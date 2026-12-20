# U11-S17-S20 — spatial/time dipole correlation for 7 solvents (single 120 ps run each)

| solvent | g_K(run) | min G(r) | r at min (A) | tau_self (ps) | tau_coll (ps) |
|---|---:|---:|---:|---:|---:|
| acetonitrile | 1.121 | 0.610 | 4.71 | 3.90 | 4.58 |
| DMF | 2.572 | 0.819 | 5.37 | 7.90 | 9.04 |
| DMSO | 3.272 | 0.999 | 3.69 | 7.40 | 8.69 |
| ethanol | 2.729 | 1.000 | 0.12 | 6.25 | 7.45 |
| ethylene glycol | 1.379 | 1.000 | 0.12 | 8.01 | 7.07 |
| formamide | 1.787 | 0.876 | 3.88 | 5.59 | 6.25 |
| methanol | 2.129 | 1.000 | 0.11 | 4.64 | 7.18 |

First-shell behaviour: acetonitrile, DMF, formamide show a dip below 1
(anti-parallel first shell); DMSO, ethanol, EG and methanol stay >=1.
Shell increments: ethanol +0.85 (0-7.3 A) then +0.88; EG +0.79 then -0.72
(anti-correlated beyond 6.9 A); methanol rises steadily to 2.08 at 16.8 A.

Caveats: one 120 ps run per solvent, g not converged (run-to-run spread
comparable to the mean), tau from FFT autocorrelation with zero-crossing
integration window; descriptive only.

## tau correlations (round 69, descriptive)

| correlation | Spearman rho | p | n |
|---|---:|---:|---:|
| g_K vs tau_coll | **+0.857** | 0.014 | 7 |
| g_K vs tau_self | +0.321 | 0.48 | 7 |
| H-bond lifetime vs tau_coll | **+1.0** | 0 | 4 |
| H-bond lifetime vs tau_self | 0.0 | 1.0 | 4 |

The collective dipole time scale (tau_coll) co-varies with g_K (larger
orientational correlation -> slower collective decay) while tau_self does not.
H-bond continuous lifetime orders the four H-bonding solvents exactly like
tau_coll. All single 120 ps runs, n=7/4, descriptive only.
