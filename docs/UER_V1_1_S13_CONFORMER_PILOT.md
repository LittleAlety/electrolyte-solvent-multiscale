# U11-S13 pilot — conformational sensitivity of the three-body term E(3)

Method: take the optimised AAB trimer and rigidly rotate fragment f2 (B) by
theta about the COM(f0)-COM(f2) axis; recompute the 4 changed single points
(trimer, f0f2, f1f2, f2) at r2SCAN-3c; reuse f0, f1, f0f1. No relaxation.

| system | twist | E3 opt (kcal/mol) | E3 twisted | delta E3 | rel change |
|---|---:|---:|---:|---:|---:|
| dmso-water | 30 | -0.930 | -0.848 | +0.082 | -8.8% |
| dmso-water | 60 | -0.930 | -0.633 | +0.297 | -32.0% |
| ethanol-formamide | 30 | -3.716 | -2.078 | +1.637 | **-44.1%** |
| formamide-DMF | 30 | -0.600 | -0.658 | -0.058 | +9.6% |
| EG-formamide | 30 | -2.477 | -2.191 | +0.286 | -11.5% |

Reading: conformational sensitivity of E(3) is strongly SYSTEM-DEPENDENT.
Ethanol-formamide (the largest |E3| at the optimised geometry) loses 44% of its
cooperativity after a 30 deg twist, while formamide-DMF (smallest |E3|) is
nearly insensitive (+9.6%). dmso-water shows a monotone increase of |delta E3|
from 30 deg to 60 deg (0.08 -> 0.30 kcal/mol, 9% -> 32%).

Caveats: rigid twist of one fragment only, not relaxed; one axis; pilot.
