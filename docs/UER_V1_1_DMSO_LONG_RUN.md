# U11-D04 — DMSO length-convergence check (200 ps vs 600 ps)

Same protocol (216 molecules, openff-2.1.0 + NAGL AM1-BCC, 298.15 K, NVT).

| prod length | g_K | block SE | eps (same run) | eps dev vs exp 46.7 |
|---|---:|---:|---:|---:|
| 200 ps | 3.668 | 1.039 | 58.78 | +25.9 % |
| **600 ps** | **2.795** | **0.357** | **49.46** | **+5.9 %** |

Extending the DMSO run from 200 to 600 ps moves g_K down to 2.80 (SE shrinks
from 1.04 to 0.36) and epsilon to 49.5, within 6 % of experiment. So the earlier
+26 % error was largely a finite-time sampling artifact for this solvent
(long orientational-correlation tail). Still a single run per length; the
run-to-run spread at shorter lengths was ~0.9. Pilot.

## Formamide 600 ps (round 104) — length does NOT fix it

| prod length | g_K | block SE | eps | dev vs exp 109.5 |
|---|---:|---:|---:|---:|
| 200 ps | 2.085 | — | 47.47 | −56.6 % |
| **600 ps** | **1.842** | 0.219 | **46.52** | **−57.5 %** |

So for formamide the −57 % error persists with a 3x longer run: it is a model
limitation (g too low: 1.84, needed ~4.5 for eps 109.5), not a sampling artifact.
Contrast DMSO where 600 ps mostly fixed the error.

## Ethanol 600 ps (round 105)

| prod length | g_K | block SE | eps | dev vs exp 24.3 |
|---|---:|---:|---:|---:|
| 200 ps | 3.528 | 0.56 | 4.53 | −81 % |
| **600 ps** | **2.939** | 0.549 | **9.51** | **−61 %** |

Length helps (4.5 -> 9.5) but the deviation remains large (-61 %): partly
sampling, partly model (H-bond donor solvent, g not high enough).

## Methanol 600 ps (round 106)

| prod length | g_K | block SE | eps | dev vs exp 32.7 |
|---|---:|---:|---:|---:|
| 200 ps | 2.946 | 0.53 | 15.21 | −53.5 % |
| **600 ps** | **2.513** | 0.233 | **14.81** | **−54.7 %** |

Again length does NOT fix it: model limitation for the O-H donor solvent.

## DMF 600 ps (round 107)

| prod length | g_K | block SE | eps | dev vs exp 36.7 |
|---|---:|---:|---:|---:|
| 200 ps | 1.252 | 0.22 | 16.35 | −55.4 % |
| **600 ps** | **1.758** | 0.137 | **21.92** | **−40.3 %** |

Length helps (16.4 -> 21.9) but a large deviation remains (-40 %): part
sampling, part model.

## Ethylene glycol 600 ps (round 108)

| prod length | g_K | block SE | eps | dev vs exp 37.0 |
|---|---:|---:|---:|---:|
| 200 ps | 1.543 | 0.28 | 7.21 | −80.5 % |
| **600 ps** | **3.591** | 0.71 | **15.28** | **−58.7 %** |

Length helps a lot (7.2 -> 15.3) but remains far below experiment.

## Acetonitrile 600 ps (round 109) and 7-solvent 600 ps ledger

| prod length | g_K | block SE | eps |
|---|---:|---:|---:|
| 200 ps | 1.675 | 0.21 | 26.24 |
| **600 ps** | **1.418** | 0.149 | **22.97** |

All seven solvents at 600 ps (single run each, 216 mol, same protocol):

| solvent | g_K(600) | eps(600) | eps exp | dev |
|---|---:|---:|---:|---:|
| DMSO | 2.795 | 49.46 | 46.7 | **+5.9 %** |
| acetonitrile | 1.418 | 22.97 | 35.9 | −36.0 % |
| DMF | 1.758 | 21.92 | 36.7 | −40.3 % |
| methanol | 2.513 | 14.81 | 32.7 | −54.7 % |
| formamide | 1.842 | 46.52 | 109.5 | −57.5 % |
| ethylene glycol | 3.591 | 15.28 | 37.0 | −58.7 % |
| ethanol | 2.939 | 9.51 | 24.3 | −60.8 % |

=> with 600 ps the fixed-charge model gets DMSO right and the rest low;
the H-bond donor solvents stay far below experiment.

## Descriptor correlations with the 600 ps values (round 111)

Spearman over n=7 solvents:
- g_K(600) vs HBD +0.69 (p=0.08), HBA +0.61, mu_rms −0.32, TPSA −0.22, rotB +0.16 (was −0.79 with the short runs — not robust).
- |eps deviation| vs HBD **+0.85 (p=0.016)**: the more H-bond donors, the larger the
  underestimation (DMSO HBD=0 is the only well-behaved one).
