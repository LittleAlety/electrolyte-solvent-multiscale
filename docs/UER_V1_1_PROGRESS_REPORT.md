# UER v1.1 — Progress Report (round 58 snapshot)

Status: living document. It summarises what has actually been computed and what
is still open; the evidence JSON files remain the source of truth.

## 1. Register state

- 64 WPs (8 done, 56 partial), 40 review subtasks U11-S01..S40 (16 partial, 24 pending)
- 16 hypotheses H-U11-01..16: 1 EXPLORATORY_POSITIVE (H01), 1
  CONDITIONALLY_SUPPORTED (H02), 1 EXPLORATORY (H10), 1 EXPLORATORY_NEGATIVE
  (H12), rest NOT_TESTED/PENDING
- 134 registered assets, 89 WP-asset links, 42 evidence files (sha256 in
  EVIDENCE_REGISTER_v1.1.csv), 153 tests pass

## 2. Level-by-level results (measured)

### L0 (single-molecule / pure-liquid endpoints)
- 118-pair design06: L0c+absolute target+Ridge LOO R2 = 0.532; relative target
  0.108; GPR 0.735; LOSO mean -0.32; family-grouped -4.26; L0a RDKit -0.056
- No universal L0 ceiling (H02 conditionally supported)

### L1 (two-body)
- r2SCAN-3c dimer binding energies + DeltaE_ex for 11 pairs, 10 fully
  frequency-verified minima (1 saddle: ethanol-formamide)
- n=9 verified pairs: Spearman rho(|DeltaE_ex|, dev) = 0.60 exact p=0.097;
  L0 {eps_lo,eps_hi} LOO R2 0.211 -> +|DeltaE_ex| 0.696, delta R2 +0.485,
  permutation p=0.0055; robust across 6 richer L0 feature sets
- rigid orientation/distance scans for 4 systems: formamide-formamide,
  dmso-water, ethanol-formamide, EG-formamide (12 twist + 10 distance each)
  - twist barriers 48.3 / 24.9 / 27.0 / 28.3 kcal/mol; barrier vs |dE| rho +0.8
  - distance curves asymmetric; compression steeper

### L2 (many-body: 16/16 compositions)
- E(3) all negative: AAA -1.33..-2.39, AAB -0.60..-3.72, ABB -0.36..-4.80,
  BBB -0.35..-1.76 kcal/mol
- mean |E3| per system: dmso-water 2.03, ethanol-formamide 2.65,
  EG-formamide 2.49, formamide-DMF 0.67; Spearman mean |E3| vs dev = -1.0 (n=4)
- trimer dipole non-additivity |Delta-mu| 0.054-0.112 D (4 AAB)
- trimer polarizability non-additivity Delta-alpha_iso (16/16): -0.117 ..
  -1.251 a.u., all negative; pooled |Delta-alpha| vs |E3| rho = -0.606
  (p=0.013), system-mean rho = -0.4 (n=4)
  -> energy and response non-additivity are not the same quantity

### L3 (liquid collective)
- acetonitrile MD 3 seeds 1 ns: eps mean 20.83, seed sd 1.29, vs exp 35.9
  (-42%) NOT_CONVERGED; fixed-charge model
- single-run g_K ledger 7 solvents: acetonitrile 1.68, DMSO 3.67, DMF 1.25,
  methanol 2.95, ethanol 3.53, EG 1.54, formamide 2.09 (not converged)
- eps(MD) vs exp: -27% (acn 300ps run), +26% DMSO, -56% DMF, -54% methanol,
  -81% ethanol, -81% EG, -57% formamide -> fixed-charge model very poor for
  H-bond donors
- G(r) finite-box (216 mol, 120 ps): acetonitrile first shell 0.61 (anti-parallel);
  DMSO G>=1 monotonic (parallel); DMF weak anti then parallel rise;
  for DMSO/DMF most of g comes from r > 10 A
- tau_self/tau_coll: acetonitrile 3.90/4.58 ps, DMSO 7.40/8.69, DMF 7.90/9.04
- mixture MD (S23/S24): DMSO-water composition series AB share
  0.371/0.273/0.038 (x=0.25/0.5/0.75); 4 systems at x=0.5 AB 0.273/0.269/0.351/0.158
  (no monotone link with dev, rho +0.2, n=4); eps ~14-15 far below experiment

### L4 (independent experimental validation)
- NOT TESTED. No independent dataset acquired yet.

## 3. Main honest caveats

- n=9 pairs (L1) share components -> exploratory, not independent validation
- n=4 systems for E3/Delta-alpha/dev relations -> descriptive only
- MD not converged; single short runs for most solvents; fixed-charge model
- all scans are rigid (no relaxation)
- nothing is independently validated; no frozen confirmation panel analyzed

## 4. Highest-value next steps

1. acquire independent experimental data and freeze a confirmation panel
2. longer / replicated MD (esp. H-bond donors)
3. S13 conformational sensitivity; S14 four-body pilot
4. DEC high-level job (16-core slot unavailable while u405 runs)


## Round 65 update (post-report additions)

- S13 conformational sensitivity: 8 twisted conformers, 4 systems
  (30/60 deg): ethanol-formamide E3 -44%/-78%, EG-formamide -12%/-44%,
  dmso-water -9%/-32%, formamide-DMF +10%/+3% (insensitive).
  |E3|opt vs |relative change at 30 deg| Spearman rho = +0.8 (n=4). 
- S12 polarizability non-additivity 16/16 compositions completed; pooled
  |dalpha| vs |E3| rho = -0.606 (p=0.013), system-mean rho -0.4 (n=4).
- Mixture MD: 4 systems at x=0.5 + DMSO-water x=0.25/0.75; AB share vs dev rho +0.2.
- g_K run-to-run variance: acetonitrile 1.25+-0.31, DMSO 2.73+-0.88, DMF 1.84+-0.55.
- Subtask register: 20 of 40 partial (S06-S08, S11-S13, S16-S24, S33-S36, S38).
- Assets 137, links 92, evidence files 45; 153 tests pass.


## Round 83 update (additional pilots)

- S01/S02: monomer polarizability tensors (6 solvents): anisotropy water 1.57 ->
  DMF 20.8 a.u.; dipole aligned with a principal axis for water/DMSO (3-7 deg),
  formamide/DMF (8-11 deg), NOT for ethanol/EG (~50-70 deg).
- S03: CHELPG charges 6 monomers; dipole from CHELPG matches QM dipole within 0.09 D.
- S04: quadrupole principal values (6 monomers): water smallest (~-5.6,-4.5,-3.2),
  DMF largest (~-27.0,-23.0,-20.2 a.u.).
- S05: EG 5 conformers: alpha_iso invariant (0.13% spread), anisotropy 3.6 vs 6.4.
- S14/S15: cyclic water tetramer E4=-0.627 kcal/mol; 2-body truncation misses
  24.2%, 2+3 truncation misses 2.3%.
- S29: vertical IE water monomer 12.47 eV -> dimer 10.98 -> tetramer 10.19 eV.
- S10: ORCA 7 rejects the SAPT keyword (negative tool check; Psi4/LED alternatives).
- S17-S20: 7-solvent G(r)/tau ledger; tau_coll vs g_K rho +0.86 (n=7); H-bond
  lifetime vs tau_coll rho 1.0 (n=4).
- S19/S21: H-bond lifetimes 4 solvents (methanol 0.47, ethanol 0.65,
  formamide 0.21, EG 0.44 ps).
- Subtask register: 28/40 partial; assets 151, links 106; 153 tests.


## Round 92 update — S10 EDA-NOCV (11 dimers)

ORCA 7 EDA-NOCV works with r2SCAN-3c (inline O(1)/O(2) fragment labels +
%eda FRAG1/FRAG2 methods). 11 dimers done (9 verified pairs + formamide-formamide +
water-water). All are electrostatically bound H-bonded dimers with small
dispersion (-0.15 to -0.9 kcal/mol). |Electrostatic| vs twist barrier rho=+1.0
(n=4); EDA terms vs |DeltaE_ex| n=9 not significant (rho -0.25..-0.55).


## Round 97 update (S25, S27, S37)

- S27: dielectric vs viscosity non-ideality: 13 overlapping pairs, rho=-0.12 (p=0.69).
- S25: DMSO-water mixture H-bond network pilot: x=0.5 -> water-water 0.531/water,
  water->DMSO 0.501/water, clusters up to ~30; CAVEAT pure-water baseline with
  same force field gives only ~0.19-0.66 H-bond/water (expected ~1.8) -> model
  under-structured, qualitative only.
- S37: draft next-acquisition decision rule from measured eta.
- Subtask register: 32/40 partial; assets 159, links 114; 153 tests.


## Round 110 update — L3 600 ps length-convergence (7 solvents)

Single 600 ps runs (50 ps equil, same protocol) vs previous 200-300 ps:
DMSO g=2.80, eps 49.46 (+5.9% vs exp 46.7; was +26%);
acetonitrile 1.42/22.97 (-36%); DMF 1.76/21.92 (-40%); methanol 2.51/14.81 (-55%);
formamide 1.84/46.52 (-57.5%); EG 3.59/15.28 (-59%); ethanol 2.94/9.51 (-61%).
=> 600 ps fixes DMSO (sampling artifact) but the H-bond donor solvents stay far
below experiment (model limitation: g too low).


## Round 120 update

- S29 water cluster VIE series complete: monomer 12.469, dimer 10.979,
  trimer 10.362, tetramer 10.187 eV (monotonic, -2.28 eV).
- S30: representative 52-atom DMSO-water solvation cluster extracted
  (4 DMSO + 4 water around a DMSO with 2 water H-bonds) - candidate only.
- S21 pure-water baseline 0.187 H-bond/molecule -> FF under-structured caveat.
- Subtask register: 35/40 partial; assets 172, links 127; 75 evidence files;
  153 tests.


## Round 158 update (BREAKTHROUGH P0/P1 progress)

- DEC high-level: candidate 5230277 converges at -739.17551784 Eh with 1 imaginary mode -50.72 cm-1
  (saddle); historical-saddle geometry 5230278 converges at -739.17550908 Eh with only -7.85 cm-1
  (near-minimum, small negative) -> both NOT strict minima; energies degenerate (0.0055 kcal/mol).
  Cost 102.4+16.6=119.0 core-h.
