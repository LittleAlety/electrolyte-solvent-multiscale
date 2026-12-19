# U11-S17/S18/S20 pilot — acetonitrile spatial and time dipole correlation

Run: 216 acetonitrile, openff-2.1.0 + NAGL AM1-BCC charges, NVT 298.15 K, 30 ps
equil + 120 ps production, sampled every 80 fs → 1500 frames. Finite periodic
box; minimum-image distances; G(r) is a finite-size diagnostic.

G(r) = 1 + <Σ_i Σ_{j≠i} μ_i·μ_j 1(r_ij ≤ r)> / <Σ_i |μ_i|²>

| r (Å) | G(r) |
|---:|---:|
| 3.3 | 0.998 |
| 4.1 | 0.735 |
| **4.9 (first shell)** | **0.568** |
| 6.5 (peak) | 1.075 |
| **8.9 (second shell)** | **0.668** |
| 11.3 | 0.982 |
| plateau | 0.946 |

**Reading**: the first coordination shell contributes −0.43 to G (antiparallel
dipoles), the second −0.34 more, then it recovers toward ~1. Acetonitrile
shows **alternating (antiferroelectric-like) local orientational order in this
120 ps run**, with g ≈ 0.95. NOTE: the earlier 300 ps run gave g = 1.675 ± 0.208
→ the run-to-run difference is large; the absolute g is NOT converged.

Time correlation (FFT autocorrelation, same run):
- C_self(t): τ_self ≈ 3.73 ps
- C_coll(t): τ_coll ≈ 2.63 ps
(these differ from an earlier single-exponential fit value 1.32 ps because the
definition/integration window differs — report both, do not mix them.)

Status: pilot only. S18 (cumulative Kirkwood factor) is directly the G(r)
curve above; S19 shells = the increments at 4.9 Å / 8.7 Å; S21 H-bond lifetime
not done; S22 shape/size not done.
