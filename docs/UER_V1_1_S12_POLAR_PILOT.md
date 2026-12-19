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

## First results (r2SCAN-3c Polar, rigid fragments from optimised trimer, AAB)

| system | alpha_iso(ABC) a.u. | Delta-alpha_iso (a.u.) | Delta-alpha anisotropy (a.u.) |
|---|---:|---:|---:|
| dmso-water AAB | 107.75 | **-0.950** | 1.954 |
| formamide-DMF AAB | 102.17 | **-1.205** | 2.166 |

Both Delta-alpha_iso are negative (polarizability reduced relative to the additive
fragment sum). Ethanol-formamide and EG-formamide AAB Polar jobs submitted.

## ALL FOUR AAB (round 52)

| system | dalpha_iso (a.u.) | anisotropy (a.u.) | E3 (kcal/mol) | dev |
|---|---:|---:|---:|---:|
| formamide-DMF | **-1.205** | 2.166 | -0.600 | 14.91 |
| dmso-water | -0.950 | 1.954 | -0.930 | 6.56 |
| ethanol-formamide | -0.829 | 1.761 | -3.716 | 2.41 |
| ethylene_glycol-formamide | -0.629 | 1.678 | -2.477 | 3.57 |

All four Delta-alpha_iso are negative. Descriptive correlations (n=4, AAB):
- |Delta-alpha| vs |E3|: Spearman rho = **-0.8** (p=0.2) -> energy and response
  non-additivity are NOT the same quantity (H-U11-10 direction).
- |Delta-alpha| vs dev: rho = +0.8 (p=0.2)
- |E3| vs dev: rho = -1.0 (p=0.0)
Signs opposite and n=4 only -> suggestive at best, no claim.

## AAA results (round 54) — 8 compositions total (AAB + AAA)

| system | AAB dalpha_iso | AAA dalpha_iso | AAB anisotropy | AAA anisotropy |
|---|---:|---:|---:|---:|
| dmso-water | -0.950 | -1.251 | 1.954 | 2.900 |
| formamide-DMF | -1.205 | -1.007 | 2.166 | 1.774 |
| ethanol-formamide | -0.829 | -0.687 | 1.761 | 1.443 |
| ethylene_glycol-formamide | -0.629 | -1.164 | 1.678 | 2.441 |

All negative. AAB vs AAA ordering differs (EG jumps from smallest |dalpha| to large).
Correlations (descriptive): AAB |dalpha| vs |E3| rho=-0.8; AAA +0.2; pooled +0.5 (n=8).
|dalpha| vs dev: AAB +0.8, AAA +0.4.

## ABB results (round 55) — 12 compositions (AAB, AAA, ABB)

ABB dalpha_iso (a.u.): dmso-water -0.584, formamide-DMF -1.078,
ethanol-formamide -0.741, EG-formamide -0.908. All negative again.

Summary of |dalpha_iso| across the three compositions:
| system | AAB | AAA | ABB |
|---|---:|---:|---:|
| dmso-water | 0.950 | 1.251 | 0.584 |
| formamide-DMF | 1.205 | 1.007 | 1.078 |
| ethanol-formamide | 0.829 | 0.687 | 0.741 |
| EG-formamide | 0.629 | 1.164 | 0.908 |

Correlations (descriptive, n=4 per composition):
- |dalpha| vs |E3|: AAB -0.8, AAA +0.2, ABB (to fill from JSON), pooled (12) see JSON.
- all signs remain mixed -> no consistent relation between energy and response non-additivity.

## BBB results (round 56) — 16/16 compositions COMPLETE

BBB dalpha_iso (a.u.): dmso-water -0.117 (very small), formamide-DMF -1.184,
ethanol-formamide -1.010, EG-formamide -1.029. All 16 compositions negative.

Full table of dalpha_iso (a.u.):
| system | AAB | AAA | ABB | BBB |
|---|---:|---:|---:|---:|
| dmso-water | -0.950 | -1.251 | -0.584 | -0.117 |
| formamide-DMF | -1.205 | -1.007 | -1.078 | -1.184 |
| ethanol-formamide | -0.829 | -0.687 | -0.741 | -1.010 |
| EG-formamide | -0.629 | -1.164 | -0.908 | -1.029 |

All 16 negative; dmso-water BBB is nearly zero (0.12). Correlations see
U11_S12_S16_ANALYSIS.json.
