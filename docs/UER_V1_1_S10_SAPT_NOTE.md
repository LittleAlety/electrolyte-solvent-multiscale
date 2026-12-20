# U11-S10 SAPT pilot — tool availability check (negative)

Tried ORCA 7.0.0 (WHU HPC) simple input `! SAPT` on the optimised water dimer
fragment geometry (job sapt_test, JobID 5229741). ORCA returns:

```
INPUT ERROR: UNRECOGNIZED OR DUPLICATED KEYWORD(S) IN SIMPLE INPUT LINE: SAPT
```

So **ORCA 7 cannot run SAPT** via a simple keyword. Options for a real
energy-decomposition pilot would be:
- Psi4 (open source) SAPT0 / DF-SAPT — not installed on the HPC area we use;
- ORCA's local energy decomposition (LED) with DLPNO-CCSD(T) — different
  decomposition, much heavier, not attempted here.

Status of U11-S10: still pending (no decomposition computed). This note records
the negative tool check so the next attempt does not repeat it.
