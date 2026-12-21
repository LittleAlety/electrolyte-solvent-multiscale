#!/usr/bin/env python3
"""EA19 DME coordination conformers: build a bidentate-chelating Li+-(DME) starting geometry by
rotating the neutral r2SCAN-3c/SMD DME geometry around the C2-C3 bond (gauche conformer),
then placing Li+ between the two ether O atoms, and prepare the cation optimisation at
r2SCAN-3c/SMD(acetonitrile)."""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"


def read_xyz(path: Path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(L[0].strip())
    return [(t[0], float(t[1]), float(t[2]), float(t[3])) for t in (l.split() for l in L[2:2 + n])]


def rot_matrix(axis, angle):
    axis = axis / np.linalg.norm(axis)
    x, y, z = axis
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def main() -> None:
    atoms = read_xyz(RES / "ea_r2sc_dme_neutral/job.xyz")
    els = [a[0] for a in atoms]
    pos = np.array([a[1:] for a in atoms], dtype=float)
    assert els[:6] == ["C", "O", "C", "C", "O", "C"]
    # rotate the C3-side group around the C2->C3 axis to make the O1-C2-C3-O4 gauche (~60 deg)
    axis = pos[3] - pos[2]
    origin = pos[2]
    side = [4, 5, 12, 13, 14, 15]  # O4, C5 and its three H (H12..H15 are methyl H on C5)
    # confirm which H belong to C5: those within 1.2 A of C5
    c5 = pos[5]
    side_h = [i for i in range(6, 16) if np.linalg.norm(pos[i] - c5) < 1.3 and i not in (3, 4, 5)]
    side = sorted(set([4, 5] + side_h))
    best = None
    for deg in range(30, 181, 15):
        ang = math.radians(deg)
        R = rot_matrix(axis, ang)
        p = pos.copy()
        for i in side:
            p[i] = origin + R @ (pos[i] - origin)
        dOO = np.linalg.norm(p[1] - p[4])
        # clash check: min pairwise distance (excluding bonded-like <0.9 A)
        mind = min(np.linalg.norm(p[i] - p[j]) for i in range(len(p)) for j in range(i + 1, len(p)))
        if best is None or dOO < best[0]:
            best = (dOO, deg, p, mind)
    dOO, deg, p, mind = best
    print(f"selected rotation {deg} deg: O1...O4 = {dOO:.3f} A, min interatomic distance {mind:.3f} A, side atoms {side}")
    # place Li above the O-O midpoint, out of the O-C-C-O plane
    o1, o2 = p[1], p[4]
    mid = (o1 + o2) / 2
    oo = o1 - o2
    cc = p[3] - p[2]
    n = np.cross(oo, cc)
    n = n / np.linalg.norm(n)
    # choose direction that points away from the C2-C3 bond midpoint
    ccmid = (p[2] + p[3]) / 2
    if np.dot(n, mid - ccmid) < 0:
        n = -n
    # choose offset so Li-O distance ~1.95 A
    half = np.linalg.norm(oo) / 2
    offset = math.sqrt(max(1.95 ** 2 - half ** 2, 0.25))
    li = mid + n * offset
    atoms_out = [(els[i], *[float(x) for x in p[i]]) for i in range(len(p))] + [("Li", *[float(x) for x in li])]
    d_li_o1 = np.linalg.norm(li - o1); d_li_o2 = np.linalg.norm(li - o2)
    print(f"Li-O1 {d_li_o1:.3f}, Li-O4 {d_li_o2:.3f} A; Li distance to C2/C3 {np.linalg.norm(li-p[2]):.3f}/{np.linalg.norm(li-p[3]):.3f}")
    name = "ea19_dme_bidentate_cation_opt"
    d = JOBS / name
    d.mkdir(parents=True, exist_ok=True)
    lines = [str(len(atoms_out)), "bidentate Li+-(DME) initial pose: gauche DME (C2-C3 rotated), Li between O1 and O4"]
    for el, x, y, z in atoms_out:
        lines.append(f"{el:2s} {x:16.10f} {y:16.10f} {z:16.10f}")
    (d / "job.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sbatch = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=ea19_dme_bidentate_cation_opt__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time=01:30:00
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
"""
    (d / "run.sbatch").write_text(sbatch, encoding="utf-8")
    (d / "job.inp").write_text("! r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile)\n%maxcore 2000\n%pal nprocs 4 end\n%scf MaxIter 400 end\n%geom MaxIter 200 end\n* xyzfile 1 1 job.xyz\n", encoding="utf-8")
    # also save the neutral gauche DME geometry for reference
    ref = JOBS / "ea19_dme_gauche_neutral_ref"
    ref.mkdir(parents=True, exist_ok=True)
    lines2 = [str(len(p)), "gauche DME (C2-C3 rotated) reference geometry"]
    for i in range(len(p)):
        lines2.append(f"{els[i]:2s} {p[i][0]:16.10f} {p[i][1]:16.10f} {p[i][2]:16.10f}")
    (ref / "job.xyz").write_text("\n".join(lines2) + "\n", encoding="utf-8")
    print("prepared", name)


if __name__ == "__main__":
    main()
