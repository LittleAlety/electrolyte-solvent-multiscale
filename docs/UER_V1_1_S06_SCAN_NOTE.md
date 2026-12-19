# U11-S06/S07/S08 pilot — formamide–formamide rigid twist and distance scans

Protocol: optimised r2SCAN-3c dimer geometry, fragment B rigidly rotated
(twist, about the COM(A)–COM(B) axis) or translated along that axis (distance);
single points at r2SCAN-3c TightSCF. 22 jobs submitted to WHU HPC.

## Self-check (passed)

twist 0° single point = −339.755756095835 Eh vs optimised dimer final energy
−339.755756103623 Eh → agreement 8×10⁻⁹ Eh. The rigid transformation reproduces
the optimised geometry.

## First point

| theta (deg) | E (Eh) | ΔE (kcal/mol) |
|---:|---:|---:|
| 0 | −339.755756 | 0.000 |
| 30 | −339.751185 | **+2.868** |

Remaining 10 twist angles (60…330) and the 10 distance points (−0.4 … +2.4 Å)
submitted; results pending.

Note: "+" in directory names was rejected by the HPC bridge path validator;
those dirs were renamed dist_pX.Y (positive) and resubmitted.
