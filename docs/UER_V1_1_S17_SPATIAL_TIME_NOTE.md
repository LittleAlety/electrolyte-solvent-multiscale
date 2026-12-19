# U11-S17/S18/S19/S20 pilot — spatial and time dipole correlation

Protocol (all solvents): 216 molecules, openff-2.1.0 + NAGL AM1-BCC charges,
NVT 298.15 K, 30 ps equil + 120 ps production, sampled every 80 fs → 1500 frames.

G(r) = 1 + <Σ_i Σ_{j≠i} μ_i·μ_j 1(r_ij ≤ r)> / <Σ_i |μ_i|²>

**Correction**: an earlier version truncated the histogram at 12 Å, which is
less than the maximum minimum-image distance (√3/2·L ≈ 0.87 L). That made
G(rmax) ≠ g_K (e.g. DMSO 1.909 vs 1.787). The final data use rmax = 0.866·L and
100 bins; now G(rmax) = g_K to within 0.002 for all three solvents. All numbers
below are from the corrected runs (new independent 120 ps trajectories).

## G(r) shell structure

### Acetonitrile (L=2.656 nm, rmax=22.86 Å, g=1.121)

| interval | ΔG | G end |
|---|---:|---:|
| 0 → 4.71 Å (first shell) | **−0.3905** | 0.610 |
| 4.71 → 8.62 Å | +0.1363 | 0.746 |
| 8.62 → 13.21 Å | +0.2097 | 0.956 |
| 13.21 → 18.04 Å | +0.1422 | 1.098 |
| rest | +0.0236 | 1.121 |

### DMSO (rmax=25.33 Å, g=3.272)

| interval | ΔG | G end |
|---|---:|---:|
| 0 → 3.69 Å | −0.0006 | 0.999 |
| 3.69 → 8.53 Å | **+0.7295** | 1.729 |
| 8.53 → 12.86 Å | +0.4417 | 2.171 |
| 12.86 → 23.55 Å | **+1.0936** | 3.264 |
| rest | +0.0075 | 3.272 |

### DMF (rmax=26.07 Å, g=2.572)

| interval | ΔG | G end |
|---|---:|---:|
| 0 → 5.37 Å | **−0.1812** | 0.819 |
| 5.37 → 9.30 Å | +0.2761 | 1.095 |
| 9.30 → 22.40 Å | **+1.4567** | 2.552 |
| rest | +0.0206 | 2.572 |

**Reading**:
- Acetonitrile: first shell **antiparallel** (G drops to 0.61), second shell
  rebound, then a slow recovery to g≈1.12.
- DMSO: **parallel everywhere** (G never below 1); G reaches 1.73 at 8.5 Å.
- DMF: weak antiparallel first shell (0.82 at 5.4 Å), then a large parallel rise.
- For DMSO and DMF the **largest contribution to g comes from r > 10 Å**
  (+1.09 and +1.46), not from the first coordination shell → a short-range
  "first-shell" descriptor alone cannot represent the collective response.

## Time correlation (FFT autocorrelation, same runs)

| solvent | τ_self (ps) | τ_coll (ps) |
|---|---:|---:|
| acetonitrile | 3.90 | 4.58 |
| DMSO | 7.40 | 8.69 |
| DMF | 7.90 | 9.04 |

## Run-to-run variation of g (same protocol, independent velocity seeds)

| solvent | 120 ps runs | 200–300 ps runs (earlier) |
|---|---|---|
| acetonitrile | 0.947, 1.258, 1.121 | 1.675 ± 0.208 (300 ps) |
| DMSO | 1.787, 2.209, 3.272 | 3.668 ± 1.039 (200 ps) |
| DMF | 1.775, 1.756, 2.572 | 1.252 ± 0.223 (200 ps) |

⇒ **g is NOT converged** in any of these runs (spread comparable to the value).
G(r) shape (sign of first shell, monotonic DMSO) is consistent across runs;
absolute plateau is not. All interpretations are structural/qualitative.

Status: S17/S18/S19/S20 pilot done for 3 solvents. S21 H-bond lifetime not done.
S22 shape/size not done. Truncation issue fixed 2026-12-20.
