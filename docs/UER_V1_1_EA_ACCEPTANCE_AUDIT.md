# EA01–EA07 acceptance audit (reduction-axis), round 166

Verdict adopted (per reviewer): **POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL**.
Under each solvent's own protocol all four give a positive EA, but a positive EA, SCF
convergence, a geometric minimum and true electronic binding are DIFFERENT levels of
evidence. No solvent is yet declared a confirmed physically bound anion.

## EA01 — independent recomputation of total energies and EA sign (raw job.out)
Recomputed from raw `FINAL SINGLE POINT ENERGY` (EA = E(neutral) − E(anion), eV):

| system | protocol | E(neutral) Eh | E(anion) Eh | EA (eV) |
|---|---|---:|---:|---:|
| acetonitrile | wB97X-D4/def2-TZVPD SMD(MeCN) Opt AnFreq | -132.867294080594 | -132.910502859861 | **+1.1758** |
| DME | wB97X-D4/def2-TZVPD SMD Opt (anion opt converged; freq crash) | -309.103787593468 | -309.136632475075 | **+0.8938** |
| EC | wB97X-D4/def2-TZVP SMD Opt | -342.649891390833 | -342.682823394780 | **+0.8961** |
| DMC | wB97X-D4/def2-TZVP SMD Opt | -343.854752193302 | -343.882689853525 | **+0.7602** |
| DME (r2SCAN-3c) | r2SCAN-3c SMD Opt AnFreq | -308.786706453441 | -308.802690763963 | +0.4350 |
| EC (r2SCAN-3c) | r2SCAN-3c SMD Opt AnFreq | -342.369126704441 | -342.405622984037 | +0.9931 |
| DME vertical SP | wB97X-D4/def2-TZVPD SMD at r2SCAN geometry | -309.103582382586 | -309.13562983381 | +0.8721 |

All signs positive; values match the earlier JSON records (max difference < 0.001 eV).

## EA02 — method consistency neutral vs anion
Every neutral/anion pair uses the identical method line (same functional, basis, SMD,
charge/multiplicity 0/1 vs -1/2). Verified from `input_method_line` and from q/mult in
job.out. No mismatch found.

## EA03 — environment audit (gas phase vs SMD)
**Every job has the SMD solvation module active** ("SMD solvation module" present in all
job.out; q=0/1, mult=1; anion q=-1, mult=2). So **all reported EA values are
SMD(acetonitrile) implicit-solvent EAs — none is gas-phase.**
Consequence: +1.176 eV for acetonitrile is NOT a gas-phase valence EA; literature
dipole-bound states and negative gas-phase EC EA refer to different physical situations.
**Follow-up (round 168, see `UER_V1_1_EA_GAS_PHASE_R0.md`):** gas-phase single points were
then run explicitly without SMD. r2SCAN-3c SP at the SMD-optimized geometries give
**negative** vertical EAs for all four solvents (AN −1.6054, DME −3.3432, EC −1.2446,
DMC −1.4893 eV; `U11_EA_GAS_R0.json`), against positive SMD values at the same level
(+1.113/+0.435/+0.993/+0.832). At the high level (wB97X-D4/def2-TZVPD) acetonitrile is
−1.3615 eV in gas phase vs +1.1758 eV in SMD (shift +2.537 eV; `U11_EA_GAS_HL.json`).
The positive EA values are therefore solvent-induced under the SMD protocol.

## EA04 — anion geometry and connectivity
Connectivity (covalent bond graph, 1.3× radii sum) identical neutral vs anion for all
checked pairs; no bond breaking / ring opening:
- acetonitrile: 5 bonds both; max bond-length change **0.076 Å** (C≡N elongation -> π* occupancy)
- DME (high level): 15 bonds both; max change **0.008 Å** (very small)
- EC (def2-TZVP): 10 bonds both; max change **0.133 Å**
- DMC (def2-TZVP): 11 bonds both; max change **0.107 Å**
=> anions are intact molecules (no dissociative/open-ring stabilization). Geometric
minimum: acetonitrile, r2SCAN-3c DME/EC anions have no imaginary frequencies (verified);
high-level DME anion frequencies missing; EC/DMC high-level frequency verification not run.

## EA05 — wavefunction stability (STAB): **PENDING new compute**
Not yet performed. Must be run for all four anions (and the collapsed EC SP state).

