#!/usr/bin/env python3
"""CFM08 stage-1: wB97X-D4/def2-TZVP spin/electron density cubes at the frozen r2SCAN geometry,
reusing the existing converged wB97X gbw files (MOREAD). Purpose: test whether the diffuse character
of the CN=4 vertical state persists at a hybrid/D4 level (i.e. is not an r2SCAN-3c artifact)."""
from __future__ import annotations
import shutil
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"
JOBS = RUN / "orca_jobs"
SB = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time=00:50:00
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

CASES = [
    ("cfm08_cn4v_wb97x_cation_dens", "ea20_li_dme2_2bi_wb97x_tzvp_cation_sp", "ea20_li_dme2_2bi_cation_opt", 1, 1, True),
    ("cfm08_cn4v_wb97x_radical_dens", "ea20_li_dme2_2bi_wb97x_tzvp_radical_sp", "ea20_li_dme2_2bi_radical_sp", 0, 2, False),
    ("cfm08_cn3v_wb97x_cation_dens", "ea20_li_dme2_wb97x_tzvp_cation_sp", "ea20_li_dme2_cation_opt", 1, 1, True),
    ("cfm08_cn3v_wb97x_radical_dens", "ea20_li_dme2_wb97x_tzvp_radical_sp", "ea20_li_dme2_radical_sp", 0, 2, False),
]


def main():
    for name, gbw_src, xyz_src, ch, mult, cation in CASES:
        d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RES / xyz_src / "job.xyz", d / "job.xyz")
        plots = ['ElDens("eldens.cube");'] + ([] if cation else ['SpinDens("spindens.cube");'])
        lines = ["! wB97X-D4 def2-TZVP TightSCF SlowConv SMD(acetonitrile)", "! MOREAD",
                 '%moinp "../' + gbw_src + '/job.gbw"', "%maxcore 2000", "%pal nprocs 4 end",
                 "%plots", "  dim1 120", "  dim2 120", "  dim3 120"] + ["  " + p for p in plots] + ["end",
                 "* xyzfile %d %d job.xyz" % (ch, mult)]
        (d / "job.inp").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (d / "run.sbatch").write_text(SB.format(name=name), encoding="utf-8")
        print("prepared", name)


if __name__ == "__main__":
    main()
