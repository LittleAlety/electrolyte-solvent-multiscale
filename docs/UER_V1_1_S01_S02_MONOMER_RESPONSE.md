# U11-S01/S02 pilot — monomer polarizability tensors and dipole-axis angles

Data: existing r2SCAN-3c `Polar` fragment outputs (pure molecules at the trimer
geometry; not re-optimised as monomers).

| monomer | alpha_iso (a.u.) | anisotropy (a.u.) | principal values (a.u.) | mu (D) | angle(mu, axes) deg |
|---|---:|---:|---|---:|---|
| water | 8.576 | 1.57 | 7.66, 8.59, 9.47 | 1.86 | 89.6, 3.2, 86.8 |
| DMSO | 49.05 | 13.09 | 40.40, 52.41, 54.35 | 4.13 | 83.1, 6.9, 89.5 |
| ethanol | 30.08 | 4.29 | 27.60, 30.09, 32.56 | 1.71 | 46.2, 71.2, 49.8 |
| formamide | 25.83 | 13.29 | 18.15, 25.84, 33.50 | 4.17 | 89.3, 82.4, 7.6 |
| ethylene glycol | 34.98 | 3.89 | 32.53, 35.49, 36.93 | 2.59 | 60.1, 49.8, 54.6 |
| DMF | 48.21 | 20.80 | 35.76, 49.15, 59.72 | 4.29 | 89.7, 79.0, 11.0 |

Reading (descriptive):
- polarizability anisotropy spans an order of magnitude: water 1.57 a.u. (nearly
  isotropic) vs DMF 20.8 a.u. (strongly anisotropic), DMSO/formamide ~13.
- the dipole is aligned with a principal axis for water/DMSO (middle axis) and
  formamide/DMF (largest axis), but NOT for ethanol or EG (angles ~50-70 deg).
- => a scalar polarizability loses very different amounts of information for
  different solvents; directionality matters most for the anisotropic ones.
Pilot only: one geometry per monomer (rigid fragment), no conformer averaging.
