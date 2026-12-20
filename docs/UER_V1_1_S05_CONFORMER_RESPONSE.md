# U11-S05 pilot — response change with conformation (ethylene glycol)

Conformers: RDKit ETKDG (8 embedded, MMFF optimised, 5 lowest kept), then
r2SCAN-3c Polar single points (no QM optimisation of the conformers).

| conformer | MMFF E | alpha_iso (a.u.) | alpha anisotropy (a.u.) |
|---|---:|---:|---:|
| 0 | 16.065 | 34.803 | **6.38** |
| 1 | 17.219 | 34.765 | 3.585 |
| 2 | 17.219 | 34.783 | 3.606 |
| 3 | 17.219 | 34.809 | 3.634 |
| 4 | 17.219 | 34.780 | 3.608 |

Reading: the isotropic polarizability is essentially conformer-independent
(34.765–34.809 a.u., 0.13 % spread). The ANISOTROPY is strongly conformer
dependent: the lowest-MMFF conformer has 6.38 a.u. vs ~3.6 a.u. for the others
(+77 %). So a scalar alpha hides conformer-dependent directional response.
Pilot: 1 molecule, MMFF geometries, 5 conformers.
