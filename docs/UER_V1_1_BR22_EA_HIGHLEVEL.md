# BR22 — high-level (wB97X-D4/def2-TZVPD SMD acetonitrile) EA for DME / EC

> **Verdict (revised round 166): POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL.** See docs/UER_V1_1_EA_ACCEPTANCE_AUDIT.md; "bound" below means positive EA under the stated protocol only.

**EA = E(neutral) − E(anion); positive = bound anion. CORRECTED SIGN (see correction note).**

| job | JobID | state | value |
|---|---|---|---|
| ea_dme_neutral | 5246591 | COMPLETED 8m12s | E=-309.10378759 Eh; 48 freqs, no imaginary; ZPE 0.14177403 |
| ea_ec_neutral | 5246593 | COMPLETED 6m32s | E=-342.65194544 Eh; 30 freqs, no imaginary; ZPE 0.07603358 |
| ea_dme_anion | 5246592 | Opt CONVERGED (3h13m), **frequency step crashed** in SCF RESPONSE | E=-309.13663248 Eh |
| ea_ec_anion | 5246594 | **FAILED** in LEANSCF (1h15m47s) | no energy |
| ea_hl_sp_dme_{neutral,anion} | 5247081/5247076 | COMPLETED | E=-309.10358238 / -309.13562983 |
| ea_hl_sp_ec_{neutral,anion} | 5247082/5247077 | COMPLETED | EC anion SP **collapsed** (invalid, EA +535 eV) |
| ea_ec_tzvp_{neutral,anion} | 5248842/5248843 | COMPLETED | E=-342.64989139 / -342.68282339 (converged) |

## Results (corrected)
| solvent | estimate | EA (eV) |
|---|---|---:|
| DME | adiabatic (def2-TZVPD, anion Opt converged) | **+0.894** |
| DME | vertical SP at r2SCAN-3c geometry | **+0.872** |
| DME | r2SCAN-3c adiabatic | **+0.435** |
| EC | def2-TZVP adiabatic (converged) | **+0.896** |
| EC | r2SCAN-3c adiabatic | **+0.993** |
| EC | def2-TZVPD (both attempts) | invalid (collapse / LEANSCF abort) |

**Both DME and EC have BOUND anions** (positive EA) at the high level; DME's anion is bound
by ~0.9 eV. Technical notes: DME frequencies are missing (CP-SCF crash), EC needed def2-TZVP
to avoid variational collapse.

## Round 170 update — supersedes "bound anion" wording above

The statements above reflect the round-166 revision ("bound" = positive EA under the stated
protocol only). Further checks: (1) high-level STAB: AN/EC/DMC stable (+0.0817/+0.1718/
+0.1699), DME inconclusive after three attempts; (2) gas-phase single points without SMD
(r2SCAN-3c and high level) give negative EAs for all four monomers — the positive high-level
values +1.1758/+0.8938/+0.8961/+0.7602 eV are SMD implicit-solvent values; (3) DME high-level
NumFreq (job 5251191) finds 1 imaginary mode (−115.27 cm⁻¹) → the high-level DME anion
geometry is a first-order saddle point, not a minimum. Verdict remains
POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL; DME PROVISIONAL. See
`docs/UER_V1_1_EA_GAS_PHASE_R0.md`, `docs/UER_V1_1_EA_ACCEPTANCE_AUDIT.md` (EA05/EA10/EA12).
