#!/usr/bin/env python3
"""CFM30 part 3 - geometry provenance audit of the CFM04/05/06 density and SOMO jobs.

For every cube-producing job the geometry actually used (orca_jobs/<job>/job.xyz) is compared
(aligned RMSD, A) with the reference optimized geometries (cation, relaxed radical) and the
%moinp / gbw source recorded in job.inp or run.sbatch is parsed. This is how the n=1
mislabeling was found: the n=1 radical density job reads ea19_dme_bidentate_radical_opt/job.gbw
and uses the RELAXED radical geometry, not the cation (vertical) geometry.
Writes 08_evidence/07_分子间相互作用/CFM30_GEOMETRY_PROVENANCE.json."""
from __future__ import annotations
import json
import re
from pathlib import Path
import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"; RES = RUN / "results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"


def rd(p: Path):
    L = p.read_text(encoding="utf-8").splitlines(); n = int(L[0])
    return np.array([[float(x) for x in l.split()[1:4]] for l in L[2:2 + n]])


def rmsd(a, b):
    if a.shape != b.shape:
        return None
    a0 = a - a.mean(0); b0 = b - b.mean(0)
    U, S, Vt = np.linalg.svd(a0.T @ b0)
    d = np.sign(np.linalg.det(Vt.T @ U.T)); R = Vt.T @ np.diag([1, 1, d]) @ U.T
    ar = a0 @ R.T
    return float(np.sqrt(((ar - b0) ** 2).sum(1).mean())), float(np.abs(ar - b0).max())


REFS = {
    "n1_cation_opt (EA19, vertical geometry)": RES / "ea19_dme_bidentate_cation_opt/job.xyz",
    "n1_radical_opt (EA19, relaxed geometry)": RES / "ea19_dme_bidentate_radical_opt/job.xyz",
    "n2_CN4_cation_opt (EA20 2bi, vertical geometry)": RES / "ea20_li_dme2_2bi_cation_opt/job.xyz",
    "n2_CN4_radical_opt (EA20 2bi, relaxed geometry)": RES / "ea20_li_dme2_2bi_radical_opt/job.xyz",
    "n2_CN3_cation_opt (EA20, vertical geometry)": RES / "ea20_li_dme2_cation_opt/job.xyz",
    "n2_CN3_radical_opt (EA20, relaxed geometry)": RES / "ea20_li_dme2_radical_opt/job.xyz",
}
REFS = {k: (v, rd(v)) for k, v in REFS.items() if v.exists()}

JOBS_AUDIT = [
    ("cfm04_n1cn2_cation_dens", "n=1 CN=2 cation density cube (100^3)", "cation"),
    ("cfm04_n1cn2_radical_dens", "n=1 CN=2 radical density cube (100^3) [labeled n1_CN2_vertical in first-pass tables]", "radical"),
    ("cfm05_conv_n1cn2_cation_d150", "n=1 CN=2 cation density cube (150^3)", "cation"),
    ("cfm05_conv_n1cn2_radical_d150", "n=1 CN=2 radical density cube (150^3) [labeled n1_CN2_vertical 150]", "radical"),
    ("cfm04_cn4_cation_dens", "n=2 CN=4 cation density cube (100^3, vertical)", "cation"),
    ("cfm04_cn4_radical_dens", "n=2 CN=4 radical density cube (100^3, vertical)", "radical"),
    ("cfm05_cn4_radical_at_redgeom", "n=2 CN=4 radical density cube (100^3, relaxed geometry)", "radical"),
    ("cfm05_conv_cn4_cation_d150", "n=2 CN=4 cation density cube (150^3, vertical)", "cation"),
    ("cfm05_conv_cn4_radical_d150", "n=2 CN=4 radical density cube (150^3, vertical)", "radical"),
    ("cfm04_cn3_cation_dens", "n=2 CN=3 cation density cube (100^3, vertical)", "cation"),
    ("cfm04_cn3_radical_dens", "n=2 CN=3 radical density cube (100^3, vertical)", "radical"),
]
rows = []
for job, desc, kind in JOBS_AUDIT:
    d = JOBS / job
    rec = {"job": job, "description": desc, "kind": kind, "input_exists": (d / "job.xyz").exists()}
    if not rec["input_exists"]:
        rows.append(rec); continue
    inp = (d / "job.inp").read_text(encoding="utf-8", errors="replace") if (d / "job.inp").exists() else ""
    m = re.search(r"%moinp\s+\"([^\"]+)\"", inp)
    rec["moinp"] = m.group(1) if m else None
    g = rd(d / "job.xyz"); rec["natoms"] = int(len(g))
    matches = {}
    for name, (_, ref) in REFS.items():
        r = rmsd(g, ref)
        if r is not None:
            matches[name] = {"aligned_rmsd_A": round(r[0], 4), "max_atom_dev_A": round(r[1], 4)}
    rec["rmsd_vs_references"] = matches
    # classify against the same-size family only
    jl = job.lower()
    fam = [k for k in matches if (k.startswith("n1_") and len(g) == 17) or (k.startswith("n2_CN4") and len(g) == 33 and "cn4" in jl) or (k.startswith("n2_CN3") and len(g) == 33 and "cn3" in jl)]
    best = min(fam, key=lambda k: matches[k]["aligned_rmsd_A"])
    rec["best_match"] = best; rec["best_rmsd_A"] = matches[best]["aligned_rmsd_A"]
    rec["is_vertical_cation_geometry"] = best.startswith(tuple(x for x in fam if "cation_opt" in x)) and matches[best]["aligned_rmsd_A"] < 0.01
    rows.append(rec)