## EA06 — SOMO / spin density
From Mulliken spin populations in the raw outputs:
- acetonitrile anion: spin on C 0.295, C 0.316, N 0.476 (delocalised over the C≡N π* orbital; H ≈ -0.03) -> consistent with a valence π* anion, not a dipole-bound state.
- (other anions: spin sum = 1.000; full per-atom table in U11_EA_AUDIT.json)
- The collapsed EC single point (def2-TZVPD SP) has spin sum **3.16** and `<S**2>` **2.56** -> not a doublet, broken state.

## EA07 — spin contamination
`<S**2>` (last value, UKS):
| anion | <S**2> | ideal 0.75 | assessment |
|---|---:|---|---|
| acetonitrile (TZVPD) | 0.7548 | 0.75 | negligible contamination |
| DME r2SCAN-3c | 0.7580 | 0.75 | negligible |
| EC r2SCAN-3c | 0.7537 | 0.75 | negligible |
| DME high level | 0.7502 | 0.75 | negligible |
| EC def2-TZVP | 0.7537 | 0.75 | negligible |
| DMC def2-TZVP | 0.7535 | 0.75 | negligible |
| **EC def2-TZVPD single point (collapsed)** | **2.562** | 0.75 | **broken / invalid state** |

## Key conclusions
1. Four solvents give positive EA under their protocols -> record as POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL.
2. **EC vs DME gap = 0.002 eV (0.19 kJ/mol)** is far below protocol uncertainty (different basis
   TZVP vs TZVPD; functional; conformer) -> **not certifiable**; ranking is AN > {EC, DME} > DMC,
   a descriptive ordering of point estimates only.
3. The EC +535 eV single-point is a variational collapse (SCF fell ~20 Eh; `<S**2>`=2.56,
   spin sum 3.16) -> invalid, not a physical state; it does not affect the def2-TZVP result
   (+0.896 eV, `<S**2>`=0.754, connectivity intact).
4. Acetonitrile +1.176 eV is an SMD implicit-solvent adiabatic EA (not gas phase); spin density
   on C≡N π* suggests a valence-type solvated anion — needs STAB and gas-phase comparison.
5. DMC def2-TZVP anion: connectivity intact, bond change 0.107 Å, `<S**2>`=0.754; whether
   the TZVP retreat artificially localises the electron remains open (EA08/EA09/STAB).
6. DME high-level anion: opt converged, `<S**2>`=0.750, but frequencies missing (CP-SCF crash);
   numerical frequency recomputation pending (EA10).

Files: U11_EA_AUDIT.json (per-pair raw parse, Mulliken spin per atom, geometry checks).

## EA05 — wavefunction stability (STAB), first results

`%scf STABPerform true STABRestartUHFifUnstable false STABMaxIter 500 STABDTol 1e-5 STABRTol 1e-5`
at the same high level as each anion (wB97X-D4/def2-TZVPD for AN, DME; def2-TZVP for EC, DMC),
SMD(acetonitrile), UHF/UKS stability analysis in the UHF/UKS space (ORCA 7).

| anion | lowest stability eigenvalue | stable? | job |
|---|---:|---|---|
| acetonitrile | **+0.0817** | YES | 5251060 |
| EC | **+0.1718** | YES | 5251067 |
| DMC | **+0.1699** | YES | 5251068 |
| DME | (running) | — | 5251061 |

Note: STAB verifies that the SCF solution is a local minimum of the electronic energy with
respect to orbital rotations in the considered (UHF/UKS) space. It is a necessary, not
sufficient, condition for physical binding; it does not by itself establish a valence-bound
anion nor exclude basis-set artifacts.

## EA05 update (DME)
- r2SCAN-3c STAB at the r2SCAN-3c DME anion geometry (job 5251372): lowest eigenvalue **+0.0040** -> stable (small).
- High-level (wB97X-D4/def2-TZVPD) STAB (job 5251061): Davidson did not converge (iteration 0 gave +0.051, residual then exploded to 6.3e7; ORCA: "the stability analysis did not converge") -> **INCONCLUSIVE**, retry 5251369 (STABNRoots 1, looser tolerances) running.
- So at present: AN, EC, DMC high-level stable; DME stable at r2SCAN-3c, high-level STAB inconclusive.

