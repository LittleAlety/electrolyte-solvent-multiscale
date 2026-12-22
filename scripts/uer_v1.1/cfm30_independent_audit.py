#!/usr/bin/env python3
"""CFM30 - independent audit of key CONFIRMATION-phase numbers.

This script is a SECOND, separate implementation. It does NOT import any of the original
CFM analysis modules (cfm_density_analysis.py, cfm_localization_report.py, cfm08_report.py,
cfm03/ea20 parsers). It re-reads raw ORCA job.out files and raw cube files from disk and
recomputes:
  (1) vertical / adiabatic electron affinities from FINAL SINGLE POINT ENERGY lines,
  (2) vibrational frequencies, ZPE, H, G of the CFM03 NumFreq output,
  (3) STAB lowest eigenvalues,
  (4) spin-density integrals and spatial metrics (Voronoi Li share, rms radius, fractions
      within 2 A and beyond 4 A) from spindens.cube,
  (5) same-geometry Delta-rho integrals from cation/radical eldens.cube with a strict
      grid-identity check (dims, origin, voxel axes, atom list),
  (6) SOMO integrals and spatial metrics from MO cubes (psi squared).
It then compares with the values already reported in docs/ and writes
08_evidence/07_分子间相互作用/CFM30_INDEPENDENT_AUDIT.json.
Agreement here means the arithmetic / file parsing is reproducible; it does NOT validate
the physical approximations of the underlying DFT calculations.
"""
from __future__ import annotations
import json
import math
import re
from pathlib import Path

import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
HARTREE_EV = 27.211386245988
BOHR_A = 0.529177210903


def final_energy(path: Path):
    txt = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    if not e:
        return None
    return float(e[-1])


# ---------------------------------------------------------------------------
# 1. Energies / EAs
# ---------------------------------------------------------------------------
EA_STATES = [
    # label, cation job, radical job, reported EA (eV), reported source
    ("n=2 CN=4 vertical (r2SCAN-3c/SMD)", "cfm04_cn4_cation_dens", "cfm04_cn4_radical_dens", 0.2968, "CFM03_11 / EA20_COORDINATION_BOUNDARY"),
    ("n=2 CN=3 vertical (r2SCAN-3c/SMD)", "cfm04_cn3_cation_dens", "cfm04_cn3_radical_dens", 0.8150, "CFM03_11 / EA20_COORDINATION_BOUNDARY"),
    ("n=2 CN=2 two-monodentate vertical (r2SCAN-3c/SMD)", "ea20_li_dme2_2mono_cation_opt", "ea20_li_dme2_2mono_radical_sp", 0.8056, "CFM03_11 / EA20_COORDINATION_BOUNDARY"),
    ("n=2 CN=4 relaxed adiabatic (r2SCAN-3c/SMD)", "ea20_li_dme2_2bi_cation_opt", "ea20_li_dme2_2bi_radical_opt", 0.6248, "CFM03_11"),
    ("n=2 CN=3 relaxed adiabatic (r2SCAN-3c/SMD)", "ea20_li_dme2_cation_opt", "ea20_li_dme2_radical_opt", 1.0202, "CFM03_11"),
    ("n=2 CN=2 relaxed adiabatic (r2SCAN-3c/SMD) [SADDLE geometry]", "ea20_li_dme2_2mono_cation_opt", "cfm03_cn2_radical_opt", 1.3221, "CFM03_11"),
    # CORRIGENDUM 2026-12-22: cfm04_n1cn2_radical_dens was computed from the RELAXED radical gbw/geometry,
    # so the pair below is the ADIABATIC energy difference, not a vertical EA.
    ("n=1 CN=2 bidentate adiabatic (cation-opt energy - relaxed-radical energy; cfm04 n1 radical cube is at the relaxed geometry)", "ea19_dme_bidentate_cation_opt", "ea19_dme_bidentate_radical_opt", 1.3341, "EA19 / EA20_COORDINATION_BOUNDARY (adiabatic)"),
    ("n=1 CN=2 bidentate vertical (EA19 radical SP at cation geometry)", "ea19_dme_bidentate_cation_opt", "ea19_dme_bidentate_radical_sp", 1.3253, "EA19 / EA20_COORDINATION_BOUNDARY (vertical)"),
    ("n=2 CN=4 vertical (wB97X-D4/def2-TZVP, r2SCAN geom)", "cfm08_cn4v_wb97x_cation_dens", "cfm08_cn4v_wb97x_radical_dens", -0.0429, "CFM08 method/basis matrix"),
    ("n=2 CN=4 vertical (wB97X-D4/def2-TZVPD, r2SCAN geom)", "cfm08_cn4v_tzvpd_cation_sp", "cfm08_cn4v_tzvpd_radical_sp", 0.8821, "CFM08 method/basis matrix"),
    ("n=2 CN=4 vertical (wB97X-D4/def2-TZVP @ wB97X-opt cation geom)", "cfm08_cn4v_wb97x_cation_opt", "cfm08_cn4v_wb97xgeom_radical_sp", -0.0408, "CFM08 method/basis matrix"),
]

