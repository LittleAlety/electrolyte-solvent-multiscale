# MPIST — Multiscale Physical Information Sufficiency Theory (working draft)

Status: **draft**, 2026-12-20. Every claim below is either proved, measured
(with its test), or explicitly labelled unverified.

## Question

For a target property (here: dielectric non-ideality of a binary liquid),
a chemical system, an error tolerance and a compute budget, **which is the
lowest physical-information level that is sufficient**?

## Levels (frozen in `UER_V1_1_INFO_LEVELS.md`)

L0a structure · L0b isolated-molecule physics · L0c pure-liquid experimental
endpoints · L1 two-body interaction · L2 many-body (three-body) · L3 liquid
collective (dipole correlation, RDF) · L4 target-mixture measurement.

## Definitions

For a fixed protocol P (same test samples, same split, same model selection):

```
L(M)      = held-out prediction loss of model M
V_k       = L(M_{k-1}) - L(M_k)        incremental value of adding level k
eta_k     = V_k / C_k                  value per unit cost
S*        = min { k : L(M_k) <= tolerance }   sufficient level
```

`V_k` must be measured on the **same test samples** for both models. Comparing
118-pair L0 with 9-pair L1 results is invalid (different samples) — that was a
mistake in an earlier draft and is corrected here.

## What we have measured so far (same split within each comparison)

| comparison | n | result |
|---|---:|---|
| L0c Ridge, absolute target | 118 pairs | LOO R² 0.532 (scale-dominated) |
| same, **relative** target | 118 | LOO R² 0.108 |
| L0c vs GPR | 118 | 0.532 → 0.735 (model form matters) |
| leave-one-solvent-out | 33 solvents | mean R² −0.32 (median 0.45) |
| **L0c → L0c+L1** (eps endpoints → +|ΔE_ex|) | 9 fully verified pairs | 0.211 → 0.696, ΔR² +0.485 |
| same, richer L0 (HBD/HBA/TPSA/MW) | 9 | ΔR² +0.49 … +0.55 |
| L0c → L0c+L1 permutation test of ΔR² | 9 | p = 0.0055 |
| L2 E(3) for 4 AAB trimers | 4 | −0.60 … −3.72 kcal/mol, all negative |
| L3 cross/self dipole fluctuation, acetonitrile | 1 system | 40.3 % cross, g=1.675 |
| actual cost | 22 dimer jobs | mean 1.47 core-h per dimer |

## The theory's falsifiable core

1. **Sufficiency is task-dependent.** There is no global "single-molecule
   ceiling": L0c with a weak model gets 0.53 absolute; GPR gets 0.735; the
   relative target drops to 0.108. Prediction: the same L0 feature set's
   achievable accuracy changes with the target and the model class.
2. **L1 adds information L0 does not contain** (H-U11-01). Prediction: on a
   frozen confirmation panel (not selected on target residuals), adding
   |ΔE_ex| reduces held-out loss by a pre-specified margin.
3. **L2 matters only where the H-bond network changes** (H-U11-03/06). Current
   evidence is *against* a simple monotone link between E(3) and non-ideality
   (formamide–DMF has the largest dev but the smallest |E3|).
4. **L3 is required when orientational correlation is strong** (H-U11-04/05).
   Prediction: systems with larger g_K need L3; `g_K` should be predictable
   from L1/L2 descriptors (this is the most interesting open bridge).
5. **Cost ordering** η: L0 cost 0 (existing data); L1 ≈ 1.47 core-h per dimer;
   L2 = many single points per trimer; L3 = ns-scale MD. The optimum
   `k*(tolerance)` should therefore switch from L0c to L1 to L2/L3 as the
   tolerance tightens.

## What would refute the theory

- If a frozen confirmation panel shows `V_1 <= 0` (ΔR² not positive out of
  sample), H-U11-01 fails and the "L1 matters" part of MPIST is refuted.
- If a single fixed L0 pipeline matches the best multi-level pipeline within
  tolerance on all tested systems, level selection has no value.
- If g_K cannot be predicted by any lower-level descriptor, the L1→L3 bridge
  is broken (the theory can still hold but loses its practical use).

## Current honest status

- L0-L1 step: **exploratory positive** (n=9, pairs share components,
  no confirmation panel yet).
- L2: 4/16 trimers, all negative, not yet linked to non-ideality.
- L3: 1 solvent, non-converged ε, structural g_K only.
- L4: never acquired (independent data still NOT_TESTED).
- Therefore: **the theory is a testable programme, not a confirmed result.**
