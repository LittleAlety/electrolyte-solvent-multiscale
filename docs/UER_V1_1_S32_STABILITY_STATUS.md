# U11-S32 status — reductive stability ranking: current state (updated round 170, 2026-12-21)

Verdict: **POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL**. Under each solvent's own SMD protocol
all four give a positive electron affinity (EA = E(neutral) − E(anion)), but none is a
confirmed physically bound anion. EA is not a stability ranking; positive EA, SCF convergence,
a geometric minimum, wavefunction stability and true electron binding are different levels of
evidence.

## 1. Headline numbers (all SMD(acetonitrile) implicit solvent, adiabatic unless stated)

| solvent | protocol (high level, mixed basis) | EA (eV) | status |
|---|---|---:|---|
| acetonitrile | wB97X-D4/def2-TZVPD SMD Opt AnFreq | +1.1758 | CONDITIONALLY_SUPPORTED |
| EC | wB97X-D4/def2-TZVP SMD Opt | +0.8961 | PROVISIONAL |
| DME | wB97X-D4/def2-TZVPD SMD Opt (analytic freq crashed) | +0.8938 | PROVISIONAL |
| DMC | wB97X-D4/def2-TZVP SMD Opt | +0.7602 | PROVISIONAL |

Unified r2SCAN-3c/SMD adiabatic (same level for all four): AN 1.113 > EC 0.993 > DMC 0.832 >
DME 0.435 eV (u11_EA_UNIFIED_R2SCAN3C.json). The DME/DMC order flips relative to the high-level
table and the EC–DME gap changes from 0.002 to 0.56 eV → the ranking is NOT robust.

Descriptive ordering only: **AN > {EC, DME} > DMC**. EC vs DME (0.002 eV = 0.19 kJ/mol) is
NOT certifiable/orderable. `ec_vs_dme_not_certifiable` in U11_S32_STABILITY_RANKING.json.

## 2. Acceptance evidence (EA01–EA12, see docs/UER_V1_1_EA_ACCEPTANCE_AUDIT.md)

- **EA01/EA02:** raw energies recomputed, signs consistent, neutral/anion methods identical.
- **EA03:** every original job had SMD(acetonitrile) active → all values are implicit-solvent EAs.
- **EA04:** connectivity intact for all four (5/15/10/11 bonds; no bond breaking/ring opening).
- **EA05 wavefunction STAB:** high level — AN +0.0817, EC +0.1718, DMC +0.1699 (stable).
  DME high level **INCONCLUSIVE after 3 attempts**: 5251061 Davidson diverged after iter 0
  (+0.051); 5251369 (STABNRoots 1, looser tol) LEANSCF Convergence failure; 5252156 (MOREAD
  from converged SMD-Opt orbitals, SCF 3 cycles to a metastable −309.117776 Eh) Davidson again
  diverged (~−6×10⁸) → LEANSCF Convergence failure (11:07). Only r2SCAN-3c DME STAB (+0.0040)
  converged (small). DME stays PROVISIONAL.
- **EA06/EA07:** anion `<S**2>` 0.750–0.758 for all valid anions; AN excess spin on C/N (π*);
  EC def2-TZVPD single-point collapse `<S**2>`=2.562, EA +535 eV invalid.
- **EA08/EA09 basis sensitivity:** ma-def2-TZVP SP at def2-TZVP geometry: EC +1.048 (+0.152),
  DMC +0.903 (+0.143) eV → shifts ~70× the EC–DME gap. def2-TZVPD collapses for EC/DMC.
- **EA11 unified r2SCAN-3c:** see above; DME/DMC order flips.
- **EA10 DME high-level numerical frequencies (job 5251191, COMPLETE, 2 h 51 min):**
  wB97X-D4/def2-TZVPD SMD(acetonitrile) NumFreq at the high-level SMD-Opt geometry (identical
  coordinates, max displacement 0.0 Å). 48 frequencies = 6 zeros + **42 vibrations**, of which
  **1 imaginary: −115.27 cm⁻¹**; lowest real mode 58.30 cm⁻¹; highest 3157.13 cm⁻¹;
  ZPE 0.14149372 Eh; enthalpy −308.98568518 Eh; G −309.02579869 Eh; E = −309.135449353974 Eh;
  `<S**2>` 0.750156; ORCA TERMINATED NORMALLY. **⇒ the high-level DME anion geometry is a
  first-order saddle point, NOT a verified minimum.**
  - The NumFreq reference SCF energy is 0.001183 Eh (0.742 kcal/mol, 0.0322 eV) ABOVE the Opt
    final energy −309.136632475075 Eh at the identical geometry → the numerical Hessian belongs
    to a slightly higher/metastable SCF solution.
  - Same-solvent reference r2SCAN-3c SMD AnFreq DME anion: 42 real modes, 0 imaginary, lowest
    45.08 cm⁻¹, ZPE 0.1294799 Eh (a true minimum at that lower level).
  - Evidence U11_EA_DME_NUMFREQ.json; `scripts/uer_v1.1/ea_dme_numfreq.py`.