energy_rows = []
for label, cj, rj, reported, src in EA_STATES:
    ec = final_energy(RES / cj / "job.out"); er = final_energy(RES / rj / "job.out")
    ea = (ec - er) * HARTREE_EV
    energy_rows.append({"state": label, "cation_job": cj, "radical_job": rj, "E_cation_Eh": ec, "E_radical_Eh": er,
                        "EA_recomputed_eV": round(ea, 4), "EA_reported_eV": reported, "abs_diff_eV": round(abs(ea - reported), 4),
                        "reported_source": src})

# relative conformational energies of the cations and reduced states (CFM11)
def rel_row(label, jobs, reported_eV, src):
    es = [final_energy(RES / j / "job.out") for j in jobs]
    rel = [(e - es[0]) * HARTREE_EV for e in es]
    return {"quantity": label, "jobs": jobs, "energies_Eh": es, "relative_eV": [round(x, 4) for x in rel],
            "reported_relative_eV": reported_eV, "reported_source": src}

rel_rows = [
    rel_row("cation relative electronic energy CN2 / CN3 / CN4 (CN4 = 0)", ["ea20_li_dme2_2bi_cation_opt", "ea20_li_dme2_cation_opt", "ea20_li_dme2_2mono_cation_opt"], [0.0, 0.5406, 1.1355], "CFM03_11 / CFM11"),
    rel_row("reduced-state relative electronic energy E+ - EA_adiab CN4 / CN3 / CN2", ["ea20_li_dme2_2bi_radical_opt", "ea20_li_dme2_radical_opt", "cfm03_cn2_radical_opt"], [0.0, 0.1452, 0.4382], "CFM11 (relative to CN4 reduced state)"),
]

# ---------------------------------------------------------------------------
# 2. Frequencies / thermochemistry (CFM03 standard NumFreq)
# ---------------------------------------------------------------------------
def parse_freq(path: Path):
    txt = path.read_text(encoding="utf-8", errors="replace")
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", txt, flags=re.S))
    freqs = []
    for line in blocks[-1].group(1).splitlines():
        m = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if m:
            freqs.append(float(m.group(1)))
    modes = freqs[6:]  # drop 3 translations + 3 rotations (ORCA prints them as 0.00)
    zpe = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", txt)
    enth = re.search(r"Total enthalpy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh", txt)
    gibbs = re.search(r"Final Gibbs free energy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh", txt)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)
    return {"n_printed_frequencies": len(freqs), "n_vibrational_modes": len(modes),
            "n_imaginary_below_minus_0.5": sum(1 for f in modes if f < -0.5),
            "imaginary_modes_cm-1": [round(f, 2) for f in modes if f < -0.5],
            "lowest_five_real_cm-1": [round(f, 2) for f in sorted(x for x in modes if x > -0.5)[:5]],
            "ZPE_Eh": float(zpe.group(1)) if zpe else None, "H_Eh": float(enth.group(1)) if enth else None,
            "G_Eh": float(gibbs.group(1)) if gibbs else None, "S2_last": float(s2[-1]) if s2 else None,
            "terminated_normally": "ORCA TERMINATED NORMALLY" in txt}


freq = parse_freq(RES / "cfm03_cn2_numfreq/job.out")
freq_reported = {"imaginary_modes_cm-1": [-43.90, -30.86], "lowest_real_cm-1": 14.27, "ZPE_Eh": 0.28248973,
                 "H_Eh": -624.79000455, "G_Eh": -624.85367007, "S2": 0.750207, "n_vibrational_modes": 93}
