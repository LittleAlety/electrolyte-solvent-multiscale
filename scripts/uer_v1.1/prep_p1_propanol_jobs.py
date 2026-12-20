#!/usr/bin/env python3
"""P1: prepare ORCA jobs for the n-propanol system (BR/P1 of BREAKTHROUGH).
Jobs: propanol monomer Opt+Freq; propanol-propanol dimer Opt; propanol-formamide dimer Opt.
Reuses the MMFF random-pose dimer builder from build_solvent_dimers.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_solvent_dimers as bd

bd.MONOMERS["propanol"] = "CCCO"
JOBS = bd.OUT / "orca_jobs"
sb0 = (JOBS / "tet_water_opt__0" / "run.sbatch").read_text(encoding="utf-8")

def write_job(name, syms, xyz, inp_extra, time="02:00:00"):
    d = JOBS / name; d.mkdir(parents=True, exist_ok=True)
    lines = [str(len(syms)), name]
    for s, (x, y, z) in zip(syms, xyz):
        lines.append(f"{s:2s} {x:14.8f} {y:14.8f} {z:14.8f}")
    (d / "job.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "job.inp").write_text(f"! r2SCAN-3c TightSCF {inp_extra}\n%maxcore 2000\n%pal nprocs 4 end\n* xyzfile 0 1 job.xyz\n", encoding="utf-8")
    sb = sb0.replace("tet_water_opt__0", name).replace("--time=02:00:00", f"--time={time}")
    (d / "run.sbatch").write_text(sb, encoding="utf-8")
    print("made", name, len(syms), "atoms")

# monomer
syms, xyz = bd.monomer_symbols_coords("propanol")
write_job("p1_propanol_monomer_optfreq", syms, xyz, "Opt AnFreq", "04:00:00")

# dimers
for tag, a, b in [("p1_propanol_dimer_opt", "propanol", "propanol"),
                  ("p1_propanol_formamide_dimer_opt", "propanol", "formamide")]:
    syms, xyz, meta = bd.build_dimer(a, b, n_poses=140)
    write_job(tag, syms, xyz, "Opt", "04:00:00")
    print("   dimer meta:", meta)
