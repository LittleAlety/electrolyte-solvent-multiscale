#!/usr/bin/env python3
"""EA12 R3 follow-up: relax the one-electron-reduced Li+-solvent complexes (charge 0, mult 2) at
r2SCAN-3c/SMD(acetonitrile) with analytic frequencies, starting from the radical SP geometry
(= cation-optimized geometry). Tests whether the Li(0)-solvent adduct is a minimum and how far
it relaxes (adiabatic EA of the complex vs the vertical EA computed before)."""
from __future__ import annotations
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"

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

INP = """! r2SCAN-3c TightSCF SlowConv Opt AnFreq SMD(acetonitrile)
%maxcore 2000
%pal nprocs 4 end
%scf MaxIter 400 end
%geom MaxIter 250 end
* xyzfile 0 2 job.xyz
"""


def main() -> None:
    for sol in ("acetonitrile", "dme", "ec", "dmc"):
        g = JOBS / f"ea_r3_li_{sol}_radical_sp" / "job.xyz"
        assert g.exists(), g
        lines = g.read_text(encoding="utf-8", errors="replace").splitlines()
        n = int(lines[0].strip())
        block = "\n".join(lines[: n + 2]) + "\n"
        name = f"ea_r3_li_{sol}_radical_opt"
        d = JOBS / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "job.xyz").write_text(block, encoding="utf-8")
        (d / "job.inp").write_text(INP, encoding="utf-8")
        (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", "02:00:00"), encoding="utf-8")
        print("prepared", name, "natoms", n)


if __name__ == "__main__":
    main()
