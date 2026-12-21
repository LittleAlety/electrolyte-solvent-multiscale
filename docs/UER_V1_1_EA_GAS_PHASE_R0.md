# EA12 (R0) — gas-phase vs SMD: the positive EA is created by the implicit solvent

Round 168. Scripts: `scripts/uer_v1.1/ea_gas_r0.py`, `ea_gas_hl.py`, `prep_ea_gas_hl.py`.
Evidence: `U11_EA_GAS_R0.json` (r2SCAN-3c), `U11_EA_GAS_HL.json` (high level).
Sign convention: **EA = E(neutral) − E(anion)**; positive = anion lower = electron attachment
favourable. Negative = anion higher = not bound at that level.

## Question
EA03 showed that every earlier EA job had `SMD(acetonitrile)` active, so the +1.176 eV
(acetonitrile) / +0.894 (DME) / +0.896 (EC) / +0.760 (DMC) eV values are implicit-solvent
numbers. The reviewer asked what the physical environment of the +1.176 eV value is, and
whether the anion is actually bound without the solvent. R0 answers this directly.

## R0 — r2SCAN-3c single points WITHOUT solvent, at the SMD(r2SCAN-3c)-optimized geometries
Jobs 5251911–5251918 (4 cores each, 15–28 s each). Method line:
`! r2SCAN-3c TightSCF SlowConv` (no SMD/CPCM). Geometries: neutral at its own SMD-optimized
geometry, anion at its own SMD-optimized geometry (from EA11 Opt).

| solvent | E_gas(neutral) Eh | E_gas(anion) Eh | <S**2> anion | EA_gas vertical (eV) | EA_SMD adiabatic (eV) | SMD shift (eV) |
|---|---:|---:|---:|---:|---:|---:|
| acetonitrile | -132.716009732 | -132.657010772 | 0.7545 | **−1.6054** | +1.113 | +2.718 |
| DME | -308.780042842 | -308.657181238 | 0.7514 | **−3.3432** | +0.435 | +3.778 |
| EC | -342.353212270 | -342.307474880 | 0.7538 | **−1.2446** | +0.993 | +2.238 |
| DMC | -343.552913489 | -343.498182327 | 0.7537 | **−1.4893** | +0.832 | +2.321 |

All 8 jobs terminated normally, SCF converged in 14–19 cycles, anion `<S**2>` 0.751–0.754
(one unpaired electron, no spin contamination). **All four gas-phase EAs are negative.**
At the same level (r2SCAN-3c/SMD) the same four pairs give positive values (+0.435 to
+1.113 eV). The sign change is produced entirely by the SMD reaction field.

## R0 high level — wB97X-D4 single points WITHOUT solvent at the high-level SMD-optimized geometries
Same functional/basis as each solvent's high-level SMD reference (only the SMD keyword
removed): wB97X-D4/def2-TZVPD for acetonitrile and DME; wB97X-D4/def2-TZVP for EC and DMC.
Geometries from `results/orca_jobs/ea_<solvent>_{neutral,anion}/job.xyz` (or `_tzvp_`).

| solvent | basis | E_gas(neutral) Eh | E_gas(anion) Eh | <S**2> anion | EA_gas (eV) | EA_SMD (eV) | ΔE_solv(neutral) eV | ΔE_solv(anion) eV | SMD shift (eV) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| acetonitrile | def2-TZVPD | -132.856313361 | -132.806278188 | 0.7556 | **−1.3615** | +1.1758 | −0.299 | −2.836 | **+2.537** |
| DME | def2-TZVPD | -309.096998408 | -309.046230137 | 0.7501 | **−1.3815** | +0.8938 | −0.185 | −2.460 | **+2.275** |
| EC | def2-TZVP | -342.633698167 | -342.585226609 | 0.7537 | **−1.3190** | +0.8961 | −0.441 | −2.656 | **+2.215** |
| DMC | def2-TZVP | -343.847315368 | -343.791279813 | 0.7536 | **−1.5248** | +0.7602 | −0.202 | −2.487 | **+2.285** |

All 8 high-level gas single points completed normally (`U11_EA_GAS_HL.json`,
`n_complete_pairs = 4`, `all_complete = true`). Jobs and runtimes: acetonitrile neutral
5251984 (27 s, SCF 21 cycles) / anion 5251985 (31 s, 21 cycles, `<S**2>` 0.7556); DME neutral
5251987 (1 min 49 s, 22 cycles) / anion 5251991 (4 min 45 s, **44 cycles**, SCF oscillated
and was step-damped before converging, `<S**2>` 0.7501); EC neutral 5251992 (54 s, 22 cycles)
/ anion 5251993 (55 s, 21 cycles, `<S**2>` 0.7537); DMC neutral 5251996 (57 s, 22 cycles) /
anion 5252001 (59 s, 21 cycles, `<S**2>` 0.7536). All anion `<S**2>` are within 0.005 of the
doublet value 0.75 → no spin contamination; the anion states are genuine doublets, not
collapsed/spin-contaminated solutions.

