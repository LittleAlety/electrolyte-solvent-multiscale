# -*- coding: utf-8 -*-
"""B01-B04 (first version): method alignment, property-dependent surrogate accuracy, ranking stability and
absolute-vs-difference separation, on the existing v1.1 EA evidence tables.

Sources (frozen v1.1 docs, zero new compute):
  docs/EA_METHOD_SENSITIVITY.csv  : 4 Li+-solvent complexes (ec, dme, acetonitrile, dmc) x 3 levels (r2SCAN-3c, wB97X-D4/def2-TZVP, wB97X-D4/def2-TZVPD)
                                    vertical SP at frozen r2SCAN cation geometry
  docs/EA_RANKING_COMPRESSION.csv : 5 protocol datasets x 4 bare solvents (acetonitrile, dme, ec, dmc)
Outputs outputs/uer_v1_2/q1/B01..B04 csv + B01_B04_SUMMARY.json
"""
from __future__ import annotations
import csv, io, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q1"
OUT.mkdir(parents=True, exist_ok=True)

def write_csv(path, rows):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    cols = list(rows[0].keys()); w.writerow(cols)
    for r in rows: w.writerow([r[c] for c in cols])
    path.write_text(buf.getvalue(), encoding="utf-8")

def rankdata(x):
    x = np.asarray(x, dtype=float); order = np.argsort(x); ranks = np.empty(len(x))
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]: j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0 + 1
        i = j + 1
    return ranks

def spearman(a, b):
    ra, rb = rankdata(a), rankdata(b)
    return float(np.corrcoef(ra, rb)[0, 1])

def kendall_tau_b(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); n = len(a); c = d = 0
    for i in range(n):
        for j in range(i + 1, n):
            da = np.sign(a[i] - a[j]); db = np.sign(b[i] - b[j])
            if da * db > 0: c += 1
            elif da * db < 0: d += 1
    return (c - d) / (c + d) if c + d else float("nan")

# ---------------- B01 alignment ----------------
ms = list(csv.DictReader(open(ROOT / "docs/EA_METHOD_SENSITIVITY.csv", encoding="utf-8-sig")))
assert len(ms) == 12
def level_of(r):
    if r["method"] == "r2SCAN-3c": return "r2SCAN-3c/def2-mTZVPP"
    return "wB97X-D4/" + r["basis"].upper()
rows = []
for r in ms:
    rows.append({"system": r["system"], "level": level_of(r), "method": r["method"], "basis": r["basis"], "state_type": r["state_type"],
                 "EA_vertical_eV": float(r["EA_vertical_eV"]), "S2_radical": float(r["S2_radical"]), "li_spin_mulliken": float(r["li_spin_mulliken"]),
                 "li_spin_loewdin": float(r["li_spin_loewdin"]), "solvent_spin_loewdin": (float(r["solvent_spin_loewdin"]) if r["solvent_spin_loewdin"] != "" else None),
                 "electron_localization": r["electron_localization"],
                 "geometry_alignment": "same frozen r2SCAN cation geometry (vertical SP)",
                 "aligned_for_comparison": True})
write_csv(OUT / "B01_METHOD_ALIGNMENT.csv", rows)

by = {(r["system"], r["level"]): r for r in rows}
systems = sorted({r["system"] for r in rows})
levels = ["r2SCAN-3c/def2-mTZVPP", "wB97X-D4/DEF2-TZVP", "wB97X-D4/DEF2-TZVPD"]
assert all((s, l) in by for s in systems for l in levels)

# ---------------- B02 surrogate accuracy (reference = wB97X-D4/def2-TZVP) ----------------
REF = "wB97X-D4/DEF2-TZVP"
b02 = []
for s in systems:
    ref = by[(s, REF)]
    for lv in ["r2SCAN-3c/def2-mTZVPP", "wB97X-D4/DEF2-TZVPD"]:
        v = by[(s, lv)]
        b02.append({"system": s, "surrogate": lv, "reference": REF, "EA_surrogate_eV": v["EA_vertical_eV"], "EA_reference_eV": ref["EA_vertical_eV"],
                    "EA_error_eV": round(v["EA_vertical_eV"] - ref["EA_vertical_eV"], 4),
                    "li_spin_loewdin_surrogate": v["li_spin_loewdin"], "li_spin_loewdin_reference": ref["li_spin_loewdin"],
                    "li_spin_loewdin_error": round(v["li_spin_loewdin"] - ref["li_spin_loewdin"], 4)})
write_csv(OUT / "B02_SURROGATE_ACCURACY.csv", b02)