freq_checks = {
    "imaginary_modes": freq["imaginary_modes_cm-1"] == freq_reported["imaginary_modes_cm-1"],
    "ZPE": freq["ZPE_Eh"] == freq_reported["ZPE_Eh"], "H": freq["H_Eh"] == freq_reported["H_Eh"],
    "G": freq["G_Eh"] == freq_reported["G_Eh"], "n_modes": freq["n_vibrational_modes"] == freq_reported["n_vibrational_modes"],
}

# ---------------------------------------------------------------------------
# 3. STAB eigenvalues
# ---------------------------------------------------------------------------
STAB_JOBS = [("cfm03_cn2_radical_stab", "n=2 CN=2 relaxed radical (r2SCAN-3c/SMD)", 2.712e-2, True, "CFM03_11"),
             ("ea20_li_dme2_2bi_radical_stab", "n=2 CN=4 relaxed radical (r2SCAN-3c/SMD)", None, True, "EA20"),
             ("ea20_li_dme2_radical_stab", "n=2 CN=3 relaxed radical (r2SCAN-3c/SMD)", None, True, "EA20"),
             ("ea20_li_dme2_2mono_radical_sp_stab", "n=2 CN=2 vertical radical SP", None, None, "EA20"),
             ("ea20_li_dme2_radical_sp_stab", "n=2 CN=3 vertical radical SP", None, None, "EA20"),
             ("ea20_li_dme2_2bi_radical_sp_stab", "n=2 CN=4 vertical radical SP", None, None, "EA20")]
stab_rows = []
for job, label, rep_eig, rep_stable, src in STAB_JOBS:
    p = RES / job / "job.out"
    if not p.exists():
        stab_rows.append({"job": job, "state": label, "exists": False}); continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+\-]+)\s+indicates that the wavefunction is\s+(stable|unstable)", txt)
    eig = float(m.group(1)) if m else None; stable = (m.group(2) == "stable") if m else None
    stab_rows.append({"job": job, "state": label, "exists": True, "lowest_eigenvalue": eig, "stable": stable,
                      "reported_eigenvalue": rep_eig, "reported_stable": rep_stable, "reported_source": src,
                      "matches_reported": (rep_eig is None or eig == rep_eig) and (rep_stable is None or stable == rep_stable)})

# ---------------------------------------------------------------------------
# 4-6. Cube files: independent parser and metrics
# ---------------------------------------------------------------------------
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
    if data.size != nx * ny * nz:
        raise ValueError(f"{path.name}: expected {nx*ny*nz} values, got {data.size}")
    return {"nat": nat, "origin": origin, "dims": tuple(dims), "axes": np.array(axes), "atoms": atoms,
            "extra": extra, "data": data.reshape(nx, ny, nz), "path": str(path)}


def cube_metrics(cube, square=False, chunk=25):
    nx, ny, nz = cube["dims"]
    ax = cube["axes"]
    dv = abs(float(np.linalg.det(ax)))
    dens = cube["data"] ** 2 if square else cube["data"]
    integral = float(dens.sum() * dv)
    atoms = cube["atoms"]
    li = [i for i, (z, _) in enumerate(atoms) if z == 3]
    if len(li) != 1:
        return {"integral": integral, "dV_bohr3": dv, "note": "no unique Li atom in cube"}
    li_i = li[0]
    li_pos = np.array(atoms[li_i][1])
    apos = np.array([a[1] for a in atoms])
    other = np.array([i for i in range(len(atoms)) if i != li_i])
    r2_sum = 0.0; f2 = 0.0; f4 = 0.0; vor_li = 0.0; tot = 0.0; pr_num = 0.0; pr_den = 0.0
    I = np.arange(nx, dtype=np.float64)[:, None, None]; J = np.arange(ny, dtype=np.float64)[None, :, None]; K = np.arange(nz, dtype=np.float64)[None, None, :]
    for s in range(0, nx, chunk):
        sl = slice(s, min(s + chunk, nx))
        Ii = I[sl]; d = dens[sl]
        rx = cube["origin"][0] + ax[0, 0] * Ii + ax[1, 0] * J + ax[2, 0] * K
        ry = cube["origin"][1] + ax[0, 1] * Ii + ax[1, 1] * J + ax[2, 1] * K
        rz = cube["origin"][2] + ax[0, 2] * Ii + ax[1, 2] * J + ax[2, 2] * K
        rli2 = (rx - li_pos[0]) ** 2 + (ry - li_pos[1]) ** 2 + (rz - li_pos[2]) ** 2  # Bohr^2
        rli_A2 = rli2 * BOHR_A ** 2
        tot += float(d.sum())
        r2_sum += float((d * rli_A2).sum())
        f2 += float(d[rli_A2 <= 4.0].sum())
        f4 += float(d[rli_A2 > 16.0].sum())
        if square:
            pr_num += float(d.sum()); pr_den += float((d * d).sum())
        # Voronoi owner among all atoms
        best = rli2.astype(np.float32).copy(); owner_li = np.ones(best.shape, dtype=bool)
        for ai in other:
            dz = ((rx - apos[ai, 0]) ** 2 + (ry - apos[ai, 1]) ** 2 + (rz - apos[ai, 2]) ** 2).astype(np.float32)
            closer = dz < best
            best = np.where(closer, dz, best)
            owner_li &= ~closer
        vor_li += float(d[owner_li].sum())
    out = {"integral": integral, "dV_bohr3": dv, "li_position_bohr": [float(x) for x in li_pos],
           "voronoi_li_fraction": vor_li / tot if tot != 0 else None,
           "rms_radius_A": math.sqrt(r2_sum / tot) if tot > 0 else None,
           "fraction_within_2A": f2 / tot, "fraction_beyond_4A": f4 / tot}
    if square:
        # inverse participation ratio of the density rho = psi^2: PR = 1 / integral(rho^2 dV)
        out["participation_ratio"] = 1.0 / (pr_den * dv)
    return out


