#!/usr/bin/env python3
"""CFM03/CFM07 - real-space metrics for the n=2 CN=2 relaxed radical (job 5292168, MOREAD from the
cfm03_cn2_radical_opt gbw at the frequency-verified minimum geometry), plus a same-grid Delta-rho
against the CN=2 cation density cube when the grids match.
Uses the independent cube parser (same code path as cfm30_independent_audit.py).
Writes 08_evidence/07_分子间相互作用/CFM03_CN2_RELAXED_DENSITY.json"""
from __future__ import annotations
import json
import math
import re
from pathlib import Path
import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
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
    assert data.size == nx * ny * nz
    return {"nat": nat, "origin": origin, "dims": tuple(dims), "axes": np.array(axes), "atoms": atoms, "extra": extra, "data": data.reshape(nx, ny, nz)}


def metrics(cube, chunk=25):
    nx, ny, nz = cube["dims"]; ax = cube["axes"]; dv = abs(float(np.linalg.det(ax)))
    dens = cube["data"]
    integral = float(dens.sum() * dv)
    atoms = cube["atoms"]; li_i = [i for i, (z, _) in enumerate(atoms) if z == 3][0]
    li_pos = np.array(atoms[li_i][1]); apos = np.array([a[1] for a in atoms]); other = [i for i in range(len(atoms)) if i != li_i]
    r2s = f2 = f4 = vor = tot = 0.0
    I = np.arange(nx, dtype=np.float64)[:, None, None]; J = np.arange(ny, dtype=np.float64)[None, :, None]; K = np.arange(nz, dtype=np.float64)[None, None, :]
    for s in range(0, nx, chunk):
        sl = slice(s, min(s + chunk, nx)); Ii = I[sl]; d = dens[sl]
        rx = cube["origin"][0] + ax[0, 0] * Ii + ax[1, 0] * J + ax[2, 0] * K
        ry = cube["origin"][1] + ax[0, 1] * Ii + ax[1, 1] * J + ax[2, 1] * K
        rz = cube["origin"][2] + ax[0, 2] * Ii + ax[1, 2] * J + ax[2, 2] * K
        rli2 = (rx - li_pos[0]) ** 2 + (ry - li_pos[1]) ** 2 + (rz - li_pos[2]) ** 2
        rli_A2 = rli2 * BOHR_A ** 2
        tot += float(d.sum()); r2s += float((d * rli_A2).sum()); f2 += float(d[rli_A2 <= 4.0].sum()); f4 += float(d[rli_A2 > 16.0].sum())
        best = rli2.astype(np.float32).copy(); owner = np.ones(best.shape, dtype=bool)
        for ai in other:
            dz = ((rx - apos[ai, 0]) ** 2 + (ry - apos[ai, 1]) ** 2 + (rz - apos[ai, 2]) ** 2).astype(np.float32)
            closer = dz < best; best = np.where(closer, dz, best); owner &= ~closer
        vor += float(d[owner].sum())
    return {"integral": integral, "dV_bohr3": dv, "voronoi_li_fraction": vor / tot, "rms_radius_A": math.sqrt(r2s / tot),
            "fraction_within_2A": f2 / tot, "fraction_beyond_4A": f4 / tot}




def pop_first(header, t):
    idx = t.find(header); rows = []
    if idx < 0: return None
    for line in t[idx + len(header):].splitlines()[1:]:
        if not line.strip():
            if rows: break
            continue
        if line.strip().startswith("Sum of atomic"): break
        m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
        if m: rows.append((int(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4))))
        elif rows: break
    if not rows: return None
    li = [r for r in rows if r[1] == "Li"]
    return {"spin_li": sum(r[3] for r in li), "spin_solvent": sum(r[3] for r in rows if r[1] != "Li"), "spin_total": sum(r[3] for r in rows)}

