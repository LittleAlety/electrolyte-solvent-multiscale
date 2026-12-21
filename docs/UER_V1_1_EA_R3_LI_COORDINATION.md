# EA12 (R3, preliminary) — Li⁺ coordination: EA rises, but the added electron goes to Li⁺, not to the solvent

Round 173. Scripts: `scripts/uer_v1.1/prep_ea_r3_li.py`, `ea_r3_li.py`. Evidence: `U11_EA_R3_LI.json`.
Level: r2SCAN-3c TightSCF SlowConv, SMD(acetonitrile), 4 cores per job.
Sign convention: EA_vertical(Li⁺ complex) = E(cation) − E(neutral radical) at the cation-optimised geometry.

## Model
For each solvent, a Li⁺–solvent complex was built from the r2SCAN-3c/SMD-optimised neutral
monomer geometry (Li⁺ placed along the N lone pair of AN; monodentate at O1 of DME; along the
carbonyl O of EC and DMC), then optimised as a cation (charge +1, mult 1). The one-electron
reduced complex (charge 0, mult 2) was then computed as a single point at the cation geometry
(no re-optimisation of the radical).

| solvent | Li⁺ site in cation (shortest Li–X) | cation Opt job / cycles / time | E(cation) Eh | radical SP job | E(radical) Eh | `<S**2>` | **EA_vertical (eV)** | bare solvent SMD adiabatic EA (eV) | Δ (eV) |
|---|---|---|---:|---|---:|---:|---:|---:|---:|
| acetonitrile | N, 1.950 Å | 5259783 / 3 / 1 min 00 s | -140.172240871 | 5259956 | -140.224427138 | 0.750056 | **+1.4201** | +1.113 | +0.307 |
| DME | O, 1.873 Å | 5259787 / 9 / 3 min 44 s | -316.231601291 | 5259957 | -316.286263703 | 0.750137 | **+1.4874** | +0.435 | +1.052 |
| EC | O(carbonyl), 1.850 Å | 5259791 / 23 / 8 min 06 s | -349.814120244 | 5260043 | -349.868114252 | 0.750082 | **+1.4693** | +0.993 | +0.476 |
| DMC | O(carbonyl), 1.834 Å | 5259796 / 22 / 8 min 06 s | -351.005977197 | 5260044 | -351.060219099 | 0.750112 | **+1.4760** | +0.832 | +0.644 |

All 8 jobs completed normally (cation Opt: HURRAY + ORCA TERMINATED NORMALLY; radical SP:
ORCA TERMINATED NORMALLY). The cation optimisations stayed monodentate at the starting site
(one Li–X close contact within 2.3 Å; no chelation of DME from the monodentate start; other
poses were not searched).

## Where does the added electron sit? (population analyses of the reduced complex)

| solvent | Mulliken spin on Li | Mulliken spin on solvent | Loewdin spin on Li | Loewdin spin on solvent | Mulliken charge on Li |
|---|---:|---:|---:|---:|---:|
| acetonitrile | 0.9988 | 0.0012 | 0.9864 | 0.0136 | −0.047 |
| DME | 0.9904 | 0.0096 | 0.9573 | 0.0427 | −0.065 |
| EC | 0.9962 | 0.0038 | 0.9808 | 0.0192 | −0.048 |
| DMC | 0.9994 | 0.0005 | 0.9762 | 0.0238 | −0.060 |

Spin sum = 1.000 in every case; `<S**2>` 0.7501–0.7501 (clean doublets). **The excess spin is on
Li, not on the solvent** (Mulliken 0.990–0.999, Loewdin 0.957–0.986; solvent ≤ 0.043). The
reduced complex is best described as a nearly neutral Li(0)–solvent adduct (Li Mulliken charge
−0.05 to −0.07; Loewdin −0.15 to −0.19), i.e. the added electron occupies a Li 2s-like orbital
and the solvent is only weakly perturbed. It is NOT a solvent π* radical anion.

## Reading
1. Within the r2SCAN-3c/SMD protocol, Li⁺ coordination raises the vertical electron affinity
   of the complex to +1.42 (AN), +1.49 (DME), +1.47 (EC), +1.48 eV (DMC). Relative to the bare
   solvent's adiabatic SMD EA the increase is +0.31 (AN), +1.05 (DME), +0.48 (EC), +0.64 eV (DMC).
2. **However, the extra electron reduces Li⁺ toward Li(0), not the solvent.** Therefore the
   positive EA of the Li⁺ complex cannot be used as evidence that the solvent binds an excess
   electron better; it reflects a Li-centred reduction channel (contact ion pair → Li atom–solvent
   adduct). Li⁺ coordination changes the character of the reduction, not just the EA magnitude.
3. This is consistent with H-U11-19 (the reductive behaviour and the electron's location depend
   on the chemical environment): gas phase → solvent-localised unbound/anion; SMD → solvent
   π* stabilization; Li⁺ present → Li-centred electron.
4. All four complexes give very similar vertical EAs (+1.42 to +1.49 eV) despite very different
   bare-solvent EAs (+0.435 to +1.113 eV): once Li⁺ is present, the electron affinity is set
   mainly by the Li⁺/Li(0) couple, so the solvent differences largely disappear.

## Caveats
- Vertical EA only: the reduced neutral complex was NOT re-optimised and no frequencies/ZPE were
  computed; the true adiabatic fate of the reduced complex (Li atom desorption, solvent
  rearrangement, etc.) is not established here.
- One Li⁺ and one solvent molecule; no counter-anion, no second coordination shell; SMD(acetonitrile)
  continuum for all four; single hand-built starting pose per solvent (monodentate).
- Mulliken and Loewdin populations are basis-dependent; both agree qualitatively (spin on Li) and
  the Mulliken values are close to 1, but exact numbers should not be over-interpreted.
- These are vertical electron affinities of cation complexes, not reduction potentials; no
  conversion to an electrode scale is made.
- r2SCAN-3c (def2-mTZVPP) has no diffuse augmentation; the radical SP states are bound doublets at
  this level, but diffuse character was not tested.