- BR02 QC: point-level dev 0..+20.27 (mean 11.569), system-level 11.569 within training 0.007-17.604.
- Frozen L0 (Ridge/GPR trained on design06 only): retrospective MAE 12.62/11.57 -> fails on new pair.
- S26: volume contraction explains only 13.9% of the dielectric non-ideality (|VE| vs |dev| rho +0.82, n=11).
- BR14/BR15: E3 and d-alpha definitions consistent (recompute err 0 / 0.0024; 16/16 negative each).
- BR23: ionization hole localised on O in water monomer (1.06 e) but delocalised in tetramer (0.27x4).
- BR19: DMSO eps agreement partly error-cancellation (mu 4.52 vs ~3.96 D; g too low) -> not validated mechanism.
- BR20: acetonitrile 216 vs 512 mol: finite size NOT separable from sampling variance.
- BR13: grouped LOSO mean MAE 1.14; strong non-ideal solvents extrapolate poorly; L1 LOSO NOT_ESTIMABLE.
- P1: propanol monomer true minimum; dE(PP)=-6.509, dE(PF)=-10.496 kcal/mol; synergy +0.142;
  adding L1 WORSENS the new-pair prediction (7.21->3.28) -> supports H18 (family/mechanism dependence).
- Assets 187, links 144, 153 tests; session core-h 172.99.


## DMSO non-convergence correction (BR21, round 158)

3 independent seeds at 600 ps (216 molecules) give eps = 32.5 / 37.0 / 47.6, plus an earlier
run 49.5 -> mean 41.6 +/- 8.2 vs experiment 46.7; seed sd / |mean-exp| = 1.6. **Convergence
FAILS; the earlier 'DMSO +5.9%' agreement is withdrawn as an accidental single-run coincidence.**


## Round 162 update (EA sign correction; P1 ZPE; BR statuses)

- **EA SIGN CORRECTION**: project convention is EA = E(neutral) - E(anion) (EA>0 = bound anion;
  calibration acetonitrile +1.176 eV). An earlier BR22 draft inverted it. Corrected values:
  DME +0.435 (r2SCAN-3c) / +0.872 vertical / +0.894 adiabatic (high level); EC +0.993 / +0.896
  (def2-TZVP retry; def2-TZVPD failed with LEANSCF abort and a +535 eV variational collapse).
  **Both DME and EC have BOUND anions**; the S32 "which solvent stabilises an electron" question
  becomes one of magnitude (ACN +1.18 > EC +0.90 ~ DME +0.89), not presence. DMC retry running.
- P1 propanol: both dimers frequency-verified as minima (no imaginary modes); ZPE-corrected
  dE(PP) -5.384, dE(PF) -8.711, dE(BB) -12.573, synergy +0.266 kcal/mol -> still small synergy
  against a large dielectric non-ideality (11.57) -> supports H18.
- BR subtask statuses: 16 partial / 8 pending; S: 38 partial / 2 pending.


## Round 166 EA acceptance revision (per reviewer)

- S32/BR22 verdict changed to **POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL**: positive EA under each
  solvent's own protocol is NOT yet a confirmed bound anion. Per-solvent: acetonitrile
  CONDITIONALLY_SUPPORTED; EC/DME/DMC PROVISIONAL.
- Ranking corrected to AN > {EC, DME} > DMC (descriptive only); EC-DME gap 0.002 eV not certifiable.
- EA01-EA07 audit (U11_EA_AUDIT.json, docs/UER_V1_1_EA_ACCEPTANCE_AUDIT.md): raw-energy recompute
  matches; neutral/anion methods identical; ALL jobs are SMD(acetonitrile) implicit-solvent EAs
  (none gas-phase); anion connectivity intact; <S**2> 0.750-0.758 for valid anions; EC TZVPD SP
  collapse has <S**2>=2.56 and spin sum 3.16 (invalid).
- New hypotheses H-U11-19, H-U11-20 (NOT_TESTED). New subtasks U11-EA01..EA12 (supplemental
  acceptance for S32/BR22). STAB (EA05), diffuse sensitivity, DME NumFreq, unified protocol and
  gas-phase R0 computations remain to be run.

## Round 168 — EA12 R0: gas-phase counter-calculations; the positive EA is solvent-induced

- **R0 (r2SCAN-3c SP without SMD at the SMD-optimized geometries, jobs 5251911–5251918):**
  all four gas-phase vertical EAs are **NEGATIVE**: acetonitrile **−1.6054**, DME **−3.3432**,
  EC **−1.2446**, DMC **−1.4893** eV (anion `<S**2>` 0.751–0.754, clean doublets). At the
  same level with SMD the same pairs give +1.113 / +0.435 / +0.993 / +0.832 eV. Evidence
  `U11_EA_GAS_R0.json`; script `scripts/uer_v1.1/ea_gas_r0.py`.
- **R0 high level (wB97X-D4 SP without SMD at the high-level SMD-optimized geometries, jobs
  5251984/85 AN, 5251987/5251991 DME, 5251992/5251993 EC, 5251996/5252001 DMC; all
  COMPLETED):** gas EA AN **−1.3615** (def2-TZVPD), DME **−1.3815** (def2-TZVPD), EC
  **−1.3190** (def2-TZVP), DMC **−1.5248** eV (def2-TZVP) vs SMD +1.1758 / +0.8938 / +0.8961
  / +0.7602 eV. SMD shifts **+2.537 / +2.275 / +2.215 / +2.285 eV**. The reaction field
  stabilises the anion by 2.46–2.84 eV and the neutral by 0.18–0.44 eV. Anion `<S**2>`
  0.7501–0.7556 (DME anion needed 44 SCF cycles with step damping, still converged normally).
  Evidence `U11_EA_GAS_HL.json`; scripts `ea_gas_hl.py`, `prep_ea_gas_hl.py`; doc
  `docs/UER_V1_1_EA_GAS_PHASE_R0.md`.
- **Interpretation:** the +1.176 eV acetonitrile value (and the other positive EA values) are
  **SMD implicit-solvent adiabatic EAs**, not gas-phase valence EAs. In the gas phase the
  compact valence π* anion lies 1.3–1.5 eV above the neutral at the high level (1.2–3.3 eV at
  r2SCAN-3c). Verdict stays POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL; no solvent is upgraded.
  Caveats: gas values are vertical-like at solvent-relaxed geometries (no gas-phase
  re-optimization), no ZPE, no diffuse dipole-bound search (def2-mTZVPP / TZVP(D) not
  designed for meV dipole-bound states). EC/DMC high-level reference is def2-TZVP because
  def2-TZVPD collapsed.
- EA12 → **partial** (R0 + R0-HL done; R2 explicit solvation, R3 Li⁺ coordination NOT run).
  H19/H20 remain formally NOT_TESTED but current_evidence updated (sign flip with environment;
  SMD shift and basis shifts dwarf EC–DME 0.002 eV).
- EA10 DME high-level NumFreq 5251191 still RUNNING (21/96 displacements at 46 min, ETA ~15:00).
- Cost ledger refreshed: previously uncounted EA/P1 jobs added from sacct; total
  **236.15 core-h** (ea 59.46, ea_stab 2.47, ea_numfreq 3.06 counted so far, ea_gas_r2sc 0.195,
  ea_gas_hl 0.754, p1_propanol 2.02, dec_high_level 119.0).
- EA05 DME high-level STAB: third attempt `ea_stab_dme_anion_retry2` (job 5252156, MOREAD from
  the converged SMD-Opt orbitals) submitted and RUNNING; SCF converged in 3 cycles to a
  metastable solution (-309.117776 Eh, 0.019 Eh above the Opt final), Davidson residual again
  diverging (lowest energy ~ -6e8, residual norm ~22.9 at iter 6). High-level DME STAB remains
  INCONCLUSIVE unless it recovers; DME stays PROVISIONAL.

## Round 169 — EA05 DME high-level STAB final (inconclusive); EA12 R2 preliminary explicit microsolvation

- **EA05 DME high-level STAB retry 2 final:** job 5252156 ended after 11:07 with ORCA
  `LEANSCF: Convergence failure` (no stability eigenvalue). It started from converged
  high-level SMD-Opt orbitals (`MOREAD`), SCF converged in 3 cycles to a metastable solution
  (-309.117776 Eh, 0.019 Eh above the Opt final). 35 Davidson "Lowest Energy" lines: each
  restart began near +0.0686 then diverged to ~−6×10⁸ (min −6.329×10⁸). Retry 5251369 also
  ended in LEANSCF failure (128 Davidson lines); first attempt 5251061 diverged after iter 0
  (+0.051). **High-level DME anion STAB remains INCONCLUSIVE after three attempts**; only
  r2SCAN-3c STAB (+0.0040) converged. DME stays PROVISIONAL. `U11_EA_STAB.json` now records
  both retries (`dme.high_level.retry`, `.retry2`); outputs of 5251369/5252156 fetched.
- **EA12 R2 preliminary — explicit microsolvation** (`U11_EA_R2_MICRO.json`, doc
  `docs/UER_V1_1_EA_R2_MICROSOLVATION.md`, scripts `prep_ea_r2_micro.py`, `ea_r2_micro.py`):
  vertical attachment to neutral r2SCAN-3c gas-phase dimers, no SMD, at the neutral-optimised
  geometry (neutral vs anion SP, charge 0/1 vs −1/2):

  | system | jobs | EA_vertical gas (eV) | shift vs monomer(s) (eV) | Mulliken spin |
  |---|---|---:|---|---|
  | (DME)2 | 5252361/5252362 | **−2.8562** | +0.487 vs DME | 0.500 / 0.500 |
  | AN–DME | 5252363/5252364 | **−2.6449** | +0.698 vs DME; −1.040 vs AN | 0.480 AN / 0.520 DME |
  | (AN)2 | 5252571/5252573 | **−2.6659** | −1.060 vs AN | 0.500 / 0.500 |

  All six SP terminated normally, SCF 15–29 cycles, anion `<S**2>` 0.7509–0.7523, spin sums
  1.0000. (AN)2 neutral geometry from new r2SCAN-3c gas Opt 5252365 (19 cycles, 5:14,
  E = -265.441713578026 Eh; converged). Neutral SPs reproduce the Opt energies to <2×10⁻⁸ Eh.
  **Reading:** one explicit solvent molecule lowers the anion by only ~0.49–0.70 eV (DME
  addition) and does not bind the electron; (AN)2 is even 1.06 eV less favourable than the AN
  monomer at the neutral-dimer geometry; spin is delocalised over both molecules. Explicit
  microsolvation at n=2 is far from the 2.46–2.84 eV SMD stabilisation → consistent with the
  bulk reaction field being needed; SMD sign flip not reproduced by one explicit partner.
  Caveats: vertical at neutral geometry, no anion relaxation/frequencies, one pose per
  composition, n=2 only, no diffuse augmentation. EA12 stays **partial** (R3 Li⁺ coordination
  and anion-relaxed/larger clusters NOT run).
