#!/usr/bin/env python3
"""CFM08/CFM09 - real-space spin density of two relaxed radicals (plain SP + %plots at final optimized geometries):
  CFM09 A relaxed radical   job 5298168  cfm09_dme3_2bi1mono_radical_opt_dens  (r2SCAN-3c/SMD, 100^3, 49 atoms; [Li(DME)2]* CN=4 + free DME)
  CFM08 wB97X-relaxed CN=4  job 5298169  cfm08_wb97x_radical_opt_dens          (wB97X-D4/def2-TZVP, 120^3, 33 atoms)
Independent cube parser; writes 08_evidence/07_分子间相互作用/CFM_RELAXED_RADICAL_DENSITIES.json"""
from __future__ import annotations
import json, math, re
from pathlib import Path
import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
BOHR_A = 0.529177210903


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
        if nat < 0: f.readline()
        data = np.fromstring(f.read(), sep=" ", dtype=np.float64)
    nx, ny, nz = dims
    assert data.size == nx * ny * nz
    return {"nat": nat, "origin": origin, "dims": tuple(dims), "axes": np.array(axes), "atoms": atoms, "data": data.reshape(nx, ny, nz)}


def metrics(cube, chunk=25):
    nx, ny, nz = cube["dims"]; ax = cube["axes"]; dv = abs(float(np.linalg.det(ax)))
    dens = cube["data"]; integral = float(dens.sum() * dv)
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


def pops(txt):
    out = {}
    for tag, header in (("mulliken", "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), ("loewdin", "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")):
        idx = txt.rfind(header); rows = []
        if idx < 0: out[tag] = None; continue
        for line in txt[idx + len(header):].splitlines()[1:]:
            if not line.strip():
                if rows: break
                continue
            if line.strip().startswith("Sum of atomic"): break
            m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
            if m: rows.append((int(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4))))
            elif rows: break
        li = [r for r in rows if r[1] == "Li"]
        out[tag] = {"spin_li": sum(r[3] for r in li), "spin_solvent": sum(r[3] for r in rows if r[1] != "Li"), "spin_total": sum(r[3] for r in rows)}
    return out


JOBS = [
    ("CFM09_A_relaxed_radical_r2SCAN", "cfm09_dme3_2bi1mono_radical_opt_dens", "r2SCAN-3c/SMD", "[Li(DME)2]* (CN=4, two bidentate) + free DME [monodentate DME ejected during relaxation from the CN=5 cation]",
     {"r2scan_ref_relaxed_n2_CN4": {"voronoi_li": 0.3851, "rms_A": 2.842, "loewdin_li": 0.8297, "mulliken_li": 1.088}}),
    ("CFM08_wB97X_relaxed_CN4", "cfm08_wb97x_radical_opt_dens", "wB97X-D4/def2-TZVP", "CN=4 two-bidentate DME radical at the wB97X-relaxed geometry (Li-O 2.096-2.211 A)",
     {"vertical_wb97x_cation_geom": {"voronoi_li": 0.042, "rms_A": 3.375, "loewdin_li": 0.5186, "mulliken_li": 1.1987}}),
]
out = {"schema": "uer.u11_cfm_relaxed_radical_densities/1.0", "date": "2026-12-22",
       "purpose": "real-space spin density at the relaxed radical geometries for CFM09 A (DME-ejected channel) and CFM08 wB97X-D4/def2-TZVP CN=4 (to test whether the relaxed wB97X state is Li-centred in real space as the r2SCAN relaxed CN=4 state is)", "cases": {}}
for key, job, method, desc, refs in JOBS:
    p = RES / job / "job.out"; pc = RES / job / "spindens.cube"
    rec = {"job": job, "method": method, "description": desc, "references": refs}
    if not (p.exists() and pc.exists()):
        rec["exists"] = False; out["cases"][key] = rec; continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    sp = read_cube(pc)
    m = metrics(sp)
    rec.update({"exists": True, "energy_Eh": float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)[-1]),
                "terminated_normally": "TERMINATED NORMALLY" in txt,
                "S2_last": float(re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)[-1]) if re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt) else None,
                "spin_density": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m.items()},
                "atomic_spin_populations": pops(txt)})
    lo = rec["atomic_spin_populations"]["loewdin"]["spin_li"]
    reasons = []
    if lo < 0.75: reasons.append(f"Loewdin Li spin {lo:.4f} < 0.75")
    if m["rms_radius_A"] >= 3.2: reasons.append(f"rms {m['rms_radius_A']:.3f} A >= 3.2 A")
    if m["fraction_within_2A"] < 0.2: reasons.append(f"<=2A fraction {m['fraction_within_2A']:.3f} < 0.2")
    if m["voronoi_li_fraction"] < 0.2: reasons.append(f"Voronoi Li share {m['voronoi_li_fraction']:.4f} < 0.2")
    rec["verdict"] = "LI_CENTERED_COMPACT" if not reasons else "NOT_LI_CENTERED"
    rec["verdict_reasons"] = reasons
    out["cases"][key] = rec
    print("==", key, job, "E", rec["energy_Eh"], "term", rec["terminated_normally"], "S2", rec["S2_last"])
    print("   spin:", rec["spin_density"])
    print("   pops:", rec["atomic_spin_populations"])
    print("   verdict:", rec["verdict"], reasons)

(EV / "CFM_RELAXED_RADICAL_DENSITIES.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("written")
