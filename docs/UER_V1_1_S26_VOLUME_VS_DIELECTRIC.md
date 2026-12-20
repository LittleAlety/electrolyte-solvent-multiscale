# S26 (partial) — volume change vs dielectric non-ideality, n-propanol + formamide

Data: BR02 densities (293.15 K) -> V^E; eps from Table 1. Two volume-fraction
conventions: phi_pureV (V_i=M_i/rho_i) vs phi_actual (V_mix=M/rho from measured density).

| quantity | value |
|---|---:|
| mean abs dev (pure-volume fractions) | 11.569 |
| mean abs dev (actual mixture volume) | 9.966 |
| mean abs **volume effect** | **1.603** |
| **fraction of dev explained by volume** | **13.9 %** |
| max |V^E| | 4.733 cm3/mol |

Correlations across the 11 compositions: |V^E| vs |dev| rho=+0.817 (p=0.002);
|V^E| vs |volume effect| rho=+0.597 (p=0.053).

Reading: mixing contraction is real and co-varies with the dielectric deviation,
but it accounts for only ~14 % of the non-ideality; ~86 % is non-volumetric
(chemical/dipolar/H-bonding) — consistent with the failure of endpoint-only L0.
Caveat: V^E recomputed from reported densities (the paper's Table 4 V^E is
internally inconsistent, see QC audit); mixing enthalpy NOT inferred from density
(remains resource-blocked as instructed).
