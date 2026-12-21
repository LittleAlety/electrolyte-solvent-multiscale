# BR22 — DME and EC electron affinities (CORRECTED sign convention)

> **Verdict (revised round 166): POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL.** All four solvents give a positive EA under their own protocol, but a positive EA is not yet proof of a physically bound anion; see docs/UER_V1_1_EA_ACCEPTANCE_AUDIT.md. Ranking: AN > {EC, DME} > DMC (descriptive point estimates; EC-DME 0.002 eV not certifiable).

**Sign convention (project): EA = E(neutral) − E(anion); EA > 0 = the anion is LOWER in
energy = BOUND. Calibration: acetonitrile +1.176 eV (U11-C07).**
> CORRECTION (2026-12-21): an earlier version of this record reported negative EA and
> "no bound anion" for DME/EC. That was a sign inversion and is corrected here.

| solvent | r2SCAN-3c EA (eV) | high-level EA (eV) | anion bound? |
|---|---:|---:|---|
| DME | **+0.435** | +0.872 (vertical SP), **+0.894** (adiabatic, def2-TZVPD) | **YES** |
| EC | **+0.993** | **+0.896** (adiabatic, def2-TZVP retry) | **YES** |

- DME high level: neutral −309.10378759, anion −309.13663248 Eh -> EA +0.894 eV. The anion
  optimization CONVERGED (HURRAY); only the numerical-frequency step crashed (SCF RESPONSE),
  so no ZPE and no frequency-verified minimum.
- EC high level: the def2-**TZVPD** attempt failed twice (Opt aborted in LEANSCF; the SP at the
  r2SCAN geometry collapsed variationally — an absurd EA of +535 eV, invalid). A retry with
  **def2-TZVP** (less diffuse) converged: neutral −342.64989139, anion −342.68282339 -> **EA +0.896 eV**.
- Both anions are geometrically stable (no imaginary modes at r2SCAN-3c).

Stability ranking context (S32): acetonitrile +1.18 eV (high level) > EC +0.90 ≈ DME +0.89
(high level) > DMC (diverged, unresolved). All bound; the ranking is about magnitude.
Caveat: EA magnitudes are level-sensitive (meta-GGA vs range-separated hybrid; TZVP vs TZVPD).

## Round 170 update — DME high-level frequency check (EA10)

The missing frequency verification for the high-level DME anion is now available: numerical
frequencies at wB97X-D4/def2-TZVPD SMD(acetonitrile) on the high-level Opt geometry
(job 5251191, COMPLETE) give 42 vibrations with **one imaginary mode at −115.27 cm⁻¹**
(lowest real mode 58.30 cm⁻¹, ZPE 0.14149372 Eh). The high-level DME anion stationary point
is therefore a **first-order saddle point, not a verified minimum**; its +0.8938 eV EA is a
protocol value at that stationary point and DME remains PROVISIONAL. The NumFreq reference
SCF energy (−309.135449353974 Eh) lies 0.001183 Eh (0.0322 eV) above the Opt final energy
at the identical geometry. The r2SCAN-3c SMD AnFreq DME anion remains all-real (42 modes,
0 imaginary, lowest 45.08 cm⁻¹, ZPE 0.1294799 Eh). Details: `U11_EA_DME_NUMFREQ.json`,
`docs/UER_V1_1_EA_ACCEPTANCE_AUDIT.md` (EA10), `docs/UER_V1_1_S32_STABILITY_STATUS.md`.