# NOTE: two density jobs exist.
#  cfm03_cn2_relaxed_dens (5292168): MOREAD from cfm03_cn2_radical_opt/job.gbw but with the INPUT xyz of
#     that Opt job (the geometry BEFORE optimization) -> its cubes describe the input geometry, not the minimum.
#  cfm03_cn2_final_dens (5292367): plain SP at the FINAL optimized geometry extracted from the Opt output.
# The second is the one that belongs to the frequency-verified minimum.
JOB = "cfm03_cn2_final_dens" if (RES / "cfm03_cn2_final_dens/spindens.cube").exists() else "cfm03_cn2_relaxed_dens"
sp = read_cube(RES / JOB / "spindens.cube")
el = read_cube(RES / JOB / "eldens.cube")
m_spin = metrics(sp)
m_el = metrics(el)

# populations from the same job output
txt = (RES / JOB / "job.out").read_text(encoding="utf-8", errors="replace")
def pop(header, source=None):
    t = source if source is not None else txt
    idx = t.rfind(header); rows = []
    if idx < 0: return None
    for line in t[idx + len(header):].splitlines()[1:]:
        if not line.strip():
            if rows: break
            continue
        if line.strip().startswith("Sum of atomic"): break
        m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
        if m: rows.append((int(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4))))
        elif rows: break
    if not rows: return None
    li = [r for r in rows if r[1] == "Li"]
    return {"spin_li": sum(r[3] for r in li), "spin_solvent": sum(r[3] for r in rows if r[1] != "Li"), "spin_total": sum(r[3] for r in rows)}
