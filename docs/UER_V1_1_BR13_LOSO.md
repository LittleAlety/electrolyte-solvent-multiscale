# BR13 — leave-one-solvent-out (grouped) validation

Grouped LOSO on design06 system-level pair dev_mean (118 pairs): hold out all pairs
containing one solvent, fit Ridge(alpha=1) on (eps_a, eps_b) of the rest, predict held-out.

- 32 held-out solvents tested; **overall mean MAE = 1.14**.
- **Strongly non-ideal solvents extrapolate poorly** (model under-predicts):
  formamide obs 6.69 vs pred 3.73 (MAE 5.29); ethanol 3.58 vs 2.34 (3.35);
  ethylene glycol 4.55 vs 5.60 (2.86); dmf 2.25 vs 3.91 (2.36).
- Weakly non-ideal solvents: MAE 0.24–1.4.

Reading: the endpoint-only L0 model does not extrapolate to unseen strongly non-ideal
solvents — it systematically compresses the non-ideality toward the mean. This is
consistent with (a) the BR02 retrospective failure on n-propanol+formamide and
(b) H-U11-18 (L1 information value may be family/mechanism dependent).
NOTE: a true LOSO on L0+L1 is NOT_ESTIMABLE with only 9-10 pairs that have computed
pair exchange energies (insufficient independent samples); reported as such, not forced.