def metrics(errs):
    e = np.array(errs, float)
    return {"n": int(len(e)), "MAE": round(float(np.mean(np.abs(e))), 4), "bias": round(float(np.mean(e)), 4), "max_abs": round(float(np.max(np.abs(e))), 4), "RMSE": round(float(np.sqrt(np.mean(e ** 2))), 4)}

r2_ea = [by[(s, "r2SCAN-3c/def2-mTZVPP")]["EA_vertical_eV"] for s in systems]
ref_ea = [by[(s, REF)]["EA_vertical_eV"] for s in systems]
tzvpd_ea = [by[(s, "wB97X-D4/DEF2-TZVP")]["EA_vertical_eV"] for s in systems]
tzvp_ea = ref_ea
b02_summary = {
    "reference": REF,
    "r2SCAN3c_vs_wB97X_TZVP_EA": {**metrics([by[(s, "r2SCAN-3c/def2-mTZVPP")]["EA_vertical_eV"] - by[(s, REF)]["EA_vertical_eV"] for s in systems]),
                                   "spearman_rank": round(spearman(r2_ea, ref_ea), 4), "kendall_tau_b": round(kendall_tau_b(r2_ea, ref_ea), 4)},
    "wB97X_TZVPD_vs_TZVP_EA": {**metrics([by[(s, "wB97X-D4/DEF2-TZVPD")]["EA_vertical_eV"] - by[(s, REF)]["EA_vertical_eV"] for s in systems]),
                               "spearman_rank": round(spearman(tzvpd_ea, tzvp_ea), 4)},
    "li_spin_loewdin_r2SCAN_vs_wB97X_TZVP": metrics([by[(s, "r2SCAN-3c/def2-mTZVPP")]["li_spin_loewdin"] - by[(s, REF)]["li_spin_loewdin"] for s in systems]),
    "li_spin_loewdin_wB97X_TZVPD_vs_TZVP": metrics([by[(s, "wB97X-D4/DEF2-TZVPD")]["li_spin_loewdin"] - by[(s, REF)]["li_spin_loewdin"] for s in systems]),
    "properties_covered": ["EA_vertical (eV)", "Li Loewdin/Mulliken spin fraction", "electron localization label"],
    "properties_not_yet_covered": ["mu", "alpha", "HOMO", "LUMO", "gap", "IP", "oxidation free energy (not yet aligned across methods in a single frozen table)"],
}
# ---------------- B03 ranking stability ----------------
rc = list(csv.DictReader(open(ROOT / "docs/EA_RANKING_COMPRESSION.csv", encoding="utf-8-sig")))
protos = {}
for r in rc:
    if r["record_type"] == "value" and r["EA_eV"] != "":
        protos.setdefault(r["dataset"], {})[r["solvent"]] = float(r["EA_eV"])
assert len(protos) == 5
solv = ["acetonitrile", "dme", "ec", "dmc"]
for p in protos: assert set(protos[p]) == set(solv), (p, protos[p].keys())
def ranks_of(vals):  # rank 1 = highest EA
    v = np.array(vals, float); order = np.argsort(-v); rk = np.empty(len(v), int)
    for i, o in enumerate(order): rk[o] = i + 1
    return rk
names = list(protos.keys())
b03 = []
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a = [protos[names[i]][s] for s in solv]; b = [protos[names[j]][s] for s in solv]
        ra, rb = ranks_of(a), ranks_of(b)
        inversions = sum(1 for x in range(4) for y in range(x + 1, 4) if (a[x] - a[y]) * (b[x] - b[y]) < 0)
        b03.append({"protocol_A": names[i], "protocol_B": names[j], "spearman": round(spearman(a, b), 4), "kendall_tau_b": round(kendall_tau_b(a, b), 4),
                    "top1_match": bool(ra[0] == rb[0]), "top2_overlap": int(len(set(np.argsort(-np.array(a))[:2]) & set(np.argsort(-np.array(b))[:2]))),
                    "pairwise_inversions": int(inversions), "max_abs_rank_diff": int(np.max(np.abs(ra - rb))),
                    "ranking_A": ">".join([solv[k] for k in np.argsort(-np.array(a))]), "ranking_B": ">".join([solv[k] for k in np.argsort(-np.array(b))]),
                    "max_abs_EA_diff_eV": round(float(np.max(np.abs(np.array(a) - np.array(b)))), 4)})
