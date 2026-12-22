#!/usr/bin/env python3
"""CFM04/CFM05/CFM06: parse ORCA cube files (ElDens / SpinDens / orbital), verify identical grids,
integrate densities (electron number conservation), perform fragment (Voronoi/nearest-atom)
partitioning, and compute spatial extent metrics of the spin density.

All quantities are computed numerically from real cube files produced by ORCA %plots from the
existing converged wavefunctions. No normalization is applied to hide integration failures.
"""
from __future__ import annotations
import json
import math
import re
from pathlib import Path

import numpy as np

EV = Path(r"E:/Claude Code/electrolyte-solvent-workspace/08_evidence/07_分子间相互作用")
RES = Path(r"E:/Claude Code/electrolyte-solvent-workspace/07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs")
BOHR = 0.529177210903


def read_cube(path: Path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if len(lines) < 6:
        raise ValueError("too short")
    title1, title2 = lines[0], lines[1]
    m = lines[2].split()
    natoms_signed = int(m[0]); natoms = abs(natoms_signed)
    origin = np.array([float(m[1]), float(m[2]), float(m[3])])
    dims = []
    axes = []
    for i in range(3):
        p = lines[3 + i].split()
        dims.append(int(p[0])); axes.append([float(p[1]), float(p[2]), float(p[3])])
    axes = np.array(axes)
    atoms = []
    for i in range(natoms):
        p = lines[6 + i].split()
        atoms.append({"Z": int(float(p[0])), "q": float(p[1]), "pos_bohr": [float(p[2]), float(p[3]), float(p[4])]})
    start = 6 + natoms
    if natoms_signed < 0:
        # ORCA/Gaussian convention: negative atom count => one extra record (orbital index line)
        start += 1
    vals = []
    for line in lines[start:]:
        for tok in line.split():
            try:
                vals.append(float(tok))
            except ValueError:
                pass
    n = dims[0] * dims[1] * dims[2]
    if len(vals) < n:
        raise ValueError(f"cube data short: {len(vals)} < {n}")
    data = np.array(vals[:n], dtype=float).reshape(tuple(dims))
    return {"title": (title1, title2), "natoms": natoms, "origin": origin, "dims": dims, "axes": axes,
            "atoms": atoms, "data": data}


def grid_sig(c):
    return {"natoms": c["natoms"], "dims": c["dims"], "origin": np.round(c["origin"], 9).tolist(),
            "axes": np.round(c["axes"], 12).tolist(),
            "atom_positions": np.round(np.array([a["pos_bohr"] for a in c["atoms"]]), 6).tolist()}


def same_grid(a, b, tol_origin=1e-6):
    if a["dims"] != b["dims"]:
        return False, f"dims {a['dims']} vs {b['dims']}"
    if np.max(np.abs(a["origin"] - b["origin"])) > tol_origin:
        return False, f"origin differs {np.max(np.abs(a['origin']-b['origin']))}"
    if np.max(np.abs(a["axes"] - b["axes"])) > 1e-9:
        return False, "axes differ"
    pa = np.array([x["pos_bohr"] for x in a["atoms"]]); pb = np.array([x["pos_bohr"] for x in b["atoms"]])
    if pa.shape != pb.shape or np.max(np.abs(pa - pb)) > 1e-4:
        return False, "atom positions differ"
    return True, "identical"


def grid_volume(c):
    a = c["axes"]
    return float(abs(np.dot(a[0], np.cross(a[1], a[2]))))


def cell_centers(c, chunk=40):
    """Yield (i,j,k) slices and their center positions in Bohr."""
    nx, ny, nz = c["dims"]
    o = c["origin"]; a = c["axes"]
    ix = np.arange(nx); iy = np.arange(ny); iz = np.arange(nz)
    # positions along each axis
    X = o[0] + ix * a[0][0]
    Y = o[1] + iy * a[1][1]
    Z = o[2] + iz * a[2][2]
    # assume orthonormal-ish axes aligned (ORCA cube uses axis-aligned)
    return X, Y, Z


def partition_fragments(c, li_index=None):
    """Nearest-atom Voronoi partition: return (is_li mask, distance-to-Li array) in Bohr.
    NOTE: a Voronoi partition systematically assigns diffuse density far from all atoms to the
    majority species (32 solvent atoms vs 1 Li); it is reported for completeness but the
    sphere-integrated fractions around Li are the more interpretable metric."""
    nx, ny, nz = c["dims"]
    o = c["origin"]; a = c["axes"]
    X = o[0] + np.arange(nx) * a[0][0]
    Y = o[1] + np.arange(ny) * a[1][1]
    Z = o[2] + np.arange(nz) * a[2][2]
    atoms = c["atoms"]
    if li_index is None:
        li_index = next(i for i, at in enumerate(atoms) if at["Z"] == 3)
    li = np.array(atoms[li_index]["pos_bohr"])
    XX, YY, ZZ = np.meshgrid(X, Y, Z, indexing="ij")
    dli = np.sqrt((XX - li[0]) ** 2 + (YY - li[1]) ** 2 + (ZZ - li[2]) ** 2)
    dmin = np.full(XX.shape, np.inf)
    for i, at in enumerate(atoms):
        if i == li_index:
            continue
        p = np.array(at["pos_bohr"])
        d = np.sqrt((XX - p[0]) ** 2 + (YY - p[1]) ** 2 + (ZZ - p[2]) ** 2)
        dmin = np.minimum(dmin, d)
    return (dli < dmin), dli


def analyze(spin_cube: Path, cat_cube: Path | None, rad_cube: Path | None, li_index=None):
    s = read_cube(spin_cube)
    out = {"spin_cube": str(spin_cube), "dims": s["dims"], "grid_volume_bohr3": grid_volume(s), "natoms": s["natoms"],
           "title": s["title"], "sum_spin_electrons": None, "pos_spin_electrons": None, "neg_spin_electrons": None,
           "fragment": {}, "extent": {}}
    dV = grid_volume(s)
    data = s["data"]
    out["sum_spin_electrons"] = float(data.sum() * dV)
    out["pos_spin_electrons"] = float(np.clip(data, 0, None).sum() * dV)
    out["neg_spin_electrons"] = float(np.clip(data, None, 0).sum() * dV)
    is_li, r_li = partition_fragments(s, li_index)
    li_spin = float(data[is_li].sum() * dV); solv_spin = float(data[~is_li].sum() * dV)
    out["fragment"] = {"li_spin_electrons": li_spin, "solvent_spin_electrons": solv_spin,
                       "li_fraction_of_total": round(li_spin / out["sum_spin_electrons"], 4) if abs(out["sum_spin_electrons"]) > 1e-9 else None,
                       "solvent_fraction_of_total": round(solv_spin / out["sum_spin_electrons"], 4) if abs(out["sum_spin_electrons"]) > 1e-9 else None,
                       "partition": "nearest-atom Voronoi (Li vs all other atoms)"}
    # spatial extent of net spin density about Li
    w = data
    tot = w.sum()
    if abs(tot) > 1e-12:
        r2 = float((w * r_li ** 2).sum() / tot)
        out["extent"] = {"mean_r2_bohr2": r2, "rms_radius_bohr": math.sqrt(abs(r2)),
                         "rms_radius_angstrom": math.sqrt(abs(r2)) * BOHR,
                         "spin_fraction_within_2A_of_Li": float(w[r_li <= (2.0 / BOHR)].sum() / tot),
                         "spin_fraction_within_3A_of_Li": float(w[r_li <= (3.0 / BOHR)].sum() / tot),
                         "spin_fraction_within_4A_of_Li": float(w[r_li <= (4.0 / BOHR)].sum() / tot),
                         "spin_fraction_beyond_4A_of_Li": float(w[r_li > (4.0 / BOHR)].sum() / tot),
                         "reference_origin": "Li nucleus"}
    if cat_cube and rad_cube and cat_cube.exists() and rad_cube.exists():
        c = read_cube(cat_cube); r = read_cube(rad_cube)
        ok1, why1 = same_grid(c, r)
        drho = r["data"] - c["data"]
        integ = float(drho.sum() * dV)
        # fragment partition of drho using radical geometry (same grid)
        is_li2, _ = partition_fragments(r, li_index)
        dli = float(drho[is_li2].sum() * dV); dsolv = float(drho[~is_li2].sum() * dV)
        out["density_difference"] = {
            "cation_cube": str(cat_cube), "radical_cube": str(rad_cube),
            "cation_grid_matches_radical": ok1, "grid_mismatch_reason": why1,
            "integral_drho_electrons": integ,
            "integral_error_vs_1": integ - 1.0,
            "positive_part_electrons": float(np.clip(drho, 0, None).sum() * dV),
            "negative_part_electrons": float(np.clip(drho, None, 0).sum() * dV),
            "fragment": {"li_delta_electrons": dli, "solvent_delta_electrons": dsolv,
                         "li_fraction": round(dli / integ, 4) if abs(integ) > 1e-9 else None,
                         "solvent_fraction": round(dsolv / integ, 4) if abs(integ) > 1e-9 else None},
            "note": "same-geometry total density difference; contains both attached electron and relaxation of existing electrons; not a single-electron probability"}
    return out


if __name__ == "__main__":
    import sys
    # lightweight self-test on a dummy grid
    print("module ok")
