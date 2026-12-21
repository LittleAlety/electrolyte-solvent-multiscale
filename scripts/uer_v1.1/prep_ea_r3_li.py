#!/usr/bin/env python3
"""EA12 R3 (preliminary): Li+ coordination — build Li+–solvent complexes from r2SCAN-3c SMD(acetonitrile)
optimised neutral monomer geometries and prepare cation optimisation jobs (charge +1, mult 1) at the same
level. A follow-up step computes the neutral radical (charge 0, mult 2) at the cation geometry -> vertical
EA of the Li+-coordinated complex = E(cation) - E(neutral radical).
"""
from __future__ import annotations
import math
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"

SBATCH = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time={time}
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

OPT_INP = """! r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile)
%maxcore 2000
%pal nprocs 4 end
%scf MaxIter 400 end
%geom MaxIter 200 end
* xyzfile 1 1 job.xyz
"""

SP_INP = """! r2SCAN-3c TightSCF SlowConv SMD(acetonitrile)
%maxcore 2000
%pal nprocs 4 end
%scf MaxIter 500 end
* xyzfile 0 2 job.xyz
"""


def read_xyz(path: Path):
    L = path.read_text(encoding="utf-8").splitlines()
    n = int(L[0].strip())
    out = []
    for l in L[2:2 + n]:
        t = l.split()
        out.append((t[0], float(t[1]), float(t[2]), float(t[3])))
    return out


def write_xyz(path: Path, atoms, comment="Li+ complex initial pose"):
    lines = [str(len(atoms)), comment]
    for el, x, y, z in atoms:
        lines.append(f"{el:2s} {x:14.8f} {y:14.8f} {z:14.8f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v)


def add(a, b, s=1.0):
    return tuple(x + s * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def build():
    poses = {}
    # acetonitrile: Li+ along the N lone pair (N...Li linear)
    at = read_xyz(RES / "ea_r2scopt_acetonitrile_neutral/job.xyz")
    n = at[2][1:]; c = at[1][1:]
    u = unit(sub(n, c))
    li = add(n, u, 1.95)
    poses["acetonitrile"] = at + [("Li", *li)]
    # DME: extended trans O-C-C-O geometry puts the C-C bond at the inversion centre, so a bridging Li+
    # pose clashes with the CH2 carbons. Start monodentate at O1 along its lone-pair bisector (away from C0, C2);
    # the optimisation may fold the chain to chelate.
    at = read_xyz(RES / "ea_r2sc_dme_neutral/job.xyz")
    o1 = at[1][1:]
    c0 = at[0][1:]; c2 = at[2][1:]
    u0 = unit(sub(c0, o1)); u2 = unit(sub(c2, o1))
    bis = unit(add(u0, u2))
    li = add(o1, bis, -1.90)
    poses["dme"] = at + [("Li", *li)]
    # EC: Li+ along the carbonyl C=O bond beyond O0
    at = read_xyz(RES / "ea_r2sc_ec_neutral/job.xyz")
    o = at[0][1:]; c = at[1][1:]
    u = unit(sub(o, c))
    li = add(o, u, 1.85)
    poses["ec"] = at + [("Li", *li)]
    # DMC: Li+ along the carbonyl C=O bond beyond O3
    at = read_xyz(RES / "ea_r2scopt_dmc_neutral/job.xyz")
    o = at[3][1:]; c = at[2][1:]
    u = unit(sub(o, c))
    li = add(o, u, 1.85)
    poses["dmc"] = at + [("Li", *li)]
    return poses


def main() -> None:
    poses = build()
    for sol, atoms in poses.items():
        name = f"ea_r3_li_{sol}_cation_opt"
        d = JOBS / name
        d.mkdir(parents=True, exist_ok=True)
        write_xyz(d / "job.xyz", atoms, f"Li+ + {sol}, initial pose from r2SCAN-3c SMD neutral geometry")
        (d / "job.inp").write_text(OPT_INP, encoding="utf-8")
        (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", "02:00:00"), encoding="utf-8")
        li = atoms[-1]
        # nearest heavy-atom distance check
        dists = []
        for el, x, y, z in atoms[:-1]:
            dd = math.dist((x, y, z), li[1:])
            if el != "H":
                dists.append((round(dd, 3), el))
        print("prepared", name, "natoms", len(atoms), "Li nearest heavy atoms", sorted(dists)[:4])
    # follow-up: neutral-radical SP (charge 0, mult 2) at each converged cation geometry
    for sol in poses:
        g = RES / f"ea_r3_li_{sol}_cation_opt" / "job.xyz"
        if not g.exists():
            continue
        atoms = read_xyz(g)
        name = f"ea_r3_li_{sol}_radical_sp"
        d = JOBS / name
        d.mkdir(parents=True, exist_ok=True)
        write_xyz(d / "job.xyz", atoms, f"neutral radical (charge 0, mult 2) SP at Li+-{sol} cation optimized geometry")
        (d / "job.inp").write_text(SP_INP, encoding="utf-8")
        (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", "01:00:00"), encoding="utf-8")
        print("prepared", name, "natoms", len(atoms))


if __name__ == "__main__":
    main()
