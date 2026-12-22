#!/usr/bin/env python3
"""Recompute the TRUE vertical n=1 CN=2 bidentate radical spin density and SOMO metrics from the
redo cubes produced by jobs 5286294 (cfm04_n1cn2_radical_vert_dens, SP at the cation-optimized
geometry with MOREAD from ea19_dme_bidentate_radical_sp/job.gbw) and 5286295
(cfm06_somo_n1cn2_vert, orca_plot MO 27 from the same gbw).
Same independent cube parser/metrics as cfm30_independent_audit.py. Writes
08_evidence/07_分子间相互作用/CFM_N1_VERTICAL_REDO.json and compares with the RELAXED n=1 values."""
from __future__ import annotations
import json
import math
from pathlib import Path
import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"; JOBS = RUN / "orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
BOHR_A = 0.529177210903
H = 27.211386245988


def read_cube(path: Path):
    with open(path, "r") as f:
        f.readline(); f.readline()
        q = f.readline().split(); nat = int(q[0]); origin = np.array([float(x) for x in q[1:4]])
        dims = []; axes = []
        for _ in range(3):
            q = f.readline().split(); dims.append(int(q[0])); axes.append([float(x) for x in q[1:4]])
        atoms = []
        for _ in range(abs(nat)):
            q = f.readline().split(); atoms.append((int(float(q[0])), [float(x) for x in q[2:5]]))
        extra = f.readline().strip() if nat < 0 else None
        data = np.fromstring(f.read(), sep=" ", dtype=np.float64)
    nx, ny, nz = dims
    assert data.size == nx * ny * nz, (path, data.size, nx * ny * nz)
    return {"nat": nat, "origin": origin, "dims": tuple(dims), "axes": np.array(axes), "atoms": atoms, "extra": extra, "data": data.reshape(nx, ny, nz), "path": str(path)}


def metrics(cube, square=False, chunk=25):
    nx, ny, nz = cube["dims"]; ax = cube["axes"]; dv = abs(float(np.linalg.det(ax)))
    dens = cube["data"] ** 2 if square else cube["data"]
    integral = float(dens.sum() * dv)
    atoms = cube["atoms"]; li_i = [i for i, (z, _) in enumerate(atoms) if z == 3][0]
    li_pos = np.array(atoms[li_i][1]); apos = np.array([a[1] for a in atoms]); other = [i for i in range(len(atoms)) if i != li_i]
    r2_sum = f2 = f4 = vor_li = tot = pr_den = 0.0
    I = np.arange(nx, dtype=np.float64)[:, None, None]; J = np.arange(ny, dtype=np.float64)[None, :, None]; K = np.arange(nz, dtype=np.float64)[None, None, :]
    for s in range(0, nx, chunk):
        sl = slice(s, min(s + chunk, nx)); Ii = I[sl]; d = dens[sl]
        rx = cube["origin"][0] + ax[0, 0] * Ii + ax[1, 0] * J + ax[2, 0] * K
        ry = cube["origin"][1] + ax[0, 1] * Ii + ax[1, 1] * J + ax[2, 1] * K
        rz = cube["origin"][2] + ax[0, 2] * Ii + ax[1, 2] * J + ax[2, 2] * K
        rli2 = (rx - li_pos[0]) ** 2 + (ry - li_pos[1]) ** 2 + (rz - li_pos[2]) ** 2
        rli_A2 = rli2 * BOHR_A ** 2
        tot += float(d.sum()); r2_sum += float((d * rli_A2).sum()); f2 += float(d[rli_A2 <= 4.0].sum()); f4 += float(d[rli_A2 > 16.0].sum())
        if square:
            pr_den += float((d * d).sum())
        best = rli2.astype(np.float32).copy(); owner_li = np.ones(best.shape, dtype=bool)
        for ai in other:
            dz = ((rx - apos[ai, 0]) ** 2 + (ry - apos[ai, 1]) ** 2 + (rz - apos[ai, 2]) ** 2).astype(np.float32)
            closer = dz < best; best = np.where(closer, dz, best); owner_li &= ~closer
        vor_li += float(d[owner_li].sum())
    out = {"integral": integral, "dV_bohr3": dv, "li_position_bohr": [float(x) for x in li_pos], "voronoi_li_fraction": vor_li / tot,
           "rms_radius_A": math.sqrt(r2_sum / tot), "fraction_within_2A": f2 / tot, "fraction_beyond_4A": f4 / tot}
    if square:
        out["participation_ratio"] = 1.0 / (pr_den * dv)
    return out


