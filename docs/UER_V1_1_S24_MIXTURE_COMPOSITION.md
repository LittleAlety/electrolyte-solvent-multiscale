# U11-S24 pilot — composition dependence of component-resolved dipole fluctuation
## DMSO–water, 216 molecules, 30 ps equil + 80 ps prod (single short run each)

| x_DMSO | nA/nB | self | cross_AA | cross_BB | **cross_AB** | g_A | g_B | corr(M_A,M_B) | ε(MD) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 54/162 | 0.314 | −0.006 | 0.321 | **0.371** | 0.967 | 3.452 | 0.655 | 22.99 |
| 0.50 | 108/108 | 0.496 | 0.058 | 0.173 | **0.273** | 1.144 | 2.812 | 0.388 | 14.05 |
| 0.75 | 162/54 | 0.786 | 0.080 | 0.096 | **0.038** | 1.110 | 2.660 | 0.053 | 19.83 |

(fractions are of <M²>; AA = DMSO–DMSO, BB = water–water, AB = DMSO–water)

Observations (single short trajectories, NOT converged; descriptive only):
- the **AB cross term is largest at water-rich x=0.25 (37%)** and nearly vanishes
  at x_DMSO=0.75 (3.8 %), while the correlation coefficient of M_A and M_B falls
  from 0.66 → 0.39 → 0.05 with increasing DMSO fraction.
- ε(MD) is non-monotonic (23.0 / 14.1 / 19.8) and far below experimental
  DMSO–water values (~50–70) → the fixed-charge model is not quantitative here.
- water's partial Kirkwood factor g_B decreases (3.45 → 2.66) as DMSO replaces
  water; DMSO's g_A stays ~1.0–1.14.

Caveats: 80 ps only, one seed, ideal-volume box density, no composition-specific
equilibration checks. S24 remains partial; needs longer runs / replicates.
