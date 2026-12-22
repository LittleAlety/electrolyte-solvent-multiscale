#!/usr/bin/env python3
"""CFM17 — component-resolved dipole fluctuation decomposition from existing mixture MD runs.

For each mixture run (real data in 07_runs/07_液相MD/u11_mixture/U11_S23_*.json):
  M = M_A + M_B
  <M^2> = self_A + cross_AA + self_B + cross_BB + 2<M_A.M_B>
Closure check: |self_A + cross_AA + self_B + cross_BB + cross_AB - total_M2| / total_M2
Also reports:
  - fraction of total variance carried by AA self/cross, BB self/cross, AB cross
  - correlation coefficient corr(M_A, M_B)
  - the implied Kirkwood-like g factors gA = <M_A^2>/self_A, gB = <M_B^2>/self_B
  - closure-implied eps from the same-run formula (only as reported; not re-derived)
No new MD is run; these are short (80 ps) descriptive trajectories (see note field of each JSON).
"""
from __future__ import annotations
import csv
import json
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
MIX = WS / "07_runs/07_液相MD/u11_mixture"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"


def main():
    rows = []
    for p in sorted(MIX.glob("U11_S23_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if "total_M2" not in d:
            continue
        total = float(d["total_M2"])
        sA = float(d["self_A"]); sB = float(d["self_B"])
        cAA = float(d["cross_AA"]); cBB = float(d["cross_BB"]); cAB = float(d["cross_AB"])
        recons = sA + cAA + sB + cBB + cAB
        closure = abs(recons - total) / total if total else None
        rows.append({
            "file": p.name, "a": d.get("a"), "b": d.get("b"), "x_a": d.get("x_a"), "nA": d.get("nA"), "nB": d.get("nB"),
            "prod_ps": d.get("prod_ps"), "n_frames": d.get("n_frames"), "box_edge_nm": d.get("box_edge_nm"),
            "self_A": sA, "self_B": sB, "cross_AA": cAA, "cross_BB": cBB, "cross_AB": cAB, "total_M2": total,
            "reconstructed_M2": recons, "closure_relative_error": closure,
            "closure_pass": bool(closure is not None and closure < 1e-9),
            "frac_self_A": sA / total, "frac_cross_AA": cAA / total, "frac_self_B": sB / total, "frac_cross_BB": cBB / total, "frac_cross_AB": cAB / total,
            "gA": d.get("gA"), "gB": d.get("gB"), "corr_coef_MA_MB": d.get("corr_coef_MA_MB"),
            "epsilon_same_run": d.get("epsilon_same_run"), "note": d.get("note"),
        })
    cols = ["file", "a", "b", "x_a", "nA", "nB", "prod_ps", "n_frames", "box_edge_nm",
            "self_A", "self_B", "cross_AA", "cross_BB", "cross_AB", "total_M2", "reconstructed_M2", "closure_relative_error", "closure_pass",
            "frac_self_A", "frac_cross_AA", "frac_self_B", "frac_cross_BB", "frac_cross_AB", "gA", "gB", "corr_coef_MA_MB", "epsilon_same_run", "note"]
    with open(DOCS / "MIXTURE_DIPOLE_COVARIANCE.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    with open(DOCS / "MIXTURE_FLUCTUATION_DECOMPOSITION.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "a", "b", "x_a", "frac_self_A", "frac_cross_AA", "frac_self_B", "frac_cross_BB", "frac_cross_AB", "closure_relative_error", "closure_pass", "epsilon_same_run"], extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    out = {"schema": "uer.cfm17.mixture_fluctuation/1.0",
           "purpose": "CFM17: component-resolved decomposition of dipole-fluctuation variance in existing binary-mixture MD runs; closure check Var(M)=self_A+cross_AA+self_B+cross_BB+2<M_A.M_B>",
           "n_runs": len(rows), "all_closure_pass": all(r["closure_pass"] for r in rows),
           "max_closure_relative_error": max((r["closure_relative_error"] or 0) for r in rows) if rows else None,
           "rows": rows,
           "caveats": ["short NVT runs (prod_ps ~80 ps), fixed charges, 298.15 K; notes in source JSONs say 'not converged; descriptive only'",
                       "no statistical error bars / block averaging available from the summary JSONs",
                       "component dipole sums use the existing md_mixture_dipole.py definition (d_i = sum q r * E); cross_AB already includes the factor 2",
                       "charged systems not present in these runs (neutral mixtures only)"]}
    (EV / "CFM17_MIXTURE_FLUCTUATION.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("runs", len(rows), "all closure pass:", out["all_closure_pass"], "max rel err", out["max_closure_relative_error"])
    for r in rows:
        print(f"{r['a']:>12s}-{r['b']:<12s} xA={r['x_a']} selfA={r['frac_self_A']:.3f} crossAA={r['frac_cross_AA']:.3f} selfB={r['frac_self_B']:.3f} crossBB={r['frac_cross_BB']:.3f} AB={r['frac_cross_AB']:.3f} corr={r['corr_coef_MA_MB']} eps={r['epsilon_same_run']} closure={r['closure_relative_error']:.2e}")


if __name__ == "__main__":
    main()
