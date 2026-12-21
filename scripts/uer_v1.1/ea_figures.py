#!/usr/bin/env python3
"""Generate real-data figures for the EA state-competition study (EA12/EA13/EA14/EA16/EA17/EA22).
Only computed data are plotted; figures requiring unavailable data (density isosurface, channel
competition) are documented as NOT_ESTIMABLE and not drawn."""
from __future__ import annotations
import csv, json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

WS = Path(__file__).resolve().parents[4]
REPO = WS / "05_code/electrolyte-solvent-multiscale"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"
FIG = DOCS / "figures"
FIG.mkdir(parents=True, exist_ok=True)
SOLV = ["acetonitrile", "dme", "ec", "dmc"]
LABEL = {"acetonitrile": "AN", "dme": "DME", "ec": "EC", "dmc": "DMC"}
COLORS = {"acetonitrile": "#4C72B0", "dme": "#DD8452", "ec": "#55A868", "dmc": "#C44E52"}


def load(name):
    return json.loads((EV / name).read_text(encoding="utf-8"))


def fig2():
    d = load("U11_EA_DEFINITION_AUDIT.json")
    rows = {r["solvent"]: r for r in d["rows"]}
    bare_r2 = [rows[s]["bare_adiabatic_r2scan3c_SMD_electronic"]["value_eV"] for s in SOLV]
    bare_hl = [rows[s]["bare_adiabatic_highlevel_SMD_electronic"]["value_eV"] for s in SOLV]
    li_ad = [rows[s]["Li_complex_adiabatic_r2scan3c_SMD_electronic"]["value_eV"] for s in SOLV]
    x = np.arange(len(SOLV)); w = 0.26
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(x - w, bare_r2, w, label="bare solvent, r2SCAN-3c/SMD adiabatic (electronic)", color="#8FB3D9")
    ax.bar(x, bare_hl, w, label="bare solvent, wB97X-D4/SMD adiabatic (electronic, mixed basis)", color="#4C72B0")
    ax.bar(x + w, li_ad, w, label="Li+-solvent complex, r2SCAN-3c/SMD adiabatic (electronic; Li-centred adduct)", color="#DD8452")
    for i, v in enumerate(li_ad):
        ax.text(i + w, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels([LABEL[s] for s in SOLV])
    ax.set_ylabel("EA (eV), electronic")
    ax.set_title("EA14: bare-solvent vs Li+-complex EAs (same definition, different targets)", fontsize=10)
    ax.set_ylim(0, 1.75)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout(); fig.savefig(FIG / "EA_fig2_bare_vs_complex_EA.png", dpi=180); plt.close(fig)


def fig3():
    # real data: vertical EA and Loewdin Li spin fraction vs CN for n=1 and n=2 DME complexes
    n1 = {1: {"EA": 1.4874, "Li": 0.9573}, 2: {"EA": 1.3253, "Li": 0.9354}}
    n2 = {2: {"EA": 0.8056, "Li": 0.7563}, 3: {"EA": 0.8150, "Li": 0.7888}, 4: {"EA": 0.2968, "Li": 0.6623}}
    n2_rel = {3: {"EA": 1.0202, "Li": 0.8679}, 4: {"EA": 0.6248, "Li": 0.8297}}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.6))
    for data, label, col, mk in ((n1, "n=1 (1 DME), vertical", "#4C72B0", "o"), (n2, "n=2 (2 DME), vertical", "#DD8452", "s")):
        xs = sorted(data)
        ax1.plot(xs, [data[x]["EA"] for x in xs], marker=mk, color=col, label=label)
        ax2.plot(xs, [data[x]["Li"] for x in xs], marker=mk, color=col, label=label)
    xs = sorted(n2_rel)
    ax1.plot(xs, [n2_rel[x]["EA"] for x in xs], linestyle="--", marker="s", mfc="white", color="#C44E52", label="n=2, relaxed (adiabatic)")
    ax2.plot(xs, [n2_rel[x]["Li"] for x in xs], linestyle="--", marker="s", mfc="white", color="#C44E52", label="n=2, relaxed radical Opt")
    ax1.set_xlabel("Li coordination number CN (final optimized geometry)")
    ax1.set_ylabel("EA (eV): vertical (filled) / adiabatic relaxed (open)")
    ax1.set_xticks([1, 2, 3, 4]); ax1.set_ylim(0, 1.75)
    ax1.set_title("EA20: EA vs CN (single candidate per point; exploratory)", fontsize=10)
    ax1.annotate("n=2 CN=4: 0.297 eV\n(localization UNRESOLVED)", xy=(4, 0.2968), xytext=(2.6, 0.5), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax1.legend(fontsize=7); ax1.grid(alpha=0.25)
    ax2.axhline(0.75, color="grey", ls="--", lw=1, label="LI_CENTERED threshold 0.75 (Loewdin)")
    ax2.set_xlabel("Li coordination number CN")
    ax2.set_ylabel("Loewdin spin fraction on Li")
    ax2.set_xticks([1, 2, 3, 4]); ax2.set_ylim(0.55, 1.02)
    ax2.set_title("EA20: Loewdin Li spin vs CN (vertical vs relaxed)", fontsize=10)
    ax2.annotate("n=2 CN=4 vertical: Loewdin 0.662 (MIXED),\nMulliken 1.199 (LI) -> UNRESOLVED;\nrelaxed spin Loewdin 0.830 (LI)", xy=(4, 0.6623), xytext=(1.9, 0.60), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax2.legend(fontsize=7); ax2.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(FIG / "EA_fig3_localization_vs_coordination.png", dpi=180); plt.close(fig)


def fig4():
    ms = load("U11_EA_METHOD_SENSITIVITY.json")["rows"]
    data = {}
    for r in ms:
        if r.get("EA_vertical_eV") is None:
            continue
        b = r["basis"].lower()
        key = "r2SCAN-3c" if r["method"].startswith("r2SCAN") else ("wB97X-D4/TZVPD" if "tzvpd" in b else "wB97X-D4/TZVP")
        data.setdefault(key, {})[r["system"]] = r
    methods = ["r2SCAN-3c", "wB97X-D4/TZVP", "wB97X-D4/TZVPD"]
    x = np.arange(len(SOLV)); w = 0.25
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.3))
    for j, m in enumerate(methods):
        vals = [data.get(m, {}).get(s, {}).get("EA_vertical_eV", np.nan) for s in SOLV]
        ax1.bar(x + (j - 1) * w, vals, w, label=m)
    ax1.set_xticks(x); ax1.set_xticklabels([LABEL[s] for s in SOLV]); ax1.set_ylabel("vertical EA at frozen geometry (eV)")
    ax1.set_title("EA17: method/basis sensitivity (frozen r2SCAN geometry, SMD)"); ax1.legend(fontsize=7)
    for s in SOLV:
        # Loewdin Li spin fraction in radical; r2SCAN vertical from reference
        ms_s = {m: data.get(m, {}).get(s, {}) for m in methods}
        vals = []
        for m in methods:
            r = ms_s[m]
            v = r.get("li_spin_loewdin")
            if v is None and m == "r2SCAN-3c":
                # reference row has only li_spin_loewdin from acceptance? check
                v = r.get("li_spin_loewdin")
            vals.append(v)
        # reference row for r2SCAN lacks loewdin? use acceptance mulliken/loewdin fractions
        acc = load("U11_EA_R3_LI_ACCEPTANCE.json"); ref = {r["solvent"]: r for r in acc["rows"]}[s]
        vals[0] = ref["population_diagnostics"]["loewdin_li_fraction"]
        ax2.plot(range(len(methods)), vals, marker="o", color=COLORS[s], label=LABEL[s])
    ax2.axhline(0.75, color="grey", ls="--", lw=1)
    ax2.set_xticks(range(len(methods))); ax2.set_xticklabels(["r2SCAN-3c", "wB97X-D4/TZVP", "wB97X-D4/TZVPD"], fontsize=8)
    ax2.set_ylabel("Loewdin spin fraction on Li (radical)")
    ax2.set_ylim(0.7, 1.02)
    ax2.set_title("EA17: localization vs method/basis (default threshold 0.75)"); ax2.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / "EA_fig4_method_basis_sensitivity.png", dpi=180); plt.close(fig)


