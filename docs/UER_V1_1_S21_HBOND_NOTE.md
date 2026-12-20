# U11-S21 pilot — hydrogen-bond population and continuous lifetime (3 solvents)

Protocol: 216 molecules, openff-2.1.0 + NAGL AM1-BCC, NVT 298.15 K, 30 ps
equil + 120 ps prod, sampled every 80 fs. Criterion: D–H···A with
d(D···A) < 3.6 Å, d(H···A) < 2.5 Å, angle D–H···A > 150°. For methanol/ethanol
D = O (O–H donors), for formamide D = N (N–H donors), acceptor always O.

| solvent | donor | H-bonds / molecule | mean continuous lifetime (ps) | median | p90 |
|---|---|---:|---:|---:|---:|
| methanol | O–H | 0.292 | 0.466 | 0.24 | 1.12 |
| ethanol | O–H | 0.530 | 0.645 | 0.40 | 1.60 |
| formamide | N–H | 0.463 | 0.212 | 0.16 | 0.48 |
| ethylene glycol | O–H (2) | 1.037 | 0.443 | 0.24 | 1.04 |

Caveats: the absolute populations are much lower than expected for real
methanol/ethanol/formamide (≈1–2 H-bonds per molecule) → the fixed-charge
model and/or the strict angle cutoff underestimate H-bonding; lifetimes are
continuous (uninterrupted) run lengths and do not separate recrossing or
hydrogen exchange. Pilot/qualitative only.

## Pure-water baseline (added round 96/115)

Same criterion, 216 water molecules (md_hbond_lifetime.py --solvent water, 100 ps):
mean **0.187 H-bonds per molecule** (n_hbonds/frame 20.1), mean continuous lifetime
0.28 ps. Expected for real water ~1.8 per molecule → the fixed-charge water model
is strongly under-structured under this criterion. Caveat applies to all S21
numbers (qualitative only).