## EA08/EA09 — basis-set sensitivity (extra diffuse functions)
Single points at the existing def2-TZVP geometries with **ma-def2-TZVP** (minimally augmented diffuse):

| solvent | def2-TZVP | ma-def2-TZVP | shift |
|---|---:|---:|---:|
| EC | +0.8961 | **+1.048** | **+0.152 eV** |
| DMC | +0.7602 | **+0.903** | **+0.143 eV** |

- The basis shift (+0.14-0.15 eV) is ~70x the EC–DME gap (0.002 eV) quoted from different protocols.
- def2-TZVPD failed for EC (LEANSCF abort, SP variational collapse) and DMC (anion SCF diverged);
  ma-def2-TZVP converged for both with <S**2> ~0.754 (no collapse).
- => **H-U11-20 (basis/stability uncertainty can exceed inter-solvent EA differences) is supported descriptively.**
- => EC and DME cannot be ordered; ranking remains AN > {EC, DME} > DMC (descriptive only).
- Note: EC/DMC ma-def2-TZVP values were computed at the def2-TZVP geometries (single points, no re-optimization).

## EA11 — unified r2SCAN-3c protocol comparison (all four solvents, same level)

r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile), adiabatic EA = E(neutral) − E(anion):

| solvent | E(neutral) Eh | E(anion) Eh | EA (eV) | <S**2> anion |
|---|---:|---:|---:|---:|
| acetonitrile | -132.727230306 | -132.768136098 | **+1.113** | 0.7545 |
| EC | -342.369126704 | -342.405622984 | **+0.993** | 0.7537 |
| DMC | -343.560480124 | -343.591071926 | **+0.832** | 0.7536 |
| DME | -308.786706453 | -308.802690764 | **+0.435** | 0.7580 |

Unified r2SCAN-3c ranking: **AN (1.113) > EC (0.993) > DMC (0.832) > DME (0.435)**.
High-level mixed-basis ranking: AN (1.176) > EC (0.896) ≈ DME (0.894) > DMC (0.760).

**Method dependence:** DME vs DMC order FLIPS between the two levels (r2SCAN-3c: DME lowest
0.435, DMC 0.832; high level: DME 0.894, DMC 0.760). EC vs DME: 0.56 eV gap at r2SCAN-3c vs
0.002 eV at high level. => The solvent ranking is NOT robust across protocols (supports
H-U11-19/H-U11-20). Positive EA is not proof of binding; verdict stays
POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL.

## EA05 update 2 (DME high-level STAB retry)
Retry 5251369 (STABNRoots 1, STABMaxDim 20, STABMaxIter 400, looser STABDTol/STABRTol 1e-4)
ended after 19:15 with **ORCA_LEANSCF Convergence failure** (SCF did not converge).
=> high-level (wB97X-D4/def2-TZVPD) DME anion STAB remains **INCONCLUSIVE**; the only
positive stability evidence for DME is r2SCAN-3c (+0.0040, small). DME stays PROVISIONAL.

## EA12 (R0) — gas-phase calculations without SMD (round 168)

Full details: `docs/UER_V1_1_EA_GAS_PHASE_R0.md`; evidence `U11_EA_GAS_R0.json`,
`U11_EA_GAS_HL.json`; scripts `ea_gas_r0.py`, `ea_gas_hl.py`, `prep_ea_gas_hl.py`.

**R0 (r2SCAN-3c SP, no SMD, at the SMD-optimized geometries; jobs 5251911–5251918):**

| solvent | E_gas(neutral) Eh | E_gas(anion) Eh | <S**2> | EA_gas (eV) | EA_SMD same level (eV) | shift (eV) |
|---|---:|---:|---:|---:|---:|---:|
| acetonitrile | -132.716009732 | -132.657010772 | 0.7545 | **−1.6054** | +1.113 | +2.718 |
| DME | -308.780042842 | -308.657181238 | 0.7514 | **−3.3432** | +0.435 | +3.778 |
| EC | -342.353212270 | -342.307474880 | 0.7538 | **−1.2446** | +0.993 | +2.238 |
| DMC | -343.552913489 | -343.498182327 | 0.7537 | **−1.4893** | +0.832 | +2.321 |

All four gas-phase vertical EAs are **negative**: at r2SCAN-3c none of the compact valence
anions is bound without the solvent. The positive SMD values are produced by the reaction field.

