# BR23 — where is the electron removed? (water cluster cations, vertical ionization)

Level: r2SCAN-3c UKS cation single point at the neutral geometry (same as S29).
Mulliken spin populations on oxygen:

| cluster | spin per O (e) | max on O | localisation |
|---|---|---|---|
| monomer | 1.059 | 1.059 | localised on the single O |
| dimer | 0.751 / 0.322 | 0.751 | partial, asymmetric |
| trimer | 0.553 / 0.314 / 0.211 | 0.553 | spread over 3 O |
| **tetramer** | **0.270 / 0.270 / 0.270 / 0.270** | 0.270 | **fully delocalised (symmetric)** |

All cations: sum of spin = 1.000; total charge +1 (sanity checks pass).

Reading: on ionisation the hole is localised on one oxygen in the isolated water
molecule but becomes increasingly **delocalised over the oxygens** as the cluster
grows; in the S4-symmetric tetramer it is shared exactly equally (0.27 each).
=> the "electron-removal site" is environment-dependent, and in a symmetric cluster
there is no single ionised molecule (state delocalised).

Caveat (important): monomer/dimer/trimer geometries are rigid CUTS of the optimised
tetramer, not their own minima, so their localization pattern is partly imposed by
the tetramer geometry. The tetramer result reflects its true S4 symmetry. Only
vertical ionisation is computed; no relaxation of the cation.
