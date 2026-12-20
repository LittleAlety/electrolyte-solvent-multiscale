# UER v1.1 — Frequency verification and the first L0→L1 information-gain test

Date: 2026-12-19 (round 10).

## EXP06 — frequency verification of the dimers (8 of 15 Freq jobs done)

At r2SCAN-3c, at each optimised dimer geometry:

| dimer | n_imag | imag_min cm⁻¹ | verified minimum |
|---|---:|---:|---|
| DMSO–water | 0 | — | yes |
| ethanolamine–formamide | 0 | — | yes |
| ethylene glycol–formamide | 0 | — | yes |
| formamide–DMF | 0 | — | yes |
| nitroethane–DME | 0 | — | yes |
| water–DME | 0 | — | yes |
| **acetonitrile–DME** | **1** | **−10.10** | **NO (saddle)** |
| **ethanol–formamide** | **1** | **−40.66** | **NO (saddle)** |

Consequence: the earlier n=10 association included ethanol–formamide, whose dimer
is a **saddle**, not a minimum. Dropping saddle-flagged pairs (and pairs whose
self dimers are not yet frequency-verified) changes the numbers.

The remaining 7 self-dimer Freq jobs were submitted (5220603–5220610) so that a
**full** AA/BB/AB verification can be made before any Boltzmann weighting.

## Pre-registered L1 information-gain test (H-U11-01), after saddle removal

n = 9 unlike pairs, identical LOO split for both models:

| model | LOO R² |
|---|---:|
| L0 = {eps_lo, eps_hi} (2 features) | 0.211 |
| L0 + \|ΔE_ex\| | **0.696** |
| incremental ΔR² | **+0.485** |
| permutation p of ΔR² (2000 shuffles) | **0.0055** |

Exact permutation for \|ΔE_ex\| vs dev_mean: ρ = 0.60, two-sided **p = 0.097**
(9! = 362,880 permutations).

## Honest qualification

- The ΔR² is a genuine **same-samples, same-split out-of-sample** increment, but
  **n=9 pairs share components heavily** (DMF 4, formamide 4, ethanolamine 4,
  ethylene glycol 3, ethanol 3), so the effective independent sample is much
  smaller than 9. This is **EXPLORATORY_POSITIVE**, not independent validation.
- The pair-level test is also small-sample; a confirmation panel that does not
  use target residuals (EXP07) is the required next step.

## Update after 16 Freq jobs (round 11)

16 dimers frequency-verified: **14 minima, 2 saddles** (same two: acetonitrile–DME
−10.10 cm⁻¹, ethanol–formamide −40.66 cm⁻¹).

**Pair-level** requirement (AB AND AA AND BB all minima): **5 of 11** pairs fully
verified. The other fully-verifiable pairs wait on the ethanolamine homodimer
Freq job (running) and on some AB Freq jobs for the newest batch-2 dimers.

Strict fully-verified subset with dev data: n=4, where L0 with 2 features is
already overfit (LOO R² = −2.86) so the ΔR² there (2.42) is **not interpretable**.
The interpretable number remains the AB-verified n=9 result (ΔR²=+0.485,
permutation p=0.0055) but it is still **exploratory** (shared components).

## Update after the ethanolamine homodimer Freq (round 12)

Pair-level verification: **8 of 11 pairs fully verified** (AB, AA, BB all zero
imaginary). The two remaining pending pairs need one more AB Freq each
(ethanolamine–ethanol, ethanol–DMF); ethanol–formamide remains a saddle.

Clean subset (n=7 with dev data):

| test | value |
|---|---:|
| Spearman ρ(|ΔE_ex|, dev) | 0.75 |
| exact permutation p (7! = 5040) | 0.066 |
| L0 {eps_lo, eps_hi} LOO R² | 0.021 |
| L0 + |ΔE_ex| LOO R² | 0.582 |
| incremental ΔR² | +0.561 |
| permutation p (ΔR², 2000 shuffles) | 0.0145 |

Still **EXPLORATORY_POSITIVE** (pairs share components). The earlier AB-only
n=9 (ΔR²=+0.485, p=0.0055) and this fully verified n=7 give the same direction.

## Bootstrap uncertainty of the n=9 L1 result (round 71)

Pair bootstrap (2000 resamples with replacement, same LOO Ridge protocol):

| statistic | observed | bootstrap mean | 95% CI | fraction > 0 |
|---|---:|---:|---|---:|
| delta R2 (L0 -> L0+|DE_ex|) | +0.485 | +0.352 | [−0.126, +0.901] | 89.1% |
| Spearman rho | 0.60 | — | [−0.263, 1.0] | — |

So the positive increment is supported in ~89% of resamples but the interval
includes zero: the effect is real-looking but small-sample uncertain.

## Jackknife influence of the n=9 L1 result (round 72)

Leave-one-pair-out delta R2: full 0.485; range 0.265–0.619 (all positive).
Most influential: dropping dmf+formamide -> 0.265; dropping
ethanolamine+formamide -> 0.619. So the sign is robust to dropping any single
pair, but the magnitude depends strongly on the highest-dev pair.
