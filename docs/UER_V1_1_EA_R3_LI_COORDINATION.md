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

---

## R3 follow-up (rounds 174–175) — the reduced Li(0)–solvent adducts relaxed: true minima, tiny relaxation gains

Scripts: `prep_ea_r3_li_radopt.py`, `ea_r3_li_radopt.py`. Evidence: `U11_EA_R3_LI_RADOPT.json`.
Each one-electron-reduced complex (charge 0, mult 2) was re-optimised at r2SCAN-3c/SMD(acetonitrile)
with analytic frequencies, starting from the vertical radical-SP geometry (= cation-optimised
geometry): `! r2SCAN-3c TightSCF SlowConv Opt AnFreq SMD(acetonitrile)`, 4 cores, 2 h limit.
Adiabatic EA(complex) = E(cation Opt) − E(reduced complex Opt).

| solvent | job | Opt cycles / elapsed | E(reduced Opt) Eh | **EA_adiabatic (eV)** | EA_vertical (eV) | relaxation gain (eV) | `<S**2>` | modes / imaginary | lowest mode cm⁻¹ | ZPE Eh | Li–X reduced (cation) Å |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| acetonitrile | 5260128 | 5 / 2 min 28 s | -140.224499083 | **+1.4220** | +1.4201 | +0.0019 | 0.750054 | 15 / **0** | 70.49 | 0.04613493 | Li–N 1.981 (1.950) |
| DME | 5260129 | 7 / 8 min 56 s | -316.286367722 | **+1.4903** | +1.4874 | +0.0029 | 0.750133 | 45 / **0** | 50.04 | 0.14159328 | Li–O 1.900 (1.873) |
| EC | 5260131 | 11 / 8 min 12 s | -349.868190926 | **+1.4713** | +1.4693 | +0.0020 | 0.750078 | 27 / **0** | 60.18 | 0.07617782 | Li–O 1.875 (1.850) |
| DMC | 5260132 | 7 / 6 min 37 s | -351.060311389 | **+1.4785** | +1.4760 | +0.0025 | 0.750109 | 33 / **0** | 65.65 | 0.09617145 | Li–O 1.860 (1.834) |

All four jobs completed normally (HURRAY + ORCA TERMINATED NORMALLY); **0 imaginary modes in
every case → the reduced complexes are true minima at r2SCAN-3c/SMD**. They remain Li-bound
adducts: one short Li–N/O contact (1.86–1.98 Å), elongated by only 0.026–0.031 Å relative to the
cation, and still monodentate.

Population analysis at the relaxed geometries confirms the Li-centred picture:
Mulliken spin on Li = 0.9993 (AN), 0.9912 (DME), 0.9961 (EC), 0.9998 (DMC); Loewdin 0.9867 /
0.9584 / 0.9803 / 0.9771; solvent spin ≤0.042; Mulliken charge on Li −0.046 to −0.063.

**Reading:** relaxing the reduced complexes gains only 0.0019–0.0029 eV relative to the vertical
values, so the R3 conclusion is unchanged and now frequency-verified: Li⁺-coordinated solvents
have adiabatic EAs of +1.42 to +1.49 eV at r2SCAN-3c/SMD, but the extra electron reduces Li⁺
toward a nearly neutral Li(0)–solvent adduct (true minimum), not the solvent π* system. The
four EAs are nearly identical, so the bare-solvent differences are largely erased once Li⁺ is
present.

Caveats: r2SCAN-3c/SMD continuum only; one Li⁺ + one solvent, single monodentate pose; spin
populations basis-dependent (Mulliken and Loewdin both reported); raw ORCA ZPE not used to
correct the EA (neutral solvent ZPE at the same level not computed in R3); EA of a cation
complex, not a reduction potential; gas-phase fate of the adduct not tested.

---

## 追加勘误（Round 178，EA13/EA14 审计；不改动上文原值）

1. 上文及 `U11_EA_R3_LI.json` 中的 `delta_vs_bare_eV`（+0.3071 / +1.0524 / +0.4763 / +0.6440 eV）是把**阳离子几何上的垂直 Li 络合物 EA** 与**裸溶剂绝热 SMD EA** 相减。按 `EA_DEFINITION_AUDIT.md`，两者定义不同、还原目标身份不同，**撤回其"配位增益"解释**；原数值保留为历史记录。
2. 上文以"8 个作业正常终止 + 自旋在 Li 上"给出的 LI_CENTERED 结论，经 `ea_r3_li.py`（EA13 修复版）动态重审：四个垂直记录 `target_state_eligible=False`，`scientific_verdict=LI_CENTERED_NO_FREQUENCY_VERIFICATION`；汇总 `PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`。原因是垂直 SP 无频率验证，且四个 Li 络合物还原态均未做波函数 STAB（`wavefunction_stable=False/NOT_ASSESSED`）。"计算完成"不等于"科学验收"。
3. Round 174–175 弛豫络合物的频率（0 虚频）只补上频率验证；STAB 仍未评估，仍为 PROVISIONAL。全部详情见 `EA_COUNTEREXAMPLES.md`、`EA_SCIENTIFIC_CONCLUSIONS.md`。
