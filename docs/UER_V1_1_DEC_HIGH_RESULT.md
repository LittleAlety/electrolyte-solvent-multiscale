# U11-C07/C08 DEC high-level results — BOTH jobs complete

Level: wB97X-D4/def2-TZVPD TightSCF SlowConv Opt AnFreq SMD(acetonitrile), charge +1, 16 cores.

| job | JobID | Elapsed | final energy (Eh) | negative modes (cm-1) | verdict |
|---|---|---|---:|---|---|
| dec_candidate_high | 5230277 | 6h24m | -739.175517838067 | **-50.72** | genuine saddle |
| dec_saddle_high | 5230278 | 1h02m | -739.175509077221 | **-7.85** | near-minimum (small negative) |

Energy difference (candidate - historical) = **-0.0055 kcal/mol = -0.00024 eV** -> the two
structures are essentially DEGENERATE at this level.

## Pre-registered acceptance (DEC_PLAN) applied honestly
- A legal minimum requires ZERO imaginary frequencies at this level.
- **dec_candidate_high**: 1 imaginary mode at -50.72 cm-1 -> **NOT a legal minimum** (saddle).
- **dec_saddle_high**: lowest non-zero mode is **-7.85 cm-1**. This is small (below the
  common ~10 cm-1 numerical threshold used to call a mode "imaginary"), but it is NOT
  exactly zero. So it is reported as a **near-minimum with one small negative mode
  (-7.85 cm-1)** — we do NOT relabel it a clean minimum, and we do NOT call it a
  validated C2 minimum.
- Therefore: at wB97X-D4/def2-TZVPD, **no strictly verified minimum was obtained for
  either starting geometry**; the historical -61.36 cm-1 "saddle" relaxed to a nearly
  flat structure (-7.85 cm-1) while the r2SCAN-3c candidate relaxed to a shallow saddle
  (-50.72 cm-1). The v1.0 verdict (PES method-dependent; legal minimum not established)
  is preserved and refined, not overwritten.

## Interpretation / caveats
- The -7.85 cm-1 value is close to the numerical accuracy of the Hessian/normal-mode
  step at this level; a tighter optimization (VeryTightOpt, finer grid) could move it
  either way. It must not be reported as proof of a minimum.
- The near-degeneracy (0.0055 kcal/mol) means the PES around this region is very flat;
  the "which geometry is the saddle" question is essentially decided by tiny energy
  differences, not by a robust barrier.
- Cost: 102.4 + 16.6 = 119.0 core-h (16 cores each).
