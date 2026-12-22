#!/usr/bin/env python3
"""CFM09 prep: [Li(DME)3]+ initial guesses built from scratch around a central Li+.

Ligand template: the r2SCAN-3c/SMD optimized bidentate chelate of [Li(DME)]+
(results/orca_jobs/ea19_dme_bidentate_cation_opt/job.xyz, O1...O4 = 2.66 A, Li-O ~1.92 A,
O-Li-O ~88 deg). Six octahedral donor vertices +-x, +-y, +-z at Li-O = d = OO/sqrt(2).
  A) cfm09_dme3_2bi1mono_cation_opt : two bidentate chelates on (+x,+y) and (-x,+z) plus one
     monodentate DME on (-y) (neutral r2SCAN DME, lone pair toward Li, Li-O 2.0 A); (-z) vacant.
     Initial target CN=5 (2 bidentate + 1 monodentate).
  B) cfm09_dme3_3bi_cation_opt    : three bidentate chelates on (+x,+y), (-x,+z), (-y,-z).
     Initial target CN=6 (three bidentate).
For every ligand the rotation about the O-O axis (or Li-O axis for the monodentate) is scanned
in 10 degree steps to maximise the minimum distance to already placed ligand atoms.
Coordination is NOT assumed in the analysis: it will be determined from the optimized geometry.
Only inputs are written here; nothing is submitted by this script."""
from __future__ import annotations
import math
import numpy as np
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"; RES = RUN / "results/orca_jobs"

VERTS = {"+x": [1, 0, 0], "-x": [-1, 0, 0], "+y": [0, 1, 0], "-y": [0, -1, 0], "+z": [0, 0, 1], "-z": [0, 0, -1]}


def read_xyz(path):
    L = Path(path).read_text(encoding="utf-8", errors="replace").splitlines(); n = int(L[0].strip())
    return [(t[0], np.array([float(t[1]), float(t[2]), float(t[3])])) for t in (l.split() for l in L[2:2 + n])]


def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def rot_axis(axis, ang):
    axis = unit(axis); x, y, z = axis; c, s = math.cos(ang), math.sin(ang)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def rot_align(a, b):
    a = unit(a); b = unit(b); v = np.cross(a, b); c = float(np.dot(a, b))
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else -np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1.0 + c)


def write_job(name, atoms, comment, walltime="03:00:00"):
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    lines = [str(len(atoms)), comment]
    for el, pos in atoms:
        lines.append(f"{el:2s} {pos[0]:16.10f} {pos[1]:16.10f} {pos[2]:16.10f}")
    (d / "job.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "job.inp").write_text("! r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile)\n%maxcore 2500\n%pal nprocs 4 end\n%scf MaxIter 500 end\n%geom MaxIter 150 end\n* xyzfile 1 1 job.xyz\n", encoding="utf-8")
    (d / "run.sbatch").write_text(f"""#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time={walltime}
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
export TMPDIR="$SLURM_SUBMIT_DIR/tmp-${{SLURM_JOB_ID}}"; mkdir -p "$TMPDIR"
export TMP="$TMPDIR" TEMP="$TMPDIR"
"$ORCA_DIR/orca" job.inp > job.out 2>&1
echo "orca exit=$?"
grep -E "FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY" job.out | tail -2
rm -rf "$TMPDIR"
""", encoding="utf-8")
    return d


def map_chelate(p, li_t, pair, d):
    """rigidly map the template chelate (O1,O4 and Li) onto two octahedral donor vertices
    at Li-O distance d; the Li-O-O frame fixes the orientation (no free rotation)."""
    o1, o4 = p[1], p[4]
    v1 = o1 - li_t; v4 = o4 - li_t
    va, vb = pair
    t1 = d * np.array(VERTS[va], float); t2 = d * np.array(VERTS[vb], float)
    # orthonormal frame of the template Li-O vectors -> orthonormal frame of the target donor directions
    e1 = unit(v1); e2 = unit(v4 - e1 * np.dot(v4, e1)); e3 = np.cross(e1, e2)
    f1 = unit(t1); f2 = unit(t2 - f1 * np.dot(t2, f1)); f3 = np.cross(f1, f2)
    R = np.stack([f1, f2, f3], axis=1) @ np.stack([e1, e2, e3], axis=1).T
    assert abs(np.linalg.det(R) - 1.0) < 1e-8
    # O1 lands exactly on vertex va; O4 lands on vb up to the 88 vs 90 deg bite difference (< 2 deg)
    q1 = R @ v1; q4 = R @ v4
    assert np.dot(q1 / np.linalg.norm(q1), f1) > 1 - 1e-9
    assert np.dot(q4 / np.linalg.norm(q4), f2) > 0.999
    return (p - li_t) @ R.T


def mirror_z(p):
    q = np.array(p, float).copy(); q[:, 2] *= -1.0
    return q


def min_inter(qs):
    md = 1e9
    for i in range(len(qs)):
        for j in range(i + 1, len(qs)):
            md = min(md, float(np.linalg.norm(qs[i][:, None, :] - qs[j][None, :, :], axis=2).min()))
    return md


