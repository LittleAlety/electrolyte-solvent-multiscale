#!/usr/bin/env python3
"""EA12 R2 (full, step 1): anion-relaxed gas-phase microsolvated dimers at r2SCAN-3c.

Take the neutral r2SCAN-3c gas-phase optimised dimer geometries, and re-optimise as the ANION
(charge -1, mult 2), gas phase (no SMD), with analytic frequencies (Opt AnFreq) to test whether
explicit microsolvation + relaxation can bind the excess electron without a continuum.

Systems: (DME)2 32 atoms, AN-DME 22 atoms, (AN)2 12 atoms. 4 cores each, 3 h limit.
Outputs (on success): adiabatic EA_dimer = E(neutral dimer Opt) - E(anion dimer Opt) (both r2SCAN-3c gas),
plus ZPE and imaginary-frequency counts for the anion.
"""
from __future__ import annotations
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

INP = """! r2SCAN-3c TightSCF SlowConv Opt AnFreq
%maxcore 2000
%pal nprocs 4 end
%scf MaxIter 400 end
%geom MaxIter 250 end
* xyzfile -1 2 job.xyz
"""

SOURCES = {
    "dme2": "dimer_dme__dme",
    "andme": "dimer_acetonitrile__dme",
    "an2": "ea_r2_an2_neutral_opt",
}


def xyz_block(path: Path) -> str:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(lines[0].strip())
    return "\n".join(lines[: n + 2]) + "\n"


def main() -> None:
    for tag, src in SOURCES.items():
        g = RES / src / "job.xyz"
        assert g.exists(), g
        name = f"ea_r2_anionopt_{tag}"
        d = JOBS / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "job.xyz").write_text(xyz_block(g), encoding="utf-8")
        (d / "job.inp").write_text(INP, encoding="utf-8")
        (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", "03:00:00"), encoding="utf-8")
        print("prepared", name, "from", src)


if __name__ == "__main__":
    main()
