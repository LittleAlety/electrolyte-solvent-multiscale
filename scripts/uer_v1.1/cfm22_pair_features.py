#!/usr/bin/env python3
"""CFM22 (partial, honest): build the real pairwise-interaction feature table from the 168 computed
dimer/trimer ORCA jobs and test, at the FEATURE level, whether the 'L1 pairwise increment' would be
concentrated in formamide-containing pairs.

What this does NOT do: it does not claim a model ΔR² gain, because the historical 9-pair mixture
label table (dev_mean per binary pair) is not present in the current workspace snapshot. That claim is
recorded as NOT_ESTIMABLE with the blockers, rather than fabricated.
"""
from __future__ import annotations
import csv
import json
import re
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"
JOBS = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs"
HARTREE_KCAL = 627.509474


def energy_from_out(p: Path):
    if not p.exists():
        return None
    t = p.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    return float(e[-1]) if e else None


def main():
    # 1) collect energies: prefer downloaded results, fall back to local input dirs (no energy there)
    names = [p.name for p in JOBS.iterdir() if p.is_dir() and (p.name.startswith("dimer_") or p.name.startswith("tri_") or p.name.startswith("monomer_"))]
    energies = {}
    for n in names:
        e = energy_from_out(RES / n / "job.out")
        if e is None:
            e = energy_from_out(JOBS / n / "job.out")
        if e is not None:
            energies[n] = e
    monomers = {n: v for n, v in energies.items() if n.startswith("monomer_")}
    dimers = {n: v for n, v in energies.items() if n.startswith("dimer_")}
    print("dirs", len(names), "with energy", len(energies), "monomers", len(monomers), "dimers", len(dimers))

    def mono(name):
        return monomers.get("monomer_" + name)

    rows = []
    for d, e in dimers.items():
        body = d[len("dimer_"):]
        if "__" not in body:
            continue
        a, b = body.split("__", 1)
        ea, eb = mono(a), mono(b)
        rec = {"pair": body, "A": a, "B": b, "E_dimer_Eh": e, "formamide_involved": ("formamide" in body)}
        if ea is not None and eb is not None:
            rec["dE_kcal"] = round((e - ea - eb) * HARTREE_KCAL, 3)
        rows.append(rec)
    # homodimer references for a synergy proxy
    homo = {r["A"]: r["dE_kcal"] for r in rows if r["A"] == r["B"] and "dE_kcal" in r}
    for r in rows:
        if r["A"] != r["B"] and "dE_kcal" in r and r["A"] in homo and r["B"] in homo:
            r["synergy_proxy_kcal"] = round(r["dE_kcal"] - 0.5 * (homo[r["A"]] + homo[r["B"]]), 3)
    ok = [r for r in rows if "dE_kcal" in r]
    syn = [r for r in rows if "synergy_proxy_kcal" in r]
    with open(DOCS / "L1_PAIR_ENERGY_TABLE.csv", "w", encoding="utf-8", newline="") as f:
        cols = ["pair", "A", "B", "E_dimer_Eh", "dE_kcal", "synergy_proxy_kcal", "formamide_involved"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

    def stats(vals):
        if not vals:
            return None
        vs = sorted(vals)
        n = len(vs)
        med = vs[n // 2] if n % 2 else 0.5 * (vs[n // 2 - 1] + vs[n // 2])
        return {"n": n, "min": round(vs[0], 3), "median": round(med, 3), "max": round(vs[-1], 3)}

    fa = [r["synergy_proxy_kcal"] for r in syn if r["formamide_involved"]]
    nf = [r["synergy_proxy_kcal"] for r in syn if not r["formamide_involved"]]
    dE_fa = [r["dE_kcal"] for r in ok if r["formamide_involved"]]
    dE_nf = [r["dE_kcal"] for r in ok if not r["formamide_involved"]]
    summary = {
        "schema": "uer.cfm22.l1_pair_features/1.0",
        "purpose": "CFM22 partial: real pairwise interaction energies from computed dimer jobs; feature-level test of the formamide-dependence hypothesis",
        "counts": {"dimer_dirs": len(dimers), "pairs_with_energy": len(ok), "pairs_with_synergy_proxy": len(syn),
                   "monomers_available": len(monomers)},
        "dE_kcal": {"formamide_involved": stats(dE_fa), "no_formamide": stats(dE_nf)},
        "synergy_proxy_kcal": {"formamide_involved": stats(fa), "no_formamide": stats(nf)},
        "NOT_ESTIMABLE": {"L1_delta_R2_formamide_dependence":
                          "historical 9-pair mixture label table (dev_mean per binary pair) is absent from the current workspace snapshot; the n=9 exploratory claim (dR2=+0.485, p=0.0055, CI[-0.126,0.901], minus-formamide dR2=-0.192) cannot be reproduced or refuted here without those labels",
                          "what_would_unblock": "locate/restore the mixture label table (85 systems/25 DOI) or recompute dev_mean from primary DOE sources"},
        "interpretation_limit": "synergy_proxy is a feature-space quantity (dE_AB - mean of homodimers); it is NOT a model increment and cannot substitute for a Delta-R2 test",
    }
    (EV / "CFM22_L1_PAIR_FEATURES.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary["dE_kcal"], ensure_ascii=False))
    print(json.dumps(summary["synergy_proxy_kcal"], ensure_ascii=False))


if __name__ == "__main__":
    main()
