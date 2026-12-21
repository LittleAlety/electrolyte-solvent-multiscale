#!/usr/bin/env python3
"""EA20 controls: build two [Li(DME)2]+ candidates with different target coordination:
  A) two monodentate DME (target CN=2): first DME from optimized monodentate Li+-(DME) cation, second trans DME.
  B) two bidentate DME (target CN=4): first DME from optimized bidentate Li+-(DME) cation, second gauche DME.
CN is determined later from final optimized geometry; initial target only. Writes cation Opt inputs."""
from __future__ import annotations
import math
import numpy as np
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"; RES = RUN / "results/orca_jobs"


def read_xyz(path):
    L = Path(path).read_text(encoding="utf-8", errors="replace").splitlines(); n = int(L[0].strip())
    return [(t[0], np.array([float(t[1]), float(t[2]), float(t[3])])) for t in (l.split() for l in L[2:2 + n])]


def unit(v):
    n = np.linalg.norm(v)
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


def place_and_scan(first_atoms, second_atoms, anchor_idx_second, anchor_target, second_axis_dir, li, u, first_li_excluded=True):
    # map second_axis_dir -> -u ; translate anchor to anchor_target ; scan rotation about u
    R0 = rot_align(second_axis_dir, -u)
    a0 = second_atoms[anchor_idx_second][1]
    q0 = np.array([a0 + R0 @ (p - a0) + (anchor_target - a0) for _, p in second_atoms])
    els1 = [a[0] for a in first_atoms]; p1 = np.array([a[1] for a in first_atoms])
    best = None
    for deg in range(0, 360, 10):
        R = rot_axis(u, math.radians(deg))
        q = np.array([anchor_target + R @ (p - anchor_target) for p in q0])
        # min distance of second DME atoms to first DME heavy/any atoms (exclude Li)
        mind = min(np.linalg.norm(q[i] - p1[j]) for i in range(len(q)) for j in range(len(p1)) if els1[j] != "Li")
        if best is None or mind > best[0]:
            best = (mind, deg, q)
    return best


def write_job(name, first_atoms, second_atoms, q, comment):
    els1 = [a[0] for a in first_atoms]; p1 = [a[1] for a in first_atoms]
    els2 = [a[0] for a in second_atoms]
    all_atoms = [(els1[i], p1[i]) for i in range(len(p1))] + [(els2[i], q[i]) for i in range(len(q))]
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    lines = [str(len(all_atoms)), comment]
    for el, p in all_atoms:
        lines.append(f"{el:2s} {p[0]:16.10f} {p[1]:16.10f} {p[2]:16.10f}")
    (d / "job.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "job.inp").write_text("! r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile)\n%maxcore 2000\n%pal nprocs 4 end\n%scf MaxIter 400 end\n%geom MaxIter 150 end\n* xyzfile 1 1 job.xyz\n", encoding="utf-8")
    (d / "run.sbatch").write_text(f"""#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time=02:30:00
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
    return all_atoms


def main():
    # ---------- A: two monodentate DME ----------
    first = read_xyz(RES / "ea_r3_li_dme_cation_opt/job.xyz")
    els = [a[0] for a in first]; p = np.array([a[1] for a in first])
    li_i = els.index("Li"); li = p[li_i]
    o_i = [i for i, e in enumerate(els) if e == "O"]
    oc = min(o_i, key=lambda i: np.linalg.norm(p[i] - li))
    print("A: first monodentate cation Li-O(coord)", oc, round(float(np.linalg.norm(p[oc] - li)), 3), "all O-Li", [(i, round(float(np.linalg.norm(p[i] - li)), 3)) for i in o_i])
    u = -unit(p[oc] - li)
    sec = read_xyz(RES / "ea_r2sc_dme_neutral/job.xyz")
    es = [a[0] for a in sec]; ps = np.array([a[1] for a in sec])
    o1 = ps[1]; c0 = ps[0]; c2 = ps[2]
    lp = -unit(unit(c0 - o1) + unit(c2 - o1))
    target_o = li + u * 1.95
    mind, deg, q = place_and_scan(first, sec, 1, target_o, lp, li, u)
    print(f"A: rotation {deg} deg min inter-fragment distance {mind:.3f} A; second O1-Li {np.linalg.norm(q[1]-li):.3f} A; second O4-Li {np.linalg.norm(q[4]-li):.3f} A")
    atomsA = write_job("ea20_li_dme2_2mono_cation_opt", first, sec, q, "[Li(DME)2]+ control A: two monodentate DME (initial target CN=2), first from optimized monodentate cation, second trans DME")
    print("prepared A natoms", len(atomsA))
    # ---------- B: two bidentate DME ----------
    firstB = read_xyz(RES / "ea19_dme_bidentate_cation_opt/job.xyz")
    elsB = [a[0] for a in firstB]; pB = np.array([a[1] for a in firstB]); liB = pB[elsB.index("Li")]
    oB = [i for i, e in enumerate(elsB) if e == "O" and np.linalg.norm(pB[i] - liB) <= 2.3]
    print("B: first bidentate Li-O contacts", [(i, round(float(np.linalg.norm(pB[i] - liB)), 3)) for i in oB])
    uB = -unit(sum(unit(pB[i] - liB) for i in oB))
    gau = read_xyz(JOBS / "ea19_dme_gauche_neutral_ref/job.xyz")
    eg = [a[0] for a in gau]; pg = np.array([a[1] for a in gau])
    o1g, o4g = pg[1], pg[4]; c2g, c3g = pg[2], pg[3]
    mid = (o1g + o4g) / 2; ccmid = (c2g + c3g) / 2
    dvec = unit(mid - ccmid)  # direction from C-C backbone toward O-O midpoint (chelating side)
    half = np.linalg.norm(o1g - o4g) / 2
    # we want mid at Li + d_target*u with Li-O ~1.95
    d_target = math.sqrt(max(1.95 ** 2 - half ** 2, 0.25))
    target_mid = liB + uB * d_target
    # rotation mapping dvec -> -u ; anchor = mid (not an atom). Handle manually with virtual anchor
    R0 = rot_align(dvec, -uB)
    q0 = np.array([mid + R0 @ (pp - mid) + (target_mid - mid) for pp in pg])
    best = None
    for deg in range(0, 360, 10):
        R = rot_axis(uB, math.radians(deg))
        qq = np.array([target_mid + R @ (pp - target_mid) for pp in q0])
        mind2 = min(np.linalg.norm(qq[i] - pB[j]) for i in range(len(qq)) for j in range(len(pB)) if elsB[j] != "Li")
        if best is None or mind2 > best[0]:
            best = (mind2, deg, qq)
    mind2, deg2, qB = best
    print(f"B: rotation {deg2} deg min inter-fragment distance {mind2:.3f} A; second O1-Li {np.linalg.norm(qB[1]-liB):.3f}, O4-Li {np.linalg.norm(qB[4]-liB):.3f} A; d_target {d_target:.3f}")
    atomsB = write_job("ea20_li_dme2_2bi_cation_opt", firstB, gau, qB, "[Li(DME)2]+ control B: two bidentate DME (initial target CN=4), first from optimized bidentate cation, second gauche DME")
    print("prepared B natoms", len(atomsB))


if __name__ == "__main__":
    main()
