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
