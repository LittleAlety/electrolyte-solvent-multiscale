# U11-S25 pilot — H-bond network / water-cluster distribution in DMSO-water

Script: md_mixture_hbond.py (same openff-2.1.0 + NAGL AM1-BCC mixture build).
Donor = water O-H; acceptor = any O (water or DMSO). Criterion: O···O<3.6 Å,
H···O<2.5 Å, O-H···O angle >150°. Union-find over water-water H-bonds gives
water cluster sizes.

| composition | water-water HB / water | water->DMSO HB / water | water in size-1 clusters |
|---|---:|---:|---:|
| x_DMSO=0.5 (108 water, 80 ps) | 0.531 | 0.501 | 0.308 |
| x_DMSO=0.05 (205 water, 60 ps) | 0.294 | 0.028 | 0.567 |

At x=0.5 the water-water H-bond graph spans clusters up to ~30 molecules;
water->DMSO H-bonds are comparable to water-water. At x=0.05 the network is
more fragmented.

CAVEAT (important): the pure-water baseline with the SAME force field gives
only ~0.19-0.66 H-bonds per water (expected ~1.8) and nearest O-O ~2.97 Å
(instead of ~2.8 Å) -> this fixed-charge water model is under-structured.
Therefore the absolute H-bond counts / cluster sizes are not quantitative;
the x=0.05 vs x=0.5 ordering is also counter-intuitive (0.29 vs 0.53) and may
be an artefact. Pilot, qualitative only.
