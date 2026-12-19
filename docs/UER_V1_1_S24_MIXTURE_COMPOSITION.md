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

## Round 48: four systems at x=0.5 (single 80 ps runs each)

| system | self | AA | BB | **AB** | gA | gB | corr | eps(MD) | dev |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DMSO–water | 0.496 | 0.058 | 0.173 | 0.273 | 1.144 | 2.812 | 0.388 | 14.05 | 6.56 |
| DMF–formamide | 0.714 | −0.065 | 0.081 | 0.269 | 0.823 | 1.235 | 0.374 | 14.55 | 14.91 |
| EG–formamide | 0.437 | 0.060 | 0.152 | **0.351** | 1.468 | 1.494 | **0.595** | 15.38 | 3.57 |
| ethanol–formamide | 0.646 | 0.044 | 0.151 | **0.158** | 1.365 | 1.288 | 0.235 | 14.07 | 2.41 |

- AB share does **not** follow the dielectric non-ideality dev (Spearman ρ=0.2, n=4).
- Largest AB share: EG–formamide (0.351, dev only 3.57); smallest: ethanol–formamide
  (0.158, smallest dev). DMF–formamide (largest dev 14.91) sits mid (0.269).
- ε(MD) ~14–15 for all four mixtures (far below experiment; short runs /
  fixed-charge) → not quantitative.
