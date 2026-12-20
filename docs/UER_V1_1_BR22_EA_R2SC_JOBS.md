# BR22 — DME / EC electron-affinity jobs at r2SCAN-3c (first pass)

Geometries reused from the earlier wB97X-D4 setups (ea_dme_*, ea_ec_*). New r2SCAN-3c
TightSCF SlowConv Opt AnFreq SMD(acetonitrile) copies, 4 cores, 6 h:

| job | charge/mult | atoms | WHU JobID |
|---|---|---|---|
| ea_r2sc_dme_neutral | 0/1 | 16 | 5245745 |
| ea_r2sc_dme_anion | -1/2 | 16 | 5245750 |
| ea_r2sc_ec_neutral | 0/1 | 10 | 5245751 |
| ea_r2sc_ec_anion | -1/2 | 10 | 5245752 |

Purpose: quick r2SCAN-3c first pass at the DME/EC electron affinities needed to extend the
stability ranking (S32), since the high-level wB97X-D4 jobs for DME/EC were not yet run.
EA will be defined as E(anion)-E(neutral) in SMD(acetonitrile), legal bound anion requires
no imaginary modes and EA>0. The wB97X-D4 level remains the definitive one.
