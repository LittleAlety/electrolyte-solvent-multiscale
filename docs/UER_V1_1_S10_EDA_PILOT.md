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

## EDA-NOCV for four more optimised dimers (round 87)

| dimer | Bond | Electrostatic | Pauli | ΔE⁰(XC) | Orbital | Dispersion | gCP |
|---|---:|---:|---:|---:|---:|---:|---:|
| water–water | −3.96 | −10.27 | +17.57 | −7.26 | −4.75 | −0.15 | +0.89 |
| dmso–water | −9.84 | −15.51 | +23.12 | −11.09 | −6.95 | −0.52 | +1.10 |
| ethanol–formamide | −9.57 | −15.66 | +22.63 | −10.43 | −6.84 | −0.53 | +1.25 |
| EG–formamide | −14.18 | −21.45 | +31.76 | −14.56 | −10.50 | −0.89 | +1.45 |
| formamide–formamide | −15.37 | −24.43 | +35.13 | −14.16 | −12.73 | −0.65 | +1.48 |

All kcal/mol, r2SCAN-3c, BSSE corrected (gCP). In every case the binding is a
balance of strong electrostatic attraction (and XC) against Pauli repulsion;
dispersion is small (−0.15 to −0.89 kcal/mol). No dimer is dispersion-bound in
this set — all are H-bonded/polar. Pilot: five dimers, rigid fragment geometries.

## Round 88: add formamide–DMF (6 dimers) and compare with non-ideality

| dimer | dev | Bond | Electrostatic | Pauli | ΔE⁰(XC) | Orbital | Dispersion |
|---|---:|---:|---:|---:|---:|---:|---:|
| ethanol–formamide | 2.41 | −9.57 | −15.66 | +22.63 | −10.43 | −6.84 | −0.53 |
| EG–formamide | 3.57 | −14.18 | −21.45 | +31.76 | −14.56 | −10.50 | −0.89 |
| dmso–water | 6.56 | −9.84 | −15.51 | +23.12 | −11.09 | −6.95 | −0.52 |
| **formamide–DMF** | **14.91** | **−7.60** | **−9.18** | +12.81 | −7.25 | −3.64 | −0.90 |

Spearman against dev (n=4, descriptive): |Electrostatic| rho = −0.8 (p=0.2);
Pauli / XC / Orbital / Bond rho = −0.4; Dispersion +0.4.
The largest-dev pair (formamide–DMF) has the smallest electrostatic term —
consistent with the earlier finding that its E(3) is smallest. No strong
systematic relation (n=4).

## Round 89: EDA terms vs twist barrier (4 systems with both)

| term (|value|) | Spearman rho vs twist barrier | p |
|---|---:|---:|
| **Electrostatic** | **+1.0** | — |
| Pauli, Orbital, Dispersion, Bond | +0.8 | 0.2 |
| ΔE⁰(XC) | +0.6 | 0.4 |

(n=4: dmso–water, formamide–formamide, ethanol–formamide, EG–formamide.)
The rigid twist barrier orders exactly like the magnitude of the electrostatic
term: the deeper the electrostatic well, the harder it is to twist the dimer.
Descriptive, n=4, but mechanistically suggestive.

## Round 91: EDA-NOCV for all 11 dimers (9 verified pairs + formamide–formamide + water–water)

New dimers (Bond, Electrostatic, Pauli, all kcal/mol):
ethanolamine–formamide (−11.25, −15.97, +23.46); EG–DMF (−12.33, −16.69, +25.58);
ethanolamine–EG (−10.55, −14.95, +22.80); ethanolamine–ethanol (−6.29, −9.34, +14.39);
ethanolamine–DMF (−7.21, −8.15, +13.39); ethanol–DMF (−7.12, −11.06, +16.70).

Correlation of EDA terms with |DeltaE_ex| across the 9 verified pairs (n=9, descriptive):
Electrostatic rho −0.38 (p=0.31); Pauli −0.43; XC −0.55 (p=0.13); Orbital −0.38;
Dispersion −0.30; Bond −0.25. None significant -> the two-body energy-decomposition
terms do NOT strongly predict the exchange energy either.