**R0-HL (wB97X-D4 SP, no SMD, at the high-level SMD-optimized geometries; all 4 pairs completed,
`U11_EA_GAS_HL.json`):**

| solvent | level | E_gas(neutral) Eh | E_gas(anion) Eh | <S**2> | EA_gas (eV) | EA_SMD (eV) | Δsolv(N) eV | Δsolv(A) eV | SMD shift (eV) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| acetonitrile | wB97X-D4/def2-TZVPD | -132.856313361 | -132.806278188 | 0.7556 | **−1.3615** | +1.1758 | −0.299 | −2.836 | +2.537 |
| DME | wB97X-D4/def2-TZVPD | -309.096998408 | -309.046230137 | 0.7501 | **−1.3815** | +0.8938 | −0.185 | −2.460 | +2.275 |
| EC | wB97X-D4/def2-TZVP | -342.633698167 | -342.585226609 | 0.7537 | **−1.3190** | +0.8961 | −0.441 | −2.656 | +2.215 |
| DMC | wB97X-D4/def2-TZVP | -343.847315368 | -343.791279813 | 0.7536 | **−1.5248** | +0.7602 | −0.202 | −2.487 | +2.285 |

Jobs 5251984/5251985 (AN), 5251987/5251991 (DME), 5251992/5251993 (EC), 5251996/5252001 (DMC);
all terminated normally, SCF 21–44 cycles (DME anion 44 cycles with step damping), anion
`<S**2>` 0.7501–0.7556 (clean doublets). Every high-level gas-phase EA is negative; the SMD
reaction field stabilises the anion by 2.46–2.84 eV vs 0.18–0.44 eV for the neutral, a
differential stabilisation of +2.22 to +2.54 eV that flips the sign. The gas-phase ordering
of the small differences differs from the SMD ordering.

Caveats: gas values use the SMD-optimized geometries (vertical-like, not gas-phase adiabatic);
no ZPE; def2-mTZVPP (r2SCAN-3c) has no diffuse functions and very diffuse dipole-bound states
(meV binding) were not searched; the negative result means the compact valence π* anion is
not bound at this level, it does not exclude a dipole-bound state. EC/DMC high-level reference
is def2-TZVP because def2-TZVPD collapsed for these anions.

**Consequence:** the +1.176 eV acetonitrile value is a solution-phase adiabatic EA under the
SMD protocol; in the gas phase at the same high-level method the anion lies 1.36 eV above the
neutral. EA12 stays **partial** (R0/R0-HL only; explicit solvation R2 and Li⁺ coordination R3
not run). Verdict remains POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL.

## EA05 update 3 (round 168, DME high-level STAB retry 2 — running)
Third attempt `ea_stab_dme_anion_retry2` (job 5252156, 4 cores, 40 min limit) starts from the
converged high-level SMD-optimized orbitals (`! MOREAD`, `%moinp "../ea_dme_anion/job.gbw"`,
same geometry E = -309.136632475075 Eh) with STABNRoots 1, STABMaxDim 25, STABMaxIter 300,
STABDTol/STABRTol 1e-4. SCF converged in 3 cycles (to a solution at -309.117776 Eh, which is
0.019 Eh ABOVE the Opt final energy — a different/metastable SCF solution), then the Davidson
stability iterations again show a diverging residual (lowest energy ~ -6e8, max residual norm
~ 22.9 at iteration 6, expansion-space rebuilds). **Final outcome (sacct): COMPLETED slab
00:11:07, but ORCA error termination `ORCA_LEANSCF: Convergence failure`; no stability
eigenvalue was produced.** The parsed output (`U11_EA_STAB.json` → dme.high_level.retry2)
shows 35 "Lowest Energy" lines: each Davidson restart begins at a small positive value
(~+0.0686 Eh) and then diverges to ~−6×10⁸ (minimum −6.329×10⁸); first attempt 5251061 had
the same pattern (first +0.051, then divergence, "stability analysis did not converge");
retry 5251369 also ended in LEANSCF failure after 128 Davidson lines. **High-level
(wB97X-D4/def2-TZVPD) DME anion STAB remains INCONCLUSIVE after three attempts**; the only
converged positive stability evidence for DME is r2SCAN-3c (+0.0040, small). DME stays
PROVISIONAL; no positive stability claim is made from any of these runs.