def fig5():
    rc = load("U11_EA_RANKING_COMPRESSION.json")
    ds = rc["datasets"]
    bare = ds["bare_adiabatic_r2scan3c_SMD_electronic"]; comp = ds["Li_complex_adiabatic_r2scan3c_SMD_electronic"]
    x = np.arange(len(SOLV)); w = 0.35
    fig, ax = plt.subplots(figsize=(8, 4.3))
    ax.bar(x - w / 2, [bare[s] for s in SOLV], w, label="bare solvent EA (r2SCAN-3c/SMD adiabatic, electronic)", color="#4C72B0")
    ax.bar(x + w / 2, [comp[s] for s in SOLV], w, label="Li+-complex EA (r2SCAN-3c/SMD adiabatic; Li-centred)", color="#DD8452")
    for i, s in enumerate(SOLV):
        ax.text(i - w / 2, bare[s] + 0.015, f"{bare[s]:.3f}", ha="center", fontsize=7)
        ax.text(i + w / 2, comp[s] + 0.015, f"{comp[s]:.3f}", ha="center", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels([LABEL[s] for s in SOLV]); ax.set_ylabel("EA (eV)")
    ax.set_title("EA22: ranking before/after state check -> NO_VALID_SOLVENT_RANKING (strict)\nrange compression 89.9%, Spearman = -1.0 (exploratory, 4 molecules)")
    ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / "EA_fig5_ranking_before_after_state_filter.png", dpi=180); plt.close(fig)


