#!/usr/bin/env python3
"""EA12 R2 (explicit microsolvation, preliminary): vertical electron attachment to neutral solvent dimers.

Question: can one explicit solvent molecule stabilise the excess electron in the gas phase (no continuum)?
Model: neutral dimers already optimised at r2SCAN-3c in the gas phase (dimer jobs, no SMD):
  dme__dme              E = -617.566616555985 Eh
  acetonitrile__dme     E = -441.502664179557 Eh
For each dimer: single point r2SCAN-3c (gas, no SMD) for the neutral (0,1) and the anion (-1,2) at the
SAME neutral-optimised geometry -> vertical EA = E(neutral) - E(anion) at fixed geometry.
Also prepares a neutral acetonitrile dimer optimisation (no converged AN__AN geometry was found locally).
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

SP_INP = """! r2SCAN-3c TightSCF SlowConv
%maxcore 2000
%pal nprocs 4 end
%scf MaxIter 400 end
* xyzfile {charge} {mult} job.xyz
"""

OPT_INP = """! r2SCAN-3c TightSCF Opt
%maxcore 2000
%pal nprocs 4 end
%geom MaxIter 250 end
* xyzfile 0 1 job.xyz
"""


def xyz_block(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    n = int(lines[0].strip())
    return "\n".join(lines[: n + 2]) + "\n"


def write_job(name: str, xyz: str, inp: str, time: str) -> None:
    d = JOBS / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "job.xyz").write_text(xyz, encoding="utf-8")
    (d / "job.inp").write_text(inp, encoding="utf-8")
    (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", time), encoding="utf-8")
    print("prepared", name)


def main() -> None:
    for tag, src in (("dme2", "dimer_dme__dme"), ("andme", "dimer_acetonitrile__dme")):
        g = RES / src / "job.xyz"
        assert g.exists(), g
        xyz = xyz_block(g)
        write_job(f"ea_r2_micro_{tag}_neutral", xyz, SP_INP.format(charge=0, mult=1), "02:00:00")
        write_job(f"ea_r2_micro_{tag}_anion", xyz, SP_INP.format(charge=-1, mult=2), "02:00:00")
    # neutral AN dimer optimisation from the MMFF pose used for the dimer jobs
    g = JOBS / "dimer_acetonitrile__acetonitrile" / "job.xyz"
    assert g.exists(), g
    write_job("ea_r2_an2_neutral_opt", xyz_block(g), OPT_INP, "02:00:00")
    # once the AN dimer optimisation has converged, SP neutral/anion at the optimised geometry
    gopt = RES / "ea_r2_an2_neutral_opt" / "job.xyz"
    if gopt.exists():
        xyz = xyz_block(gopt)
        write_job("ea_r2_micro_an2_neutral", xyz, SP_INP.format(charge=0, mult=1), "02:00:00")
        write_job("ea_r2_micro_an2_anion", xyz, SP_INP.format(charge=-1, mult=2), "02:00:00")


if __name__ == "__main__":
    main()