- H-U11-19 `current_evidence` updated with R2 preliminary (status still NOT_TESTED for full
  R0–R3). Cost ledger: +8 jobs (STAB retry2 0.741 core-h; R2 micro 7 jobs 0.589 core-h),
  NumFreq elapsed refreshed to 01:03:56 (4.262 core-h so far); total **238.68 core-h**,
  145 job entries.
- **EA10 DME high-level NumFreq 5251191** still RUNNING: 32/96 displaced geometries at
  ~1 h 04 min (~2.0 min per displacement), ETA ~14:55–15:05. Not yet parsed.

## Round 170 — EA10 DME high-level NumFreq complete: ONE IMAGINARY MODE (−115.27 cm⁻¹)

- Job **5251191** (`ea_dme_anion_numfreq`, wB97X-D4/def2-TZVPD SMD(acetonitrile) NumFreq at the
  high-level SMD-Opt DME anion geometry, identical coordinates) **COMPLETED**, ORCA TERMINATED
  NORMALLY, 2 h 51 min 13 s, 4 cores (11.414 core-h; 96 displaced gradients).
  - 48 frequencies = 6 zeros + **42 vibrations**; **1 imaginary mode: −115.27 cm⁻¹**
    (ORCA flags `***imaginary mode***`); lowest real 58.30 cm⁻¹; highest 3157.13 cm⁻¹.
  - ZPE 0.14149372 Eh; H −308.98568518 Eh; G −309.02579869 Eh; E −309.135449353974 Eh;
    `<S**2>` 0.750156.
  - **⇒ the high-level DME anion stationary point is a first-order saddle point, NOT a verified
    minimum.** EA +0.8938 eV is a protocol value at that stationary point; DME stays PROVISIONAL.
  - NumFreq reference SCF energy is **0.001183 Eh (0.742 kcal/mol, 0.0322 eV) above the Opt
    final energy** −309.136632475075 Eh at the identical geometry → the Hessian belongs to a
    slightly higher/metastable SCF solution (same energy as first STAB attempt 5251061).
  - Same-solvent lower-level reference r2SCAN-3c SMD AnFreq DME anion: 42 real modes,
    0 imaginary, lowest 45.08 cm⁻¹, ZPE 0.1294799 Eh (true minimum at r2SCAN-3c).
  - Evidence `U11_EA_DME_NUMFREQ.json` (`status=COMPLETE`,
    `verdict=IMAGINARY_FREQUENCIES_PRESENT`), parser `scripts/uer_v1.1/ea_dme_numfreq.py`,
    docs `UER_V1_1_EA_ACCEPTANCE_AUDIT.md` (EA10 + current verdict),
    `UER_V1_1_S32_STABILITY_STATUS.md` (rewritten to current state).
- EA10 → **done** (negative result recorded; displaced re-optimization along the imaginary
  mode NOT done). EA05 stays partial (DME high-level STAB inconclusive after 3 attempts).
  EA12 stays partial (R0/R0-HL complete; R2 preliminary done; R2 full + R3 not run).
  Subtasks: 7 done (EA01–EA04, EA06, EA07, EA10), 76 rows total.
- `U11_S32_STABILITY_RANKING.json` updated: DME entry/limitation now records the imaginary
  mode and saddle-point status; per-solvent limitations include the gas-phase counter-values;
  new fields `gas_phase_countercalculation` and `dme_numfreq`; verdict unchanged
  POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL; ranking AN > {EC, DME} > DMC descriptive only.
- H-U11-19/H-U11-20 `current_evidence` updated with the DME NumFreq negative result.
- Cost ledger: NumFreq 5251191 final 02:51:13 COMPLETED → 11.414 core-h; total **245.83
  core-h** (145 job entries).
- **Evidence consistency corrections (round 170):**
  - `U11_BR22_EA_DME_EC_R2SC.json`: `EA_eV_with_ZPE` had an inverted ZPE term (−0.716/−1.105 eV).
    Correct formula EA_ZPE = EA_elec + [ZPE(neutral) − ZPE(anion)]; raw ZPE DME 0.13981599 vs
    0.12947990 Eh → **+0.716 eV**; EC 0.07467499 vs 0.07057741 Eh → **+1.105 eV** (electronic
    +0.435/+0.993). `bound_anion=true` replaced by `protocol_positive_ea=true` /
    `physically_verified_bound_anion=false`;
  - `U11_BR22_EA_HIGHLEVEL.json`: `single_point_vertical.results[dme].vertical_EA_eV` was
    still −0.872 (sign error); corrected to **+0.872 eV** (E_neutral − E_anion). Conclusion
    reworded to "positive EA under the SMD protocol only"; DME anion record marked
    `legal_minimum=false` with the NumFreq imaginary-mode follow-up;
  - `U11_C07_ELECTRON_AFFINITY.json`: note formula corrected (EA = E(neutral) − E(anion)),
    added verdict POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL, per-solvent verdicts
    (AN CONDITIONALLY_SUPPORTED; EC/DME/DMC PROVISIONAL), `legal_bound_anion=false` for all
    four, gas-phase counter-values; `U11_STATUS_SNAPSHOT.json` marked HISTORICAL (2026-12-19).

## Rounds 171–172 — EA12 R2 full step 1: anion-relaxed gas-phase dimers (r2SCAN-3c Opt AnFreq)

- Three anion optimisation + analytic frequency jobs at r2SCAN-3c gas phase (no SMD), starting
  from neutral r2SCAN-3c gas-optimised dimers, 4 cores each, all COMPLETED normally
  (`U11_EA_R2_ANIONOPT.json`; scripts `prep_ea_r2_anion_opt.py`, `ea_r2_anionopt.py`):
  - **(AN)2**, job 5255766: 98 Opt cycles, 38:58, E(anion) -265.402610994 Eh, adiabatic gas
    **EA −1.0640 eV**, vertical −2.6659 → relaxation gain +1.6019 eV; 30 modes, **0 imaginary**
    (lowest 25.95 cm⁻¹) → true minimum at this level; `<S**2>` 0.7536; ZPE 0.08648176 Eh;
    connectivity unchanged (10 bonds).
  - **AN–DME**, job 5255762: 229 Opt cycles, 2:21:42, E(anion) -441.460793851 Eh, adiabatic gas
    **EA −1.1393 eV**, vertical −2.6449 → gain +1.5056 eV; 60 modes, **0 imaginary** (lowest
    14.92 cm⁻¹) → true minimum; `<S**2>` 0.7545; ZPE 0.18245955 Eh; 20 bonds unchanged.
  - **(DME)2**, job 5255761: 41 Opt cycles, 56:26, E(anion) -617.468598606 Eh, adiabatic gas
    **EA −2.6672 eV**, vertical −2.8562 → gain +0.189 eV; 90 modes, **2 imaginary**
    (−60.64, −20.27 cm⁻¹; lowest real 27.04) → saddle, not a verified minimum; `<S**2>` 0.7509;
    ZPE 0.26793809 Eh; 30 bonds unchanged.
- **Conclusion:** one explicit partner plus full anion relaxation still does not bind the excess
  electron in the gas phase at r2SCAN-3c; relaxation recovers 1.5–1.6 eV (AN-containing dimers)
  or 0.19 eV (DME dimer), far short of the 2.46–2.84 eV SMD stabilisation. Two relaxed anions
  are verified minima; (DME)2 remains a saddle. Caveats: single conformer, gas only, no diffuse
  augmentation, neutral dimers without ZPE. EA12 stays **partial** (n≥3/other conformers,
  SMD+explicit, R3 Li⁺ not done). H19 evidence updated; DME stays PROVISIONAL.
- Cost: 3 jobs × 4 cores: 5255761 0.94 h → 3.764 core-h; 5255762 2.361 h → 9.446 core-h;
  5255766 0.649 h → 2.598 core-h; **+15.81 core-h**, ledger total to be updated below.

## Round 173 — EA12 R3 preliminary: Li⁺ coordination raises EA but the electron goes to Li⁺

- 8 jobs at r2SCAN-3c/SMD(acetonitrile), all COMPLETED normally (`U11_EA_R3_LI.json`; scripts
  `prep_ea_r3_li.py`, `ea_r3_li.py`; doc `UER_V1_1_EA_R3_LI_COORDINATION.md`): Li⁺–solvent
  cation Opt (+1,1) then neutral radical SP (0,2) at the cation geometry.
  - acetonitrile: cation 5259783 (3 cycles, 1:00) E -140.172240871; radical 5259956 E
    -140.224427138, `<S**2>` 0.750056 → **EA_vert +1.4201 eV** (bare SMD adiabatic +1.113, Δ +0.307).
  - DME: cation 5259787 (9 cycles, 3:44) E -316.231601291; radical 5259957 E -316.286263703,
    `<S**2>` 0.750137 → **+1.4874 eV** (bare +0.435, Δ +1.052).
  - EC: cation 5259791 (23 cycles, 8:06) E -349.814120244; radical 5260043 E -349.868114252,
    `<S**2>` 0.750082 → **+1.4693 eV** (bare +0.993, Δ +0.476).
  - DMC: cation 5259796 (22 cycles, 8:06) E -351.005977197; radical 5260044 E -351.060219099,
    `<S**2>` 0.750112 → **+1.4760 eV** (bare +0.832, Δ +0.644).
  - Cations stayed monodentate (Li–N 1.950 Å; Li–O 1.873/1.850/1.834 Å); no conformational search.
- **Key finding:** in the one-electron-reduced neutral complexes the spin is on **Li**, not on
  the solvent: Mulliken spin on Li 0.9988/0.9904/0.9962/0.9994; Loewdin 0.9864/0.9573/0.9808/
  0.9762 (solvent ≤0.043); Mulliken charge on Li −0.048 to −0.065. The reduced complex is a
  nearly neutral Li(0)–solvent adduct. Li⁺ coordination therefore opens a **Li-centred reduction
  channel**; the +1.42 to +1.49 eV EAs are NOT a measure of solvent-bound anion stability. Note
  the solvent differences nearly vanish (+1.42 to +1.49 eV) once Li⁺ is present.
