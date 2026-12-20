# U11-S28 synthesis — environment-dependent electronic response (pilot evidence collected)

Evidence already computed in S01-S05, S12, S16, S29 (r2SCAN-3c, rigid fragments):

| observable | change with environment / cluster | source |
|---|---|---|
| polarizability non-additivity Δα | 16/16 trimer compositions negative; Δα_iso −0.12 to −1.25 a.u. | U11_S12_THREE_BODY_POLARIZABILITY.json |
| dipole non-additivity Δμ | 4 AAB trimers: 0.054–0.112 D | U11_C09_TRIMER_DIPOLE_NONADDITIVITY.json |
| vertical ionization energy (water) | monomer 12.469 -> dimer 10.979 -> tetramer 10.187 eV | U11_S29_IONIZATION_PILOT.json |
| polarizability anisotropy with conformer (EG) | 3.6–6.4 a.u. while α_iso varies 0.13% | U11_S05_CONFORMER_RESPONSE.json |
| monomer α_iso / anisotropy | 8.6 (water) to 49 (DMSO) a.u.; anisotropy 1.6–21 | U11_S01_S02_MONOMER_RESPONSE.json |
| quadrupole | principal values −3.2 to −27 a.u. | U11_S04_QUADRUPOLE_MONOMERS.json |

Reading: the environment (H-bonding / cluster) changes the ELECTRONIC response
of a solvent molecule measurably: polarizability is reduced non-additively,
the dipole is shifted by ~0.05–0.1 D, and the vertical ionization energy drops
by ~2.3 eV from monomer to tetramer. Scalar α is robust to conformer but the
anisotropy is not.

Limits: every number is from rigid fragments at a few geometries, r2SCAN-3c only;
no liquid ensemble sampling; S28 stays partial (no full distribution of
environment-dependent response).
