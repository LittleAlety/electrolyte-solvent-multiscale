#!/usr/bin/env python3
"""RCI13 follow-up: wB97X-D4/def2-TZVP/SMD real-space spin density of the EC2 trans-derived radical at the
wB97X-relaxed geometry (opt2), to test whether the r2SCAN 'ligand-centred' character persists at the higher level.

Job 5351141 rci13_ec2_trans_wb97x_radical_dens: single point + %plots dim1/2/3 120 ElDens/SpinDens at the opt2 geometry
(E=-692.844273615789 Eh, matches freq2). Reads spindens.cube + job.out; writes RCI13_EC2_WB97X_DENSITY.json and merges
into RCI13_EC2_HIGHER_LEVEL.json / RCI13_EC2_LIGAND_STAB.json.
"""
from __future__ import annotations
import json, math, re, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
JOB = "rci13_ec2_trans_wb97x_radical_dens"
JOB_ID = "5351141"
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
        if nat < 0:
            f.readline()
        data = np.fromstring(f.read(), sep=" ", dtype=np.float64)
    nx, ny, nz = dims
    assert data.size == nx * ny * nz, (data.size, dims)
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
            "fraction_within_2A": f2 / tot, "fraction_beyond_4A": f4 / tot, "li_cube_atom_index": int(li_i), "natoms": len(atoms)}


def pops(txt):
    out = {}
    for tag, header in (("mulliken", "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), ("loewdin", "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")):
        idx = txt.rfind(header); rows = []
        if idx < 0:
            out[tag] = None; continue
        for line in txt[idx + len(header):].splitlines()[1:]:
            if not line.strip():
                if rows: break
                continue
            if line.strip().startswith("Sum of atomic"): break
            m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
            if m: rows.append((int(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4))))
            elif rows: break
        li = [r for r in rows if r[1] == "Li"]
        out[tag] = {"spin_li": sum(r[3] for r in li), "spin_solvent": sum(r[3] for r in rows if r[1] != "Li"),
                    "charge_li": sum(r[2] for r in li), "n_atoms": len(rows),
                    "top_spin_atoms": [{"index": r[0], "element": r[1], "spin": round(r[3], 6)} for r in sorted(rows, key=lambda x: -abs(x[3]))[:5]]}
    return out


txt = (RES / JOB / "job.out").read_text(encoding="utf-8", errors="replace")
e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
sg = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)
cube = read_cube(RES / JOB / "spindens.cube")
m = metrics(cube)
pw = pops(txt)
rec = {"schema": "uer.rci13.ec2_wb97x_density/1.0", "date": "2026-12-24",
       "purpose": "RCI13 follow-up: wB97X-D4/def2-TZVP/SMD real-space spin density (120^3 cube) of the EC2 trans-derived radical at its wB97X-relaxed minimum (opt2 geometry), to test whether the r2SCAN ligand-centred character persists at the higher level.",
       "job_id": JOB_ID, "job": JOB, "method": "wB97X-D4/def2-TZVP TightSCF SlowConv SMD(acetonitrile) SP + %plots 120^3 ElDens/SpinDens",
       "geometry": "results/orca_jobs/rci13_ec2_trans_wb97x_radical_opt2/job.xyz (wB97X-relaxed minimum, freq2 0 imaginary modes)",
       "terminated_normally": "TERMINATED NORMALLY" in txt, "energy_Eh": float(e[-1]) if e else None, "s2_last": float(sg[-1]) if sg else None,
       "spin_density_cube": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m.items()},
       "atomic_spin_populations": pw,
       "comparison_r2scan_trans_relaxed": {"spin_density_100": {"voronoi_li_fraction": 0.014236, "rms_radius_A": 3.289679, "fraction_within_2A": 0.135063, "fraction_beyond_4A": 0.128696},
                                           "mulliken_li_spin": 0.031498, "loewdin_li_spin": 0.032937, "verdict": "NOT_LI_CENTERED (ligand-centred)"},
       "r2scan_cis_relaxed_reference": {"voronoi_li_fraction": 0.801807, "rms_radius_A": 2.485404, "loewdin_li_spin": 0.946297, "verdict": "LI_CENTERED_COMPACT"},
       "verdict": None}
# decision logic (same multi-criterion rule as the r2SCAN EC2 analysis)
lo = pw["loewdin"]["spin_li"] if pw.get("loewdin") else None
reasons = []
if lo is not None and lo < 0.75: reasons.append(f"Loewdin Li spin {lo:.4f} < 0.75")
if m["rms_radius_A"] >= 3.2: reasons.append(f"real-space extended: rms {m['rms_radius_A']:.3f} A >= 3.2")
if m["fraction_within_2A"] < 0.2: reasons.append(f"only {m['fraction_within_2A']:.3f} of spin within 2 A of Li")
if m["voronoi_li_fraction"] < 0.2: reasons.append(f"Voronoi Li share {m['voronoi_li_fraction']:.4f} < 0.2")
rec["verdict"] = "NOT_LI_CENTERED (ligand-centred spin density persists at wB97X)" if reasons else "LI_CENTERED (compact)"
rec["verdict_reasons"] = reasons
rec["notes"] = [
    "Single point at the wB97X-relaxed geometry (opt2); energy equals the freq2 energy (-692.844273615789 Eh).",
    "r2SCAN trans ligand-centred verdict was based on the r2SCAN relaxed geometry; here the geometry is the wB97X minimum (Li-O 1.890/1.898/2.053 A, CN=3 vs r2SCAN CN=2).",
    "120^3 vs earlier r2SCAN 100^3 grid: grid difference small (previously 100->150 changed VorLi by 1e-4); no 150^3 re-run for wB97X.",
]
(EV / "RCI13_EC2_WB97X_DENSITY.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# merge into higher-level + RCI13 evidence
for fn in ("RCI13_EC2_HIGHER_LEVEL.json", "RCI13_EC2_LIGAND_STAB.json"):
    p = EV / fn; d = json.loads(p.read_text(encoding="utf-8"))
    d.setdefault("higher_level_wb97x", {})["density"] = {"job_id": JOB_ID, "job": JOB, "energy_Eh": rec["energy_Eh"], "terminated_normally": rec["terminated_normally"],
                                                          "spin_density": rec["spin_density_cube"], "atomic_spin_populations": pw, "verdict": rec["verdict"], "verdict_reasons": reasons,
                                                          "evidence": "RCI13_EC2_WB97X_DENSITY.json"}
    if fn == "RCI13_EC2_LIGAND_STAB.json":
        d["status"] = ("DONE (r2SCAN-3c/SMD STAB stable) + higher-level wB97X-D4/def2-TZVP/SMD Opt+AnFreq done (0 imaginary mode after follow-up); "
                       "wB97X spin density " + ("LIGAND-CENTRED (NOT_LI_CENTERED)" if reasons else "LI_CENTERED") + " at the wB97X minimum; see higher_level_wb97x and RCI13_EC2_WB97X_DENSITY.json")
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(json.dumps({"energy": rec["energy_Eh"], "s2": rec["s2_last"], "terminated": rec["terminated_normally"], "cube": rec["spin_density_cube"],
                  "mulliken_li": pw["mulliken"]["spin_li"] if pw.get("mulliken") else None, "loewdin_li": lo, "verdict": rec["verdict"], "reasons": reasons}, ensure_ascii=False, indent=1))
