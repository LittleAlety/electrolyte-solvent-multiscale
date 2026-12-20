# Audit of the n=9 L1 result (BR12/BR13)

Historical result (kept unchanged in U11_H01_INFO_GAIN.json): LOO Ridge (alpha=1),
L0={eps_lo,eps_hi} -> +|ΔE_ex|: ΔR² = +0.485, nominal permutation p=0.0055.

## Exchangeability check (new: U11_H01_EXCHANGEABILITY_AUDIT.json)

- 9 pairs share **7 components**: degrees dmf 4, ethanolamine 4, formamide 3,
  ethylene glycol 3, ethanol 2, dmso 1, water 1. The 9 pairs are NOT exchangeable.
- The exact 9! permutation test and the pair bootstrap treat them as iid ->
  **p=0.0055 and the bootstrap CI are nominal/descriptive only**.
- Component-deletion influence (ΔR² after removing all pairs containing a component):

| dropped component | n pairs left | ΔR² | Spearman rho |
|---|---:|---:|---:|
| dmf | 5 | +0.755 | 0.70 |
| dmso | 8 | +0.378 | 0.43 |
| ethanol | 7 | +0.561 | 0.75 |
| ethanolamine | 5 | +0.864 | 0.90 |
| ethylene glycol | 6 | +0.425 | 0.94 |
| **formamide** | 6 | **−0.192** | 0.03 |
| water | 8 | +0.378 | 0.43 |

=> The positive ΔR² survives dropping any single component EXCEPT formamide:
dropping formamide (it appears in 3 pairs: dmf+formamide, ethanolamine+formamide,
EG+formamide) flips the sign. So the n=9 result is **fragile / driven by the
formamide-containing pairs**; status remains EXPLORATORY, not confirmatory.
Model choice (alpha=1 fixed a priori, two L0 features), panel selection
(frequency-verified subset, 10/11 pairs) and same-pair comparison are unchanged.