def fig_extra_attachment():
    rows = list(csv.DictReader(open(DOCS / "EA_ATTACHMENT_DENSITY.csv", encoding="utf-8")))
    sel = [r for r in rows if r["state"].startswith("vertical") and r["method"] in ("r2SCAN-3c/SMD", "wB97X-D4/def2-tzvp")]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    labels = [f"{LABEL[r['solvent']]}\n{'TZVP' if 'tzvp' in r['method'].lower() else 'r2SCAN'}" for r in sel]
    spin = [float(r["mulliken_spin_fraction_li_radical"]) for r in sel]
    att_m = [float(r["mulliken_attachment_fraction_li"]) for r in sel]
    att_l = [float(r["loewdin_attachment_fraction_li"]) for r in sel]
    idx = np.arange(len(sel)); w = 0.25
    ax.bar(idx - w, spin, w, label="spin fraction on Li (Mulliken total spin)")
    ax.bar(idx, att_m, w, label="attachment fraction on Li (Mulliken charge change)")
    ax.bar(idx + w, att_l, w, label="attachment fraction on Li (Loewdin charge change)")
    ax.set_xticks(idx); ax.set_xticklabels(labels, fontsize=7, rotation=30, ha="right")
    ax.set_ylabel("fraction on Li"); ax.set_ylim(0, 1.35); ax.axhline(0.75, color="grey", ls="--", lw=1)
    ax.set_title("EA16: spin density vs electron attachment density on Li (r2SCAN-3c and wB97X-D4/TZVP)")
    ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / "EA_fig_extra_spin_vs_attachment.png", dpi=180); plt.close(fig)


def main():
    fig2(); fig3(); fig4(); fig5(); fig_extra_attachment()
    print("figures written to", FIG)
    for p in sorted(FIG.glob("*.png")):
        print(p.name, p.stat().st_size)


if __name__ == "__main__":
    main()