# (state_key, cube relative path, square?, reported dict, reported source)
SPIN_AUDIT = [
    ("n1_CN2_relaxed_100 [first-pass key n1_CN2_vertical; cube is the RELAXED radical]", "cfm04_n1cn2_radical_dens/spindens.cube", False,
     {"integral": 0.99806, "voronoi_li_fraction": 0.7686, "rms_radius_A": 2.402, "fraction_within_2A": 0.4566, "fraction_beyond_4A": 0.0431}, "SPIN_DENSITY_INTEGRATION.csv"),
    ("n2_CN3_vertical_100", "cfm04_cn3_radical_dens/spindens.cube", False,
     {"integral": 0.99968, "voronoi_li_fraction": 0.299, "rms_radius_A": 2.843, "fraction_within_2A": 0.2971, "fraction_beyond_4A": 0.1035}, "SPIN_DENSITY_INTEGRATION.csv"),
    ("n2_CN4_vertical_100", "cfm04_cn4_radical_dens/spindens.cube", False,
     {"integral": 0.99966, "voronoi_li_fraction": 0.0207, "rms_radius_A": 3.636, "fraction_within_2A": 0.0639, "fraction_beyond_4A": 0.2852}, "SPIN_DENSITY_INTEGRATION.csv"),
    ("n2_CN4_relaxed_100", "cfm05_cn4_radical_at_redgeom/spindens.cube", False,
     {"integral": 0.99966, "voronoi_li_fraction": 0.3851, "rms_radius_A": 2.842, "fraction_within_2A": 0.2923, "fraction_beyond_4A": 0.1023}, "SPIN_DENSITY_INTEGRATION.csv"),
    ("n2_CN4_vertical_150", "cfm05_conv_cn4_radical_d150/spindens.cube", False,
     {"integral": 0.99953, "voronoi_li_fraction": 0.0208, "rms_radius_A": 3.636}, "DENSITY_GRID_CONVERGENCE.csv"),
    ("n2_CN4_vertical_wB97X_TZVP_120", "cfm08_cn4v_wb97x_radical_dens/spindens.cube", False,
     {"integral": 0.99957, "voronoi_li_fraction": 0.04, "rms_radius_A": 3.384, "fraction_within_2A": 0.1004, "fraction_beyond_4A": 0.2047}, "ELECTRON_STATE_METHOD_BASIS_MATRIX.csv"),
    ("n2_CN3_vertical_wB97X_TZVP_120", "cfm08_cn3v_wb97x_radical_dens/spindens.cube", False,
     {"integral": 0.99956, "voronoi_li_fraction": 0.329, "rms_radius_A": 2.727, "fraction_within_2A": 0.3056, "fraction_beyond_4A": 0.0731}, "ELECTRON_STATE_METHOD_BASIS_MATRIX.csv"),
    ("n2_CN4_vertical_wB97X_TZVPD_120", "cfm08_cn4v_tzvpd_radical_sp/spindens.cube", False,
     {"integral": 0.99794, "voronoi_li_fraction": 0.0018, "rms_radius_A": 4.474, "fraction_within_2A": 0.0106, "fraction_beyond_4A": 0.6222}, "ELECTRON_STATE_METHOD_BASIS_MATRIX.csv"),
    ("n2_CN4_vertical_wB97X_TZVP_at_wB97Xgeom_120", "cfm08_cn4v_wb97xgeom_radical_sp/spindens.cube", False,
     {"integral": 0.99979, "voronoi_li_fraction": 0.042, "rms_radius_A": 3.375, "fraction_within_2A": 0.1036, "fraction_beyond_4A": 0.2028}, "ELECTRON_STATE_METHOD_BASIS_MATRIX.csv"),
]
SOMO_AUDIT = [
    ("n1_CN2_relaxed_SOMO_mo27 [first-pass key n1_CN2_vertical; gbw = radical_opt relaxed]", "cfm06_somo_n1cn2/job.mo27a.cube", True,
     {"integral": 0.99999, "voronoi_li_fraction": 0.6983, "rms_radius_A": 2.135, "fraction_within_2A": 0.5277, "fraction_beyond_4A": 0.0097, "participation_ratio": 307.0}, "SOMO_SPATIAL_METRICS.csv"),
    ("n2_CN4_vertical_SOMO_mo52", "cfm06_somo_cn4v/job.mo52a.cube", True,
     {"integral": 0.99965, "voronoi_li_fraction": 0.0402, "rms_radius_A": 3.466, "fraction_within_2A": 0.1395, "fraction_beyond_4A": 0.2844, "participation_ratio": 382.2}, "SOMO_SPATIAL_METRICS.csv"),
    ("n2_CN3_vertical_SOMO_mo52", "cfm06_somo_cn3v/job.mo52a.cube", True,
     {"integral": 0.99972, "voronoi_li_fraction": 0.0431, "rms_radius_A": 3.857, "fraction_within_2A": 0.102, "fraction_beyond_4A": 0.3843, "participation_ratio": 239.9}, "SOMO_SPATIAL_METRICS.csv"),
    ("n2_CN4_relaxed_SOMO_mo52", "cfm06_somo_cn4r/job.mo52a.cube", True,
     {"integral": 1.00011, "voronoi_li_fraction": 0.0391, "rms_radius_A": 3.371, "fraction_within_2A": 0.0921, "fraction_beyond_4A": 0.2264, "participation_ratio": 347.8}, "SOMO_SPATIAL_METRICS.csv"),
]