write_csv(OUT / "B03_RANK_STABILITY.csv", b03)
# ---------------- B04 absolute vs difference ----------------
diffs = {s: by[(s, REF)]["EA_vertical_eV"] - by[(s, "r2SCAN-3c/def2-mTZVPP")]["EA_vertical_eV"] for s in systems}
mean_shift = float(np.mean(list(diffs.values())))
b04 = []
for s in systems:
    raw = by[(s, "r2SCAN-3c/def2-mTZVPP")]["EA_vertical_eV"]; ref = by[(s, REF)]["EA_vertical_eV"]
    b04.append({"system": s, "r2SCAN_EA_eV": raw, "wB97X_TZVP_EA_eV": ref, "difference_eV": round(ref - raw, 4),
                "residual_after_constant_offset_eV": round((ref - raw) - mean_shift, 4),
                "abs_error_before_offset": round(abs(ref - raw), 4), "abs_error_after_offset": round(abs((ref - raw) - mean_shift), 4),
                "ratio_surrogate_over_reference": round(raw / ref, 4)})
write_csv(OUT / "B04_ABSOLUTE_VS_DIFFERENCE.csv", b04)
b04_summary = {"mean_shift_wB97X_minus_r2SCAN_eV": round(mean_shift, 4), "sd_shift_eV": round(float(np.std(list(diffs.values()), ddof=1)), 4),
               "MAE_before_offset_eV": round(float(np.mean([abs(v) for v in diffs.values()])), 4), "MAE_after_constant_offset_eV": round(float(np.mean([abs(v - mean_shift) for v in diffs.values()])), 4),
               "pearson_r": round(float(np.corrcoef(r2_ea, ref_ea)[0, 1]), 4), "spearman": round(spearman(r2_ea, ref_ea), 4),
               "ranking_r2SCAN": ">".join([systems[k] for k in np.argsort(-np.array(r2_ea))]), "ranking_wB97X_TZVP": ">".join([systems[k] for k in np.argsort(-np.array(ref_ea))]),
               "note": "A constant mean shift does not change Pearson correlation or ranks; the residual spread of the shift is the part a constant calibration cannot remove."}
summary = {"schema": "uer.v1_2.b01_b04/1.0", "generated_at": rg.now_iso(), "n_systems": len(systems), "systems": systems, "levels": levels,
           "B01": {"aligned_rows": len(rows), "geometry": "vertical SP at frozen r2SCAN cation geometry for all 12 rows", "state": "vertical radical SP", "units": "eV"},
           "B02": b02_summary, "B03": {"n_protocols": len(names), "n_solvents": len(solv), "n_pairs": len(b03),
                                        "min_spearman": min(r["spearman"] for r in b03), "max_spearman": max(r["spearman"] for r in b03),
                                        "n_pairs_with_inversion": sum(1 for r in b03 if r["pairwise_inversions"] > 0),
                                        "protocols": names},
           "B04": b04_summary, "new_core_hours": 0.0,
           "limitations": ["Only EA_vertical and Li spin/localization are aligned across methods here (4 systems x 3 levels); other properties (mu, alpha, HOMO/LUMO/gap, IP, oxidation free energy) are not yet in one frozen aligned table -> B02 partial.",
                           "All EA rows are vertical SP at frozen r2SCAN cation geometry; no adiabatic comparison across methods here.",
                           "n=4 systems: rank correlations (Spearman/Kendall) are descriptive only, with no statistical power; they are NOT a surrogate-certification result.",
                           "The five ranking protocols in EA_RANKING_COMPRESSION differ in state (bare vs Li-complex, vertical vs adiabatic, gas vs SMD) as well as method, so B03 differences mix protocol and method effects."]}
rg.atomic_write_json(OUT / "B01_B04_SUMMARY.json", summary, allow_overwrite=True)
print("B02 r2SCAN vs wB97X-TZVP EA:", b02_summary["r2SCAN3c_vs_wB97X_TZVP_EA"])
print("B02 TZVPD vs TZVP EA:", b02_summary["wB97X_TZVPD_vs_TZVP_EA"])
print("B02 Li spin Loewdin r2SCAN vs wB97X:", b02_summary["li_spin_loewdin_r2SCAN_vs_wB97X_TZVP"])
print("B03 protocols:", names)
print("B03 spearman range", summary["B03"]["min_spearman"], summary["B03"]["max_spearman"], "inversion pairs", summary["B03"]["n_pairs_with_inversion"])
for r in b03: print("   ", r["protocol_A"][:34], "vs", r["protocol_B"][:34], "rho", r["spearman"], "tau", r["kendall_tau_b"], "inv", r["pairwise_inversions"], "top1", r["top1_match"])
print("B04:", b04_summary)
for r in b04: print("   ", r["system"], r["r2SCAN_EA_eV"], r["wB97X_TZVP_EA_eV"], r["difference_eV"], r["residual_after_constant_offset_eV"])