def geom(path):
    L = Path(path).read_text().splitlines(); n = int(L[0])
    return np.array([[float(x) for x in l.split()[1:4]] for l in L[2:2 + n]])


# ---- spin density (vertical) ----
sp = read_cube(RES / "cfm04_n1cn2_radical_vert_dens/spindens.cube")
m_spin = metrics(sp)
# ---- electron density (vertical radical) ----
el = read_cube(RES / "cfm04_n1cn2_radical_vert_dens/eldens.cube")
m_el = metrics(el)
# ---- SOMO (vertical) ----
mo = read_cube(RES / "cfm06_somo_n1cn2_vert/job.mo27a.cube")
m_somo = metrics(mo, square=True)
# ---- geometry provenance of the redo cube: atoms in cube vs cation-optimized geometry ----
cat_geom = geom(RES / "ea19_dme_bidentate_cation_opt/job.xyz")
cube_pos = np.array([a[1] for a in sp["atoms"]]) * BOHR_A  # cube atom coordinates in Bohr -> A
# compare sorted by element order as written in cube (same atom order as input xyz)
max_dev_cat = float(np.abs(cube_pos - cat_geom).max()) if cube_pos.shape == cat_geom.shape else None
rad_opt_geom = geom(RES / "ea19_dme_bidentate_radical_opt/job.xyz")
max_dev_relaxed = float(np.abs(cube_pos - rad_opt_geom).max()) if cube_pos.shape == rad_opt_geom.shape else None

# ---- Delta-rho check: cation cube at cation geometry vs new radical cube at cation geometry ----
cat = read_cube(RES / "cfm04_n1cn2_cation_dens/eldens.cube")
same_dims = cat["dims"] == el["dims"]
odiff = float(np.abs(cat["origin"] - el["origin"]).max()); adiff = float(np.abs(cat["axes"] - el["axes"]).max())
same = bool(same_dims and odiff < 1e-9 and adiff < 1e-9 and len(cat["atoms"]) == len(el["atoms"]))
drho = None
drho_extra = {}
if same:
    dd = el["data"] - cat["data"]; dv = abs(float(np.linalg.det(el["axes"])))
    drho = float(dd.sum() * dv)
    # signed Voronoi-Li share, positive/negative electron counts and radial fractions of Delta-rho
    nx, ny, nz = el["dims"]; ax = el["axes"]; o = el["origin"]
    atoms = el["atoms"]; li_i = [i for i, (z, _) in enumerate(atoms) if z == 3][0]
    li_pos = np.array(atoms[li_i][1]); apos = np.array([a[1] for a in atoms]); other = [i for i in range(len(atoms)) if i != li_i]
    I = np.arange(nx, dtype=np.float64)[:, None, None]; J = np.arange(ny, dtype=np.float64)[None, :, None]; K = np.arange(nz, dtype=np.float64)[None, None, :]
    vor = tot = f2 = f4 = r2s = 0.0
    for s0 in range(0, nx, 25):
        sl = slice(s0, min(s0 + 25, nx)); Ii = I[sl]; d = dd[sl]
        rx = o[0] + ax[0, 0] * Ii + ax[1, 0] * J + ax[2, 0] * K
        ry = o[1] + ax[0, 1] * Ii + ax[1, 1] * J + ax[2, 1] * K
        rz = o[2] + ax[0, 2] * Ii + ax[1, 2] * J + ax[2, 2] * K
        rli2 = (rx - li_pos[0]) ** 2 + (ry - li_pos[1]) ** 2 + (rz - li_pos[2]) ** 2
        rli_A2 = rli2 * BOHR_A ** 2
        tot += float(d.sum()); f2 += float(d[rli_A2 <= 4.0].sum()); f4 += float(d[rli_A2 > 16.0].sum()); r2s += float((d * rli_A2).sum())
        best = rli2.astype(np.float32).copy(); owner_li = np.ones(best.shape, dtype=bool)
        for ai in other:
            dz = ((rx - apos[ai, 0]) ** 2 + (ry - apos[ai, 1]) ** 2 + (rz - apos[ai, 2]) ** 2).astype(np.float32)
            closer = dz < best; best = np.where(closer, dz, best); owner_li &= ~closer
        vor += float(d[owner_li].sum())
    drho_extra = {"positive_electrons": float(dd[dd > 0].sum() * dv), "negative_electrons": float(dd[dd < 0].sum() * dv),
                  "voronoi_li_fraction_signed": vor / tot, "fraction_within_2A": f2 / tot, "fraction_beyond_4A": f4 / tot,
                  "rms_radius_A": math.sqrt(r2s / tot), "integral_check": tot * dv}

