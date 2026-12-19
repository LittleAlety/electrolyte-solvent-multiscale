# U11-C09 — First three-body non-additivity results (AAB trimers)

Level: r2SCAN-3c (ORCA 7.0.0, WHU HPC). The trimer is optimised; all fragments
are **rigid cuts from the same optimised trimer geometry** (no relaxation mixed
into the many-body term).

```
E(3) = E_ABC − E_AB − E_AC − E_BC + E_A + E_B + E_C
```

| system (AAB) | E3 (kcal/mol) | pairwise sum | E3 / Σpairs |
|---|---:|---:|---:|
| **ethanol–formamide** | **−3.72** | −20.45 | 18.2 % |
| ethylene glycol–formamide | **−2.48** | −23.97 | 10.3 % |
| DMSO–water | **−0.93** | −19.33 | 4.8 % |
| formamide–DMF | **−0.60** | −25.34 | 2.4 % |

All three are **negative (cooperative)**. Magnitudes are 2–10 % of the pairwise
binding, i.e. not negligible but not dominant at the AAB composition.

## Important negative observation

The largest dielectric non-ideality pair (formamide–DMF, dev 14.91) has the
**smallest** |E3| (0.60), while ethylene glycol–formamide (dev 3.57) has the
largest (2.48). So **E3 does not simply track non-ideality** — a naive
"three-body explains the residual" story is not supported by these three points.
A larger, balanced set (all 16 compositions + more systems) is needed before any
claim.

## Status

4 of 16 trimer compositions computed (one AAB per system). NOTE: the trimer
geometries have not been frequency-verified yet; in particular
ethanol–formamide's *dimer* was a saddle, so its trimer minimum status is open.
All four E3 are negative; the order (ethanol-formamide 3.72 > EG-formamide 2.48
> DMSO-water 0.93 > formamide-DMF 0.60) again does NOT match dielectric
non-ideality order. The full 16
(AAA/AAB/ABB/BBB × 4 systems) plus dipole/polarizability non-additivity are
outstanding.

## Update 2026-12-20: first AAA result (all 16 trimer geometries now optimised)

`tri_dmso__water__AAA` (30 atoms) rigid fragments:

| composition | E3 (kcal/mol) | pairwise sum | ratio |
|---|---:|---:|---:|
| **dmso–water AAA** | **−2.392** | −17.75 | 13.5 % |
| dmso–water AAB | −0.930 | −19.33 | 4.8 % |
| ethanol–formamide AAB | −3.716 | −20.45 | 18.2 % |
| EG–formamide AAB | −2.477 | −23.97 | 10.3 % |
| formamide–DMF AAB | −0.600 | −25.34 | 2.4 % |

5/16 compositions now have E(3); all negative. For dmso–water the AAA cluster
(three DMSO) is more cooperative than AAB (2.39 vs 0.93). Other compositions'
fragment single points are running now.
