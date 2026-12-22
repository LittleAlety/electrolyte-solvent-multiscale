#!/usr/bin/env python3
"""CFM08 stage-2 inputs:
 A) wB97X-D4/def2-TZVP geometry re-optimization of the n=2 CN=4 cation (from r2SCAN geometry).
 B) def2-TZVPD fixed-geometry single points (cation + radical) at the frozen r2SCAN CN=4 geometry.
Purpose: test whether the diffuse/compact character and the vertical-EA boundary survive a
larger diffuse basis and a higher-level geometry."""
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


def mk(name, method, xyz_src, ch, mult, extra="", time="02:30:00", plots=None):
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(RES / xyz_src / "job.xyz", d / "job.xyz")
    lines = ["! " + method, "%maxcore 3000", "%pal nprocs 4 end"]
    if extra:
        lines += extra.splitlines()
    if plots:
        lines += ["%plots", "  dim1 %d" % plots, "  dim2 %d" % plots, "  dim3 %d" % plots,
                  '  ElDens("eldens.cube");', '  SpinDens("spindens.cube");', "end"]
    lines.append("* xyzfile %d %d job.xyz" % (ch, mult))
    (d / "job.inp").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "run.sbatch").write_text(SB.format(name=name, time=time), encoding="utf-8")
    return name


def main():
    out = []
    # A) higher-level geometry re-optimization of the CN=4 cation
    out.append(mk("cfm08_cn4v_wb97x_cation_opt", "wB97X-D4 def2-TZVP TightSCF SlowConv Opt SMD(acetonitrile)",
                  "ea20_li_dme2_2bi_cation_opt", 1, 1, extra="%scf MaxIter 400 end\n%geom MaxIter 120 end", time="02:30:00"))
    # B) def2-TZVPD fixed-geometry SPs (cation + radical) at frozen r2SCAN cation geometry
    out.append(mk("cfm08_cn4v_tzvpd_cation_sp", "wB97X-D4 def2-TZVPD TightSCF SlowConv SMD(acetonitrile)",
                  "ea20_li_dme2_2bi_cation_opt", 1, 1, extra="%scf MaxIter 500 end", time="02:00:00"))
    out.append(mk("cfm08_cn4v_tzvpd_radical_sp", "wB97X-D4 def2-TZVPD TightSCF SlowConv SMD(acetonitrile)",
                  "ea20_li_dme2_2bi_radical_sp", 0, 2, extra="%scf MaxIter 500 end", time="02:00:00",
                  plots=120))
    print("prepared", len(out)); [print(" ", x) for x in out]


if __name__ == "__main__":
    main()
