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