## EA12 (R2 preliminary) — explicit microsolvation with neutral dimers (round 169)

Full details: `docs/UER_V1_1_EA_R2_MICROSOLVATION.md`; evidence `U11_EA_R2_MICRO.json`.
r2SCAN-3c gas-phase SP (no SMD) at neutral r2SCAN-3c gas-optimised dimer geometries, neutral
vs anion at the same geometry (vertical attachment):

| system | E(neutral) Eh | E(anion) Eh | `<S**2>` | EA_vertical (eV) | shift vs monomer (eV) | spin by fragment |
|---|---:|---:|---:|---:|---|---|
| (DME)2 | -617.566616539 | -617.461654789 | 0.7509 | **−2.8562** | +0.487 vs DME | 0.500 / 0.500 |
| AN–DME | -441.502664173 | -441.405464862 | 0.7517 | **−2.6449** | +0.698 vs DME; −1.040 vs AN | 0.480 AN / 0.520 DME |
| (AN)2 | -265.441713581 | -265.343744980 | 0.7523 | **−2.6659** | −1.060 vs AN | 0.500 / 0.500 |

All three neutral dimers give strongly negative vertical gas-phase EAs. Adding one DME lowers
the anion by +0.487 eV relative to the DME monomer; adding AN to DME lowers it by +0.698 eV
relative to DME; adding a second AN makes the EA 1.060 eV more negative than the AN monomer.
The spin is delocalised over both molecules (0.500/0.500 in the symmetric dimers; 0.480 AN /
0.520 DME in AN–DME). One explicit solvent molecule does not bind the electron. This is a
preliminary R2 probe (vertical, neutral geometry, no anion relaxation/frequencies, only one
pose per composition, n=2 only); R3 Li⁺ coordination not run. EA12 remains **partial**.

## EA10 — DME high-level numerical frequencies (job 5251191, COMPLETE): one imaginary mode

Numerical Hessian (NumFreq; 96 displaced gradients) at the wB97X-D4/def2-TZVPD
SMD(acetonitrile) level on the high-level SMD-Optimized DME anion geometry
(`ea_dme_anion_numfreq`; geometry identical to `ea_dme_anion/job.xyz`, max atomic displacement
0.000 Å). Job 5251191, 4 cores, COMPLETED, ORCA TERMINATED NORMALLY, total run time
2 h 51 min 13 s (10273 s ≈ 11.41 core-h). Evidence `U11_EA_DME_NUMFREQ.json`
(`status=COMPLETE`, `verdict=IMAGINARY_FREQUENCIES_PRESENT`), parser `ea_dme_numfreq.py`.

| quantity | value |
|---|---:|
| E (NumFreq reference SP) | −309.135449353974 Eh |
| `<S**2>` | 0.750156 |
| frequencies printed | 48 (6 zeros + 42 vibrations) |
| **imaginary modes** | **1: −115.27 cm⁻¹** (ORCA flag `***imaginary mode***`) |
| lowest five vibrations (cm⁻¹) | −115.27, 58.30, 121.38, 150.47, 174.78 |
| lowest real frequency | 58.30 cm⁻¹ |
| highest frequency | 3157.13 cm⁻¹ |
| ZPE | 0.14149372 Eh (88.79 kcal/mol) |
| total enthalpy | −308.98568518 Eh |
| Gibbs free energy | −309.02579869 Eh |

Reference at the same solvent, lower level: r2SCAN-3c SMD AnFreq DME anion
(`ea_r2sc_dme_anion`): 42 vibrations, **0 imaginary**, lowest 45.08 cm⁻¹, ZPE 0.1294799 Eh.

**Reference-energy caveat.** At the identical geometry, the NumFreq job's initial SCF
converged (38 cycles) to a solution **0.001183 Eh (0.742 kcal/mol, 0.0322 eV) ABOVE the Opt
final energy** −309.136632475075 Eh. The numerical Hessian therefore belongs to this slightly
higher/metastable reference wavefunction. The same value (−309.135449353974 Eh) was obtained
by the first high-level STAB attempt 5251061.