- Caveats: vertical EA only (radical not re-optimised, no frequencies/ZPE), one Li⁺ + one
  solvent, SMD continuum, one hand-built monodentate pose, population analysis basis-dependent,
  not a reduction potential. EA12 stays **partial** (R3 relaxed/frequency-verified complexes and
  n≥3 clusters not done). H19 evidence updated (environment changes both magnitude and site).
- Cost: 8 jobs × 4 cores: 5259783 0.067, 5259787 0.249, 5259791 0.540, 5259796 0.540,
  5259956 0.032, 5259957 0.039, 5260043 0.036, 5260044 0.041 core-h → **+1.543 core-h**;
  ledger total **263.18 core-h** (156 job entries).

## Rounds 174–175 — EA12 R3 follow-up: reduced Li(0)–solvent adducts are true minima, Li-centred spin confirmed

- Four Opt AnFreq jobs at r2SCAN-3c/SMD(acetonitrile) for the one-electron-reduced Li⁺–solvent
  complexes (charge 0, mult 2), starting from the vertical radical-SP geometries (= cation
  geometries); all COMPLETED normally (`U11_EA_R3_LI_RADOPT.json`; scripts
  `prep_ea_r3_li_radopt.py`, `ea_r3_li_radopt.py`):
  - acetonitrile, job 5260128: 5 cycles, 2:28, E(red) -140.224499083 Eh, **EA_adiabatic +1.4220 eV**
    (vertical +1.4201, gain +0.0019); 15 modes, **0 imaginary** (lowest 70.49 cm⁻¹); ZPE 0.04613493 Eh;
    `<S**2>` 0.750054; Mulliken spin on Li 0.9993 (Loewdin 0.9867); Li–N 1.981 Å (cation 1.950).
  - DME, job 5260129: 7 cycles, 8:56, E(red) -316.286367722 Eh, **+1.4903 eV** (vertical +1.4874,
    gain +0.0029); 45 modes, **0 imaginary** (lowest 50.04); ZPE 0.14159328 Eh; `<S**2>` 0.750133;
    Mulliken spin on Li 0.9912 (Loewdin 0.9584); Li–O 1.900 Å (cation 1.873).
  - EC, job 5260131: 11 cycles, 8:12, E(red) -349.868190926 Eh, **+1.4713 eV** (vertical +1.4693,
    gain +0.0020); 27 modes, **0 imaginary** (lowest 60.18); ZPE 0.07617782 Eh; `<S**2>` 0.750078;
    Mulliken spin on Li 0.9961 (Loewdin 0.9803); Li–O 1.875 Å (cation 1.850).
  - DMC, job 5260132: 7 cycles, 6:37, E(red) -351.060311389 Eh, **+1.4785 eV** (vertical +1.4760,
    gain +0.0025); 33 modes, **0 imaginary** (lowest 65.65); ZPE 0.09617145 Eh; `<S**2>` 0.750109;
    Mulliken spin on Li 0.9998 (Loewdin 0.9771); Li–O 1.860 Å (cation 1.834).
- All four reduced complexes are **true minima** at this level and remain monodentate Li-bound
  adducts (Li–X elongated only 0.026–0.031 Å). Spin on Li 0.9912–0.9998 (Loewdin 0.9584–0.9867),
  solvent ≤0.042; Mulliken charge on Li −0.046 to −0.063. Relaxation gains are tiny (≤0.003 eV),
  so the R3 conclusion stands and is now frequency-verified: Li⁺ coordination gives adiabatic EAs
  of +1.42 to +1.49 eV but reduces Li⁺ toward a nearly neutral Li(0)–solvent adduct, not the
  solvent π* system. Caveats: SMD continuum only, one Li⁺ + one solvent, single monodentate pose,
  population analysis basis-dependent, EA of cation complex not a reduction potential.
- Cost: 4 jobs × 4 cores: 5260128 2:28 → 0.164 core-h; 5260129 8:56 → 0.596; 5260131 8:12 → 0.547;
  5260132 6:37 → 0.441; **+1.748 core-h** → ledger total **264.93 core-h** (160 job entries).

## Rounds 176–178 — 新阶段 P0：EA13 动态验收器修复、EA14 定义统一、EA22 探索性压缩、EA23 预注册

- **EA13 动态验收器**：新增纯逻辑模块 `scripts/uer_v1.1/ea_state_acceptance.py`，重写 `ea_r3_li.py` 为完全数据驱动的验收器（不再写死 verdict/interpretation/自旋/EA 数字）。裸溶剂参考从冻结证据 `U11_EA_UNIFIED_R2SCAN3C.json` 读取并登记 sha256、层级、几何协议、平衡 SMD 溶剂模型；基线冻结在 `U11_EA_BARE_REFERENCE_FREEZE.json`。逐记录输出 job_terminated / scf_converged / geometry_converged / frequency_verified / wavefunction_stable / spin_purity / population_available / electron_localization / target_state_eligible / scientific_verdict，区分计算完成与科学验收。几何一致性：阳离子终几何与自由基 SP 输入几何逐原子比较，坐标 sha256+最大位移（实测 1e-8 Å）。输出 `U11_EA_R3_LI_ACCEPTANCE.json` 与 `docs/EA_STATE_ACCEPTANCE.csv`。
- **重审结果**：四个垂直记录电子定位均为 LI_CENTERED（Mulliken 0.990–0.999；Loewdin 0.957–0.986，两法一致），但频率未验证且 STAB 未做 → `target_state_eligible=False`，`scientific_verdict=LI_CENTERED_NO_FREQUENCY_VERIFICATION`；汇总 `PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`。Round 173 原文保留；追加勘误撤回 `delta_vs_bare_eV` 的配位增益解释。
- **反事实测试**：`tests/unified/test_ea_state_acceptance.py` 13 项全过（10 种反事实：全溶剂中心、2Li+2溶剂、布居缺失、Mulliken/Loewdin 冲突、总自旋不守恒、SCF 收敛但 STAB 失败、几何不匹配、EA 符号反转、裸溶剂参考版本变化、仅 3/4 作业成功；均不会错误输出统一 Li 中心接受结论）。文档 `docs/EA_COUNTEREXAMPLES.md`。
- **EA14 定义统一**：`scripts/uer_v1.1/ea_definition_audit.py` 生成 `docs/EA_DEFINITION_AUDIT.md` 与 `U11_EA_DEFINITION_AUDIT.json`。四类定义（裸溶剂垂直/绝热、Li 络合物垂直/绝热）分别记录电子能、ZPE 校正、热修正、自由能修正；缺失显式标 MISSING；全部为平衡 SMD，非平衡溶剂化 NOT_COMPUTED。电子能：裸溶剂 r2SCAN-3c/SMD 绝热 1.113/0.435/0.993/0.832 eV；高层级/SMD 绝热 1.176/0.894/0.896/0.760 eV；Li 络合物垂直 1.4201/1.4874/1.4693/1.4760 eV；Li 络合物绝热 1.4220/1.4903/1.4713/1.4785 eV。同定义绝热差（络合物−裸溶剂）+0.309/+1.055/+0.478/+0.646 eV，但还原目标身份不同，不能称配位增益。
- **EA22 探索性排序压缩**（`ea_ranking_compression.py` → `docs/EA_RANKING_COMPRESSION.csv`、`U11_EA_RANKING_COMPRESSION.json`）：裸溶剂 r2SCAN-3c/SMD 绝热电子 EA 极差 0.6781 eV、标准差 0.2956；Li 络合物绝热 EA 极差 0.0683 eV、标准差 0.0301；极差压缩 89.9%、标准差压缩 89.8%、平均成对差压缩 90.3%；排序由 AN>EC>DMC>DME 变为 DME>DMC>EC>AN，Spearman=−1.0。严格电子态筛选后 **NO_VALID_SOLVENT_RANKING**；仅探索性（4 分子、单构象、电子能、STAB 未评估）。
- **EA23 预注册**：新增 H-U11-21..25（对应 H-A..H-E），状态 NOT_TESTED，详表 `docs/EA_PREREGISTERED_HYPOTHESES.csv`；主假说表由 19 行增至 24 行。
- **R3 补充气相 Li(0) 结合能**（9 个气相 r2SCAN-3c SP 作业：5261262–5261265 adduct、5261266/68/69/70 solvent、5261284 Li atom）：在 SMD 优化还原络合物几何上 D_e = E(Li)+E(溶剂片段)−E(加合物) = +0.4507 (AN)、+0.5004 (DME)、+0.5842 (EC)、+0.5809 eV (DMC)，表明 Li(0)–溶剂加合物在气相也结合约 0.45–0.58 eV（仅电子能、无 BSSE/ZPE、未气相重优化）。证据 `U11_EA_R3_GAS_BINDING.json`。
- **其他交付**：`docs/EA_UNCERTAINTY_BUDGET.csv`（27 项来源/量级/状态）、`EA_LOCALIZATION_ANALYSIS.csv`（仅两种布居判据+阈值敏感性，真实数据）、`EA_RELAXATION_PATHWAYS.csv`（R3/R2 真实数据）、`EA_MULTIGUESS_RESULTS.csv`/`EA_METHOD_SENSITIVITY.csv`/`EA_COORDINATION_BOUNDARY.csv`/`EA_CHANNEL_COMPETITION.csv`（未完成项显式 NOT_RUN/NOT_IDENTIFIABLE 模板）、`EA_SCIENTIFIC_CONCLUSIONS.md`（六问回答、未完成清单）。科研图尚未生成（数据不足项按规则 NOT_ESTIMABLE）。成本台账将补记 9 个气相 SP 作业约 0.232 core-h。

## Round 179 — EA18 STAB 4/4 stable → 弛豫组 UNIFIED_LI_CENTERED_ACCEPTED；EA15 两初猜同解

