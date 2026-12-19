# U11-S12 pilot — three-body polarizability non-additivity (r2SCAN-3c Polar)

Smoke test: `Polar` keyword on the water fragment (job polar_test_water) →
ORCA terminated normally, static polarizability tensor printed
(isotropic 8.576 a.u. for that rigid-cut water). So r2SCAN-3c supports the
static dipole-dipole polarizability.

Design: for an AAB trimer compute the tensor for ABC, 3 dimers, 3 monomers at
the SAME geometry (optimised trimer + rigid cuts), then
  Δα = α_ABC − Σ_pairs α_ij + Σ_i α_i      (tensor, 3x3)
reported as isotropic part and anisotropy.

Submitted: dmso–water AAB and formamide–DMF AAB (7 jobs each, 14 total).
