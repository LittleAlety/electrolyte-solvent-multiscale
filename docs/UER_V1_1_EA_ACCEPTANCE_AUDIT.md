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
Gas-phase R0 calculations have NOT been run yet (EA12 / R0-R5 plan).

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
