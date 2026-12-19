# U11-S23/S24 pilot — component-resolved dipole fluctuation in a binary mixture

Script `md_mixture_dipole.py`: binary mixture MD (openff-2.1.0 + NAGL AM1-BCC,
NVT 298.15 K, PME), then
M = M_A + M_B,  <M²> = <M_A²> + <M_B²> + 2<M_A·M_B> = self + cross_AA + cross_BB + cross_AB.

## DMSO–water, x_DMSO = 0.5 (108 + 108 = 216 molecules), 30 ps equil + 80 ps prod

| contribution | fraction of <M²> |
|---|---:|
| self (Σ_i μ_i²) | 49.6 % |
| cross_AA (DMSO–DMSO) | 5.8 % |
| cross_BB (water–water) | 17.3 % |
| **cross_AB (DMSO–water)** | **27.3 %** |

- g_A (DMSO partial) = 1.144; g_B (water partial) = 2.812
- corr coefficient of M_A and M_B = +0.388
- ε(same run) = 14.05 — far below the experimental value of the mixture
  (likely force-field/short-run, NOT converged; single 80 ps run).

Pilot only (one composition, one short trajectory). S24 (composition dependence)
not yet run. Note the cross term is a large share (>25 %) at x=0.5 → the
"component-resolved" description is meaningful to pursue (H-U11-12).
