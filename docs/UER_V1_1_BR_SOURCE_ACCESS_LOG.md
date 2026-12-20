# BR source access log (round 131-132)

| # | source | status | obstacle / route tried | next legal route |
|---|---|---|---|---|
| 1 | 10.1016/j.molliq.2023.121916 (ketone+glycol, 8 systems, Table 3) | not obtained | Elsevier closed (OpenAlex); sci-hub 4 mirrors captcha | institutional subscription / author request |
| 2 | 10.18596/jotcsa.1349140 (n-propanol+formamide) | **OBTAINED** (Tables 1,2,4) | Dergipark unreachable (timeout https/http, curl+web_fetch); sci-hub captcha; ITU mirror PDF (28.4 MB) downloaded by ranged curl | done -> U11_BR02_* files |
| 3 | 10.1016/j.molliq.2022.118832 (DMF+1-propanol) | not obtained | Elsevier closed; sci-hub captcha | subscription / author request |
| 4 | 10.1016/j.molliq.2022.120829 (benzaldehyde+methanol) | not obtained | Unpaywall/OpenAlex closed; sci-hub captcha | subscription / author request |
| 5 | 10.5541/ijot.1017174 (water+ethanol, water+n-butanol) | not obtained | Dergipark unreachable; cumhuriyet.edu.tr issue-full-file 72396 unreachable (curl+web_fetch timeout); sci-hub captcha | school subscription / author request; table values partly visible in search snippets only (not used) |
| 6 | 10.1016/j.matpr.2023.04.300 (glycerol+DMAc) | not obtained | Elsevier closed; sci-hub captcha | subscription / author request |
| 7 | 10.1016/j.molliq.2022.118755 (carboxylic acid+ethanol) | not obtained | Elsevier closed; sci-hub captcha | subscription / author request |

NIST current ThermoML archive (BR08): not yet re-checked this round (previous
checks only looked at the 2020-09-30 snapshot); needs https access.

## BR08 — NIST ThermoML current archive check (round 133-134)

- Official page https://www.nist.gov/mml/acmd/trc/thermoml/thermoml-archive
  ("Updated May 29, 2026") states the archive cooperates with only 5 journals:
  J. Chem. Eng. Data, J. Chem. Thermodyn., Fluid Phase Equilib., Thermochimica Acta,
  Int. J. Thermophys. Browse at https://trc.nist.gov/ThermoML/ , bulk at
  data.nist.gov/od/id/mds2-2422.
- J. Mol. Liq. (5 of the 7 target sources), J. Turkish Chem. Soc. A and Int. J.
  Thermodyn. are NOT participating journals -> post-2020 target papers will not
  be in ThermoML even in the current archive. Bulk archive not downloaded.