**Interpretation.** The high-level (wB97X-D4/def2-TZVPD, SMD) DME anion stationary point
found by analytic-gradient Opt is a **first-order saddle point, not a verified minimum**. Its
EA (+0.8938 eV) is a protocol value evaluated at that stationary point. DME remains
PROVISIONAL; the only converged true-minimum evidence for a DME anion is at the lower
r2SCAN-3c level (AnFreq 42 real modes, STAB +0.0040). Whether relaxing along the imaginary
mode gives a true high-level minimum has NOT been tested (would require displaced
re-optimization and a new NumFreq).

## Current EA verdict (after EA10 and R0/R0-HL/R2-preliminary)

Verdict: **POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL**.
- acetonitrile: CONDITIONALLY_SUPPORTED — high-level STAB +0.0817, AnFreq no imaginary;
  +1.1758 eV is SMD adiabatic EA; gas phase at the same level −1.3615 eV (SMD shift +2.537 eV).
- EC: PROVISIONAL — def2-TZVP only (TZVPD collapsed); STAB +0.1718; gas phase −1.3190 eV.
- DME: PROVISIONAL — high-level stationary point has 1 imaginary NumFreq mode (−115.27 cm⁻¹);
  high-level STAB inconclusive (3 attempts); r2SCAN-3c stable (+0.0040) and all-real AnFreq;
  gas phase −1.3815 eV.
- DMC: PROVISIONAL — def2-TZVP only; STAB +0.1699; gas phase −1.5248 eV.
- Ranking descriptive only: AN > {EC, DME} > DMC; EC vs DME not orderable.
- EA12 stays partial: R0, R0-HL complete; R2 preliminary (n=2 neutral dimers, vertical) done;
  R2 full (anion-relaxed/larger clusters) and R3 Li⁺ coordination NOT run.

## EA12 (R2 full, step 1) — anion-relaxed gas-phase dimers at r2SCAN-3c (rounds 171–172)

Scripts `prep_ea_r2_anion_opt.py`, `ea_r2_anionopt.py`; evidence `U11_EA_R2_ANIONOPT.json`;
doc `UER_V1_1_EA_R2_MICROSOLVATION.md`. Each anion (charge −1, mult 2) was re-optimised in the
gas phase at r2SCAN-3c from the neutral r2SCAN-3c gas-optimised dimer geometry, with analytic
frequencies (`Opt AnFreq`, 4 cores). EA_adiabatic = E(neutral dimer Opt) − E(anion dimer Opt).

| system | job | Opt cycles / elapsed | E(anion Opt) Eh | EA_adiabatic gas (eV) | vertical EA (eV) | relaxation gain (eV) | `<S**2>` | modes / imaginary | ZPE Eh |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| (AN)2 | 5255766 | 98 / 38:58 | -265.402610994 | **−1.0640** | −2.6659 | +1.6019 | 0.753592 | 30 / **0** (lowest 25.95) | 0.08648176 |
| AN–DME | 5255762 | 229 / 2:21:42 | -441.460793851 | **−1.1393** | −2.6449 | +1.5056 | 0.754465 | 60 / **0** (lowest 14.92) | 0.18245955 |
| (DME)2 | 5255761 | 41 / 56:26 | -617.468598606 | **−2.6672** | −2.8562 | +0.189 | 0.750891 | 90 / **2** (−60.64, −20.27) | 0.26793809 |

All three completed normally (HURRAY + ORCA TERMINATED NORMALLY). All three adiabatic
gas-phase EAs are **negative**. (AN)2 and AN–DME relaxed anions are **verified minima** at this
level (0 imaginary modes); (DME)2 is still a **saddle** (2 imaginary modes). No bonds formed or
broken; Mulliken/geometries remain non-dissociated dimers. Relaxation recovers 1.5–1.6 eV for
AN-containing dimers and only 0.19 eV for (DME)2 — far less than the 2.46–2.84 eV SMD
stabilisation of the monomer anion. One explicit solvent molecule, even with full relaxation,
does not bind the electron in the gas phase at r2SCAN-3c. Caveats: single conformer per
composition; gas phase only; no diffuse augmentation; neutral dimers lack frequencies (only
electronic adiabatic EA reported; anion ZPE raw, not used to correct EA).

**EA12 remains partial:** R0 and R0-HL complete; R2 preliminary (vertical) and R2 step 1
(anion-relaxed n=2) complete; still NOT run: larger clusters (n≥3) / other conformers, SMD +
explicit combined treatment, and R3 Li⁺ coordination.

