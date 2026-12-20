# BR21 — pre-registered convergence protocol for long MD trajectories

Written BEFORE the runs (pre-registration). Applies to the dipole-correlation / Kirkwood-g
estimates for any solvent.

## Quantities
g_K, cross/total ratio, eps(same run). Block standard error of g_K.

## Protocol
1. System: 216 molecules (standard size), openff-2.1.0 + NAGL AM1-BCC, NVT 298.15 K, PME.
2. Equilibration: 50 ps (discarded).
3. Production: segments of 200 ps, up to a **maximum of 1200 ps**.
4. After each 200 ps segment k, compute g_K(k), eps(k) and the block SE over the
   cumulative trajectory.
5. **Convergence criterion (pre-registered):** stop when
   (a) |g_K(k) - g_K(k-1)| < 0.5 * SE_cum(k), AND
   (b) SE_cum(k) < 0.15 * g_K(k),
   for two consecutive segments.
6. **Seeds:** repeat with >=3 independent velocity seeds at the chosen size; report
   mean +/- sd across seeds, and the per-seed convergence length.
7. **Finite-size check (paired, same length & seeds):** repeat at 512 molecules for the
   selected solvent(s); only claim a finite-size effect if the size difference exceeds
   the seed-to-seed sd.
8. **Reporting:** report the convergence length, the converged g_K +/- SE +/- seed sd,
   and whether criterion (a)/(b) were met. If not converged by 1200 ps -> report
   NOT_CONVERGED (do not report a point value as converged).
9. Budget note: 200 ps at 216 molecules ~= 0.11-0.18 core-h on local CPU; full protocol
   1200 ps x 3 seeds x 7 solvents is ~ 4.6-7.6 core-h per solvent at 216 molecules.

## Status
Protocol DRAFTED, not yet executed end-to-end. The DMSO 600 ps and acetonitrile
216/512 single runs (BR19/BR20) demonstrate the problem (run-to-run scatter exceeds the
effect) but do NOT satisfy this protocol.