**High-level gas-phase EA (eV):** acetonitrile −1.3615, DME −1.3815, EC −1.3190,
DMC −1.5248. **High-level SMD EA (eV):** +1.1758, +0.8938, +0.8961, +0.7602.
**SMD shift (eV):** +2.537, +2.275, +2.215, +2.285. In every case the SMD reaction field
stabilises the anion by 2.46–2.84 eV and the neutral by only 0.18–0.44 eV, so the
differential stabilisation (+2.22 to +2.54 eV) exceeds the gas-phase endothermicity
(1.32–1.52 eV) and flips the sign. Note that the high-level gas-phase order
(DME −1.38 ≈ AN −1.36 > EC −1.32 > DMC −1.52 in binding) is different from the SMD order:
the solvent not only changes the sign but also reshuffles the small differences.
ΔE_solv(X) = E_SMD(X) − E_gas(X) at the SMD-optimized geometry (negative = stabilised).

### Acetonitrile at the high level: the +1.176 eV is a solvent effect of +2.54 eV on an unbound gas-phase anion
- gas-phase vertical EA at wB97X-D4/def2-TZVPD: **−1.3615 eV** (anion above neutral).
- SMD EA from the same raw energies: **+1.1758 eV**.
- SMD stabilises the neutral by 0.299 eV but the anion by **2.836 eV**; the differential
  stabilisation is +2.537 eV, which flips the sign.
- Therefore the reported acetonitrile +1.176 eV **must not be described as a gas-phase
  valence EA**. It is the adiabatic EA under the SMD(acetonitrile) implicit-solvent
  protocol. The same holds, with an even larger gas-phase endothermicity, for r2SCAN-3c DME
  (−3.343 eV), EC (−1.245 eV) and DMC (−1.489 eV).

## Caveats (apply to both R0 and R0-HL)
1. Geometries are the SMD-optimized ones (neutral and anion each at their own SMD geometry);
   no gas-phase re-optimization was attempted. The gas values are therefore vertical-like
   attachment energies at solvent-relaxed geometries, not gas-phase adiabatic EAs.
2. Single-point electronic energies only; no ZPE / thermal corrections.
3. r2SCAN-3c uses def2-mTZVPP (no diffuse augmentation). A negative EA means the compact
   valence π* anion is not bound at this level. Very diffuse dipole-bound states (binding of
   a few meV, e.g. the literature acetonitrile dipole-bound anion) are outside what these
   bases/methods describe and were **not searched**; the present result does not rule them out.
4. For EC and DMC the high-level SMD reference is def2-TZVP, because def2-TZVPD collapsed
   for these anions (EA08/EA09). The gas SP uses the same basis as the reference, so the
   gas-vs-SMD comparison is like-for-like, but it is a TZVP-level (not TZVPD-level) number.
5. The SMD shift is the difference of continuum solvation energies at fixed geometry; it is
   not a free energy and contains no explicit solvent molecules, no Li⁺ coordination and no
   thermal/entropic contribution.

## What this changes in the verdict
- Verdict stays **POSITIVE_EA_UNDER_COMPUTATIONAL_PROTOCOL**; no solvent is upgraded to a
  physically bound anion.
- EA03 ("all EA are SMD values") is now backed by direct gas-phase counter-calculations:
  at r2SCAN-3c all four gas-phase EAs are negative; at the high level **all four** gas-phase
  EAs are negative (−1.36, −1.38, −1.32, −1.52 eV for AN, DME, EC, DMC) with SMD shifts of
  +2.54, +2.28, +2.22, +2.29 eV.
- EA12 is **partial**: R0 (gas-phase r2SCAN-3c, 4/4) and R0-HL (gas-phase high level, 4/4)
  are done; R2 (explicit solvation) and R3 (Li⁺ coordination) are still NOT run.
- H-U11-19 (environment dependence) gains descriptive support: the sign of the EA changes
  qualitatively between gas phase and SMD for every solvent, and even the ordering of the
  gas-phase values differs from the SMD ordering. It remains NOT_TESTED formally because
  R2/R3 are not run and the gas values are vertical-like at solvent geometries.
