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

**Reading (corrected S19 shell decomposition)**: the cumulative increments between
successive minima are

| interval | ΔG |
|---|---:|
| 0 → 4.90 Å (first shell) | **−0.4318** |
| 4.90 → 8.70 Å (second shell) | **+0.0951** |
| 8.70 → 11.90 Å (rest) | **+0.2823** |
| sum = g − 1 | −0.0544 |

i.e. the first shell is strongly antiparallel (−0.43); the second interval
rebounds above 1 (peak 1.075 at 6.5 Å) then drops again to 0.663 at 8.7 Å, net
+0.095; the rest recovers +0.28 to the plateau 0.946. Acetonitrile shows
**alternating (antiferroelectric-like) local orientational order in this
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

## DMSO (same protocol, 120 ps prod, 1500 frames)

| r (Å) | G(r) |
|---:|---:|
| 4.1 | 1.012 |
| 4.9 | 1.300 |
| 5.7 | 1.693 |
| **6.5 (peak)** | **1.884** |
| 8.9 (dip) | 1.673 |
| 11.3 | 1.966 |
| plateau | 1.787 |

- **no negative shell**: G stays ≥1 at all r → parallel (ferroelectric-like) local
  orientational order, opposite to acetonitrile's antiparallel first shell.
- shell increments: [0,3.7 Å] −0.001; [3.7,8.7 Å] +0.666; [8.7,11.9 Å] +0.244.
- time: τ_self = **7.37 ps**, τ_coll = **9.05 ps** (acetonitrile: 3.73 / 2.63 ps).
- ⚠ g run-to-run: 1.787 here (120 ps) vs **3.668 ± 1.039** (200 ps run) → not
  converged; block SE of the long run was ±1.04.
