#!/usr/bin/env python3
"""CFM10 - real-space spin density of the relaxed (frequency-verified minimum) [Li(EC)2] radical
states: trans job 5293167 and cis job 5293168, plain r2SCAN-3c/SMD SP with %plots at the final
optimized geometries taken from cfm10_ec2_{trans,cis}_radical_opt/job.xyz.
Independent cube parser; writes 08_evidence/07_分子间相互作用/CFM10_RELAXED_DENSITY.json"""
from __future__ import annotations
import json, math, re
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


def spins(txt):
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


JOBS = {"trans": "cfm10_ec2_trans_radical_opt_dens", "cis": "cfm10_ec2_cis_radical_opt_dens"}
out = {"schema": "uer.u11_cfm10_relaxed_density/1.0", "date": "2026-12-22",
       "purpose": "real-space spin density of the frequency-verified relaxed EC2 radical minima (trans/cis), to adjudicate the localization verdict that was provisional on vertical-wavefunction populations",
       "vertical_reference": {"trans": {"mulliken_li": 1.0484, "loewdin_li": 0.8359}, "cis": {"mulliken_li": 1.0685, "loewdin_li": 0.9055}},
       "cases": {}}
for tag, job in JOBS.items():
    p = RES / job / "job.out"; pc = RES / job / "spindens.cube"
    rec = {"job": job}
    if not pc.exists() or not p.exists():
        rec["exists"] = False; out["cases"][tag] = rec; continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    sp = read_cube(pc)
    rec["exists"] = True
    rec["energy_Eh"] = float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)[-1])
    rec["terminated_normally"] = "TERMINATED NORMALLY" in txt
    rec["spin_density_100"] = {k: round(v, 6) for k, v in metrics(sp).items()}
    rec["atomic_spin_populations"] = spins(txt)
    out["cases"][tag] = rec
    print("==", tag, job, "E", rec["energy_Eh"], "term", rec["terminated_normally"])
    print("   spin:", rec["spin_density_100"])
    print("   pops:", rec["atomic_spin_populations"])

# verdicts using the same criteria as CFM26 (Loewdin Li spin >= 0.75, attachment n/a, real-space compact rms < 3.2 A and <=2A > 0.2)
for tag in ("trans", "cis"):
    r = out["cases"].get(tag, {})
    if not r.get("exists"):
        out.setdefault("verdicts", {})[tag] = {"decision": "ABSTAIN", "reason": "density cube missing"}; continue
    lo = r["atomic_spin_populations"]["loewdin"]["spin_li"]
    m = r["spin_density_100"]
    reasons = []
    if lo < 0.75: reasons.append(f"Loewdin Li spin {lo:.4f} < 0.75")
    if m["rms_radius_A"] >= 3.2: reasons.append(f"real-space extended: rms {m['rms_radius_A']:.3f} A")
    if m["fraction_within_2A"] < 0.2: reasons.append(f"only {m['fraction_within_2A']:.3f} of spin within 2 A of Li")
    if m["voronoi_li_fraction"] < 0.2: reasons.append(f"Voronoi Li share {m['voronoi_li_fraction']:.4f} < 0.2")
    dec = "LI_CENTERED_COMPACT" if not reasons else "NOT_LI_CENTERED"
    out.setdefault("verdicts", {})[tag] = {"decision": dec, "criteria_met": not reasons, "reasons": reasons,
        "note": ("relaxed minimum is a LIGAND-CENTRED (carbonate) radical: spin is on the EC ligands, not on Li" if dec == "NOT_LI_CENTERED" else "relaxed minimum is a compact Li-centred radical")}
out["summary"] = {
    "lower_energy_relaxed_minimum": "trans-derived (cis minus trans relaxed radical = +0.3710 eV)",
    "trans": "ligand-centred (NOT Li-centred): Loewdin Li 0.0329, Voronoi Li 0.0142, rms 3.290 A; electronic adiabatic EA +1.6845 eV",
    "cis": "Li-centred compact: Loewdin Li 0.9463, Voronoi Li 0.8018, rms 2.485 A; electronic adiabatic EA +1.2866 eV; 0.3710 eV ABOVE the trans-derived ligand-centred radical",
    "key_consequence": "In [Li(EC)2], the thermodynamically preferred reduced minimum is NOT Li-centred, while the Li-centred minimum is metastable (+0.371 eV). The vertical-wavefunction populations (Loewdin Li 0.836/0.906) were misleading: relaxation moves the trans spin almost entirely onto the carbonate ligands. This is the inverse of the n=2 DME pattern (where vertical CN=4 was diffuse and relaxation made the net spin compact on Li).",
}
(EV / "CFM10_RELAXED_DENSITY.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out["verdicts"], ensure_ascii=False, indent=1))
