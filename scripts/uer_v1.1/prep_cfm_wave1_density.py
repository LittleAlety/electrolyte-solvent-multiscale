#!/usr/bin/env python3
"""Prepare CONFIRMATION Wave-1 jobs (CFM03 + CFM04/05/06 density cubes).
All inputs derive from existing frozen geometries in 07_runs/.../results/orca_jobs (copied here).
Writes under orca_jobs/ and prints a manifest."""
from __future__ import annotations
import shutil
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"
JOBS = RUN / "orca_jobs"

METH = "! r2SCAN-3c TightSCF SlowConv SMD(acetonitrile)"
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


def mk(name, xyz_src, charge, mult, extra="", plots=None, use_moread=False, time="00:40:00"):
    d = JOBS / name
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(xyz_src, d / "job.xyz")
    lines = [METH]
    if use_moread:
        lines.append("! MOREAD")
        lines.append('%moinp "job.gbw"')
    lines += ["%maxcore 2000", "%pal nprocs 4 end"]
    if extra:
        lines += extra.splitlines()
    if plots:
        lines.append("%plots")
        lines.append("  dim1 %d" % plots["dim"])
        lines.append("  dim2 %d" % plots["dim"])
        lines.append("  dim3 %d" % plots["dim"])
        for cmd in plots["cmds"]:
            lines.append("  " + cmd)
        lines.append("end")
    lines.append("* xyzfile %d %d job.xyz" % (charge, mult))
    (d / "job.inp").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "run.sbatch").write_text(SB.format(name=name, time=time), encoding="utf-8")
    return name


def main():
    prepared = []
    # ---------- CFM03: CN=2 two-monodentate reduced radical Opt AnFreq ----------
    prepared.append(mk("cfm03_cn2_radical_opt", RES / "ea20_li_dme2_2mono_cation_opt/job.xyz", 0, 2,
                       extra="%scf MaxIter 400 end\n%geom MaxIter 150 end", time="01:40:00"))
    # replace method line to include Opt AnFreq
    p = JOBS / "cfm03_cn2_radical_opt/job.inp"
    t = p.read_text(encoding="utf-8").replace(METH, "! r2SCAN-3c TightSCF SlowConv Opt AnFreq SMD(acetonitrile)")
    p.write_text(t, encoding="utf-8")

    D = 100
    eld = ["ElDens(\"eldens.cube\");"]
    eldspin = ["ElDens(\"eldens.cube\");", "SpinDens(\"spindens.cube\");"]
    # ---------- CFM04/05: CN=3 vertical (cation geom) ----------
    prepared.append(mk("cfm04_cn3_cation_dens", RES / "ea20_li_dme2_cation_opt/job.xyz", 1, 1, plots={"dim": D, "cmds": eld}, use_moread=True))
    prepared.append(mk("cfm04_cn3_radical_dens", RES / "ea20_li_dme2_radical_sp/job.xyz", 0, 2, plots={"dim": D, "cmds": eldspin}, use_moread=True))
    # ---------- CFM04/05: CN=4 vertical (cation geom) ----------
    prepared.append(mk("cfm04_cn4_cation_dens", RES / "ea20_li_dme2_2bi_cation_opt/job.xyz", 1, 1, plots={"dim": D, "cmds": eld}, use_moread=True))
    prepared.append(mk("cfm04_cn4_radical_dens", RES / "ea20_li_dme2_2bi_radical_sp/job.xyz", 0, 2, plots={"dim": D, "cmds": eldspin}, use_moread=True))
    # ---------- CFM05: CN=4 relaxed geometry (cation SP re-computed at R_red) ----------
    prepared.append(mk("cfm05_cn4_cation_at_redgeom", RES / "ea20_li_dme2_2bi_radical_opt/job.xyz", 1, 1, plots={"dim": D, "cmds": eld}, use_moread=False))
    prepared.append(mk("cfm05_cn4_radical_at_redgeom", RES / "ea20_li_dme2_2bi_radical_opt/job.xyz", 0, 2, plots={"dim": D, "cmds": eldspin}, use_moread=True))
    # ---------- n=1 CN=2 reference (bidentate) ----------
    prepared.append(mk("cfm04_n1cn2_cation_dens", RES / "ea19_dme_bidentate_cation_opt/job.xyz", 1, 1, plots={"dim": D, "cmds": eld}, use_moread=True))
    prepared.append(mk("cfm04_n1cn2_radical_dens", RES / "ea19_dme_bidentate_radical_opt/job.xyz", 0, 2, plots={"dim": D, "cmds": eldspin}, use_moread=True))
    print("prepared", len(prepared), "jobs")
    for n in prepared:
        print(" ", n, (JOBS / n / "job.inp").read_text(encoding="utf-8").splitlines()[0])


if __name__ == "__main__":
    main()
