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

## Update 2026-12-20 (round 33): 9/16 compositions have E(3); 4/4 AAA complete

| comp | dmso–water | ethanol–formamide | EG–formamide | formamide–DMF |
|---|---:|---:|---:|---:|
| AAA | −2.392 | −2.062 | −1.330 | −1.357 |
| AAB | −0.930 | −3.716 | −2.477 | −0.600 |
| ABB | pending | pending | pending | pending |
| BBB | pending | pending | pending | −0.349 |

(ratio to pairwise sum: AAA 13.5%, 12.0%, 4.9%, 5.2%; AAB 4.8%, 18.2%, 10.3%, 2.4%;
BBB(DMF) 2.1%)

Descriptive correlation |E3| vs system non-ideality (dev, n=4 systems):
- AAB: Spearman rho = **−1.0** (p=0.0; perfect anti-correlation, n=4)
- AAA: rho = 0.0 (p=1.0)
→ With 4 systems this is only suggestive: no consistent monotone relation across
compositions. The earlier "E3 does not track non-ideality" observation stands.

All AAA E3 are negative (cooperative). For dmso–water AAA is 2.6x the AAB value;
for formamide–DMF AAA is 2.3x the AAB value.

## Update 2026-12-20 (round 34): 11/16 compositions

New ABB results:
- **dmso–water ABB: −3.020 kcal/mol** (pairwise sum −17.02, ratio 17.7%)
- **ethanol–formamide ABB: −3.460 kcal/mol** (pairwise sum −22.49, ratio 15.4%)

All computed E(3) remain negative (cooperative): 4 AAA, 4 AAB, 2 ABB, 1 BBB.
Remaining: EG–formamide ABB, formamide–DMF ABB, and BBB for dmso–water,
ethanol–formamide, EG–formamide.

## Update round 35: 12/16 compositions

- **EG–formamide ABB: −4.797 kcal/mol** (pairwise sum −24.36, ratio 19.7%) — largest |E3| so far.
- Remaining: formamide–DMF ABB; BBB for dmso–water, ethanol–formamide, EG–formamide.

## Update round 36: 13/16 compositions; all four ABB done

- formamide–DMF ABB: −0.355 kcal/mol (pairwise sum −20.31, ratio 1.7%).
- formamide–DMF is now complete across all four compositions:
  AAA −1.357, AAB −0.600, ABB −0.355, BBB −0.349 (all negative; decreasing with B).
- Remaining: BBB for dmso–water, ethanol–formamide, EG–formamide.

## Update round 37: 14/16 compositions

- **dmso–water BBB: −1.758 kcal/mol** (pairwise sum −12.27, ratio 14.3%).
- Remaining: ethanol–formamide BBB (5/6 fragments done at last check) and EG–formamide BBB.
- dmso–water composition series: AAA −2.392, AAB −0.930, ABB −3.020, BBB −1.758.

## FINAL (round 38): 16/16 compositions complete

| comp | dmso–water | ethanol–formamide | EG–formamide | formamide–DMF |
|---|---:|---:|---:|---:|
| AAA | −2.392 | −2.062 | −1.330 | −1.357 |
| AAB | −0.930 | −3.716 | −2.477 | −0.600 |
| ABB | −3.020 | −3.460 | −4.797 | −0.355 |
| BBB | −1.758 | −1.367 | −1.358 | −0.349 |
| **mean** | −2.025 | −2.651 | −2.490 | **−0.665** |

All 16 E(3) are **negative** (cooperative). Mean |E3| per system vs its dielectric
dev (dmso–water 6.56, ethanol–formamide 2.41, EG–formamide 3.57,
formamide–DMF 14.91):

| comp | Spearman ρ(|E3|, dev) |
|---|---:|
| AAA | 0.0 |
| AAB | −1.0 |
| ABB | −0.8 |
| BBB | −0.4 |
| mean over compositions | **−1.0** |

→ The system with the **largest** non-ideality (formamide–DMF, dev 14.91) has
the **smallest** mean |E3| (−0.665); the most cooperative system is
ethanol–formamide (−2.651), whose dev is the smallest (2.41). This is
descriptive (3–4 systems, n=4 per composition) but it **does not support**
"larger three-body non-additivity → larger non-ideality". H-U11-03 remains
PENDING (and points opposite for this small set).
