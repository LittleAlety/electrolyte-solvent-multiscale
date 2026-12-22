#!/usr/bin/env python3
"""CFM18 - composition dependence of the mixture dielectric response (ZERO new MD).
Reads existing 80 ps mixture runs under 07_runs/07_液相MD/u11_mixture/:
  S23 DMSO-water at x_A = 0.25, 0.50, 0.75; S23 single-composition runs at x_A = 0.50 for
  DMF-formamide, ethanol-formamide, ethylene-glycol-formamide; S24 composition summary;
  S25 DMSO-water H-bond / water-cluster statistics at x_A = 0.05 and 0.50.
Writes 08_evidence/07_分子间相互作用/CFM18_MIXTURE_COMPOSITION_DEPENDENCE.json.
"""
from __future__ import annotations
import json, math
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
MIX = WS / "07_runs/07_液相MD/u11_mixture"
EV = WS / "08_evidence/07_分子间相互作用"

s23 = {}
for fn in ["dmso_water_x0.25", "dmso_water_x0.50", "dmso_water_x0.75", "dmf_formamide_x0.50", "ethanol_formamide_x0.50", "ethylene_glycol_formamide_x0.50"]:
    s23[fn] = json.loads((MIX / f"U11_S23_{fn}.json").read_text(encoding="utf-8"))
s24 = json.loads((MIX / "U11_S24_MIXTURE_COMPOSITION.json").read_text(encoding="utf-8"))
s25 = {x: json.loads((MIX / f"U11_S25_dmso_water_x{x}_hbond.json").read_text(encoding="utf-8")) for x in ["0.05", "0.5"]}
cross = json.loads((MIX / "U11_S23_CROSS_SYSTEM_X05.json").read_text(encoding="utf-8"))

series = []
for fn, d in s23.items():
    if d["a"] == "dmso" and d["b"] == "water":
        series.append({"x_a": d["x_a"], "nA": d["nA"], "nB": d["nB"], "prod_ps": d["prod_ps"], "n_frames": d["n_frames"],
                       "epsilon_same_run": d["epsilon_same_run"], "gA": d["gA"], "gB": d["gB"],
                       "frac_self": d["frac_self"], "frac_AA": d["frac_AA"], "frac_BB": d["frac_BB"], "frac_AB": d["frac_AB"],
                       "corr_MAMB": d["corr_coef_MA_MB"], "total_M2": d["total_M2"],
                       "frac_self_A": round(d["self_A"] / d["total_M2"], 5), "frac_self_B": round(d["self_B"] / d["total_M2"], 5)})
series.sort(key=lambda r: r["x_a"])

# closure check (algebraic identity, implementation consistency only)
closure = []
for fn, d in s23.items():
    recon = d["self_A"] + d["cross_AA"] + d["self_B"] + d["cross_BB"] + d["cross_AB"]
    closure.append({"system": fn, "closure_relative_error": abs(recon - d["total_M2"]) / d["total_M2"]})
max_closure = max(c["closure_relative_error"] for c in closure)

# composition trend for DMSO-water
eps_series = [r["epsilon_same_run"] for r in series]; xs = [r["x_a"] for r in series]
ab_series = [r["frac_AB"] for r in series]; corr_series = [r["corr_MAMB"] for r in series]
non_monotonic = not (eps_series[0] <= eps_series[1] <= eps_series[2] or eps_series[0] >= eps_series[1] >= eps_series[2])
ab_rank_monotone = all(ab_series[i] > ab_series[i + 1] for i in range(len(ab_series) - 1))
corr_rank_monotone = all(corr_series[i] > corr_series[i + 1] for i in range(len(corr_series) - 1))

# H-bond / cluster comparison (water-rich x=0.05 vs equimolar x=0.5)
hb = {}
for x, d in s25.items():
    fr = d["water_cluster_size_fractions"]
    frac_single = fr.get("1", 0.0)
    frac_ge5 = sum(v for k, v in fr.items() if int(k) >= 5)
    frac_ge10 = sum(v for k, v in fr.items() if int(k) >= 10)
    max_size = max(int(k) for k, v in fr.items() if v > 0)
    hb[x] = {"x_a": d["x_a"], "n_water": d["n_water"], "prod_ps": d["prod_ps"], "n_frames": d["n_frames"],
             "ww_per_water": d["ww_per_water"], "wA_per_water": d["wA_per_water"],
             "water_water_hbonds_mean": d["water_water_hbonds_mean"], "water_to_other_hbonds_mean": d["water_to_other_hbonds_mean"],
             "frac_water_in_cluster_size_1": frac_single, "frac_water_in_cluster_size_ge5": round(frac_ge5, 4), "frac_water_in_cluster_size_ge10": round(frac_ge10, 4),
             "max_cluster_size_sampled": max_size}

