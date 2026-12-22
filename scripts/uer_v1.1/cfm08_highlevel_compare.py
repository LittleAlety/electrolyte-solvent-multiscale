#!/usr/bin/env python3
"""CFM08 stage-1 analysis: compare real-space spin-density metrics of the n=2 vertical states
between r2SCAN-3c/SMD and wB97X-D4/def2-TZVP at the same (frozen r2SCAN) geometry.
Answers: is the CN=4 'diffuse' character method-robust, or an r2SCAN artifact?"""
from __future__ import annotations
import csv
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"
BOHR = 0.529177210903
_spec = importlib.util.spec_from_file_location("cda", REPO / "scripts/uer_v1.1/cfm_density_analysis.py")
cda = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(cda)

CASES = [
    ("n2_CN3_vertical", "r2SCAN-3c/SMD", "cfm04_cn3_radical_dens", "cfm04_cn3_cation_dens", "wB97X-D4/def2-TZVP", "cfm08_cn3v_wb97x_radical_dens", "cfm08_cn3v_wb97x_cation_dens"),
    ("n2_CN4_vertical", "r2SCAN-3c/SMD", "cfm04_cn4_radical_dens", "cfm04_cn4_cation_dens", "wB97X-D4/def2-TZVP", "cfm08_cn4v_wb97x_radical_dens", "cfm08_cn4v_wb97x_cation_dens"),
]


def metrics(rdir, cdir):
    sp = cda.read_cube(RES / rdir / "spindens.cube"); dV = cda.grid_volume(sp)
    spin = np.asarray(sp["data"], float); tot = float(spin.sum() * dV)
    is_li, r = cda.partition_fragments(sp); r = np.asarray(r, float)
    m = {"grid": sp["dims"][0], "spin_integral": round(tot, 5),
         "voronoi_li": round(float(spin[is_li].sum() * dV) / tot, 4),
         "rms_radius_A": round(math.sqrt(float((spin * r * r).sum() * dV) / tot) * BOHR, 3),
         "frac_within_2A": round(float(spin[r <= 2.0 / BOHR].sum() * dV) / tot, 4),
         "frac_within_3A": round(float(spin[r <= 3.0 / BOHR].sum() * dV) / tot, 4),
         "frac_beyond_4A": round(float(spin[r > 4.0 / BOHR].sum() * dV) / tot, 4)}
    if cdir and (RES / cdir / "eldens.cube").exists():
        c = cda.read_cube(RES / cdir / "eldens.cube"); rad = cda.read_cube(RES / rdir / "eldens.cube")
        ok, why = cda.same_grid(c, rad)
        m["drho_grid_identical"] = bool(ok)
        if ok:
            dr = np.asarray(rad["data"], float) - np.asarray(c["data"], float)
            m["drho_integral"] = round(float(dr.sum() * dV), 5)
            m["drho_error"] = round(float(dr.sum() * dV) - 1.0, 6)
    return m


def main():
    rows = []
    for key, m1, r1, c1, m2, r2, c2 in CASES:
        a = metrics(r1, c1); b = metrics(r2, c2) if (RES / r2 / "spindens.cube").exists() else None
        rows.append({"state_key": key, "method": m1, **a})
        if b:
            rows.append({"state_key": key, "method": m2, **b})
    with open(DOCS / "ELECTRON_STATE_METHOD_BASIS_MATRIX.csv", "w", encoding="utf-8", newline="") as f:
        cols = ["state_key", "method", "grid", "spin_integral", "voronoi_li", "rms_radius_A", "frac_within_2A", "frac_within_3A", "frac_beyond_4A"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    out = {"schema": "uer.cfm08.method_basis_matrix/1.0",
           "purpose": "CFM08 stage-1: real-space spin-density metrics at frozen r2SCAN geometry, r2SCAN-3c/SMD vs wB97X-D4/def2-TZVP",
           "rows": rows}
    (EV / "CFM08_METHOD_BASIS_MATRIX.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in rows:
        print(f"{r['state_key']:18s} {r['method']:22s} spin={r['spin_integral']} VorLi={r['voronoi_li']} rms={r['rms_radius_A']} <2A={r['frac_within_2A']} >4A={r['frac_beyond_4A']} drho={r.get('drho_integral')}")


if __name__ == "__main__":
    main()