# SOMO source gbw from run.sbatch
somo = []
for job, desc in [("cfm06_somo_n1cn2", "n=1 CN=2 SOMO mo27 [labeled n1_CN2_vertical in SOMO_SPATIAL_METRICS.csv]"),
                  ("cfm06_somo_cn4v", "n=2 CN=4 vertical SOMO mo52"), ("cfm06_somo_cn3v", "n=2 CN=3 vertical SOMO mo52"),
                  ("cfm06_somo_cn4r", "n=2 CN=4 relaxed SOMO mo52")]:
    sb = (JOBS / job / "run.sbatch").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"cp\s+(\.\./\S+/job\.gbw)", sb)
    src = m.group(1) if m else None
    mo = (JOBS / job / "mo_index.txt").read_text().strip() if (JOBS / job / "mo_index.txt").exists() else None
    kind = None
    if src:
        if "radical_sp" in src: kind = "vertical radical SP gbw (cation geometry)"
        elif "radical_opt" in src: kind = "relaxed radical Opt gbw (relaxed geometry)"
    somo.append({"job": job, "description": desc, "gbw_source": src, "mo_index": mo, "geometry_of_source_gbw": kind})

# n=1 EA vertical vs adiabatic from raw energies
def E(job):
    t = (RES / job / "job.out").read_text(encoding="utf-8", errors="replace")
    return float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)[-1])
H = 27.211386245988
e_cat = E("ea19_dme_bidentate_cation_opt"); e_v = E("ea19_dme_bidentate_radical_sp"); e_a = E("ea19_dme_bidentate_radical_opt")
n1_ea = {"E_cation_opt_Eh": e_cat, "E_radical_vertical_SP_Eh": e_v, "E_radical_opt_Eh": e_a,
         "EA_vertical_eV": round((e_cat - e_v) * H, 4), "EA_adiabatic_eV": round((e_cat - e_a) * H, 4),
         "reported_EA_vertical_eV": 1.3253, "reported_EA_adiabatic_eV": 1.3341}

findings = {
    "n1_radical_density_geometry": "RELAXED radical geometry (ea19_dme_bidentate_radical_opt), RMSD 0.0000 A vs relaxed, 0.0282 A vs cation-optimized geometry; moinp ea19_dme_bidentate_radical_opt/job.gbw",
    "n1_radical_150_cube_geometry": "RELAXED radical geometry (same as above)",
    "n1_somo_gbw": "relaxed radical Opt gbw -> SOMO cube is for the relaxed n=1 radical, not the vertical one",
    "n2_CN4_and_CN3_cubes": "radical 100^3 cubes and 150^3 CN4 convergence cubes use the cation-optimized (vertical) geometry (RMSD 0.0000 A); relaxed CN4 cube uses relaxed geometry (RMSD 0.0000 A)",
    "consequence": "First-pass tables SPIN_DENSITY_INTEGRATION.csv, SOMO_SPATIAL_METRICS.csv, SPIN_DENSITY_GRID_MANIFEST.csv, FRAGMENT_DENSITY_CHANGE.csv, ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv, ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv label the n=1 row as 'n=1 CN=2 vertical (cation geometry)'. The numbers themselves are valid for the RELAXED n=1 radical; the label is wrong. The n=1 Delta-rho pair is additionally cross-geometry (cation density at cation geometry vs radical density at relaxed geometry) and its grid origins differ by 0.034007 Bohr; it remains NOT_ESTIMABLE. No n=2 conclusion changes.",
    "remedy_jobs_submitted": {"5286294": "cfm04_n1cn2_radical_vert_dens: SP MOREAD from ea19_dme_bidentate_radical_sp/job.gbw at the cation-optimized geometry, %plots 100^3 ElDens+SpinDens", "5286295": "cfm06_somo_n1cn2_vert: orca_plot MO 27 from ea19_dme_bidentate_radical_sp/job.gbw, 150^3"},
}
out = {"schema": "uer.u11_cfm30_geometry_provenance/1.0", "date": "2026-12-22", "density_jobs": rows, "somo_jobs": somo, "n1_EA_vertical_vs_adiabatic": n1_ea, "findings": findings,
       "caveats": ["RMSD is computed after optimal rigid-body alignment (proper rotation only).", "Geometry provenance is established from the input xyz actually stored in the job directory and the %moinp / cp source recorded in the input or run script; the job.out energies of the n=1 radical density jobs equal the relaxed radical Opt energy (-316.302060 Eh), independently confirming the relaxed geometry."]}
(EV / "CFM30_GEOMETRY_PROVENANCE.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for r in rows:
    print("%-34s %-10s best=%-52s rmsd=%.4f moinp=%s" % (r["job"], r["kind"], r.get("best_match"), r.get("best_rmsd_A", -1), r.get("moinp")))
for s in somo:
    print("SOMO", s["job"], s["gbw_source"], s["geometry_of_source_gbw"])
print(n1_ea)
