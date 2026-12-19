# U11-S06/S07/S08 pilot — formamide–formamide rigid twist and distance scans

Protocol: optimised r2SCAN-3c dimer geometry, fragment B rigidly rotated
(twist, about the COM(A)–COM(B) axis) or translated along that axis (distance);
single points at r2SCAN-3c TightSCF, 4 cores each.

## Twist scan — COMPLETE (12 points)

| theta (deg) | ΔE (kcal/mol) |
|---:|---:|
| 0 | 0.000 |
| 30 | 2.868 |
| 60 | 8.666 |
| 90 | 14.896 |
| 120 | 23.411 |
| 150 | 37.659 |
| **180** | **48.322** |
| 210 | 37.665 |
| 240 | 23.415 |
| 270 | 14.893 |
| 300 | 8.677 |
| 330 | 2.874 |

- **Self-check**: θ=0 single point (−339.755756095835 Eh) equals the optimised
  dimer final energy (−339.755756103623) to 8×10⁻⁹ Eh.
- Symmetric: 30 ↔ 330 (2.868/2.874), 60 ↔ 300 (8.666/8.677), 90 ↔ 270 (14.896/14.893),
  120 ↔ 240 (23.411/23.415), 150 ↔ 210 (37.659/37.665) → rigid rotation is exact.
- **Barrier 48.3 kcal/mol at 180°**: rigidly rotating the H-bonded pair about the
  COM–COM axis destroys the hydrogen bond / causes steric clash. This is the
  orientation PES of the *rigid* dimer, not a relaxed scan and not a thermal average.

## Distance scan — first submission had a unit bug

The first 10 distance jobs all returned identical energies because the
translation used `dr*1e-10` while coordinates are in Å (bug in
`prep_dimer_orientation_scans.py`; fixed to `axis*dr`).  Depths re-generated
(verified coordinate shifts 3.31 → 5.97 Å) and re-submitted (5226276–5226289).
Those earlier "all-zero" results are invalid and are NOT used.

## Fragment bookkeeping (also fixed)

Only 44 of the 96 trimer-fragment single points had actually been submitted
(others were uploaded but never submitted while the queue was full). 13 of the
52 missing were submitted; the rest will follow as slots free.

## Distance scan — COMPLETE (10 points, after unit fix)

| Δr (Å) | ΔE (kcal/mol) |
|---:|---:|
| −0.4 | 8.032 |
| −0.2 | 1.474 |
| **0.0** | **0.000** |
| +0.2 | 0.820 |
| +0.4 | 2.551 |
| +0.8 | 6.332 |
| +1.2 | 9.305 |
| +1.6 | 11.347 |
| +2.0 | 12.726 |
| +2.4 | 13.642 |

- Minimum at Δr = 0 (the optimised dimer; confirms the scan is centred right).
- **Asymmetric**: compression (−0.4 Å) costs +8.03 kcal/mol while the same
  extension costs +2.55; repulsion wall steeper than the attractive tail.
- Rigid scan (no relaxation of internal geometry / no relaxation of the other
  DOF) → the true relaxed distance PEC would be lower, especially at short r.

## Second system: dmso–water (13 atoms) — twist complete, distance 9/10 (last point submitted)

Twist barrier and shape:

| θ (deg) | formamide–formamide | dmso–water |
|---:|---:|---:|
| 0 | 0.000 | 0.000 |
| 30 | 2.868 | 2.466 |
| 60 | 8.666 | 8.132 |
| 90 | 14.896 | 14.317 |
| 120 | 23.411 | 19.716 |
| 150 | 37.659 | 23.527 |
| **180** | **48.322** | **24.914** |

Both symmetric about 180°. The rigid twist barrier for dmso–water is about half
of formamide–formamide (24.9 vs 48.3 kcal/mol), while the binding energies are
10.2 vs 14.8 kcal/mol (ratio barrier/binding 2.44 vs 3.27).

Distance scans (Δr relative to the optimised dimer):

| Δr (Å) | formamide–formamide | dmso–water |
|---:|---:|---:|
| −0.4 | 8.032 | 3.875 |
| −0.2 | 1.474 | 0.757 |
| 0 | 0.000 | 0.000 |
| +0.2 | 0.820 | 0.473 |
| +0.4 | 2.551 | 1.502 |
| +0.8 | 6.332 | 3.911 |
| +1.2 | 9.305 | 5.975 |
| +1.6 | 11.347 | 7.473 |
| +2.0 | 12.726 | 8.481 |

dmso–water is softer in both coordinates; both show steeper compression than
extension. Still rigid scans only.

## Round 41 update

- dmso–water distance scan **complete 10/10** (last point +2.4 Å → +9.127 kcal/mol).
- Ethanol–formamide and EG–formamide twist+distance scans generated (22 each),
  uploaded; 21 twist jobs submitted (ethanol 12 + EG 9); queue full at 20.

## Round 42: four systems' twist scans complete

| system | twist max (kcal/mol) | θ at max | −dE_dimer | barrier/\|dE\| | dev |
|---|---:|---:|---:|---:|---:|
| formamide–formamide | 48.322 | 180° | 14.765 | 3.27 | — |
| dmso–water | 24.914 | 180° | 10.227 | 2.44 | 6.56 |
| **ethanol–formamide** | **26.960** | 180° | 9.680 | 2.79 | 2.41 |
| **EG–formamide** | **28.289** | **210°** | 13.136 | 2.15 | 3.57 |

- Three systems are symmetric about 180°; EG–formamide is **asymmetric** (max at
  210°): the EG dimer does not have a mirror symmetry about the twist plane.
- Barrier vs |dE_dimer| across the 4 systems: Spearman ρ = **+0.8** (p=0.20) —
  stronger binding tends to a higher twist barrier, but the ratio varies 2.15–3.27.
- distance scans: ethanol–formamide 10/10 complete; EG–formamide 3/10 (running).

All rigid scans (no relaxation).

## Round 43: all four systems' distance scans complete (10/10 each)

| Δr (Å) | formamide–formamide | dmso–water | ethanol–formamide | EG–formamide |
|---:|---:|---:|---:|---:|
| −0.4 | 8.032 | 3.875 | 5.071 | 8.004 |
| −0.2 | 1.474 | 0.757 | 0.945 | 1.429 |
| 0.0 | 0.000 | 0.000 | 0.000 | 0.000 |
| +0.2 | 0.820 | 0.473 | 0.562 | 0.853 |
| +0.4 | 2.551 | 1.502 | 1.731 | 2.569 |
| +0.8 | 6.332 | 3.911 | 4.255 | 6.270 |
| +1.2 | 9.305 | 5.975 | 6.180 | 9.118 |
| +1.6 | 11.347 | 7.473 | 7.464 | 11.058 |
| +2.0 | 12.726 | 8.481 | 8.301 | 12.330 |
| +2.4 | 13.642 | 9.127 | 8.835 | 13.152 |

All four are asymmetric (compression steeper than extension) and the two
formamide-containing systems are the stiffest, dmso–water the softest.
Rigid scans only.
