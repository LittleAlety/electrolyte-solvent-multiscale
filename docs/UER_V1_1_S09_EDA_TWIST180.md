# U11-S09 pilot — H-bonded vs non-H-bonded (twist 180 deg) conformer via EDA-NOCV

Same dimers, EDA-NOCV at the optimised geometry vs the 180 deg-twisted geometry
from the S06 scan (r2SCAN-3c, BSSE corrected, kcal/mol).

| dimer | state | Bond | Electrostatic | Pauli | ΔE⁰(XC) | Orbital | Dispersion |
|---|---|---:|---:|---:|---:|---:|---:|
| dmso–water | optimised | −9.84 | −15.51 | +23.12 | −11.09 | −6.95 | −0.52 |
| dmso–water | twist 180° | +15.29 | −0.18 | +34.13 | −14.92 | −4.14 | −0.53 |
| formamide–formamide | optimised | −15.37 | −24.43 | +35.13 | −14.16 | −12.73 | −0.65 |
| formamide–formamide | twist 180° | +33.11 | +2.30 | +60.31 | −21.80 | −8.50 | −0.67 |

Changes on twisting to 180° (twist − optimised):
- dmso–water: ΔBond +25.13; ΔElectrostatic +15.33; ΔPauli +11.01; ΔXC −3.83;
  ΔOrbital +2.81; ΔDispersion −0.01
- formamide–formamide: ΔBond +48.48; ΔElectrostatic +26.73; ΔPauli +25.18;
  ΔXC −7.64; ΔOrbital +4.23; ΔDispersion −0.02

ΔBond matches the S06 twist barrier (24.91 / 48.32 kcal/mol) to 0.2-0.9 kcal/mol
(EDA is BSSE-corrected, the scan is not) — consistency check passed.

Reading: breaking the H-bond by twisting is mostly LOSS OF ELECTROSTATIC
ATTRACTION plus INCREASED PAULI REPULSION, partly offset by more negative XC.
Dispersion is unchanged (~0).