- 4 个 r2SCAN-3c/SMD(乙腈) STAB 作业（还原络合物电荷 0 二重态，在其 Opt 极小几何上）全部正常终止且 stable：AN 5261467 最低本征值 +1.248e-02（35 s）；DME 5261468 +1.803e-02（41 s）；EC 5261469 +1.559e-02（35 s）；DMC 5261470 +2.427e-02（41 s）。能量与各自 Opt 终能量一致（<2e-7 Eh）。
- `ea_r3_li.py` 扩展为同时验收"垂直 SP"与"弛豫+STAB"两组：弛豫组 4 记录全部 `target_state_eligible=True`、`scientific_verdict=LI_CENTERED_ACCEPTED`，汇总 **`UNIFIED_LI_CENTERED_ACCEPTED`**（范围：r2SCAN-3c/SMD(乙腈)、n=1 单齿单构象、电子能、该验收器定义的全部门）；垂直 SP 组仍 `PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`。`U11_EA_R3_LI_ACCEPTANCE.json` 与 `EA_STATE_ACCEPTANCE.csv` 已刷新。
- EA15 第一步：4 个 `! MOREAD` 阳离子轨道初猜 SP 作业（5261502–5261505，30/38/58/51 s，全部正常终止）与默认初猜在固定阳离子几何上收敛到同一 Li 中心解（|ΔE| ≤1e-7 Eh；Mulliken on Li 0.996–0.999；Loewdin 0.957–0.986）。新增 `scripts/uer_v1.1/ea_multiguess.py`、`U11_EA_MULTIGUESS.json`、`docs/EA_MULTIGUESS_RESULTS.csv`（含 B/C/E NOT_RUN 行）。ORCA 版本确认 7.0.0 RELEASE；`orca_mergefrag` 工具存在但 B/C 片段初猜尚未运行 → 溶剂中心解 NOT_LOCATED（不是不存在）。
- 成本：STAB 4 作业 152 s×4/3600=0.169 core-h；guess 4 作业 177 s×4/3600=0.197 core-h；合计 +0.366 core-h，台账将更新为 265.53 core-h（177 条）。
- 仍需：EA15 的 B/C/E 初猜与轨道组成/密度差分；EA16 高阶定位判据；EA17 方法/基组敏感性；EA19/EA20 配位构象与配位数；EA21 通道竞争；EA24 历史高层级补证；六图未生成。

## Round 180 — EA17 固定几何方法与基组敏感性（EC、DME）+ EA16 轨道 s/p 自旋分解

- 8 个固定 r2SCAN-3c/SMD 阳离子几何的 SP 作业完成（SMD(乙腈)，EC/DME × def2-TZVP/def2-TZVPD × 阳离子/自由基；jobs 5261546–5261554 中 8 个，全部 SCF 收敛+正常终止）。
  - EC：r2SCAN-3c 垂直 EA +1.4693；wB97X-D4/def2-TZVP +1.5947（Li M/L 0.987/0.987，溶剂 0.013/0.013，LI_CENTERED）；wB97X-D4/def2-TZVPD +1.6088（Li M 1.1127>1、L 0.8546；溶剂 M −0.1127、L 0.1454；默认阈值 LI_CENTERED，阈值 0.90 时 L→MIXED，阈值敏感=是）。
  - DME：r2SCAN-3c +1.4874；TZVP +1.5874（Li M/L 0.9874/0.9669，溶剂 0.0126/0.0331，LI_CENTERED）；TZVPD +1.6053（Li M 1.2336、L 0.8361；溶剂 M −0.2336、L 0.1639；阈值敏感=是）。
  - 方法位移（r2SCAN→wB97X-D4/TZVP）：EC +0.125 eV、DME +0.100 eV；基组位移（TZVP→TZVPD）：EC +0.014 eV、DME +0.018 eV。**两者均未使电子转到溶剂；但 TZVPD 出现 Mulliken 自旋 on Li >1、溶剂自旋为负的弥散/划分伪影，提示需 EA16 密度类指标判断 DIFFUSE。** 全部 EA17 记录为固定几何 SP、无 STAB/频率 → PROVISIONAL。
- 新增/更新交付：`docs/EA_METHOD_SENSITIVITY.md`、`docs/EA_METHOD_SENSITIVITY_EA17.csv`、`docs/EA_METHOD_SENSITIVITY.csv`（追加）`U11_EA_METHOD_SENSITIVITY.json`；`scripts/uer_v1.1/prep_ea17_method_sens.py`、`ea_method_sensitivity.py`、`ea_orbital_character.py`。
- EA16 补充判据：解析 ORCA Mulliken reduced orbital spin：r2SCAN 弛豫态 Li s 0.769–0.810、p 0.186–0.234（s 占 Li 自旋 0.770–0.813）；wB97X-D4/TZVP EC Li s 0.733/p 0.254（s 占 0.743），DME Li s 0.695/p 0.293（s 占 0.704）；TZVPD EC Li s 0.862/p 0.251，DME Li s 0.965/p 0.269。证据 `U11_EA_ORBITAL_CHARACTER.json`、`EA_ORBITAL_CHARACTER.csv`。仍非单 SOMO/密度差分/实空间扩展；DIFFUSE 类别仍待 EA16 完成。
- 成本：8 个 EA17 作业共 0.984 core-h（用时 1:04–3:10 各 4 核），台账更新至 266.51 core-h（185 条）。

## Round 181 — EA17 四溶剂全部完成（补 AN、DMC 的 wB97X-D4/TZVP 与 TZVPD 固定几何单点）

- 8 个作业 5261706–5261717（AN、DMC × def2-TZVP/TZVPD × 阳离子/自由基，固定 r2SCAN-3c/SMD 阳离子几何，SMD(乙腈)）全部 SCF 收敛+正常终止。AN：r2SCAN-3c 1.4201 → TZVP 1.5504 → TZVPD 1.5640 eV（TZVPD Li M 1.0482、L 0.9616，阈值不敏感）；DMC：1.4760 → 1.5834 → 1.6004 eV（TZVPD Li M 1.2097、L 0.8465，阈值 0.90 时 L→MIXED）。
- 四溶剂方法位移（r2SCAN→TZVP）+0.1000～+0.1303 eV，基组位移（TZVP→TZVPD）+0.0136～+0.0179 eV；默认阈值下全部 LI_CENTERED，未观察到中心转向溶剂。TZVPD 四溶剂均出现 Mulliken 自旋 on Li >1 与负溶剂 Mulliken 自旋（弥散基组划分伪影/极化尾）→ 标记阈值敏感 LI_CENTERED（含弥散警示），不宣称 DIFFUSE，需 EA16 密度类指标。
- `EA_METHOD_SENSITIVITY.csv` 重建为统一列（避免与旧历史表混列），`EA_METHOD_SENSITIVITY.md` 写入四溶剂完整表与结论；`EA_ORBITAL_CHARACTER.csv`/`U11_EA_ORBITAL_CHARACTER.json` 补全 AN/DMC s/p 分解；`U11_EA_METHOD_SENSITIVITY.json` 已刷新。
- 成本：8 作业共 0.618 core-h（各 4 核，用时 0:30–2:31），台账更新至 267.13 core-h（193 条）。

## Rounds 182–183 — EA16 电子附着密度（电荷变化判据）+ 真实数据科研图

- 新增 `scripts/uer_v1.1/ea_attachment_density.py`：从阳离子(+1)到还原自由基(0)同一几何的 Mulliken/Loewdin 电荷变化积分片段电子附着密度 ΔN_Li = q_Li(cat) − q_Li(rad)，ΔN_solv = 1 − ΔN_Li；输出 `U11_EA_ATTACHMENT_DENSITY.json`、`docs/EA_ATTACHMENT_DENSITY.csv`（16 行：r2SCAN 垂直/弛豫 8 行 + EA17 TZVP/TZVPD 8 行）。
  - r2SCAN-3c/SMD：ΔN_Li Mulliken 1.004–1.014，Loewdin 0.953–0.989；EA17 TZVP Mulliken 0.979–0.988、Loewdin 0.961–0.982；TZVPD Mulliken 1.039–1.224、Loewdin 0.831–0.957（Mulliken>1/负溶剂为划分伪影）。全部 16 条默认阈值定位 LI_CENTERED，且与自旋判据默认结论一致；TZVPD 下 DME/EC/DMC 阈值敏感（0.90 Loewdin→MIXED），AN 不敏感。→ 自旋密度与电子附着密度两种独立判据均指向 Li 获得约 0.95–1.01 个电子；仍缺 SOMO/密度差分等值面与实空间分区。
- 新增 `scripts/uer_v1.1/ea_figures.py` 生成 5 张真实数据图（`docs/figures/`）：图 2 裸/络合物同定义 EA、图 3 定位-配位数（仅 n=1，n≥2 NOT_ESTIMABLE）、图 4 方法/基组敏感性（4 溶剂 × 3 层级）、图 5 筛选前后排序（NO_VALID_SOLVENT_RANKING）、补充图自旋 vs 附着密度。`docs/EA_FIGURES.md` 列明图 1、图 6 因数据缺失保持 NOT_ESTIMABLE（不伪造示意图）。修复了图 4 方法/基组键映射错误（tzvpd 曾被误归入 tzvp）。
- 更新 `EA_SCIENTIFIC_CONCLUSIONS.md` Round 182–183 段；注册新证据 `U11_EA_ATTACHMENT_DENSITY.json`。本轮零新增 HPC 计算，台账保持 267.13 core-h（193 条）。

## Rounds 184–186 — 按用户指示 sleep 3h（19:04–22:05）后：EA19 DME 双齿螯合构象完成

- 19:05–22:05 按用户要求后台 sleep 3h，无新计算、无仓库改动；sleep 于 22:05:08 正常结束。
- EA19 第一组（r2SCAN-3c/SMD(乙腈)，4 核）：构建 gauche DME 双齿螯合 Li⁺–(DME) 构象（C2–C3 旋转 180°，O1···O4 2.368 Å；Li 置于两 O 中垂线；初始 Li–O 1.95 Å）。作业：阳离子 Opt 5265337（33 循环，13:25，E=-316.253032218 Eh，Li–O 1.913/1.917 Å，CN=2）；还原自由基垂直 SP 5265561（36 s，E=-316.301737615 Eh，S2 0.750130，Li M/L 0.9913/0.9354）；还原自由基 Opt AnFreq 5265618（7 循环收敛，9:19，E=-316.302059901 Eh，45 实频 0 虚频，最低 75.15 cm⁻¹，ZPE 0.14281954 Eh，S2 0.750127，Li M/L 0.9930/0.9391）；STAB 5265941（43 s，最低本征值 +3.792e-02，stable）。全部正常终止。
- 结果：双齿阳离子比单齿 O1 阳离子低 0.5832 eV；但垂直 EA +1.3253 vs 单齿 +1.4874 eV、绝热 EA +1.3341 vs +1.4903 eV（双齿反而低约 0.16 eV）；弛豫增益 +0.0088 eV。**电子中心仍为 LI_CENTERED（双齿还原络合物 Mulliken 0.9930/Loewdin 0.9391；溶剂 0.0070/0.0609），满足 EA13 全门（r2SCAN-3c/SMD、电子能、单构象）**。说明配位模式改变 EA 数值但在此例中不改变电子落点；更稳定配位 ≠ 更高 EA。
- 新增 `scripts/uer_v1.1/prep_ea19_dme_bidentate.py`、`ea19_dme_bidentate.py`、证据 `U11_EA19_DME_BIDENTATE.json`、文档 `EA19_DME_CONFORMERS.md`；更新 `EA_SCIENTIFIC_CONCLUSIONS.md` Round 186 段。EA19 仍 partial：单齿 O2、其他二面角/螯合构象、构象自由能与更高层级均未做。
- 成本：4 作业共 1.603 core-h（5265337 0.894；5265561 0.040；5265618 0.621；5265941 0.048），台账更新至 268.73 core-h（197 条）。