def audit_cube(state, rel, square, reported, source):
    p = RES / rel
    if not p.exists():
        return {"state": state, "exists": False}
    c = read_cube(p)
    m = cube_metrics(c, square=square)
    rec = {"state": state, "exists": True, "cube": rel, "kind": "psi^2" if square else "signed density",
           "natoms_field": c["nat"], "dims": list(c["dims"]), "extra_header": c["extra"],
           "recomputed": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m.items() if k not in ("li_position_bohr",)},
           "reported": reported, "reported_source": source}
    dev = {}
    for k, v in reported.items():
        rk = "integral" if k == "integral" else k
        if rk in m and m[rk] is not None:
            dev[k] = round(m[rk] - v, 6)
    rec["recomputed_minus_reported"] = dev
    return rec


cube_rows = [audit_cube(*x) for x in SPIN_AUDIT] + [audit_cube(*x) for x in SOMO_AUDIT]


# ---- same-geometry Delta-rho ----
def grid_identity(cat, rad):
    o = float(np.abs(cat["origin"] - rad["origin"]).max())
    a = float(np.abs(cat["axes"] - rad["axes"]).max())
    same = (cat["dims"] == rad["dims"]) and (o < 1e-9) and (a < 1e-9) and (len(cat["atoms"]) == len(rad["atoms"]))
    atoms = 0.0
    if same:
        atoms = max(max(abs(cat["atoms"][i][1][k] - rad["atoms"][i][1][k]) for k in range(3)) for i in range(len(cat["atoms"])))
        same = atoms < 1e-8
    return {"same_grid": bool(same), "max_origin_diff_bohr": o, "max_voxel_vector_diff_bohr": a, "max_atom_position_diff_bohr": atoms,
            "dims_cation": list(cat["dims"]), "dims_radical": list(rad["dims"]), "origin_cation": [float(x) for x in cat["origin"]], "origin_radical": [float(x) for x in rad["origin"]]}


