# U11-S10 pilot — energy decomposition via ORCA EDA-NOCV (water dimer)

ORCA 7's plain SAPT keyword does not exist; ORCA's own EDA-NOCV (with BSSE
correction) works with r2SCAN-3c. Input recipe (after 5 failed tries):
atom-symbol fragment labels in inline xyz (`O(1)`, `O(2)`), plus

```
%eda
  FRAG1 "r2SCAN-3c"
  FRAG2 "r2SCAN-3c"
end
```

System: water dimer (H-bonded, rigid cut from the optimised cyclic tetramer).

| term | kcal/mol |
|---|---:|
| **Bond energy** | **−3.96** |
| Electrostatic | −10.27 |
| Pauli repulsion | +17.57 |
| Orbital (ε) | −4.75 |
| Delta E^0(XC) | −7.26 |
| Dispersion | −0.15 |
| gCP correction | +0.89 |

NOCV: the leading pair contributes −4.00 kcal/mol (charge transfer −40.94 /
polarization +36.94). Dispersion is small (−0.15) for this H-bonded dimer.

Reading: water dimer binding is a balance of electrostatic attraction (−10.3)
against Pauli repulsion (+17.6), with XC (−7.3) and orbital relaxation (−4.8)
contributing. Pilot only: one dimer, rigid fragment geometry, no frequency
verification; EDA-NOCV is not SAPT (different partition).
