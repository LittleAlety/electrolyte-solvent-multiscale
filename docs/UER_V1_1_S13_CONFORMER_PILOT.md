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


## Extended to 60 degrees for all four systems (round 64)

| system | twist 30 deg rel change | twist 60 deg rel change | E3(60 deg) kcal/mol |
|---|---:|---:|---:|
| dmso-water | -8.8% | -32.0% | -0.633 |
| ethanol-formamide | -44.1% | **-77.9%** | -0.822 |
| formamide-DMF | +9.6% | +2.9% | -0.618 |
| EG-formamide | -11.5% | -44.3% | -1.380 |

At 60 deg the ordering of sensitivity is ethanol-formamide >> EG-formamide >
dmso-water >> formamide-DMF (nearly insensitive even at 60 deg).
Still rigid twists, no relaxation; 8 conformers total.