- **EA12 environment response:**
  - **R0** (r2SCAN-3c SP without SMD at SMD-optimized monomer geometries, 5251911–5251918):
    all four gas-phase vertical EAs **negative**: AN −1.6054, DME −3.3432, EC −1.2446,
    DMC −1.4893 eV (anion `<S**2>` 0.751–0.754). U11_EA_GAS_R0.json.
  - **R0-HL** (wB97X-D4 gas SP at high-level SMD geometries, all 4 pairs complete):
    AN −1.3615 (def2-TZVPD), DME −1.3815 (def2-TZVPD), EC −1.3190 (def2-TZVP), DMC −1.5248
    (def2-TZVP) eV vs SMD +1.1758/+0.8938/+0.8961/+0.7602. ΔE_solv(anion) −2.84/−2.46/−2.66/−2.49
    eV vs ΔE_solv(neutral) −0.30/−0.18/−0.44/−0.20 eV; SMD shifts +2.537/+2.275/+2.215/+2.285 eV.
    U11_EA_GAS_HL.json. **The +1.176 eV acetonitrile value is an SMD solution-phase EA; in the
    gas phase at the same high-level method the anion lies 1.36 eV above the neutral.**
  - **R2 preliminary** (vertical attachment to neutral r2SCAN-3c gas dimers, no SMD; SP neutral
    vs anion at neutral-optimized geometry): (DME)2 −2.8562 eV (shift +0.487 vs DME monomer;
    spin 0.500/0.500), AN–DME −2.6449 eV (+0.698 vs DME; −1.040 vs AN; spin 0.480 AN/0.520 DME),
    (AN)2 −2.6659 eV (−1.060 vs AN; spin 0.500/0.500). One explicit solvent molecule does not
    bind the electron; spin is delocalised over both molecules. U11_EA_R2_MICRO.json.
  - Not run: R2 full (anion-relaxed microsolvated clusters, frequencies, n≥3), R3 Li⁺
    coordination.

## 3. Per-solvent verdict (current)

| solvent | verdict | key limitation |
|---|---|---|
| acetonitrile | CONDITIONALLY_SUPPORTED | +1.176 eV is SMD adiabatic EA, gas phase −1.3615 eV at same level; high-level STAB +0.0817 and AnFreq no imaginary converged |
| EC | PROVISIONAL | def2-TZVPD failed (LEANSCF abort / variational collapse); value from def2-TZVP; high-level STAB positive (+0.1718); no high-level freq for EC reported here; gas phase −1.319 eV |
| DME | PROVISIONAL | high-level geometry has 1 imaginary NumFreq mode (−115.27 cm⁻¹) → saddle point, not a minimum; high-level STAB inconclusive (3 attempts); only r2SCAN-3c (+0.0040 STAB; AnFreq 0 imaginary) converged; gas phase −1.3815 eV |
| DMC | PROVISIONAL | def2-TZVPD anion SCF diverged; value from def2-TZVP; possible artificial localisation; high-level STAB positive (+0.1699); gas phase −1.5248 eV |

## 4. What would change the verdict
- A genuine minimum for the high-level DME anion (displace along the −115.27 cm⁻¹ mode and
  re-optimize) with no imaginary frequencies and a converged stability eigenvalue.
- Explicit-solvent (R2 full) and Li⁺-coordinated (R3) treatments: EA magnitude and ordering
  are environment-dependent.
- Certified uncertainty budget across basis/functional/numerical settings before any
  solvent-to-solvent ordering (especially EC vs DME) is claimed.

Historical note: an early version of this file listed DMC as "anion SCF diverged" and DME/EC
as "not run". Those statements are superseded by the high-level def2-TZVP DME/EC/DMC results
and the EA01–EA12 acceptance work above.
