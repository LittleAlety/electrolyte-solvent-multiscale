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
