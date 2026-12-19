# UER v1.1 — Information-level definitions (L0a–L4)

Revised after the 2026-12-19 review: the earlier "L0" mixed three different things.

| level | information source | example features | status in UER v1.1 |
|---|---|---|---|
| L0a | molecular structure (graph, functional groups, HBD/HBA) | RDKit descriptors, SMARTS counts | available for all 364 molecules |
| L0b | isolated-molecule physics | μ, α, HOMO/LUMO, conformers (gfn2/CORE239 layer) | partial coverage (dipole 238, polarizability 213 of 364) |
| L0c | pure-liquid experimental properties | ε_a, ε_b, V_m, density, viscosity | available for the design06 pairs |
| L1 | two-body interaction | binding energy, ΔE_ex, pair response | 5 complete ΔE_ex pairs (growing) |
| L2 | many-body interaction | E(3), non-additive dipole/polarizability | trimer geometries built, not yet computed |
| L3 | liquid collective behaviour | dipole cross correlation, g_K, RDF | acetonitrile pilot only |
| L4 | target mixture measurement | measured property at >=1 composition | historical data only |

## Important correction

The previous "L0 ceiling R²=0.53" was **L0c only** (pure-liquid experimental
endpoints). It is **not** a ceiling for all single-molecule information, and it is
not a ceiling for any possible method. Remaining error may come from model form,
missing L0b features, experimental noise, family effects, or real collective
effects. Language is corrected throughout.

## Incremental information value

```
V_k = L(M_{k-1}) - L(M_k)          (same test samples, same split, same model
                                     selection protocol)
eta_k = V_k / C_k                   (value per unit cost)
```

All level comparisons must use **identical test samples and splits**. Comparing
the 118-pair L0 result with the 5-pair L1 result is invalid and is not done.
