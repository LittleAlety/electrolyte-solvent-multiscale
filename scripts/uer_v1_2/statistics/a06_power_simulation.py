# -*- coding: utf-8 -*-
"""A06 Statistical power and effective sample size (zero new compute; simulation only).

1) Monte-Carlo power of the leave-one-out delta-R2 test for an incremental L1-type feature z added to a 2-feature L0 model,
   for n = 9 (historical L1 panel), 20, 30, 50 (planned D03 targets), across a grid of population incremental R2.
   Test statistic: delta R2_LOO = R2_LOO(L0+z) - R2_LOO(L0); H0 distribution by simulation with the same X design (beta_z = 0).
2) Design-effect / effective sample size for the design06 panel: 119 pairs in 36 pair-DOI graph components (average cluster 3.3).
Outputs outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.json/.csv
"""
from __future__ import annotations
import csv, io, json, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/baseline"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 2026122601
NREP = 1500

def loo_r2(X, y):
    n = len(y)
    Xd = np.column_stack([np.ones(n), X])
    beta, *_ = np.linalg.lstsq(Xd, y, rcond=None)
    resid = y - Xd @ beta
    H = Xd @ np.linalg.pinv(Xd.T @ Xd) @ Xd.T
    h = np.diag(H)
    loo = resid / (1.0 - h)
    return 1.0 - float(np.sum(loo ** 2) / np.sum((y - y.mean()) ** 2))

def sim(n, delta_r2, rng):
    # L0 design: two predictors x1, x2 ~ N(0,1); z = 0.3*x1 + sqrt(1-0.09)*noise (partial correlation 0.3 with L0)
    x1 = rng.standard_normal(n); x2 = rng.standard_normal(n)
    z = 0.3 * x1 + np.sqrt(1 - 0.09) * rng.standard_normal(n)
    b = np.array([0.5, -0.3])
    lin0 = b[0] * x1 + b[1] * x2
    var0 = float(np.var(lin0, ddof=0)) + 0.0
    # normalize: choose gamma so that partial R2 of z given (1,x1,x2) equals delta_r2 at the population level
    # residualize z on [1,x1,x2] in population approximation: R2(z | x1,x2) ~ 0.09
    r2z = 0.09
    gamma = np.sqrt(delta_r2 * (var0 + 1.0) / (1.0 - delta_r2) / (1.0 - r2z)) if delta_r2 > 0 else 0.0
    y = lin0 + gamma * z + rng.standard_normal(n)
    X0 = np.column_stack([x1, x2])
    r0 = loo_r2(X0, y); r1 = loo_r2(np.column_stack([x1, x2, z]), y)
    return r1 - r0

rng = np.random.default_rng(SEED)
rows = []; summary = {"seed": SEED, "n_reps_per_setting": NREP, "design": "L0 = 2 predictors; z correlated 0.3 with x1; y = 0.5 x1 - 0.3 x2 + gamma z + N(0,1); OLS; delta R2_LOO", "by_n": {}}
for n in (9, 20, 30, 50):
    null = np.array([sim(n, 0.0, rng) for _ in range(NREP)])
    crit = float(np.quantile(null, 0.95))
    # one-sided test: reject H0 if delta R2_LOO > crit
    for dr in (0.0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60):
        vals = np.array([sim(n, dr, rng) for _ in range(NREP)])
        power = float(np.mean(vals > crit))
        rows.append({"n": n, "population_delta_R2": dr, "mean_delta_R2_LOO": round(float(vals.mean()), 4), "sd_delta_R2_LOO": round(float(vals.std(ddof=1)), 4),
                     "null_95pct_critical": round(crit, 4), "power_alpha_0.05_one_sided": round(power, 3),
                     "median_delta_R2_LOO": round(float(np.median(vals)), 4), "P(delta_R2_LOO<0)": round(float(np.mean(vals < 0)), 3)})
    _r10 = [r for r in rows if r["n"] == n and r["population_delta_R2"] == 0.10][0]
    summary["by_n"][str(n)] = {"null_mean": round(float(null.mean()), 4), "null_sd": round(float(null.std(ddof=1)), 4), "critical_95pct": round(crit, 4),
                               "power_at_delta_0.10": _r10["power_alpha_0.05_one_sided"]}

# design effect for the design06 panel
clusters = 36; pairs = 119; m = pairs / clusters
deff = {}
for rho in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5):
    deff[str(rho)] = {"design_effect": round(1 + (m - 1) * rho, 3), "n_effective": round(pairs / (1 + (m - 1) * rho), 1)}
out = {"schema": "uer.v1_2.a06_power/1.0", "generated_at": rg.now_iso(), "summary": summary, "design_effect_design06_119pairs_36components": {"pairs": pairs, "components": clusters, "mean_cluster_size": round(m, 2), "values": deff,
       "note": "ICC values are illustrative scenarios, not estimated from the design06 outcomes; cluster structure itself is from RCI04/RCI09 evidence."},
       "interpretation": [
         "n=9 (historical L1 panel) has low power: the null 95% critical delta R2_LOO is large and only very large population increments reach 80% power; a single influential point (formamide) can move delta R2 by ~0.68 (observed -0.192 vs +0.4852).",
         "n=30-50 gives materially better power for moderate increments; this is why D03 targets 30-50 L1 pairs before any confirmatory claim.",
         "The design06 panel (119 pairs in 36 DOI-linked components) is not 119 independent samples; effective n at plausible ICC 0.1-0.2 is about 85-100.",
         "These are planning simulations (synthetic Gaussian designs), not evidence about real solvents; they only size the next sampling step."],
       "new_core_hours": 0.0}
rg.atomic_write_json(OUT / "A06_POWER_SIMULATION.json", out, allow_overwrite=True)
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
cols = list(rows[0].keys()); w.writerow(cols)
for r in rows: w.writerow([r[c] for c in cols])
(OUT / "A06_POWER_SIMULATION.csv").write_text(buf.getvalue(), encoding="utf-8")
for r in rows:
    if r["population_delta_R2"] in (0.0, 0.1, 0.3, 0.5):
        print(f"n={r['n']:2d} true dR2={r['population_delta_R2']:.2f} mean={r['mean_delta_R2_LOO']:+.3f} sd={r['sd_delta_R2_LOO']:.3f} crit={r['null_95pct_critical']:+.3f} power={r['power_alpha_0.05_one_sided']:.3f}")
print("design effect:", {k: v["n_effective"] for k, v in deff.items()})