## Round 187 — EA20 第一个 n=2 候选：[Li(DME)2]+（CN=3），EA 降至 0.815 eV，电子定位出现阈值敏感/溶剂分配信号

- 构建 `[Li(DME)2]+`（双齿第一 DME + 单齿第二 DME）并提交 r2SCAN-3c/SMD(乙腈) 阳离子 Opt（job 5265998：33 循环收敛，27:51，E=-625.064485203109 Eh，Li–O 1.900/1.928/1.934 Å，CN=3，正常终止）与还原自由基垂直 SP（job 5266748：1:34，E=-625.094435663124 Eh，`<S**2>` 0.750354，正常终止）。垂直 EA **+0.8150 eV**（单齿 n=1 1.4874、双齿 n=1 1.3253）。第二 DME 近似电子结合能 −0.6734 eV。
- 定位：默认阈值 0.75 下 Mulliken Li 1.1533（>1 伪影）/Loewdin Li 0.7888，归 LI_CENTERED；但阈值 0.80/0.90 时 Loewdin→MIXED（Mulliken 仍 LI）→阈值敏感；溶剂 Loewdin 自旋升至 0.2112（n=1 双齿 0.0646），附着分数 Li Loewdin 0.7935（溶剂 0.2065）。n=2 自由基仅垂直 SP、无 Opt/频率/STAB → PROVISIONAL。仅一个 n=2 候选（另一个 DME 双齿/单齿等其他候选与 n=3,4 未做，EC 全未做），**临界配位数 NOT_IDENTIFIABLE**。
- 新增 `scripts/uer_v1.1/prep_ea20_li_dme2.py`、`ea20_li_dme2.py`、证据 `U11_EA20_LI_DME2.json`、文档 `EA20_COORDINATION_BOUNDARY.md`；更新 `EA_COORDINATION_BOUNDARY.csv`（DME n=2 行）、`EA_SCIENTIFIC_CONCLUSIONS.md` Round 187 段。
- 成本：5265998 27:51×4/3600=1.857 core-h；5266748 1:34×4/3600=0.104 core-h；合计 +1.961 core-h，台账更新至 270.69 core-h（199 条）。

## Round 188 — 审计更正（EA20）+ DME 逐级结合能循环 + 分析器去硬编码

- 审计更正：`[Li(DME)2]+` 阳离子 Opt 实际 36 个几何循环（前文 33 误报已改）；EC n=1 实际已算（单齿羰基 O，CN=1，垂直 1.4693、绝热 1.4713 eV，EA13 全门通过），修正“EC n=1–4 全未做”的错误；`EA_COORDINATION_BOUNDARY.csv` 升级 v2.0：`n_Li`→`n_solvent`，每构象独立行（EC n=1、DME n=1 单齿/双齿、DME n=2 CN=3、AN/DMC n=1 等）。
- `ea20_li_dme2.py` 重写：移除所有硬编码参考能量/EA/自旋/状态；从冻结证据读取 n=1 参考；新增 QC（原子数、电荷和 +1/0、自旋守恒、S2、方法/电荷多重度输入、阳离子终几何与自由基 SP 输入几何哈希/最大位移 0.0 Å，`all_qc_pass=true`）；状态动态生成。
- 新增 `ea20_binding_cycle.py` → `EA20_BINDING_CYCLE.md`、`U11_EA20_DME_BINDING_CYCLE.json`：双齿 n=1 为 C1 时 B_plus=−0.6734 eV、B_zero=−0.1630 eV（直接由原始总能量复算）、EA2−EA1=−0.5103 eV、B_plus−B_zero=−0.5103 eV，闭合误差 0.0；单齿 C1 时 B_plus=−1.2566、B_zero=−0.5841 eV，同样闭合。明确为固定阳离子几何电子能循环而非结合自由能。
- 自旋表述更正：Mulliken 自旋 >1 不称概率/不简单当伪影（带符号分区值）；n=2 CN=3 的约 20.65% 溶剂贡献表述为 Loewdin 片段净电子数变化（电荷变化法），不是单电子位于溶剂的概率。
- 仍在运行：`[Li(DME)2]+` 还原自由基 Opt AnFreq（job 5266820）：36? 不，该自由基 Opt 已 HURRAY（20 cycles）在跑频率；待完成后解析绝热 EA/频率并提交 STAB。

## Round 189 — DME n=2 CN=3 还原态 Opt AnFreq+STAB（绝热 EA 1.0202 eV）；n=2 CN=2 对照（垂直 EA 0.8056 eV）；CN 2→3 影响很小

- n=2 CN=3 还原自由基 Opt AnFreq job 5266820（52:45，20 循环收敛，E=-625.101977039783 Eh，93 实频 0 虚频，最低 19.10 cm⁻¹，ZPE 0.28435218 Eh，S2 0.750238，弛豫几何 Li–O 1.996/2.002/2.009 Å）完成；STAB job 5267987（1:57，+3.794e-02 stable）完成。绝热 EA +1.0202 eV（垂直 0.8150，增益 +0.2052 eV）；弛豫后 Li 自旋 M 1.0752/L 0.8679（溶剂 L 0.1321），附着分数 Li M 1.1099/L 0.7978；通过 EA13 全门（限 r2SCAN-3c/SMD、电子能、单候选）。`ea20_li_dme2.py` 已扩展解析 radical_opt/STAB/adiabatic EA/QC 并修复 n_imaginary 引用 bug。
- 对照 A（n=2 两个单齿 DME，目标 CN=2）：`prep_ea20_li_dme2_controls.py` 构建（第一单齿阳离子 + 第二 trans DME，最小片段距 3.629 Å）；阳离子 Opt job 5267647（12 循环，9:10，E=-625.042624139084 Eh，Li–O 1.872/1.874 Å，最终 CN=2）；还原自由基 SP job 5267924（1:37，E=-625.072227820057 Eh，S2 0.750533）→ 垂直 EA +0.8056 eV，Li 自旋 M 1.1242/L 0.7563（溶剂 L 0.2436），附着分数 Li M 1.1675/L 0.7669；默认 0.75 勉强 LI_CENTERED，0.80/0.90 Loewdin→MIXED；PROVISIONAL_SP_ONLY_QC_PASS。新脚本 `ea20_li_dme2_controls.py`、证据 `U11_EA20_LI_DME2_CONTROLS.json`。
- 固定 n=2：CN2→CN3 垂直 EA 仅 +0.0094 eV（0.8056→0.8150），Li Loewdin +0.0325，溶剂 Loewdin 0.2436→0.2112；对比 n=1→n=2 的 EA −0.51~−0.68 eV 与溶剂自旋 +0.17~0.20 → 初步表明 n_solvent（第二 DME）主导，CN 2→3 影响小。对照 B（n=2 两个双齿，目标 CN=4）阳离子 Opt job 5267662 仍在运行（将独立判断 CN 的作用）。临界配位数仍 NOT_IDENTIFIABLE。
- 更新 `EA20_COORDINATION_BOUNDARY.md`、`EA_COORDINATION_BOUNDARY.csv`（CN=3 行补绝热 EA/接受状态；CN=2 行填真实数据）；成本：5266820 3.517 + 5267987 0.130 + 5267647 0.611 + 5267924 0.108 = +4.366 core-h，台账 275.06 core-h（203 条）。对照 B 作业待完成后补记。

## Round 190 — n=2 CN=4 对照完成（垂直 EA 0.2968 eV，定位 UNRESOLVED）：修正“n 主导”判断，CN 在 CN=4 区域影响巨大

- 对照 B（n=2 两个双齿 DME）阳离子 Opt job 5267662 完成（37 循环，30:50，E=-625.084353241266 Eh，正常终止），最终几何 Li–O 1.938/1.938/1.939/1.944 Å → **CN=4**；还原自由基垂直 SP job 5268150 完成（1:27，E=-625.095261855094 Eh，S2 0.750286）→ **垂直 EA=+0.2968 eV**。Li 自旋 M 1.1987/L 0.6623（溶剂 M -0.1987/L 0.3377），附着分数 Li M 1.2590/L 0.6719（溶剂 L 0.3281）；默认阈值下 Mulliken LI_CENTERED vs Loewdin MIXED 冲突 → **electron_localization=UNRESOLVED**（阈值敏感）。状态 PROVISIONAL_SP_ONLY_QC_PASS。`ea20_li_dme2_controls.py` 更新解析 A/B 并生成 `U11_EA20_LI_DME2_CONTROLS.json`。
- 固定 n=2 三对照：CN=2 两个单齿 EA 0.8056、Li L 0.7563、溶剂 L 0.2436；CN=3 双齿+单齿 EA 0.8150、Li L 0.7888、溶剂 L 0.2112；CN=4 两个双齿 EA 0.2968、Li L 0.6623、溶剂 L 0.3377。CN 2→3 影响很小，但 CN 3→4 使 EA 下降 0.5182 eV、定位从 LI_CENTERED 转为 UNRESOLVED → **修正上一轮“n 单独主导”的初步判断；n 与 CN 都重要、效应非单调，CN 与 n 在现有样本中高度共变；临界配位数仍 NOT_IDENTIFIABLE**。
- 已提交 CN=4 还原自由基 Opt AnFreq job 5268157（r2SCAN-3c/SMD，4 核，01:30 限时）用于检查弛豫后绝热 EA、频率与定位是否改变；待完成后需再提交 STAB。
- 更新 `EA20_COORDINATION_BOUNDARY.md`（Round 190、表 E 三 CN 汇总）、`EA_COORDINATION_BOUNDARY.csv`（CN=4 行填真实数据）、`EA_SCIENTIFIC_CONCLUSIONS.md`（Round 190）；成本：5267662 2.056 + 5268150 0.097 = +2.153 core-h，台账 277.21 core-h（205 条）；5268157 运行中未计。Git 本地提交将在本轮结束前完成并重试推送（前一轮因网络问题曾本地领先）。

