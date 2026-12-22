#!/usr/bin/env python3
"""CFM10 stage 2 prep: from a converged [Li(EC)2]+ cation geometry write the one-electron-reduced
radical inputs (charge 0, multiplicity 2) at the same level r2SCAN-3c/SMD(acetonitrile):
  <prefix>_radical_sp      : single point (vertical attachment)
  <prefix>_radical_sp_stab : single point + SCF stability analysis (STABPerform)
  <prefix>_radical_opt     : Opt AnFreq (adiabatic relaxation; only meaningful if SP shows binding)
Usage: python prep_cfm10_stage2.py <cation_job_name> <prefix>
Reads results/orca_jobs/<cation_job_name>/job.xyz; writes inputs to orca_jobs/<prefix>_*.
Only inputs are written; nothing is submitted."""
from __future__ import annotations
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"; RES = RUN / "results/orca_jobs"

SBATCH = """#!/bin/bash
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
"""

SP_INP = "! r2SCAN-3c TightSCF SlowConv SMD(acetonitrile)\n%maxcore 2500\n%pal nprocs 4 end\n%scf MaxIter 500 end\n* xyzfile 0 2 job.xyz\n"
STAB_INP = ("! r2SCAN-3c TightSCF SlowConv SMD(acetonitrile)\n%maxcore 2500\n%pal nprocs 4 end\n%scf MaxIter 500\n"
            "  STABPerform true\n  STABRestartUHFifUnstable false\n  STABMaxIter 500\n  STABDTol 1e-5\n  end\n* xyzfile 0 2 job.xyz\n")
OPT_INP = "! r2SCAN-3c TightSCF SlowConv Opt AnFreq SMD(acetonitrile)\n%maxcore 2500\n%pal nprocs 4 end\n%scf MaxIter 500 end\n%geom MaxIter 120 end\n* xyzfile 0 2 job.xyz\n"


def write(name, xyz_text, inp, walltime, comment):
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    lines = xyz_text.splitlines(); n = int(lines[0])
    body = [str(n), comment] + lines[2:2 + n]
    (d / "job.xyz").write_text("\n".join(body) + "\n", encoding="utf-8")
    (d / "job.inp").write_text(inp, encoding="utf-8")
    (d / "run.sbatch").write_text(SBATCH.format(name=name, walltime=walltime), encoding="utf-8")
    return d


def main():
    cation_job, prefix = sys.argv[1], sys.argv[2]
    src = RES / cation_job / "job.xyz"
    xyz = src.read_text(encoding="utf-8")
    n = int(xyz.splitlines()[0])
    assert n == 21, "expected 21-atom [Li(EC)2]+ cation geometry"
    for suffix, inp, wall, com in (
        ("_radical_sp", SP_INP, "00:30:00", f"[Li(EC)2]+ one-electron-reduced radical vertical SP at {cation_job} geometry; charge 0 mult 2"),
        ("_radical_sp_stab", STAB_INP, "00:40:00", f"[Li(EC)2]+ radical vertical SP + STAB at {cation_job} geometry; charge 0 mult 2"),
        ("_radical_opt", OPT_INP, "03:00:00", f"[Li(EC)2]+ radical Opt AnFreq from {cation_job} geometry; charge 0 mult 2"),
    ):
        d = write(prefix + suffix, xyz, inp, wall, com)
        print("wrote", d)


if __name__ == "__main__":
    main()
