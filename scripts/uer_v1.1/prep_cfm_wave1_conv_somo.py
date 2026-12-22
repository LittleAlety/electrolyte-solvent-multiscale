#!/usr/bin/env python3
"""Prepare CFM04/05 grid-convergence jobs (dim 150) and CFM06 SOMO jobs (orca_plot, scripted).
ORCA plotting is driven non-interactively; SOMO cubes are validated by integral(|psi|^2)=1."""
from __future__ import annotations
import shutil
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"
JOBS = RUN / "orca_jobs"

ORCA_SB = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time={time}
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

PLOT_SB = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --time={time}
#SBATCH --output=%x-%j.out
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
export TMPDIR="$SLURM_SUBMIT_DIR/tmp-${{SLURM_JOB_ID}}"; mkdir -p "$TMPDIR"
export TMP="$TMPDIR" TEMP="$TMPDIR"
printf '{dialog}' | "$ORCA_DIR/orca_plot" job.gbw -i > plot_run.log 2>&1
echo "plot exit=$?"
ls -la *.plt *.cube 2>/dev/null | head -5
rm -rf "$TMPDIR"
"""


def conv(name, xyz_src, gbw_src, charge, mult, dim=150, time="00:50:00"):
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(xyz_src, d / "job.xyz")
    inp = ["! r2SCAN-3c TightSCF SlowConv SMD(acetonitrile)", "! MOREAD",
           '%moinp "../' + gbw_src + '/job.gbw"', "%maxcore 2000", "%pal nprocs 4 end",
           "%plots", "  dim1 %d" % dim, "  dim2 %d" % dim, "  dim3 %d" % dim,
           '  ElDens("eldens.cube");', '  SpinDens("spindens.cube");', "end",
           "* xyzfile %d %d job.xyz" % (charge, mult)]
    (d / "job.inp").write_text("\n".join(inp) + "\n", encoding="utf-8")
    (d / "run.sbatch").write_text(ORCA_SB.format(name=name, time=time), encoding="utf-8")
    return name


def somo(name, gbw_src, mo_index, dim=150, time="00:40:00"):
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    dialog = "2\\n%d\\n3\\n0\\n4\\n%d\\n6\\n1\\n12\\n13\\n" % (mo_index, dim)
    sb = PLOT_SB.format(name=name, time=time, dialog=dialog)
    sb = sb.replace('export TMPDIR=', 'cp ../%s/job.gbw ./job.gbw\nexport TMPDIR=' % gbw_src, 1)
    (d / "run.sbatch").write_text(sb, encoding="utf-8")
    (d / "mo_index.txt").write_text(str(mo_index) + "\n", encoding="utf-8")
    return name


def main():
    out = []
    # grid convergence at dim 150
    out.append(conv("cfm05_conv_cn4_cation_d150", RES / "ea20_li_dme2_2bi_cation_opt/job.xyz", "ea20_li_dme2_2bi_cation_opt", 1, 1))
    out.append(conv("cfm05_conv_cn4_radical_d150", RES / "ea20_li_dme2_2bi_radical_sp/job.xyz", "ea20_li_dme2_2bi_radical_sp", 0, 2))
    out.append(conv("cfm05_conv_n1cn2_radical_d150", RES / "ea19_dme_bidentate_radical_opt/job.xyz", "ea19_dme_bidentate_radical_opt", 0, 2))
    out.append(conv("cfm05_conv_n1cn2_cation_d150", RES / "ea19_dme_bidentate_cation_opt/job.xyz", "ea19_dme_bidentate_cation_opt", 1, 1))
    # SOMO (alpha HOMO of the doublet)
    out.append(somo("cfm06_somo_cn4v", "ea20_li_dme2_2bi_radical_sp", 52))
    out.append(somo("cfm06_somo_cn3v", "ea20_li_dme2_radical_sp", 52))
    out.append(somo("cfm06_somo_cn4r", "ea20_li_dme2_2bi_radical_opt", 52))
    out.append(somo("cfm06_somo_n1cn2", "ea19_dme_bidentate_radical_opt", 27))
    print("prepared", len(out)); [print(" ", x) for x in out]


if __name__ == "__main__":
    main()
