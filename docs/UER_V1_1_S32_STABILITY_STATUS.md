# U11-S32 status — stability ranking inputs available so far

From U11_C07_ELECTRON_AFFINITY.json (wB97X-D4/def2-TZVPD Opt AnFreq SMD(acetonitrile)):

| solvent | anion status | EA (eV, electronic) | EA (eV, with ZPE) |
|---|---|---:|---:|
| acetonitrile | legal bound anion, 0 imaginary | 1.176 | 1.256 |
| DMC | anion SCF diverged (no converged energy) | — | — |
| DME | not run | — | — |
| EC | not run | — | — |

So a full stability ranking (S32) needs at least the DME and EC electron affinities
(yet to be computed; each ~15 core-h at this level) and is not attempted here.
DMC shows no legal isolated bound anion at this level (negative result).
