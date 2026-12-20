# P1 — n-propanol microphysics jobs (queued)

Prepared by scripts/uer_v1.1/prep_p1_propanol_jobs.py (RDKit ETKDG + MMFF random-pose
dimers; reuse of verified formamide-formamide dimer `dimer_formamide__formamide`
already in the repo). ORCA r2SCAN-3c TightSCF, 4 cores each.

| job | atoms | type | start pose (MMFF kcal, min interfrag A) | WHU JobID |
|---|---:|---|---|---|
| p1_propanol_monomer_optfreq | 12 | Opt AnFreq | lowest EtKDG/MMFF conformer | 5244864 |
| p1_propanol_dimer_opt | 24 | Opt | -10.14, 1.74 | 5244865 |
| p1_propanol_formamide_dimer_opt | 18 | Opt | -41.42, 1.88 | 5244866 |

Status at submit (01:01): PENDING behind dec_saddle_high (5230278, 16 cores) which
holds the 16-core quota; they will start when it ends. All are retrospective
mechanism checks (labels already seen) — not blind.
Planned analysis: exchange energy (rigid-fragment decomposition, same protocol as
U11-C09), monomer dipole, frequency minimality check, conformer sensitivity.
