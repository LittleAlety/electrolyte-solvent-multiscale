#!/usr/bin/env python3
"""CFM07 partition robustness: compare three independent real-space partitions of the spin density
for the CN=4 states:
  P1 nearest-atom Voronoi (Li vs all solvent atoms)
  P2 covalent-radius basins: point belongs to an atom if within 1.2 * covalent radius (Li 1.28 A)
  P3 disjoint spherical shells around Li (2 / 3 / 4 A) reported separately
If P1 and P2 agree within a few percent the "Li vs solvent" space assignment is robust; a large gap
means the diffuse density lies outside all atomic basins (interstitial) and no partition can call it
atom-centred.

Covalent radii (Cordero 2008): Li 1.28, O 0.66, C 0.76, H 0.31 (Angstrom).
"""
from __future__ import annotations
import csv
import importlib.util
import json
from pathlib import Path

import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"
BOHR = 0.529177210903
RCOV = {3: 1.28, 8: 0.66, 6: 0.76, 1: 0.31}

_spec = importlib.util.spec_from_file_location("cda", REPO / "scripts/uer_v1.1/cfm_density_analysis.py")
cda = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(cda)

CASES = [("n1_CN2_vertical", "cfm04_n1cn2_radical_dens"), ("n2_CN3_vertical", "cfm04_cn3_radical_dens"),
         ("n2_CN4_vertical", "cfm04_cn4_radical_dens"), ("n2_CN4_relaxed", "cfm05_cn4_radical_at_redgeom")]


def analyse(d):
    c = cda.read_cube(RES / d / "spindens.cube"); dV = cda.grid_volume(c)
    spin = np.asarray(c["data"], float); tot = float(spin.sum() * dV)
    nx, ny, nz = c["dims"]; o = c["origin"]; a = c["axes"]
    X = o[0] + np.arange(nx) * a[0][0]; Y = o[1] + np.arange(ny) * a[1][1]; Z = o[2] + np.arange(nz) * a[2][2]
    XX, YY, ZZ = np.meshgrid(X, Y, Z, indexing="ij")
    li = next(at for at in c["atoms"] if at["Z"] == 3)
    lp = np.array(li["pos_bohr"]); r_li = np.sqrt((XX - lp[0]) ** 2 + (YY - lp[1]) ** 2 + (ZZ - lp[2]) ** 2)
    # P2 covalent basins
    in_li_basin = r_li <= (1.2 * RCOV[3] / BOHR)
    in_any_basin = np.zeros(XX.shape, dtype=bool)
    for at in c["atoms"]:
        p = np.array(at["pos_bohr"]); rr = RCOV.get(at["Z"], 0.7) * 1.2 / BOHR
        dist = (XX - p[0]) ** 2 + (YY - p[1]) ** 2 + (ZZ - p[2]) ** 2
        in_any_basin |= (dist <= rr * rr)
    # P1 voronoi
    is_li_v, _ = cda.partition_fragments(c)
    li_v = float(spin[is_li_v].sum() * dV) / tot
    li_b = float(spin[in_li_basin].sum() * dV) / tot
    interstitial = float(spin[~in_any_basin].sum() * dV) / tot
    shells = {}
    for r in (1.5, 2.0, 2.5, 3.0, 4.0, 5.0):
        shells[str(r)] = round(float(spin[r_li <= r / BOHR].sum() * dV) / tot, 4)
    return {"voronoi_li": round(li_v, 4), "covalent_basin_li": round(li_b, 4),
            "interstitial_fraction": round(interstitial, 4), "shells_cumulative": shells,
            "delta_voronoi_minus_covalent": round(li_v - li_b, 4)}


def main():
    rows = []
    for key, d in CASES:
        r = analyse(d)
        rows.append({"state_key": key, **r})
        print(key, r)
    with open(DOCS / "PARTITION_ROBUSTNESS.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["state_key", "voronoi_li_fraction", "covalent_basin_li_fraction", "interstitial_fraction",
                    "shell_1.5A", "shell_2A", "shell_2.5A", "shell_3A", "shell_4A", "shell_5A", "delta_voronoi_minus_covalent"])
        for r in rows:
            s = r["shells_cumulative"]
            w.writerow([r["state_key"], r["voronoi_li"], r["covalent_basin_li"], r["interstitial_fraction"],
                        s["1.5"], s["2.0"], s["2.5"], s["3.0"], s["4.0"], s["5.0"], r["delta_voronoi_minus_covalent"]])
    (EV / "CFM_PARTITION_ROBUSTNESS.json").write_text(json.dumps({"schema": "uer.cfm.partition_robustness/1.0",
        "purpose": "CFM07: check whether 'Li vs solvent' real-space assignment of spin density is partition-robust",
        "partition_definitions": {"P1_voronoi": "nearest nucleus", "P2_covalent_basin": "within 1.2 x covalent radius of an atom (Cordero radii)",
                                  "P3_shells": "cumulative spherical shells around Li"},
        "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
    print("written PARTITION_ROBUSTNESS.csv + CFM_PARTITION_ROBUSTNESS.json")


if __name__ == "__main__":
    main()
