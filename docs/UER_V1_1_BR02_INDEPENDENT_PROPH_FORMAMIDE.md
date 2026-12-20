# BR02 — first independent binary-mixture dataset acquired (n-propanol + formamide)

Source: A. V. Navarkhele & V. V. Navarkhele, J. Turkish Chem. Soc. A **2024**,
11(3), 1017–1024, DOI 10.18596/jotcsa.1349140 (gold OA, CC-BY-NC-ND).
Obtained from the ITU-hosted issue PDF (the Dergipark site was unreachable from
this machine and Sci-Hub mirrors showed a captcha).

## Independence checks
- DOI not in the ThermoML-2020 training file (0 rows).
- pair n-propanol+formamide not in design06 (124 pairs, 0 points for this pair);
  both species appear in other pairs.
- So: a NEW pair (unseen specific pair) though both solvents are individually seen.
  This is retrospective external validation, NOT a strict blind test.

## Tables extracted (11 mole fractions x_formamide = 0…1)
- Table 1: static permittivity at 293.15 / 298.15 / 303.15 K (wet sensor, FDR;
  manufacturer uncertainty ~ ±3 %; temperature ±1 °C; atmospheric pressure).
- Table 2: density (g/cm3) and refractive index nD at 293.15 K.
- Table 4: excess molar volume V^E (cm3/mol) at 293.15 K (paper: negative over
  entire range, min −2.99 at x=0.41).

## Derived quantities (293.15 K)
- mole-fraction excess permittivity ε^E = ε − [x ε_f + (1−x) ε_p]: positive,
  max +6.06 at x≈0.62.
- our volume-fraction definition dev = ε − [φ ε_f + (1−φ) ε_p] with
  φ = x V_f/(x V_f+(1−x) V_p), V from density: **positive, max +20.3** at x≈0.62.
- V^E recomputed from reported densities: min −4.73; the paper's tabulated V^E
  is min −2.99 -> max |difference| 1.8 cm3/mol. Also the paper's Table 3 pure
  V_m(n-propanol)=77.29 does not match M/ρ=74.82 (Table 2 density 0.8032).
  => internal inconsistencies in the source's derived quantities; flag before
  using its V^E. Raw ε, ρ, nD are internally consistent (monotone, standard).

Files: U11_BR02_PROPANOL_FORMAMIDE_EPS.csv, U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv,
U11_BR02_PROPANOL_FORMAMIDE.json.  Frozen model not yet run on it (next step).

## Comparison with the training dev distribution (descriptive, not blind)

design06 points (n=5066 valid): dev mean 0.0, sd 2.72, 5/50/95 % = −2.40 / −0.10 / +3.84,
max +15.49 (|dev|>20 in 0.34 % of points).

New pair (n-propanol + formamide, 293.15 K): **dev = 0 … +20.27 (all non-negative)**,
i.e. stronger positive non-ideality than 95 % of training points and above the
training maximum. The new pair is thus an extrapolative, strongly positive case:
any frozen L0 model trained on the 118-pair panel would be tested outside its
observed range here.


## Retrospective L0 prediction on the new pair (round 133, NOT blind)

Ridge(alpha=1) on standardized (eps_a, eps_b) fit on design06 points (n=? is in JSON) to predict dev.
Because (eps_a, eps_b) are fixed for a pair, the model predicts a **constant**
dev = -1.05 for all 11 compositions, whereas the observed dev runs
0 -> +20.27 (mean 11.57). MAE = 12.62.
=> the L0 endpoint-only baseline fails on this independent, strongly
non-ideal pair; adding a real composition-dependent descriptor (or L1 pair
exchange energy) is needed. Retrospective only (target already seen).

## Pure-component consistency with training data (round 136)

- 1-propanol: training 293.15 K = 21.15–21.23 (3 DOIs), new 21.55 (+1.9 %);
  training 298.15 K = 20.45, new 19.88 (−2.8 %).
- formamide: training 303.15 K = 106.14 (4 DOIs), new 107.35 (+1.1 %).
=> new pure endpoints agree with training within the stated ±3 % sensor
uncertainty — acceptable data quality at the pure-component level.
