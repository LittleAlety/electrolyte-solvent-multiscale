#!/usr/bin/env python3
"""CFM10 prep: [Li(EC)2]+ n=2 ethylene-carbonate control candidates.
Base: optimized r2SCAN-3c/SMD monodentate [Li(EC)]+ cation (ea_r3_li_ec_cation_opt, Li-O(carbonyl) 1.85 A).
Second EC: neutral r2SCAN-3c/SMD EC (ea_ec_neutral); carbonyl O (index 0) lone pair = unit(O0 - C1)
pointing at Li; initial Li-O = 1.90 A. Two initial poses:
  trans: second O on the opposite side of Li from the first Li-O bond (target CN=2, ~180 deg)
  cis  : second O at ~90 deg to the first Li-O bond (target CN=2, bent)
Rotation of the incoming EC about the Li-O axis is scanned in 10 deg steps for the largest
minimum distance to the existing fragment. Only inputs are written here; nothing is submitted."""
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


def write_job(name, atoms, comment, walltime="01:30:00"):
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


def main():
    first = read_xyz(RES / "ea_r3_li_ec_cation_opt/job.xyz")
    fels = [a[0] for a in first]; fp = np.array([a[1] for a in first])
    li = fp[fels.index("Li")]
    o_first = [i for i, e in enumerate(fels) if e == "O" and np.linalg.norm(fp[i] - li) < 2.3]
    assert len(first) == 11 and len(o_first) == 1, "base is not the monodentate Li(EC)+ cation"
    u1 = unit(fp[o_first[0]] - li)
    print("base [Li(EC)]+ natoms", len(first), "Li-O(carbonyl)", round(float(np.linalg.norm(fp[o_first[0]] - li)), 3), "A")

    sec = read_xyz(RES / "ea_ec_neutral/job.xyz")
    sels = [a[0] for a in sec]; sp = np.array([a[1] for a in sec])
    assert len(sec) == 10 and sels[0] == "O" and sels[1] == "C"
    o0 = sp[0]; c1 = sp[1]
    lp = unit(o0 - c1)  # carbonyl lone-pair direction, away from C
    existing = np.array([fp[j] for j in range(len(fp)) if fels[j] != "Li"])

    # cis direction: any unit vector perpendicular to u1
    tmp = np.array([1.0, 0, 0]) if abs(u1[0]) < 0.9 else np.array([0, 1.0, 0])
    uperp = unit(np.cross(u1, tmp))
    poses = {"trans": -u1, "cis": uperp}
    for tag, u in poses.items():
        L = 1.90
        t = li + L * u
        R0 = rot_align(lp, -u)
        q0 = np.array([o0 + R0 @ (pp - o0) + (t - o0) for pp in sp])
        best = None
        for deg in range(0, 360, 10):
            R = rot_axis(u, math.radians(deg))
            q = t + (q0 - t) @ R.T
            md = float(np.linalg.norm(q[:, None, :] - existing[None, :, :], axis=2).min())
            if best is None or md > best[0]:
                best = (md, deg, q)
        md, deg, q = best
        atoms = [(fels[i], fp[i]) for i in range(len(fp))] + [(sels[i], q[i]) for i in range(len(q))]
        name = f"cfm10_ec2_{tag}_cation_opt"
        d = write_job(name, atoms, f"[Li(EC)2]+ n=2 control, {tag} initial pose: first EC from optimized monodentate cation, second EC from neutral r2SCAN EC, carbonyl O toward Li")
        pos = np.array([x[1] for x in atoms]); dm = 1e9
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                dm = min(dm, float(np.linalg.norm(pos[i] - pos[j])))
        oo = [(k, round(float(np.linalg.norm(q[k] - li)), 3)) for k in range(6) if sels[k] == "O"]
        print(f"{tag}: rotation {deg} deg, min dist to existing fragment {md:.3f} A, second EC O-Li {oo}, min interatomic {dm:.3f} A -> {d}")


if __name__ == "__main__":
    main()