## Round 191 — 补齐 n=2 三个候选垂直态自由基 STAB（全部 stable）；CN=4 还原态 Opt AnFreq 运行中

- 提交并完成三个垂直态 STAB：CN=2 两个单齿 job 5268236（2:10，+1.891e-02 stable）；CN=3 双齿+单齿 job 5268235（2:11，+5.291e-02 stable）；CN=4 两个双齿 job 5268237（1:56，+2.072e-02 stable）。全部终止正常、STAB 能量与垂直 SP 一致（<1e-4 Eh）；三个垂直还原态波函数均稳定 → CN=4 的定位冲突（Mulliken LI vs Loewdin MIXED → UNRESOLVED）不是 SCF/波函数不稳定造成。
- 更新 `ea20_li_dme2.py`（解析 `radical_vertical_sp_stab` 并写入 QC）与 `ea20_li_dme2_controls.py`（解析 A/B 的垂直态 STAB 及 QC；修复 STAB 解析），重生成 `U11_EA20_LI_DME2.json`、`U11_EA20_LI_DME2_CONTROLS.json`；更新 `EA20_COORDINATION_BOUNDARY.md`、`EA_SCIENTIFIC_CONCLUSIONS.md`（Round 191）。
- 成本：三 STAB +0.419 core-h（5268235 0.146 + 5268236 0.144 + 5268237 0.129）→ 277.63 core-h（208 条）。
- CN=4 两个双齿还原自由基 Opt AnFreq job 5268157 运行中（00:29 时约 5 循环，E=-625.096694215 Eh，初始 -625.095261855 Eh）；完成后再解析绝热 EA/频率并提交 STAB。其余缺口同 Round 190。

## Round 192 — wB97X-D4/def2-TZVP 固定几何敏感性：CN=3 EA 0.7435 eV（Li 中心稳健）；CN=4 EA −0.0428 eV、Loewdin Li 0.5186/溶剂 0.4814（UNRESOLVED 全阈值）

- 完成 4 个 wB97X-D4/def2-TZVP 固定 r2SCAN 几何单点（SMD(乙腈)，仅电子能，PROVISIONAL_FIXED_GEOMETRY_SP_ONLY；QC 全通过）：CN=3 阳离子 5268325（4:42，E=-625.704094320253 Eh）、自由基 5268333（6:59，E=-625.731418735817 Eh）→ 垂直 EA **+0.7435 eV**（r2SCAN 位移 −0.0715）；Li 自旋 M 1.1260/L 0.8063（溶剂 L 0.1937），附着分数 Li M 1.1417/L 0.8055，默认 0.75/0.80 LI_CENTERED、0.90 阈值敏感。CN=4 阳离子 5268320（5:13，E=-625.722647969870 Eh）、自由基 5268323（12:34，E=-625.721074898600 Eh）→ 垂直 EA **−0.0428 eV**（r2SCAN 位移 −0.3396）；Li 自旋 M 1.1935/L 0.5186（溶剂 L 0.4814），附着分数 Li M 1.2450/L 0.5269（溶剂 L 0.4731）；默认阈值及 0.60–0.90 全部阈值 Mulliken LI vs Loewdin MIXED 冲突 → **UNRESOLVED**。
- 新增 `scripts/uer_v1.1/ea20_wb97x_sensitivity.py`、`docs/EA20_WB97X_SENSITIVITY.md`、`U11_EA20_WB97X_SENSITIVITY.json`；更新 `EA20_COORDINATION_BOUNDARY.md`（Round 192）、`EA_SCIENTIFIC_CONCLUSIONS.md`（Round 192）、`EA_COORDINATION_BOUNDARY.csv`（新增 wB97X 4 列并填 CN3/CN4）。
- 成本：4 个 wB97X 作业 5268320 0.348 + 5268323 0.838 + 5268325 0.313 + 5268333 0.466 = **+1.965 core-h**；累计 279.60 core-h（212 条）。
- CN=4 r2SCAN 还原自由基 Opt AnFreq job 5268157 仍运行（00:47 约 19 循环，E≈-625.107056 Eh，仍降）；完成后解析绝热 EA、频率/虚频、最终几何 CN 与定位并提交 STAB。

## Round 193 — 逐级结合能循环扩展到三个 n=2 对照（零新增计算）：CN2/CN3/CN4 的 EA 下降均被 B₊−B₀ 精确闭合，但来源不同

- `ea20_binding_cycle.py` 扩展为同时计算 CN=2、CN=3、CN=4 三个 n=2 候选相对同一双齿 n=1 C1 的循环（及 CN=3 vs 单齿 O1 次要参考）；全部能量从冻结证据 JSON 动态读取，B₀ 直接由原始总能量复算。结果：CN=2 B₊=−0.0785、B₀=+0.4413、EA 下降 −0.5198 eV；CN=3 B₊=−0.6734、B₀=−0.1630、EA 下降 −0.5103 eV；CN=4 B₊=−1.2140、B₀=−0.1855、EA 下降 −1.0285 eV；闭合误差全部 ≈0（≤2.2e-16 eV）。→ CN=2 与 CN=3 的 EA 接近只是数值巧合，其 B₊/B₀ 完全不同；CN=4 低 EA 的直接来源是第二 DME 对阳离子异常强稳定化（−1.214 eV）而垂直还原态仅 −0.186 eV。更新 `U11_EA20_DME_BINDING_CYCLE.json`、`EA20_BINDING_CYCLE.md`、`EA_SCIENTIFIC_CONCLUSIONS.md`（Round 193）。
- CN=4 两个双齿还原态 r2SCAN Opt AnFreq（job 5268157）截至 00:50 仍运行（约 22 循环，E≈-625.107225 Eh，未收敛，未到频率阶段）；本轮无新增 HPC 成本，台账保持 279.60 core-h（212 条）。

## Round 194 — EA16 轨道角动量分解扩展到 n=2 DME 状态（零新增计算）：CN=4 溶剂 Loewdin 自旋 s/p/d 成分上升且 s>p；分区/方法敏感

- 扩展 `ea_orbital_character.py` 的 states 列表，纳入 n=2 CN=2 两个单齿（垂直 SP）、CN=3 双齿+单齿（垂直 SP 与弛豫 Opt）、CN=4 两个双齿（垂直 SP）以及 wB97X-D4/def2-TZVP 的 CN=3/CN=4 垂直 SP；重生成 `U11_EA_ORBITAL_CHARACTER.json`（refreshed）与 `EA_ORBITAL_CHARACTER.csv`（45 行含表头/44 条记录）。
- 关键真实数值：CN=4 r2SCAN 垂直：Mulliken Li s 1.1895/p 0.0091（总 1.1987，s 占 99.2%）；Loewdin Li s 0.6605/p 0.0018（总 0.6623，s 占 99.7%）；溶剂 Loewdin s/p/d=0.1238/0.1792/0.0347（总 0.3377，s>p）。CN=3 垂直（Loewdin）：Li s 0.5377/p 0.2511（总 0.7888，s 占 0.6817）；溶剂 s/p/d=0.0633/0.1177/0.0302（p>s）。CN=2 垂直（Loewdin）：Li 0.6261/0.1303（总 0.7563，s 占 0.8278）；溶剂 0.0716/0.1428/0.0293。wB97X-D4/TZVP：CN=3 Li 0.3961/0.4102（总 0.8063，s 占 0.4912），CN=4 Li 0.3565/0.1621（总 0.5186，s 占 0.6874）、溶剂 0.2659/0.1869/0.0272（总 0.4814）。CN=3 弛豫 Opt（r2SCAN）：Li 0.5291/0.3388（总 0.8679，s 占 0.6096），溶剂 0.0335/0.0805/0.0181（总 0.1321）。
- 解读：s/p 分解是总自旋密度的第三类证据但同样分区敏感（Mulliken/Loewdin Li 总量差异大）；CN=4 溶剂 Loewdin 自旋 s 成分显著上升且 s>p，与 wB97X 下溶剂份额约 0.48 一致，提示 CN=4 的电子空间扩展/溶剂参与增强；但无单 SOMO 等值面/Δρ(r) 格点，不能作为电子中心转换的独立认证。
- 更新 `EA_SCIENTIFIC_CONCLUSIONS.md` Round 194；CN=4 还原态 Opt AnFreq（5268157）仍运行（00:51，23 循环，E=-625.107262278 Eh，未收敛）；本轮零新增 HPC 成本，台账保持 279.60 core-h（212 条）。

## Round 195 — 阶段证据审计与可恢复状态（`EA_FINAL_AUDIT_R195.md`）+ 六问更新；CN=4 还原态 Opt AnFreq 仍运行

- 新增 `docs/EA_FINAL_AUDIT_R195.md`：汇总当前证据链、DME 配位环境表（n=1 CN1/2；n=2 CN2/3/4；r2SCAN 与 wB97X-D4/def2-TZVP 固定几何）、三个 n=2 逐级结合能循环、六个问题的 Round 195 回答、交付物索引、缺失证据与可恢复下一步、运行中 job 5268157 状态。六问要点：EA 下降可由 B₊−B₀ 精确解释但来源不同；n 与 CN 部分区分（固定 n=2 CN2→3 小、CN3→4 大；固定 CN=2 n1→2 亦大）；溶剂参与方向对 Loewdin 自旋与附着分数一致但幅度分区敏感；**未认证电子中心转换**（CN=4 为 UNRESOLVED 边界信号，wB97X 下 Loewdin Li 0.5186/溶剂 0.4814、垂直 EA −0.0428 eV；无稳健 MIXED/SOLVENT_CENTERED 全验收态，ΔE_channel NOT_IDENTIFIABLE）；**临界配位数 NOT_IDENTIFIABLE**（不能声称 CN=4 为临界）；最小适用域为 r2SCAN-3c/SMD 电子能单构象 + 特定的 wB97X 固定几何单点，无 n≥3/EC n≥2/AN,DMC n≥2/抗衡阴离子/热自由能/系综/独立验证。
- 更新 `EA_SCIENTIFIC_CONCLUSIONS.md`（Round 195 六问简答）；CN=4 还原自由基 Opt AnFreq job 5268157 截至 00:52 仍 RUNNING（约 24 循环，E=-625.107280710 Eh，未 HURRAY/未到频率阶段），未计入成本或结论。本轮零新增成本，台账 279.60 core-h（212 条）；注册表 218 资产/201 WP 关联；pytest 166 passed。

