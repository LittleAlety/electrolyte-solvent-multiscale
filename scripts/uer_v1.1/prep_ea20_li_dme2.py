#!/usr/bin/env python3
"""EA20 coordination-number boundary, first candidate n=2: build [Li(DME)2]+ from the
r2SCAN-3c/SMD-optimized bidentate Li+-(DME) cation (first DME) plus a second neutral DME molecule
(r2SCAN-3c/SMD optimized) placed with one ether O pointing at Li along its lone-pair bisector.
Scans rotation about the Li-O(second) axis to avoid clashes; writes the cation Opt input."""
from __future__ import annotations
import math
import numpy as np
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"


def read_xyz(path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines(); n = int(L[0].strip())
    return [(t[0], np.array([float(t[1]), float(t[2]), float(t[3])])) for t in (l.split() for l in L[2:2 + n])]


def unit(v):
    return v / np.linalg.norm(v)


def rot_axis(axis, ang):
    axis = unit(axis); x, y, z = axis; c, s = math.cos(ang), math.sin(ang)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def main():
    first = read_xyz(RES / "ea19_dme_bidentate_cation_opt/job.xyz")
    els1 = [a[0] for a in first]; p1 = np.array([a[1] for a in first])
    li_idx = els1.index("Li"); li = p1[li_idx]
    o_idx = [i for i, e in enumerate(els1) if e == "O" and np.linalg.norm(p1[i] - li) < 2.3]
    print("first DME coordinating O indices", o_idx, [round(float(np.linalg.norm(p1[i] - li)), 3) for i in o_idx])
    mean_u = unit(sum(unit(p1[i] - li) for i in o_idx))
    u = -mean_u  # open side opposite the chelating oxygens
    # second neutral DME
    sec = read_xyz(RES / "ea_r2sc_dme_neutral/job.xyz")
    els2 = [a[0] for a in sec]; p2 = np.array([a[1] for a in sec])
    # O1 index 1, bonded C0 and C2
    o1 = p2[1]; c0 = p2[0]; c2 = p2[2]
    lp = -unit(unit(c0 - o1) + unit(c2 - o1))  # lone-pair direction at O1 (away from carbons)
    # rotation R mapping lp -> -u (so Li lies along lone pair)
    a = unit(lp); b = -u
    v = np.cross(a, b); c = float(np.dot(a, b))
    if np.linalg.norm(v) < 1e-8:
        R0 = np.eye(3) if c > 0 else -np.eye(3)
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R0 = np.eye(3) + vx + vx @ vx * (1.0 / (1.0 + c))
    target_o = li + u * 1.95
    q0 = np.array([o1 + R0 @ (p - o1) + (target_o - o1) for p in p2])  # O1 maps to target_o
    # scan rotation about axis through O1 along u
    best = None
    for deg in range(0, 360, 15):
        ang = math.radians(deg)
        R = rot_axis(u, ang)
        q = np.array([target_o + R @ (p - target_o) for p in q0])
        # min distance between second DME atoms and first DME atoms (exclude Li) and to Li
        mind = min(np.linalg.norm(q[i] - p1[j]) for i in range(len(q)) for j in range(len(p1)) if j != li_idx)
        if best is None or mind > best[0]:
            best = (mind, deg, q)
    mind, deg, q = best
    print(f"second DME rotation {deg} deg: min inter-fragment distance {mind:.3f} A; second O1-Li {np.linalg.norm(q[1]-li):.3f} A")
    all_atoms = [(els1[i], p1[i]) for i in range(len(p1))] + [(els2[i], q[i]) for i in range(len(q))]
    name = "ea20_li_dme2_cation_opt"
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    lines = [str(len(all_atoms)), "[Li(DME)2]+ candidate n=2: bidentate first DME + monodentate second DME"]
    for el, p in all_atoms:
        lines.append(f"{el:2s} {p[0]:16.10f} {p[1]:16.10f} {p[2]:16.10f}")
    (d / "job.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "job.inp").write_text("! r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile)\n%maxcore 2000\n%pal nprocs 4 end\n%scf MaxIter 400 end\n%geom MaxIter 200 end\n* xyzfile 1 1 job.xyz\n", encoding="utf-8")
    (d / "run.sbatch").write_text("""#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=ea20_li_dme2_cation_opt__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time=02:30:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
export TMPDIR="$SLURM_SUBMIT_DIR/tmp-${SLURM_JOB_ID}"; mkdir -p "$TMPDIR"
export TMP="$TMPDIR" TEMP="$TMPDIR"
"$ORCA_DIR/orca" job.inp > job.out 2>&1
echo "orca exit=$?"
grep -E "FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY" job.out | tail -2
rm -rf "$TMPDIR"
""", encoding="utf-8")
    print("prepared", name, "natoms", len(all_atoms))


if __name__ == "__main__":
    main()
