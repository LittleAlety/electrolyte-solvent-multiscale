# BR22 — high-level (wB97X-D4/def2-TZVPD SMD acetonitrile) EA status for DME / EC

Jobs submitted when the 16-core quota freed (5246591-4), 8 cores each.

| job | JobID | state | result |
|---|---|---|---|
| ea_dme_neutral | 5246591 | COMPLETED (8m12s) | E=-309.103787593468 Eh; 48 freqs, **no imaginary** (lowest 68.9 cm-1); ZPE 0.14177403 -> legal minimum |
| ea_ec_neutral | 5246593 | COMPLETED (6m32s) | E=-342.651945437967 Eh; 30 freqs, **no imaginary**; ZPE 0.07603358 -> legal minimum |
| ea_dme_anion | 5246592 | RUNNING (>=1h50m) | pending |
| ea_ec_anion | 5246594 | **FAILED**: COMPLETED slab (1h15m47s) but ORCA **error termination in LEANSCF** (rank abort, signal 6) | no converged anion energy |

EC anion note: the high-level anion run aborted inside LEANSCF — a technical failure, not a
physical result. Together with the earlier DMC anion SCF divergence (U11_C07), this suggests
that isolated-anion SCF in SMD(acetonitrile) is numerically fragile at this level for these
carbonate/ether solvents; a bound EC anion could neither be confirmed nor excluded here.
This will be recorded as a NEGATIVE/inconclusive technical outcome, not as an EA value.

## Single-point (vertical) EA at the r2SCAN-3c geometries (high level, 4 cores)

| solvent | E(neutral) Eh | E(anion) Eh | vertical EA (eV) | valid? |
|---|---:|---:|---:|---|
| DME | -309.103582 | -309.135630 | **-0.872** | yes (sign agrees with r2SCAN-3c -0.435) |
| EC | -342.647490 | -362.321844 | (-535.4) | **NO - variational collapse** |

EC single point: the SCF energy fell from -342.55 to -362.32 Eh across iterations
(~20 Eh) - the excess electron collapsed into the diffuse basis/SMD cavity. This is a
numerical artifact, not a physical anion state.

**BR22 high-level conclusion**
- DME: **no bound anion** at the high level (vertical EA -0.87 eV), consistent with the
  r2SCAN-3c result (-0.44 eV).
- EC: **inconclusive** — Opt+Freq aborted in LEANSCF, SP collapsed variationally. The
  r2SCAN-3c value (-0.99 eV, unbound) remains a lower-level indication only. A stabilized
  SCF protocol or a different functional would be required.

## DME anion Opt+Freq (5246592) — optimization converged, frequency step crashed

- Job el四月 3h13m; **THE OPTIMIZATION HAS CONVERGED (HURRAY)**; final E = -309.136632475075 Eh.
- Then the numerical-frequency step aborted (ORCA error termination in **SCF RESPONSE**, signal 6).

| quantity | value |
|---|---:|
| E(neutral, optimised) | -309.103787593468 Eh |
| E(anion, optimised) | -309.136632475075 Eh |
| **adiabatic EA (electronic)** | **-0.893 eV** |
| vertical EA (SP at r2SCAN-3c geom) | -0.872 eV |
| r2SCAN-3c adiabatic EA | -0.435 eV |

**DME has no bound anion at the high level** (two independent high-level estimates -0.87/-0.89 eV,
sign consistent with r2SCAN-3c). Frequencies are missing, so the anion geometry is not
frequency-verified (no ZPE).
