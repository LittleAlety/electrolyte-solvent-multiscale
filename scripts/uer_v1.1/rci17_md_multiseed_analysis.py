#!/usr/bin/env python3
"""RCI17 - aggregate the new multi-seed DMSO MD ensemble and separate within-run vs between-seed error.

Reads 07_runs/07_液相MD/u11_dipole_rci17/RCI17_dmso_multiseed_raw.json (written by rci17_md_multiseed.py)
and the registered CFM15 ensemble (for comparison); writes
08_evidence/07_分子间相互作用/RCI17_MD_MULTISEED.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RUN = WS / "07_runs/07_液相MD/u11_dipole_rci17"
EV = WS / "08_evidence/07_分子间相互作用"

raw = json.loads((RUN / "RCI17_dmso_multiseed_raw.json").read_text(encoding="utf-8"))
cfm15 = json.loads((EV / "CFM15_PURE_MD_CONVERGENCE.json").read_text(encoding="utf-8"))
hist = cfm15["dmso_600ps_seed_ensemble"]

recs = raw["records"]
assert raw["completed"] is True and len(recs) == len(raw["seeds"]) == 5, "run incomplete"

def stats(v):
    v = np.array(v, float)
    return {"n": int(v.size), "mean": round(float(v.mean()), 4), "sd": round(float(v.std(ddof=1)), 4),
            "min": round(float(v.min()), 4), "max": round(float(v.max()), 4)}

eps = [r["epsilon_same_run"] for r in recs]
g = [r["kirkwood_g"] for r in recs]
eps_bse = [r["eps_block_se"] for r in recs]
g_bse = [r["kirkwood_g_block_se"] for r in recs]
cross = [r["cross_over_total"] for r in recs]

seeds = [{"seed": r["seed"], "eps": r["epsilon_same_run"], "eps_block_se": r["eps_block_se"],
          "g": r["kirkwood_g"], "g_block_se": r["kirkwood_g_block_se"],
          "cross_over_total": round(r["cross_over_total"], 4), "timing_s": r["timing_s"]} for r in recs]

s_eps = stats(eps); s_g = stats(g)
eps_cv = 100 * s_eps["sd"] / s_eps["mean"]
g_cv = 100 * s_g["sd"] / s_g["mean"]

# error separation: between-seed spread vs typical within-run 8-block SE
err = {
    "between_seed_eps_sd": s_eps["sd"], "between_seed_eps_cv_pct": round(eps_cv, 2),
    "within_run_eps_block_se": {"mean": round(float(np.mean(eps_bse)), 4), "min": round(float(np.min(eps_bse)), 4), "max": round(float(np.max(eps_bse)), 4)},
    "ratio_between_seed_eps_sd_to_mean_block_se": round(s_eps["sd"] / float(np.mean(eps_bse)), 2),
    "between_seed_g_sd": s_g["sd"], "between_seed_g_cv_pct": round(g_cv, 2),
    "within_run_g_block_se": {"mean": round(float(np.mean(g_bse)), 4), "min": round(float(np.min(g_bse)), 4), "max": round(float(np.max(g_bse)), 4)},
    "ratio_between_seed_g_sd_to_mean_block_se": round(s_g["sd"] / float(np.mean(g_bse)), 2),
}

converged = (eps_cv <= 5.0) and (g_cv <= 5.0)
err["interpretation"] = (
    f"Between-seed spread exceeds the within-run 8-block SE for both quantities: for epsilon the sd ({s_eps['sd']}) is "
    f"{err['ratio_between_seed_eps_sd_to_mean_block_se']}x the mean block SE ({err['within_run_eps_block_se']['mean']}; per-seed "
    f"{err['within_run_eps_block_se']['min']}-{err['within_run_eps_block_se']['max']}); for g the sd ({s_g['sd']}) is only "
    f"{err['ratio_between_seed_g_sd_to_mean_block_se']}x the mean block SE ({err['within_run_g_block_se']['mean']}; per-seed "
    f"{err['within_run_g_block_se']['min']}-{err['within_run_g_block_se']['max']}), i.e. the g block SE is itself large and unstable. "
    f"Conclusion: a single-run block SE is NOT a valid uncertainty for epsilon (underestimates seed-to-seed dispersion ~10x) and is "
    f"at best marginally smaller than seed-to-seed spread for g; seed-to-seed dispersion dominates the error budget.")
if not converged:
    verdict = (f"NOT_CONVERGED at 100 ps: new 5-seed DMSO ensemble epsilon = {s_eps['mean']} +/- {s_eps['sd']} "
               f"(range {s_eps['min']}-{s_eps['max']}, CV {eps_cv:.1f}%), Kirkwood g = {s_g['mean']} +/- {s_g['sd']} "
               f"(range {s_g['min']}-{s_g['max']}, CV {g_cv:.1f}%). Between-seed spread dominates the error budget: "
               f"epsilon sd {s_eps['sd']} vs mean within-run block SE {err['within_run_eps_block_se']['mean']} (ratio ~{err['ratio_between_seed_eps_sd_to_mean_block_se']:.0f}x); "
               f"g sd {s_g['sd']} vs mean block SE {err['within_run_g_block_se']['mean']} (ratio ~{err['ratio_between_seed_g_sd_to_mean_block_se']:.1f}x; the g block SE is itself large, 0.41-1.21). "
               f"No converged dielectric constant or 'required run length' can be claimed from 100 ps. The result is consistent with CFM15's "
               f"NOT_CONVERGED verdict for DMSO and quantifies why: sampling dispersion, not force-field bias alone, is of the same order as the "
               f"200-600 ps differences (CFM16), so the dielectric bias decomposition remains NOT_IDENTIFIABLE.")
else:
    verdict = (f"CONVERGED_AT_THIS_LENGTH by the 5% CV criterion: epsilon = {s_eps['mean']} +/- {s_eps['sd']} (CV {eps_cv:.1f}%), "
               f"g = {s_g['mean']} +/- {s_g['sd']} (CV {g_cv:.1f}%); still compare with historical 600 ps ensemble before any claim.")

out = {
    "schema": "uer.rci17.md_multiseed/1.0", "date": "2026-12-23",
    "purpose": "RCI17 multi-seed MD convergence / error separation: five new independent velocity seeds of DMSO (216 molecules) on the same fixed-charge U11-D04 setup, 30 ps equilibration + 100 ps production each, sampling every 0.2 ps (500 samples/seed), CPU (16 threads).",
    "setup": {"solvent": "dmso", "n_molecules": raw["n_molecules"], "equil_ps": raw["equil_ps"], "prod_ps": raw["prod_ps"],
              "seeds": raw["seeds"], "platform": raw["platform"], "threads": raw["threads"],
              "forcefield": recs[0]["forcefield"], "charge_model": recs[0]["charge_model"],
              "note": "Same initial positions for every seed (fixed placement RNG 20261219 in build()); seeds differ ONLY in the initial velocities drawn with setVelocitiesToTemperature(T, seed). Same protocol/settings as U11-D04 (openff-2.1.0 + NAGL charges, PME, 2 fs Langevin, switching 0.9 nm, cutoff 1.0 nm)."},
    "seeds": seeds,
    "summary": {"epsilon": s_eps, "kirkwood_g": s_g, "cross_over_total": stats(cross),
                "eps_block_se": stats(eps_bse), "g_block_se": stats(g_bse)},
    "error_separation": err,
    "historical_comparison": {
        "source": "CFM15_PURE_MD_CONVERGENCE.json dmso_600ps_seed_ensemble (5 seeds x 600 ps, 30 000 samples, 50 ps equil)",
        "historical_epsilon": hist["epsilon"], "historical_kirkwood_g": hist["kirkwood_g"],
        "historical_block_se_range": hist["block_se_range"], "historical_cross_over_total": hist["cross_over_total"],
        "historical_seed6_1200ps": cfm15["dmso_1200ps_seed6"]["epsilon_same_run"],
        "note": "Historical 600 ps ensemble: epsilon mean 44.49 sd 10.82 (CV 24.3%); g mean 2.696 sd 0.724 (CV 26.9%); seed6 1200 ps epsilon 57.97. New 100 ps ensemble spreads are compared in error_separation; the new runs are 6x shorter so the larger/equal spread is expected.",
        "new_100ps_vs_historical_600ps": {
            "eps_mean_new": s_eps["mean"], "eps_mean_historical": hist["epsilon"]["mean"],
            "eps_sd_new": s_eps["sd"], "eps_sd_historical": hist["epsilon"]["sd"],
            "g_mean_new": s_g["mean"], "g_mean_historical": hist["kirkwood_g"]["mean"],
            "g_sd_new": s_g["sd"], "g_sd_historical": hist["kirkwood_g"]["sd"],
            "note": "New 100 ps seeds (equil 30 ps) are NOT length-matched to the historical 600 ps seeds (equil 50 ps); the comparison is descriptive only (both ensembles are unconverged). New eps mean is lower than the historical 600 ps mean, but with sd 8.9 the two ensembles overlap and the difference cannot be attributed to run length from 5 seeds.",
        },
    },
    "verdict": verdict,
    "verdict_label": "CONVERGED_AT_THIS_LENGTH" if converged else "NOT_CONVERGED",
    "caveats": [
        "all five seeds share the same initial configuration (different velocities only)",
        "100 ps production is much shorter than the historical 600 ps seeds and the Debye relaxation time of DMSO (~20 ps); the epsilon estimator from total dipole fluctuations is dominated by slow collective modes",
        "8-block SE (12.5 ps blocks) is itself an underestimate when block length < correlation time; it is reported only as the within-run metric",
        "fixed-charge non-polarizable model, eps_inf = 1 convention; NOT a claim about the true dielectric constant of DMSO (experimental ~46.7-47 at 298 K, context only)",
        "new runs are local CPU (OpenMM), not ORCA; no ORCA core-hours booked for RCI17",
    ],
}
(EV / "RCI17_MD_MULTISEED.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"summary": out["summary"], "error_separation": err, "verdict": verdict}, ensure_ascii=False, indent=1))
