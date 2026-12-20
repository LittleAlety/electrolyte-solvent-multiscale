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

## EDA follow-up attempts (round 85, also negative)

- `! r2SCAN-3c TightSCF EDA` on water dimer (JobID 5229764) → ORCA 7 does have
  an EDA keyword, but: "Atom nr. 0 has fragment ID: 0 ... Fragment ID should be
  1 or 2".
- trying to put the fragment ID as a 5th column in the xyz file → parse error
  ("Expected the y atomic coordinate. Instead found 1").
- trying a `%eda` block with `Frag1 0,1,2` / `Frag2 3,4,5` → "Invalid assignment
  in EDA block".
So the ORCA EDA route exists in principle but its fragment-assignment syntax
was not resolved here. S10 stays pending; no decomposition numbers produced.