def main():
    tmpl = read_xyz(RES / "ea19_dme_bidentate_cation_opt/job.xyz")
    tels = [a[0] for a in tmpl]; tp = np.array([a[1] for a in tmpl])
    assert tels[-1] == "Li" and len(tmpl) == 17
    els = tels[:16]; p_orig = tp[:16]; li_orig = tp[16]
    p_mir = mirror_z(p_orig); li_mir = mirror_z(tp)[16]
    dOO = float(np.linalg.norm(p_orig[1] - p_orig[4])); d = dOO / math.sqrt(2)
    print("template chelate O-O %.3f A -> octahedral Li-O d = %.3f A" % (dOO, d))

    # ---------- B: three bidentate: (+x,+y) mirror, (-x,+z) orig, (-y,-z) orig ----------
    combosB = [(("+x", "+y"), "mirror"), (("-x", "+z"), "orig"), (("-y", "-z"), "orig")]
    qB = []
    for pair, var in combosB:
        q = map_chelate(p_mir if var == "mirror" else p_orig, li_mir if var == "mirror" else li_orig, pair, d)
        qB.append(q)
    mdB = min_inter(qB)
    print("B assembly %s -> min inter-ligand distance %.3f A" % (combosB, mdB))
    atomsB = [(els[i], qB[k][i]) for k in range(3) for i in range(16)] + [("Li", np.zeros(3))]
    dB = write_job("cfm09_dme3_3bi_cation_opt", atomsB,
                   "[Li(DME)3]+ candidate B: three bidentate DME on octahedral vertices (+x,+y)(-x,+z)(-y,-z); template = optimized EA19 bidentate chelate; initial target CN=6")

    # ---------- A: two bidentate + one monodentate ----------
    # chelates: (+x,+y) mirror and (+z,-y) orig ; monodentate on -z (vacant: -x)
    qA1 = map_chelate(p_mir, li_mir, ("+x", "+y"), d)
    qA2 = map_chelate(p_orig, li_orig, ("+z", "-y"), d)
    mono = read_xyz(RES / "ea_r2sc_dme_neutral/job.xyz")
    mels = [x[0] for x in mono]; mp = np.array([x[1] for x in mono])
    om = mp[1]; lp = -unit(unit(mp[0] - om) + unit(mp[2] - om))
    L = 2.0; u = np.array(VERTS["-z"], float); t = L * u
    R0 = rot_align(lp, -u)
    q0 = np.array([om + R0 @ (pp - om) + (t - om) for pp in mp])
    best = None
    for phi in range(0, 360, 10):
        R = rot_axis(u, math.radians(phi))
        q = q0 @ R.T  # rotation about axis u through Li at origin; t lies on u
        md = min(float(np.linalg.norm(q[:, None, :] - qA1[None, :, :], axis=2).min()),
                 float(np.linalg.norm(q[:, None, :] - qA2[None, :, :], axis=2).min()))
        if best is None or md > best[0]:
            best = (md, phi, q)
    md, phi, qm = best
    print("A assembly chelates (+x,+y)mirror (+z,-y)orig, monodentate -z: rotation %d deg, mono-to-chelate min %.3f A, chelate-chelate min %.3f A; O-Li %.3f A" % (
        phi, md, float(np.linalg.norm(qA1[:, None, :] - qA2[None, :, :], axis=2).min()), float(np.linalg.norm(qm[1]))))
    atomsA = [(els[i], qA1[i]) for i in range(16)] + [(els[i], qA2[i]) for i in range(16)] + [(mels[i], qm[i]) for i in range(16)] + [("Li", np.zeros(3))]
    dA = write_job("cfm09_dme3_2bi1mono_cation_opt", atomsA,
                   "[Li(DME)3]+ candidate A: two bidentate DME on (+x,+y)(+z,-y) + one monodentate DME on -z; ligands from optimized EA19 chelate and neutral r2SCAN DME; initial target CN=5")

    for tag, at in (("A", atomsA), ("B", atomsB)):
        pos = np.array([x[1] for x in at]); els_t = [x[0] for x in at]
        dm = 1e9; pair = None
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                dd = float(np.linalg.norm(pos[i] - pos[j]))
                if dd < dm:
                    dm = dd; pair = (i, els_t[i], j, els_t[j])
        print(tag, "natoms", len(at), "min interatomic distance %.3f A" % dm, pair)
        frags = [range(0, 16), range(16, 32), range(32, 48)]
        for x in range(3):
            for y in range(x + 1, 3):
                dd = np.linalg.norm(pos[list(frags[x])][:, None, :] - pos[list(frags[y])][None, :, :], axis=2).min()
                print("   frag%d-frag%d min %.3f A" % (x + 1, y + 1, float(dd)))
        li = pos[-1]
        for x in range(3):
            oidx = [k for k in frags[x] if els_t[k] == "O"]
            print("   frag%d O-Li distances" % (x + 1), [round(float(np.linalg.norm(pos[k] - li)), 3) for k in oidx])


if __name__ == "__main__":
    main()