reported_relaxed = {
    "spin": {"integral": 0.99806, "voronoi_li_fraction": 0.7686, "rms_radius_A": 2.402, "fraction_within_2A": 0.4566, "fraction_beyond_4A": 0.0431},
    "somo": {"integral": 0.99999, "voronoi_li_fraction": 0.6983, "rms_radius_A": 2.135, "fraction_within_2A": 0.5277, "fraction_beyond_4A": 0.0097, "participation_ratio": 307.0},
}
delta_spin = {k: round(m_spin[k] - reported_relaxed["spin"][k], 5) for k in reported_relaxed["spin"]}
delta_somo = {k: round(m_somo[k] - reported_relaxed["somo"][k], 5) for k in reported_relaxed["somo"]}

out = {
    "schema": "uer.u11_cfm_n1_vertical_redo/1.0", "date": "2026-12-22",
    "purpose": "true vertical n=1 CN=2 bidentate reduced-state spin density and SOMO from the EA19 vertical radical SP wavefunction at the cation-optimized geometry (redo after the n=1 vertical/relaxed mislabel corrigendum)",
    "jobs": {"5286294": "cfm04_n1cn2_radical_vert_dens (SP MOREAD ea19_dme_bidentate_radical_sp/job.gbw, cation-optimized geometry, %plots 100^3 ElDens+SpinDens)", "5286295": "cfm06_somo_n1cn2_vert (orca_plot MO 27 from same gbw, 150^3)"},
    "spin_density_vertical_100": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m_spin.items() if k != "li_position_bohr"},
    "electron_density_vertical_100": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m_el.items() if k != "li_position_bohr"},
    "somo_vertical_150": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m_somo.items() if k != "li_position_bohr"},
    "geometry_check": {"cube_atom_coords_vs_cation_opt_max_abs_A": max_dev_cat, "cube_atom_coords_vs_relaxed_radical_opt_max_abs_A": max_dev_relaxed,
                       "note": "cube atom list is written in Bohr; converted to A with 0.529177210903 for comparison with the input xyz files"},
    "relaxed_reference_first_pass": reported_relaxed,
    "vertical_minus_relaxed": {"spin": delta_spin, "somo": delta_somo},
    "delta_rho_attempt": {"cation_cube": "cfm04_n1cn2_cation_dens/eldens.cube (cation-optimized geometry)", "radical_cube": "cfm04_n1cn2_radical_vert_dens/eldens.cube (cation-optimized geometry, true vertical wavefunction)",
                           "same_grid": same, "max_origin_diff_bohr": odiff, "max_voxel_vector_diff_bohr": adiff, "drho_integral": drho,
                           "status": "ESTIMABLE_SAME_GRID" if same else "NOT_ESTIMABLE_GRID_MISMATCH_REFUSED",
                           "drho_error": (drho - 1.0) if drho is not None else None, **drho_extra},
    "limits": ["Vertical radical state is an SP (unrelaxed) wavefunction; spin populations from job.out and real-space metrics describe that vertical attachment only.",
               "Single conformer (bidentate n=1); no frequency/STAB of a vertical state is meaningful (it is not a stationary point).",
               "Even if the vertical radical density is now at the same geometry as the cation cube, Delta-rho requires identical grids; refusal is mandatory if origins/axes differ."],
}
(EV / "CFM_N1_VERTICAL_REDO.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("VERTICAL spin:", out["spin_density_vertical_100"])
print("VERTICAL eldens integral:", out["electron_density_vertical_100"]["integral"])
print("VERTICAL SOMO:", out["somo_vertical_150"])
print("geometry max dev vs cation opt (A):", max_dev_cat, " vs relaxed:", max_dev_relaxed)
print("vertical - relaxed spin:", delta_spin); print("vertical - relaxed somo:", delta_somo)
print("Delta-rho attempt:", out["delta_rho_attempt"])