cross_rows = [{"system": r["system"], "self": r["self"], "AA": r["AA"], "BB": r["BB"], "AB": r["AB"], "gA": r["gA"], "gB": r["gB"], "corr_MAMB": r["corr_MAMB"], "eps_md": r["eps_md"]} for r in cross["rows"]]
cross_eps = [r["eps_md"] for r in cross_rows]

out = {"schema": "uer.cfm18.mixture_composition_dependence/1.0", "date": "2026-12-23",
       "purpose": "CFM18: composition dependence of the existing binary-mixture MD dielectric response (zero new MD); DMSO-water x_A=0.25/0.50/0.75 plus four cross-system runs at x_A=0.50 and water H-bond/cluster statistics at x_A=0.05/0.50.",
       "dmso_water_series": series,
       "closure_check": {"max_relative_error": max_closure, "all_pass": max_closure < 1e-12, "note": "algebraic identity from the definitions - implementation consistency only, not a physical validation"},
       "trends": {"epsilon_vs_x": eps_series, "epsilon_non_monotonic": non_monotonic, "epsilon_min_at_x": xs[eps_series.index(min(eps_series))],
                  "frac_AB_vs_x": ab_series, "frac_AB_strictly_decreasing_with_x_A": ab_rank_monotone, "corr_MAMB_vs_x": corr_series, "corr_strictly_decreasing_with_x_A": corr_rank_monotone,
                  "gA_vs_x": [r["gA"] for r in series], "gB_vs_x": [r["gB"] for r in series]},
       "ideal_mixing_reference": {"status": "NOT_ESTIMABLE", "reason": "no pure-component MD runs with the same 80 ps protocol exist for water or DMSO (DMSO pure is a 600 ps run: 49.456, different protocol/length; water pure MD not present); comparing to a linear interpolation of experimental pure-liquid epsilon would mix simulation and experiment, so no excess-epsilon quantity is defined here"},
       "hbond_cluster": hb,
       "cross_system_x050": cross_rows,
       "cross_system_epsilon_range": [min(cross_eps), max(cross_eps)],
       "verdict": "DESCRIPTIVE_ONLY / NOT_CONVERGED. In the single 80 ps fixed-charge runs of DMSO-water: epsilon(x_A=0.25, 0.50, 0.75) = " + ", ".join(f"{e:.2f}" for e in eps_series) + " (non-monotonic" + (", minimum at x_A=0.50" if non_monotonic and xs[eps_series.index(min(eps_series))] == 0.5 else "") + "); the A-B cross-term share of the dipole-fluctuation variance falls from " + f"{ab_series[0]:.3f}" + " to " + f"{ab_series[-1]:.3f}" + " as x_A rises, and corr(M_A,M_B) falls from " + f"{corr_series[0]:.3f}" + " to " + f"{corr_series[-1]:.3f}" + ". Water H-bond statistics at x_A=0.05 vs 0.50: water-water H-bonds per water " + f"{hb['0.05']['ww_per_water']:.3f} vs {hb['0.5']['ww_per_water']:.3f}" + ", water-to-DMSO H-bonds per water " + f"{hb['0.05']['wA_per_water']:.3f} vs {hb['0.5']['wA_per_water']:.3f}" + ", fraction of water in clusters of size >=5 " + f"{hb['0.05']['frac_water_in_cluster_size_ge5']:.3f} vs {hb['0.5']['frac_water_in_cluster_size_ge5']:.3f}" + " (largest sampled cluster " + f"{hb['0.05']['max_cluster_size_sampled']} vs {hb['0.5']['max_cluster_size_sampled']}" + "). At x_A=0.50 four different binary systems give epsilon " + f"{min(cross_eps):.2f}-{max(cross_eps):.2f}" + ". These are single 80 ps runs without error bars; no mixing law, no composition derivative, and no excess-epsilon can be estimated from them.",
       "caveats": ["single 80 ps NVT run per composition, fixed charges, 298.15 K; no block statistics / error bars in the summary JSONs", "the three DMSO-water compositions are different runs (different seeds), so part of the non-monotonicity may be sampling noise; the source JSON says 'not converged; descriptive only'", "H-bond definition: donor = water O-H, acceptor = any O; strict geometric criterion; from a separate 60 ps run at x=0.05 and an 80 ps run at x=0.5", "no comparison with experiment is made here (no experimental mixture epsilon in the workspace)"]}

(EV / "CFM18_MIXTURE_COMPOSITION_DEPENDENCE.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out["trends"], ensure_ascii=False))
print(json.dumps(hb, ensure_ascii=False))
print("cross eps", cross_eps, "closure", max_closure)
print(out["verdict"])
