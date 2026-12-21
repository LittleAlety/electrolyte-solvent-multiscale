#!/usr/bin/env python3
"""EA17 method/basis sensitivity (step 1): frozen-geometry single points for EC and DME at
wB97X-D4/def2-TZVP and wB97X-D4/def2-TZVPD, SMD(acetonitrile), for the Li+-solvent cation
(charge +1, mult 1) and the one-electron-reduced neutral radical (charge 0, mult 2) at the
same r2SCAN-3c/SMD-optimized cation geometry. Electronic state identity is judged from parsed
Mulliken and Loewdin spin populations (with threshold sensitivity via ea_state_acceptance)."""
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

INP = """! wB97X-D4 {basis} TightSCF SlowConv SMD(acetonitrile)
%maxcore 2000
%pal nprocs 4 end
%scf MaxIter 500 end
* xyzfile {charge} {mult} job.xyz
"""


def main() -> None:
    for sol in ("ec", "dme", "acetonitrile", "dmc"):
        g = JOBS / f"ea_r3_li_{sol}_radical_sp" / "job.xyz"
        assert g.exists(), g
        lines = g.read_text(encoding="utf-8", errors="replace").splitlines()
        n = int(lines[0].strip())
        block = "\n".join(lines[: n + 2]) + "\n"
        for basis in ("def2-TZVP", "def2-TZVPD"):
            tag = basis.lower()
            for role, charge, mult in (("cation", 1, 1), ("radical", 0, 2)):
                name = f"ea17_{sol}_{tag}_{role}_sp"
                d = JOBS / name
                d.mkdir(parents=True, exist_ok=True)
                (d / "job.xyz").write_text(block, encoding="utf-8")
                (d / "job.inp").write_text(INP.format(basis=basis, charge=charge, mult=mult), encoding="utf-8")
                (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", "02:00:00"), encoding="utf-8")
                print("prepared", name, "natoms", n)


if __name__ == "__main__":
    main()
