# U11-S30 pilot — representative solvation cluster via mixture MD

Script: md_extract_cluster.py. Protocol: DMSO–water x=0.5, 216 molecules,
openff-2.1.0 + NAGL AM1-BCC, 30 ps equilibration, sample every 2 ps over 10
frames; pick the DMSO molecule with the most water H-bonds and take all
molecules with any atom within 4.5 Å of that DMSO oxygen.

Best frame: central DMSO index 8, **2 water H-bonds**; cluster = **4 DMSO + 4 water =
52 atoms**.

Outputs:
- U11_S30_CLUSTER_dmso_water_x0.5.xyz (52 atoms)
- U11_S30_CLUSTER_dmso_water_x0.5.json (meta)

Caveat: single snapshot, not optimised, from the under-structured fixed-charge
mixture (see S25 note); candidate cluster only, no energies computed.
