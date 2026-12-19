#!/usr/bin/env python3
"""U11-S12: static polarizability tensor of trimers and their rigid fragments.

For each AAB trimer: 7 jobs (ABC + 3 dimers + 3 monomers) at r2SCAN-3c TightSCF Polar,
geometry from the SAME optimised trimer / rigid cut.
"""
from __future__ import annotations
import shutil, sys
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
RUN=WS/"07_runs/06_分子间相互作用/u11_interaction_energies"
RES=RUN/"results/orca_jobs"; JOBS=RUN/"orca_jobs"
SBATCH=JOBS.joinpath("polar_test_water/run.sbatch").read_text(encoding="utf-8",errors="replace")
INP="! r2SCAN-3c TightSCF Polar\n%maxcore 2000\n%pal nprocs 4 end\n* xyzfile 0 1 job.xyz\n"

def main() -> int:
    systems=sys.argv[1:] or ["dmso__water","formamide__dmf"]
    made=0
    for arg in systems:
        sysname, comp = (arg.split(":") + ["AAB"])[:2] if ":" in arg else (arg, "AAB")
        base=f"tri_{sysname}__{comp}"
        for tag in ["", "f0","f1","f2","f0f1","f0f2","f1f2"]:
            name=f"polar_{sysname}__{comp}" + (f"__{tag}" if tag else "")
            src=(RES/base/"job.xyz") if tag=="" else (JOBS/f"{base}__{tag}"/"job.xyz")
            d=JOBS/name; d.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,d/"job.xyz")
            (d/"job.inp").write_text(INP,encoding="utf-8")
            sb=SBATCH.replace("polar_test_water",name)
            (d/"run.sbatch").write_text(sb,encoding="utf-8")
            made+=1
    print("made",made,"polar jobs for",systems)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
