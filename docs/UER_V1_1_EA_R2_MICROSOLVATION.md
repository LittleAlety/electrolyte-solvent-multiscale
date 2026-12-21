# EA12 (R2, preliminary) — explicit microsolvation: one explicit solvent molecule is not enough

Round 169. Scripts: `scripts/uer_v1.1/prep_ea_r2_micro.py`, `ea_r2_micro.py`.
Evidence: `U11_EA_R2_MICRO.json`. Sign convention: EA = E(neutral) − E(anion); positive = anion lower.

## Question
R0/R0-HL showed that the positive EA values of the monomers are produced by the SMD
continuum. R2 asks whether **explicit solvent molecules** can stabilise the excess electron
without any continuum. As a first, cheap and well-defined probe we compute the **vertical**
electron attachment to neutral solvent dimers in the gas phase.

## Model and level
- Dimers: the neutral r2SCAN-3c gas-phase optimised structures from the interaction-energy
  work: `(DME)2` (E = -617.566616555985 Eh) and `AN–DME` (E = -441.502664179557 Eh).
  `(AN)2` was re-optimised at r2SCAN-3c gas phase (`ea_r2_an2_neutral_opt`).
- Single points: `r2SCAN-3c TightSCF SlowConv`, **gas phase, no SMD**, charge 0 mult 1
  (neutral) and charge −1 mult 2 (anion) at the **same neutral-optimised geometry**.
- EA_vertical = E(neutral) − E(anion) at that geometry. No anion re-optimisation, no
  frequencies → no claim about an anion minimum. Monomer gas references (r2SCAN-3c, from
  `U11_EA_GAS_R0.json`): acetonitrile −1.6054 eV, DME −3.3432 eV.

## Results (r2SCAN-3c, gas phase, no SMD)

| system | jobs neutral/anion | E(neutral) Eh | E(anion) Eh | `<S**2>` | EA_vertical (eV) | shift vs monomer(s) (eV) | Mulliken spin by fragment |
|---|---|---:|---:|---:|---:|---|---|
| (DME)2 | 5252361 / 5252362 | -617.566616539 | -617.461654789 | 0.7509 | **−2.8562** | +0.487 vs DME | 0.500 / 0.500 (DME A / DME B) |
| AN–DME | 5252363 / 5252364 | -441.502664173 | -441.405464862 | 0.7517 | **−2.6449** | +0.698 vs DME; −1.040 vs AN | 0.480 AN / 0.520 DME |
| (AN)2 | 5252571 / 5252573 | -265.441713581 | -265.343744980 | 0.7523 | **−2.6659** | −1.060 vs AN | 0.500 / 0.500 (AN A / AN B) |

All six SP jobs terminated normally, SCF converged in 15–29 cycles, anion `<S**2>` 0.7509 /
0.7517 / 0.7523 (clean doublets), Mulliken spin sums 1.0000. The neutral SP energies
reproduce the optimisation final energies to < 2×10⁻⁸ Eh. (AN)2 neutral geometry:
`ea_r2_an2_neutral_opt` job 5252365, r2SCAN-3c gas-phase Opt from the MMFF pose, converged in
19 cycles, 5 min 12 s, E = -265.441713578026 Eh.

## Reading
1. **One explicit solvent molecule does not bind the electron in the gas phase at r2SCAN-3c.**
   The vertical EA stays strongly negative: −2.856 eV for (DME)2, −2.645 eV for AN–DME and
   −2.666 eV for (AN)2.
2. There is a real but modest **explicit stabilisation by DME**: adding one DME lowers the
   anion by 0.487 eV relative to the DME monomer; adding one AN to DME lowers it by 0.698 eV
   relative to the DME monomer. Adding a DME to AN makes the vertical EA more negative by
   1.040 eV relative to the AN monomer.
3. **Adding a second AN does not help at this geometry:** (AN)2 has EA −2.666 eV, i.e.
   1.060 eV *more negative* than the AN monomer (−1.605 eV). The symmetric dimer delocalises
   the excess electron equally over both AN molecules (Mulliken spin 0.500/0.500), exactly as
   in (DME)2 (0.500/0.500); AN–DME has 0.480 AN / 0.520 DME. The anion is not a localised
   monomer π* radical anion in these dimers. The neutral-dimer geometry is presumably not the
   optimal anion geometry; no anion relaxation was attempted, so the (AN)2 number is a
   vertical attachment energy of the neutral dimer, not evidence that AN clusters cannot bind
   an electron after relaxation.
4. Comparison with the continuum: SMD stabilises the monomer anion by 2.46–2.84 eV relative
   to the neutral. One explicit DME gives only ~0.49 eV of differential stabilisation, and
   AN–DME ~0.70 eV relative to DME. This is consistent with the picture that many solvent
   molecules (or a dielectric continuum) are needed; a single explicit molecule is far from
   sufficient, and the SMD sign flip is not reproduced by one explicit partner.

## Caveats
- Vertical attachment at the neutral-optimised geometry only; anion relaxation could lower
  the anion energy, but relaxation alone is unlikely to recover ~2.6–2.9 eV (not tested).
- Gas phase only; no SMD was included in these R2 jobs (that is the point: isolate the
  explicit contribution).
- r2SCAN-3c/def2-mTZVPP lacks diffuse augmentation; very diffuse dipole-bound states are not
  described. A negative EA here means the compact valence state is not bound.
- One geometry per composition (the lowest neutral dimer found); other poses/conformers and
  larger clusters (n ≥ 3) were not sampled. Anion relaxation could change the numbers
  substantially (especially the symmetric dimers); not attempted here.
- This is a preliminary R2 probe; EA12 remains **partial** (full R2 with optimised
  microsolvated anion clusters, frequencies and larger n, plus R3 Li⁺ coordination, not done).
