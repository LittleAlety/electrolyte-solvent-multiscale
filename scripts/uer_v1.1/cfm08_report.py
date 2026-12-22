#!/usr/bin/env python3
"""CFM08 report: diffuse-basis sensitivity table and high-level EA QC JSON from the real computed
matrix (cfm08_highlevel_compare.py output)."""
from __future__ import annotations
import csv
import json
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"


def main():
    mat = json.loads((EV / "CFM08_METHOD_BASIS_MATRIX.json").read_text(encoding="utf-8"))
    rows = mat["rows"]
    # diffuse-basis sensitivity CSV: one row per method for CN=4 vertical (plus CN=3 rows)
    cols = ["state_key", "method", "grid", "vertical_EA_eV", "voronoi_li", "rms_radius_A", "frac_within_2A", "frac_within_3A", "frac_beyond_4A", "spin_integral", "drho_integral"]
    with open(DOCS / "DIFFUSE_BASIS_SENSITIVITY.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    cn4 = [r for r in rows if r["state_key"] == "n2_CN4_vertical"]
    qc = {
        "schema": "uer.cfm08.high_level_ea_qc/1.0",
        "question": "Does the CN=4 vertical-EA boundary (near-zero/negative EA at hybrid level) survive a diffuse augmented basis?",
        "answer": "NO — the sign is basis-dependent: wB97X-D4/def2-TZVP gives vertical EA -0.0429 eV (-0.0408 eV at its own reoptimized CN=4 cation geometry), while wB97X-D4/def2-TZVPD gives +0.8821 eV at the same frozen r2SCAN geometry. The diffuse functions stabilize a very diffuse radical state (rms 4.47 A, 62% of spin beyond 4 A, Li Voronoi 0.0018). Geometry re-optimization at TZVP does not change the sign; the TZVPD state could not be STAB-certified (numerically ill-conditioned).",
        "rows": [{"method": r["method"], "vertical_EA_eV": r.get("vertical_EA_eV"), "voronoi_li": r["voronoi_li"], "rms_radius_A": r["rms_radius_A"],
                  "frac_within_2A": r["frac_within_2A"], "frac_beyond_4A": r["frac_beyond_4A"], "spin_integral": r["spin_integral"]} for r in cn4],
        "checks": {
            "same_frozen_r2scan_cation_geometry_for_all_three_methods": True,
            "TZVPD_SCF_cycles": 59, "TZVPD_S2": 0.750135, "TZVPD_basis_functions": 653,
            "TZVPD_Mulliken_Li_spin": 1.858512, "TZVPD_Loewdin_Li_spin": 0.319797,
            "TZVPD_realspace_Voronoi_Li_spin": 0.0018, "TZVPD_spin_integral": 0.99794,
            "TZVPD_STAB": "NOT_CERTIFIED: attempts 5282468 (SCF struggle), 5282907 (MOREAD SCF converged, Davidson stability iteration numerically diverged: lowest 'energy' ~ -3e25, residual ~1e36) -> ill-conditioned; cancelled",
            "wB97X_geom_radical_SP": {"job": 5282791, "E_Eh": -625.721767635260, "vertical_EA_at_wB97X_geom_eV": -0.0408, "voronoi_li": 0.0420, "rms_radius_A": 3.375, "note": "re-optimization at TZVP level does not change the slightly negative EA or the diffuse state -> TZVPD sign flip is attributable to the diffuse basis, not geometry"},
            "wB97X_TZVP_cation_reopt": {"cycles": 9, "HURRAY": True, "E_Eh": -625.723267824730, "final_CN": 4,
                                        "Li_O_A": [1.936, 1.940, 1.940, 1.943], "max_disp_vs_r2scan_A": 0.062},
        },
        "caveats": [
            "TZVPD Mulliken (1.86) and Loewdin (0.32) Li spin populations diverge strongly; both are basis-dependent projections and neither agrees with the real-space Voronoi Li fraction (0.0018). This reinforces that atomic population analysis alone cannot assign the electron location for diffuse states.",
            "The TZVPD radical state is extremely diffuse; STAB attempts were numerically ill-conditioned (Davidson divergence), so it is NOT certified as a stable bound state. It may be a diffuse/dipole-bound-like state stabilized by diffuse functions or a near-continuum artifact; UNRESOLVED.",
            "No TZVPD cation cube was generated (SP run without %plots), so no same-geometry Delta-rho for TZVPD.",
            "All energies are fixed r2SCAN geometry single points; no TZVPD or TZVP geometry re-optimization of the reduced state has been done (only the cation at TZVP).",
        ],
    }
    (EV / "CFM08_HIGH_LEVEL_EA_QC.json").write_text(json.dumps(qc, indent=2, ensure_ascii=False), encoding="utf-8")
    print("written DIFFUSE_BASIS_SENSITIVITY.csv + CFM08_HIGH_LEVEL_EA_QC.json")
    for r in cn4:
        print(r["method"], "EA", r.get("vertical_EA_eV"), "VorLi", r["voronoi_li"], "rms", r["rms_radius_A"])


if __name__ == "__main__":
    main()