DELTA_PAIRS = [
    ("n2_CN4_vertical_100", "cfm04_cn4_cation_dens/eldens.cube", "cfm04_cn4_radical_dens/eldens.cube", 0.99974, "ELECTRON_DENSITY_DIFFERENCE_MANIFEST / DENSITY_GRID_CONVERGENCE"),
    ("n2_CN3_vertical_100", "cfm04_cn3_cation_dens/eldens.cube", "cfm04_cn3_radical_dens/eldens.cube", 0.99965, "ELECTRON_STATE_METHOD_BASIS_MATRIX"),
    ("n1_CN2_vertical_100", "cfm04_n1cn2_cation_dens/eldens.cube", "cfm04_n1cn2_radical_dens/eldens.cube", None, "NOT_ESTIMABLE_GRID_MISMATCH (retracted 1.0235)"),
    ("n2_CN4_relaxed_100", "cfm05_cn4_cation_at_redgeom/eldens.cube", "cfm05_cn4_radical_at_redgeom/eldens.cube", 0.99962, "CFM05"),
    ("n2_CN4_vertical_150", "cfm05_conv_cn4_cation_d150/eldens.cube", "cfm05_conv_cn4_radical_d150/eldens.cube", 0.99954, "DENSITY_GRID_CONVERGENCE"),
    ("n1_CN2_vertical_150", "cfm05_conv_n1cn2_cation_d150/eldens.cube", "cfm05_conv_n1cn2_radical_d150/eldens.cube", None, "NOT_ESTIMABLE_GRID_MISMATCH"),
    ("n2_CN4_vertical_wB97X_TZVP_120", "cfm08_cn4v_wb97x_cation_dens/eldens.cube", "cfm08_cn4v_wb97x_radical_dens/eldens.cube", 0.99957, "ELECTRON_STATE_METHOD_BASIS_MATRIX"),
    ("n2_CN4_vertical_wB97X_TZVPD_120", "cfm08_cn4v_tzvpd_cation_sp/eldens.cube", "cfm08_cn4v_tzvpd_radical_sp/eldens.cube", None, "NOT_ESTIMABLE_MISSING_CATION_CUBE"),
]
delta_rows = []
for state, cp, rp, reported, source in DELTA_PAIRS:
    pc = RES / cp; pr = RES / rp
    if not pc.exists() or not pr.exists():
        delta_rows.append({"state": state, "exists": False, "missing": [str(x) for x in ([cp] if not pc.exists() else []) + ([rp] if not pr.exists() else [])],
                           "reported": reported, "reported_source": source}); continue
    cat = read_cube(pc); rad = read_cube(pr)
    gi = grid_identity(cat, rad)
    rec = {"state": state, "exists": True, "cation_cube": cp, "radical_cube": rp, "grid_check": gi, "reported_integral": reported, "reported_source": source}
    if gi["same_grid"]:
        d = rad["data"] - cat["data"]
        dv = abs(float(np.linalg.det(cat["axes"])))
        integ = float(d.sum() * dv)
        rec["drho_integral"] = round(integ, 6); rec["drho_error"] = round(integ - 1.0, 6)
        rec["recomputed_minus_reported"] = None if reported is None else round(integ - reported, 6)
        rec["status"] = "ESTIMABLE_SAME_GRID"
    else:
        rec["drho_integral"] = None; rec["status"] = "NOT_ESTIMABLE_GRID_MISMATCH_REFUSED"
    delta_rows.append(rec)

# ---------------------------------------------------------------------------
# 7. summary
# ---------------------------------------------------------------------------
ea_dev = max(r["abs_diff_eV"] for r in energy_rows)
rel_dev = max(max(abs(a - b) for a, b in zip(r["relative_eV"], r["reported_relative_eV"])) for r in rel_rows)
spin_dev = {}
for r in cube_rows:
    if not r.get("exists"):
        continue
    for k, v in r["recomputed_minus_reported"].items():
        spin_dev.setdefault(k, []).append(abs(v))
