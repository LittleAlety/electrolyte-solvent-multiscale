# BR21 executed — DMSO 600 ps, 5 seeded runs + 1 earlier: SCATTER, not a converged value

Same protocol (216 molecules, NAGL AM1-BCC, 298.15 K, 50 ps equil + 600 ps prod),
velocities reseeded per run.

| run | g_K | block SE | eps |
|---|---:|---:|---:|
| seed 1 | 1.901 | 0.173 | 32.52 |
| seed 2 | 2.254 | 0.404 | 36.99 |
| seed 3 | 2.889 | 0.702 | 47.60 |
| seed 4 | 3.805 | 0.812 | 60.59 |
| seed 5 | 2.632 | 0.463 | 44.75 |
| earlier run (Dec 20) | 2.795 | 0.357 | 49.46 |

- g_K: **2.71 ± 0.65** (seed sd, n=6)
- eps: **45.3 ± 9.9**, range **32.5 – 60.6**; experiment 46.7
- |mean − experiment| = 1.4 while the seed sd = 9.9 -> **sd / |deviation| = 7.2**

## Verdict (pre-registered criterion applied honestly)
**Convergence FAILS.** 600 ps at 216 molecules does not converge the DMSO dielectric constant.
Two separate statements must be kept apart:
1. the **ensemble mean** (45.3) is close to experiment (46.7, −3 %) — the model may be
   approximately unbiased for DMSO **in the ensemble average**;
2. the **single-run scatter** is ±9.9 (≈22 % of the value), far larger than any precision
   claim. Therefore a single run's agreement (e.g. the earlier +5.9 %) is NOT evidence of
   accuracy, and no quantitative per-run dielectric prediction is defensible.
Reaching the pre-registered criterion (SE < 0.15 g and run-to-run convergence) would need
much longer trajectories and/or more seeds than run here.

## Longer trajectory test (seed 6, 1200 ps)

| run | prod_ps | g_K | eps |
|---|---:|---:|---:|
| seed 6 | 1200 | 3.412 | 57.97 |

A 1200 ps single run does **not** approach the experimental 46.7; it sits near the TOP of the
600 ps scatter band (32.5–60.6). Conclusion: neither 600 ps nor 1200 ps gives a converged
single-trajectory estimate; only an ensemble average over seeds lands near experiment
(45.3 ± 9.9 vs 46.7, −3 %).