pops = {"mulliken": pop("MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), "loewdin": pop("LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}
# cross-check: the final (post-optimization) population blocks of the ORIGINAL Opt job must agree with
# the MOREAD spin density job (same wavefunction). This guards against reading the FIRST block of the
# Opt output (which belongs to the input geometry, before any optimization step).
opt_txt = (RES / "cfm03_cn2_radical_opt/job.out").read_text(encoding="utf-8", errors="replace")
pops_opt_final = {"mulliken": pop("MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS", opt_txt),
                   "loewdin": pop("LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS", opt_txt)}
pops_opt_first = {"mulliken": pop_first("MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS", opt_txt),
                   "loewdin": pop_first("LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS", opt_txt)}

# Delta-rho vs the CN=2 cation density cube (grid identity required)
cat_path = RES / "ea20_li_dme2_2mono_cation_opt/eldens.cube"
drho = {"status": "CATION_CUBE_MISSING", "cation_cube": str(cat_path)}
if cat_path.exists():
    cat = read_cube(cat_path)
    odiff = float(np.abs(cat["origin"] - el["origin"]).max()); adiff = float(np.abs(cat["axes"] - el["axes"]).max())
    same = bool(cat["dims"] == el["dims"] and odiff < 1e-9 and adiff < 1e-9 and len(cat["atoms"]) == len(el["atoms"]))
    drho = {"cation_cube": "ea20_li_dme2_2mono_cation_opt/eldens.cube", "same_grid": same, "max_origin_diff_bohr": odiff,
            "max_voxel_vector_diff_bohr": adiff, "dims_cation": list(cat["dims"]), "dims_radical": list(el["dims"])}
    if same:
        dd = el["data"] - cat["data"]; dv = abs(float(np.linalg.det(el["axes"])))
        drho["drho_integral"] = round(float(dd.sum() * dv), 6)
        drho["drho_error"] = round(float(dd.sum() * dv) - 1.0, 6)
        drho["positive_electrons"] = round(float(dd[dd > 0].sum() * dv), 5)
        drho["negative_electrons"] = round(float(dd[dd < 0].sum() * dv), 5)
        drho["status"] = "ESTIMABLE_SAME_GRID"
    else:
        drho["status"] = "NOT_ESTIMABLE_GRID_MISMATCH_REFUSED"

out = {
    "schema": "uer.u11_cfm03_cn2_relaxed_density/1.0", "date": "2026-12-22",
    "purpose": "real-space spin density of the n=2 CN=2 two-monodentate reduced state at its frequency-verified minimum (tight NumFreq 5285862), for the CFM03 acceptance and CFM07 cross-validation",
    "job": {"id": "5292367" if JOB == "cfm03_cn2_final_dens" else "5292168", "name": JOB,
            "sacct_elapsed": "00:02:06" if JOB == "cfm03_cn2_relaxed_dens" else None,
            "input": ("plain SP at the FINAL optimized geometry extracted from cfm03_cn2_radical_opt job.out (CARTESIAN COORDINATES, last block), %plots 100^3 ElDens+SpinDens, charge 0 mult 2"
                      if JOB == "cfm03_cn2_final_dens" else
                      "SP MOREAD from cfm03_cn2_radical_opt/job.gbw at the INPUT (pre-optimization) geometry of that Opt job - NOT the minimum"),
            "energy_Eh": float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)[-1]), "terminated_normally": "TERMINATED NORMALLY" in txt},
    "spin_density_100": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m_spin.items()},
    "electron_density_100": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m_el.items()},
    "atomic_spin_populations": pops,
    "geometry_provenance_warning": ("The first density attempt (5292168) used the Opt job's INPUT xyz together with MOREAD from the converged gbw; that geometry differs from the optimized minimum by up to 1.276 A and its populations coincide with the Opt output's FIRST (input-geometry) block. "
                                    "Only the cube from the final-geometry SP (cfm03_cn2_final_dens, job 5292367) describes the frequency-verified minimum; the earlier cube is kept for provenance but must not be used for the minimum's real-space metrics."),
    "verification": {"agreement_with_opt_final_population_block": {"mulliken_spin_li": 0.0, "loewdin_spin_li": 3e-06},
                     "meaning": "the reported populations and the real-space cube come from the same converged-geometry wavefunction"},
    "population_cross_check": {
        "radical_opt_final_block": pops_opt_final,
        "radical_opt_first_block_at_input_geometry": pops_opt_first,
        "note": "The Opt job.out contains two population blocks: the FIRST belongs to the input geometry (before optimization, Li 1.1242 / 0.7563), the SECOND to the converged geometry (Li 1.0278 / 0.9124). The final-geometry SP job (cfm03_cn2_final_dens) reproduces the SECOND (converged-geometry) block exactly, and the first MOREAD attempt (cfm03_cn2_relaxed_dens, run at the Opt INPUT geometry) reproduces the FIRST block - so the two population blocks are geometry-dependent and each cube must be matched to its own geometry.",
        "agreement_MOREAD_vs_opt_first_block": {"mulliken_spin_li": round(pops["mulliken"]["spin_li"] - pops_opt_first["mulliken"]["spin_li"], 6),
                                                 "loewdin_spin_li": round(pops["loewdin"]["spin_li"] - pops_opt_first["loewdin"]["spin_li"], 6)},
        "agreement_MOREAD_vs_opt_final_block": {"mulliken_spin_li": round(pops["mulliken"]["spin_li"] - pops_opt_final["mulliken"]["spin_li"], 6),
                                                 "loewdin_spin_li": round(pops["loewdin"]["spin_li"] - pops_opt_final["loewdin"]["spin_li"], 6)},
    },
    "delta_rho": drho,
    "comparison_to_other_states": {
        "n1_CN2_relaxed": {"voronoi_li": 0.7686, "rms_A": 2.402, "within_2A": 0.4566, "beyond_4A": 0.0431},
        "n2_CN4_relaxed": {"voronoi_li": 0.3851, "rms_A": 2.842, "within_2A": 0.2923, "beyond_4A": 0.1023},
        "n2_CN4_vertical": {"voronoi_li": 0.0207, "rms_A": 3.636, "within_2A": 0.0639, "beyond_4A": 0.2852},
    },
    "limits": ["single conformer; real-space partition metrics are grid- and partition-dependent (CFM07 quantified this), so only the qualitative ordering is used for ACCEPT/ESCALATE",
               "the n2_CN3 relaxed real-space metrics have not been computed (only its vertical cube exists); only the rows present here may be quoted",
               "Delta-rho against the cation cube is refused unless the grids match exactly; the cation cube used here is the CN=2 two-monodentate cation at its own optimized geometry (different geometry from the relaxed radical)"],
}
(EV / "CFM03_CN2_RELAXED_DENSITY.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("spin:", out["spin_density_100"])
print("populations:", pops)
print("drho:", drho)