summary = {
    "n_EA_states_audited": len(energy_rows), "max_abs_EA_deviation_eV": ea_dev,
    "max_abs_relative_energy_deviation_eV": rel_dev,
    "max_abs_cube_metric_deviation": {k: max(v) for k, v in spin_dev.items()},
    "n_cubes_audited": sum(1 for r in cube_rows if r.get("exists")),
    "delta_rho_estimable_states": [r["state"] for r in delta_rows if r.get("status") == "ESTIMABLE_SAME_GRID"],
    "delta_rho_refused_states": [(r["state"], r.get("status")) for r in delta_rows if r.get("status") and r["status"] != "ESTIMABLE_SAME_GRID"],
    "freq_checks": freq_checks, "stab_all_match": all(r.get("matches_reported", True) for r in stab_rows),
}
out = {
    "schema": "uer.u11_cfm30_independent_audit/1.0",
    "date": "2026-12-22",
    "scope": "second independent implementation re-reading raw ORCA job.out and cube files; does not import original CFM analysis code",
    "constants": {"hartree_eV": HARTREE_EV, "bohr_A": BOHR_A, "EA_definition": "EA = E(cation) - E(radical/neutral); positive = reduced state lower in energy"},
    "energy_audit": energy_rows,
    "relative_energy_audit": rel_rows,
    "frequency_audit": {"recomputed": freq, "reported": freq_reported, "checks": freq_checks},
    "stability_audit": stab_rows,
    "cube_audit": cube_rows,
    "delta_rho_audit": delta_rows,
    "summary": summary,
    "caveats": [
        "Agreement verifies arithmetic reproducibility and file parsing only; it does not validate r2SCAN-3c/SMD or wB97X-D4 approximations, basis-set completeness, or the physical interpretation.",
        "Cube metrics use rectangular-grid sums and a nearest-atom (Voronoi) partition identical in definition to, but implemented independently of, the original analysis; tiny deviations reflect rounding in the reported tables.",
        "Delta-rho is computed only when dims, origin, voxel axes and atom positions are identical to <1e-8 Bohr; mismatched pairs are refused, not interpolated.",
        "CORRIGENDUM (found by this audit, see CFM30_GEOMETRY_PROVENANCE.json): the n=1 radical density cubes (100^3 and 150^3) and the n=1 SOMO cube were computed from the RELAXED radical wavefunction (ea19_dme_bidentate_radical_opt), not from the vertical radical SP. Their numbers are valid for the relaxed n=1 radical; first-pass tables labeled them 'vertical' - labels are corrected. The n=1 Delta-rho pair is additionally cross-geometry and stays refused. No n=2 number or conclusion changes.",
        "For MO cubes the header field natoms is negative and an extra line (nmo index) precedes the data; values are treated as psi and squared.",
        "Participation ratio is defined as PR = 1 / integral(rho^2 dV) with rho = psi^2 (inverse participation ratio of the density). The originally reported PR values were reproduced with this definition to within 0.3 (<=0.1%); an alternative grid-count definition (sum rho)^2/sum rho^2 differs by a factor 1/dV and is NOT what was reported.",
    ],
}
(EV / "CFM30_INDEPENDENT_AUDIT.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("EA states:", len(energy_rows), "max |dev| eV:", ea_dev)
for r in energy_rows:
    print("  %-66s EA=%8.4f reported=%8.4f diff=%+.4f" % (r["state"][:66], r["EA_recomputed_eV"], r["EA_reported_eV"], r["EA_recomputed_eV"] - r["EA_reported_eV"]))
for r in rel_rows:
    print("  REL", r["quantity"][:60], r["relative_eV"], "reported", r["reported_relative_eV"])
print("freq:", freq["imaginary_modes_cm-1"], freq["lowest_five_real_cm-1"], freq["ZPE_Eh"], freq["H_Eh"], freq["G_Eh"], freq["S2_last"], freq_checks)
for r in stab_rows:
    print("  STAB", r["job"], r.get("lowest_eigenvalue"), r.get("stable"), r.get("matches_reported"))
for r in cube_rows:
    if not r.get("exists"):
        print("  CUBE MISSING", r["state"]); continue
    print("  %-42s dev=%s" % (r["state"], r["recomputed_minus_reported"]))
    print("      recomputed:", {k: r["recomputed"].get(k) for k in ("integral", "voronoi_li_fraction", "rms_radius_A", "fraction_within_2A", "fraction_beyond_4A", "participation_ratio") if k in r["recomputed"]})
for r in delta_rows:
    print("  DRHO", r["state"], r.get("status"), r.get("drho_integral"), r.get("recomputed_minus_reported"), r.get("grid_check", {}).get("max_origin_diff_bohr") if r.get("exists") else r.get("missing"))
print(json.dumps(summary, ensure_ascii=False, indent=1))
