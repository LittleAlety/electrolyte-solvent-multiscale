# U11-S33–S37 — Information sufficiency: a decision formulation

Draft, 2026-12-20. Extends `UER_V1_1_MPIST_THEORY.md`.

## 0. Problem statement (S33/S35)

For a chemical system x, a prediction task t (target + loss) and a tolerance R_max:

```
S*(x,t) = argmin_{S subseteq I}  C(S, x)
          subject to            R(S, x, t) <= R_max
```

I = all obtainable physical information; S = any SUBSET (not necessarily a
contiguous level); C = acquisition cost; R = validated prediction/decision risk.
This is deliberately a subset-selection problem: a system may not need L1/L2 at
all and may instead profit from one L3 observable directly.

## 1. Conditional information gain (S33)

For a baseline information set B and a candidate addition A:

```
V(A | B) = R(B) - R(B ∪ A)        (risk reduction on held-out data)
eta(A | B) = V(A | B) / C(A)
```

**Null hypothesis** H0: V(A|B) <= 0 (A adds nothing beyond B).
Operational test (already used for H-U11-01): identical LOO split for both
models; permutation null by shuffling A's values across samples; statistic =
delta R² (or delta MSE).

Measured: A = |ΔE_ex|, B = {eps_lo, eps_hi}, n = 9 fully frequency-verified
pairs: V = +0.485 (ΔR²), permutation p = 0.0055. Robust to six richer B sets
(+0.49 … +0.55). Status: EXPLORATORY_POSITIVE (pairs share components).

## 2. Redundancy and complementarity (S34)

```
redundant:      V(A|B) ≈ 0
complementary:  V(A|B) > 0 and V(A|∅) small (A only useful with B)
substitute:     V(A|B) ≈ V(A|∅) and V(B|A) ≈ V(B|∅)
```

Descriptive correlation on the same 9 pairs: Pearson |ΔE_ex|–dev 0.928,
eps_hi–dev 0.776, eps_hi–|ΔE_ex| 0.550. Not identical information.

## 3. Local sufficiency (S35)

R(S,x,t) varies by system → S* is system-dependent. The hypothesis H-U11-15
states that the optimal subset differs between chemical families/targets.
Test design: for each family (or residual stratum), estimate V(A|B) separately;
require enough systems per stratum before claiming heterogeneity.

## 4. Accuracy–cost Pareto frontier (S36)

For every admissible S, plot (C(S), R(S)); the Pareto set is the non-dominated
frontier. Measured (same n=9 pairs, cost from sacct: mean dimer opt 1.466
core-h, 3 dimers per pair = 4.4 core-h):

| S | cost (core-h/pair) | LOO R² | LOO MSE |
|---|---:|---:|---:|
| eps_lo, eps_hi | 0 | 0.211 | 16.38 |
| eps + RDKit descriptors | 0 | −0.054 | 21.88 |
| eps + |ΔE_ex| | 4.4 | 0.696 | 6.31 |
| eps + descriptors + |ΔE_ex| | 4.4 | 0.488 | 10.62 |

All numbers are small-sample illustrations; the frontier is not a validated
decision rule.

## 5. Optimal next acquisition (S37)

Greedy rule: choose the next observable A maximizing expected risk reduction
per cost, E[V(A|B)]/C(A). The expectation must be estimable from cheap
information (otherwise it is circular). Candidate cheap predictors: L0
endpoints, L0 residual magnitude from the L0 model, family.

Status: formulation only. No prospective experiment yet.

## 6. What would falsify the framework

- If V(A|B) shows no positive values beyond the noise null across many
  independent systems, subset selection over information has no value.
- If the measured Pareto frontier is dominated by a single fixed pipeline on
  every system/tolerance, S* is trivial.