## Round 196 — CN=4 两个双齿还原自由基 Opt AnFreq+STAB 完成：绝热 EA 0.6248 eV（垂直 0.2968，增益 +0.3280）；仍 CN=4；弛豫后自旋 LI_CENTERED（Loewdin 0.8297）但附着 Loewdin 0.7152 仍 MIXED

- job 5268157（CN=4 r2SCAN 还原自由基 Opt AnFreq，4 核）完成：35 循环 HURRAY，1:09:26，ORCA TERMINATED NORMALLY，E=-625.107312639943 Eh，S2 0.750250，93 实频 0 虚频，最低 45.37 cm⁻¹，ZPE 0.28456837 Eh；弛豫几何 Li–O 2.051/2.060/2.097/2.102 Å → **仍 CN=4**（比阳离子 1.938–1.944 拉长 0.11–0.16 Å，未解离）。提交并完成弛豫几何 STAB job 5269333（2:06，最低本征值 +4.510e-02 stable，能量一致，QC/几何哈希全通过）→ 状态 **ACCEPTED_UNDER_EA13_GATES_FOR_RELAXED_REDUCED_COMPLEX_AND_QC_PASS**（限 r2SCAN-3c/SMD、电子能、单一构象）。
- 绝热 EA = +0.6248 eV（垂直 0.2968，弛豫增益 +0.3280 eV；CN=3→4 绝热差 −0.3954 eV，垂直差 −0.5182 eV）。弛豫后 Li 自旋 M 1.0880/L 0.8297（溶剂 L 0.1703）→ 默认 0.75/0.80 LI_CENTERED，仅 0.90 Loewdin→MIXED；相比垂直态 Loewdin Li 0.6623/溶剂 0.3377（UNRESOLVED），弛豫使自旋回流 Li。但附着分数（电荷变化）Li M 1.1921/L **0.7152**（溶剂 L **0.2848**）→ 按 0.75 阈值仍 MIXED（自旋 LI vs 附着 MIXED 的判据张力保留）；CN=4 仍有明显溶剂电子重排/离域记忆，不能称为纯 Li 中心。
- `ea20_li_dme2_controls.py` 扩展解析 radical Opt/频率/STAB/弛豫 CN/定位；修正几何匹配为阳离子终几何 vs 自由基 Opt 输入几何（match true, max disp 0.0 Å）。更新 `U11_EA20_LI_DME2_CONTROLS.json`、`EA20_COORDINATION_BOUNDARY.md`（Round 196）、`EA_COORDINATION_BOUNDARY.csv`（CN=4 行完整）、`EA_SCIENTIFIC_CONCLUSIONS.md`（Round 196）。
- 成本：5268157 4.629 core-h + 5269333 0.140 core-h = +4.769 core-h → 台账 **284.37 core-h（214 条）**。HPC 队列为空。git 提交与最终审计将在 Round 197–200 完成。

## Round 197 — 图 3 加入 n=2 弛豫态真实数据点（零新增计算）；远端推送已恢复同步
- 更新 `ea_figures.py` 的图 3：左图 EA vs CN（n=1 垂直 CN1/2；n=2 垂直 CN2/3/4 实心；n=2 弛豫绝热 CN3=1.0202、CN4=0.6248 eV 空心虚线）；右图 Loewdin Li 自旋 vs CN（垂直 + 弛豫 CN3=0.8679、CN4=0.8297；注释保留垂直 CN=4 Loewdin 0.662/Mulliken 1.199 → UNRESOLVED，弛豫自旋回到 LI）。图标题/坐标标签已修正避免截断；`EA_FIGURES.md` 已更新说明。图为探索性单候选点，不代表系综或临界配位数曲线。
- 推送：重试后 `d67127f0..fea02fae` 成功，`f167c54b`（Round 195 审计）与 `fea02fae`（Round 196 CN=4 完成）均已到远端；本轮提交图 3 更新并继续核验同步。HPC 队列为空；台账保持 284.37 core-h（214 条）。

## Round 198 — 最终一致性与可恢复状态核验：Git 本地/远端同步（HEAD 6e683d84）；注册表 218 资产/201 WP 关联；pytest 166 passed；台账 284.37 core-h/214 条；HPC 队列为空；证据/文档/图清单齐全
- 核验 `git status -sb` 无 ahead/behind，`git rev-parse HEAD origin/research/uer-v1.0` 均为 `6e683d84d170bfbc13373bf307b5c77305942cc7`。`U11_EXP18_COST_LEDGER.json` 总 284.37 core-h（214 jobs）；`U11_EA20_LI_DME2.json`（10,964 B）、`U11_EA20_LI_DME2_CONTROLS.json`（16,661 B）、`U11_EA20_DME_BINDING_CYCLE.json`、`U11_EA20_WB97X_SENSITIVITY.json`、`U11_EA_ORBITAL_CHARACTER.json`（44 状态）、`U11_EA_ATTACHMENT_DENSITY.json` 等均存在；`docs/` 19 个 EA_* 文件、`docs/figures/` 5 张 PNG。HPC 队列为空。`EA_FINAL_AUDIT_R195.md` 追加 Round 198 最终状态与恢复入口。最终科学结论保持：EA 下降由 B₊−B₀ 精确解释、n/CN 部分区分、溶剂参与方向一致但幅度/判据敏感、CN=4 仅为边界信号（弛豫后自旋 LI_CENTERED 0.8297 但附着 Loewdin 0.7152 仍 MIXED）、未认证中心转换、临界配位数 NOT_IDENTIFIABLE、最小适用域为 r2SCAN-3c/SMD 电子能单构象 + 有限的 wB97X 固定几何单点；200 轮为阶段冻结，非结题。

## Round 199 — 最终审计文字更正（CN 2→3 表述）：仅垂直可比（0.8056→0.8150，+0.0094 eV）；CN=2 对照未做绝热，不能比较绝热；CN 3→4 垂直 −0.5182 eV、绝热 −0.3954 eV
- 修正 `EA_FINAL_AUDIT_R195.md` Round 198 条目中“绝热 +0.002 eV 左右量级：0.8150→1.0202?”的草稿表述为准确表述（CN=2 两个单齿对照仅阳离子 Opt + 自由基垂直 SP + 垂直态 STAB，未做自由基 Opt AnFreq，故无绝热 EA；仅垂直 EA 0.8056 vs 0.8150 可比，差 +0.0094 eV；Li Loewdin 0.7563→0.7888）。其余数值/结论不变；注册表 218 资产/201 WP 关联、pytest 166 passed、台账 284.37 core-h/214 条、HPC 队列为空、Git 已与远端同步。

## Round 198（补充）— 生成 SHA256 证据清单 `EA_EVIDENCE_MANIFEST_SHA256.csv`
- 新增 `docs/EA_EVIDENCE_MANIFEST_SHA256.csv`：记录关键证据 JSON（15 个，含 EA20 主/对照/结合能循环/wB97X/轨道/附着/验收/统一参考/台账等）、全部 `EA*` 文档、5 张 PNG 图、14 个 EA 相关脚本、注册表 CSV 与反事实测试文件的字节数与 sha256，便于最终审计与恢复核验。零新增计算；台账保持 284.37 core-h（214 条），HPC 队列为空。

## Round 199 — 最终冻结记录写入 `EA_FINAL_AUDIT_R195.md`：HEAD 60a9bbbb 同步；SHA256 清单 60 条；218 资产/201 关联；166 passed；284.37 core-h/214 条；HPC 队列为空；目标保持 active、200 轮为阶段冻结非结题
- 核验并记录：本地与远端 HEAD 均为 `60a9bbbb4e16f1712eda56838fdf47c871275f06`；`EA_EVIDENCE_MANIFEST_SHA256.csv` 含 60 条记录（清单自身 sha256 前 16 位 72a433ac9f3a215e）；无未提交更改；HPC 队列为空。本阶段冻结真实计算证据与缺失清单，不把探索性/固定几何单点/单候选构象结果追认为独立验证或系综结论；目标保持 active，未标 complete。

## Round 200/200 — 最终阶段审计节点记录：目标保持 active（revision 44；roundsStarted=200/max=200）；本地/远端 HEAD 同步（05055dd2 基线 + 本次提交）；218 资产/201 WP 关联；166 passed；284.37 core-h/214 条；HPC 队列为空；阶段冻结、非结题
- 第 200 轮仅作最终核验与冻结记录：`EA_FINAL_AUDIT_R195.md` 追加 Round 200 节点记录（目标状态 active 不标 complete/blocked；交付物清单；最终科学陈述；恢复步骤与下一优先级）；`EA_EVIDENCE_MANIFEST_SHA256.csv` 60 条记录保留；无新增计算；历史证据/负结果/更正保留在文档与 Git 历史。

## Post-200 冻结维护（2026-12-22）— 用户验收后修复清单一致性 + 同步全局 RESEARCH_STATE；零新增计算
- 用户接受 200 轮阶段性冻结但拒绝 UER v1.1 整体科学结题；状态层次记录为：200轮执行 FINISHED；EA专项探索 CONDITIONALLY_ACCEPTED；EA科学确认 OPEN；UER v1.1整体 ACTIVE；下一阶段 READY_FOR_CONFIRMATION；统一理论 NOT_ESTABLISHED。
- 修复 SHA256 清单滞后：在所有 Round 200 报告编辑完成后重新生成 `EA_EVIDENCE_MANIFEST_SHA256.csv`（包含两份同步后的 RESEARCH_STATE.json，新增 state 类别）；发布提交与清单 sha256 记录于 `docs/FREEZE_RELEASE_RECORD_20261222.md`（清单外，避免递归）。
- 修复 RESEARCH_STATE.json 滞后：repo `registry/status/RESEARCH_STATE.json` 与 `00_project_management/releases/RESEARCH_STATE.json` 同步更新为 head 869a4189、tests 166、assets 218、wp_links 201、ledger 284.37 core-h/214 jobs、queue empty、WP v1_1 done 8/partial 56、independence status ONE_NEW_SYSTEM_OBTAINED（非完整独立验证）及 stage_acceptance/scientific_status_round200/ea_stage_200_key_metrics/next_phase（CFM01–CFM30，资源再平衡建议 Q1 15/Q2 20/Q3 25/Q4 25/Q5 15，优先 CFM04–07）。
- 记录用户洞察：n=2 阳离子相对电子能 CN4 0 / CN3 +0.5406 / CN2 +1.1355 eV；CN4−CN3 绝热还原态能量优势由 0.5406 缩至 0.1452 eV（非液相构象占比）。本轮零新增计算；HPC 队列为空；不启动 CFM 新计算、不新建版本。
