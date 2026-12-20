# BR21 executed — DMSO 600 ps, 3 independent seeds (+1 earlier): NOT CONVERGED

Same protocol (216 molecules, NAGL AM1-BCC, 298.15 K, 50 ps equil + 600 ps prod),
velocities reseeded per run.

| run | g_K | block SE | eps |
|---|---:|---:|---:|
| seed 1 | 1.901 | 0.173 | 32.52 |
| seed 2 | 2.254 | 0.404 | 36.99 |
| seed 3 | 2.889 | 0.702 | 47.60 |
| earlier run (Dec 20) | 2.795 | 0.357 | 49.46 |

- g_K: mean **2.46 ± 0.47** (seed sd)
- eps: mean **41.6 ± 8.2**, range 32.5–49.5; experiment 46.7.
- **seed sd / |mean − experiment| = 1.62** -> the run-to-run scatter EXCEEDS the deviation.

## Verdict (pre-registered criterion applied)
**FAILS convergence.** 600 ps at 216 molecules does not converge the DMSO dielectric
constant: the seed scatter is comparable to (larger than) the gap to experiment.
=> The earlier claim "DMSO +5.9 % vs experiment" must be WITHDRAWN as an accidental
single-run coincidence at the high end of the scatter (consistent with the BR19
error-cancellation analysis). No quantitative dielectric prediction can be made from
these fixed-charge trajectories without the full protocol (up to 1200 ps + 3+ seeds +
larger box, which is still to be run).