## EA12 (R3 preliminary) — Li⁺ coordination: positive EA but Li-centred reduction (round 173)

Full details `docs/UER_V1_1_EA_R3_LI_COORDINATION.md`; evidence `U11_EA_R3_LI.json`; scripts
`prep_ea_r3_li.py`, `ea_r3_li.py`. r2SCAN-3c/SMD(acetonitrile): Li⁺–solvent cation optimised
(charge +1, mult 1), then neutral radical SP at the cation geometry (charge 0, mult 2);
EA_vertical = E(cation) − E(radical).

| solvent | cation job | E(cation) Eh | radical job | E(radical) Eh | `<S**2>` | EA_vert (eV) | bare SMD EA (eV) | Δ (eV) |
|---|---|---:|---|---:|---:|---:|---:|---:|
| acetonitrile | 5259783 | -140.172240871 | 5259956 | -140.224427138 | 0.750056 | **+1.4201** | +1.113 | +0.307 |
| DME | 5259787 | -316.231601291 | 5259957 | -316.286263703 | 0.750137 | **+1.4874** | +0.435 | +1.052 |
| EC | 5259791 | -349.814120244 | 5260043 | -349.868114252 | 0.750082 | **+1.4693** | +0.993 | +0.476 |
| DMC | 5259796 | -351.005977197 | 5260044 | -351.060219099 | 0.750112 | **+1.4760** | +0.832 | +0.644 |

All 8 jobs completed normally. The cation optimisations stayed monodentate at the starting site
(Li–N 1.950 Å in AN; Li–O 1.873/1.850/1.834 Å in DME/EC/DMC). **Spin of the reduced complexes is
on Li, not on the solvent**: Mulliken spin on Li 0.9988/0.9904/0.9962/0.9994, Loewdin
0.9864/0.9573/0.9808/0.9762 (solvent ≤0.043); Mulliken charge on Li −0.048 to −0.065. The reduced
complex is a nearly neutral Li(0)–solvent adduct, not a solvent π* radical anion.

**Interpretation:** Li⁺ coordination raises the vertical EA of the complex to +1.42 to +1.49 eV
(versus +0.435 to +1.113 eV bare) but the extra electron reduces Li⁺ toward Li(0). This is a
Li-centred reduction channel, not enhanced solvent electron binding. Caveats: vertical EA only
(radical not re-optimised, no frequencies/ZPE), one Li⁺ + one solvent, SMD continuum, single
monodentate starting pose, population analysis basis-dependent, not a reduction potential.
EA12 remains **partial**: R0, R0-HL, R2 preliminary, R2 step 1 (anion-relaxed dimers) and R3
preliminary (Li⁺ complexes, vertical) done; R3 with relaxed reduced complexes/frequencies and
n≥3 clusters not done.

### EA12 R3 follow-up — reduced Li(0)–solvent adducts relaxed (rounds 174–175)

`U11_EA_R3_LI_RADOPT.json` (scripts `prep_ea_r3_li_radopt.py`, `ea_r3_li_radopt.py`): the four
one-electron-reduced complexes (charge 0, mult 2) were re-optimised at r2SCAN-3c/SMD(acetonitrile)
with analytic frequencies from the vertical radical-SP geometries. All four converged normally
and have **0 imaginary modes** (true minima at this level): AN job 5260128 (+1.4220 eV adiabatic,
+1.4201 vertical, gain +0.0019; 15 modes, lowest 70.49 cm⁻¹), DME 5260129 (+1.4903 / +1.4874,
+0.0029; 45 modes, lowest 50.04), EC 5260131 (+1.4713 / +1.4693, +0.0020; 27 modes, lowest
60.18), DMC 5260132 (+1.4785 / +1.4760, +0.0025; 33 modes, lowest 65.65). Reduced complexes stay
monodentate Li-bound adducts (Li–N/O 1.86–1.98 Å, +0.026–0.031 Å vs cation); Mulliken spin on Li
0.9912–0.9998 (Loewdin 0.9584–0.9867), solvent ≤0.042. Relaxation gains tiny → Li-centred
reduction conclusion unchanged and frequency-verified. R3 relaxed/frequency-verified reduced
complexes done; n≥3 clusters, other coordination modes, counter-anion/second shell, gas-phase
fate NOT run. EA12 stays **partial**.
