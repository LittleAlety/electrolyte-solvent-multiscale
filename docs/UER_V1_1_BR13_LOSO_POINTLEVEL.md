# BR13 (point level) — grouped leave-one-solvent-out at the composition-point level

Evaluated separately from the system-level dev_mean analysis (no mixing of the two tasks).

- Design: hold out ALL composition points of every pair containing one solvent; fit
  Ridge(alpha=1) on (eps_a, eps_b) of the remaining points; predict the held-out dev.
- 67 solvent groups with >=20 test points; **mean MAE 1.889** vs the **zero-deviation
  baseline 1.631**.

**Result: the endpoint-only L0 model is WORSE than predicting "no non-ideality" (0) at the
point level on unseen solvents.** The largest errors are exactly the strongly non-ideal
solvents, e.g. a formamide-containing group with observed mean dev −6.7 (MAE 8.5) and one
with observed −16.5 (MAE 19.7), where the model predicts values near 0-3.

Interpretation: L0 endpoints carry almost no transferable information about the
composition-resolved (point-level) non-ideality of an unseen solvent pair. This is
consistent with (a) the BR02 retrospective failure, (b) the system-level LOSO
under-prediction of strong non-ideal pairs (BR13 earlier), and (c) the L0 audit
(EXP03/EXP04: LOSO R2 negative).
Caveat: L1 was not included here because pair exchange energies exist for only 9-10 pairs;
a point-level L1 LOSO is NOT_ESTIMABLE with the current computed set.
