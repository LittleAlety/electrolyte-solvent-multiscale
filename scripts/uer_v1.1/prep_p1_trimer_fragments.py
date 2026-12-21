#!/usr/bin/env python3
"""P1: cut rigid fragments from the optimised propanol+2formamide (ABB) trimer and
write 6 single-point jobs (3 monomers + 3 dimers) for the many-body E(3) decomposition.
Fragment atom ranges: f0 = propanol [0:12], f1 = formamide [12:18], f2 = formamide [18:24]."""
from __future__ import annotations
import sys
from pathlib import Path
WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
JOBS=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs"
FR={"f0":range(0,12),"f1":range(12,18),"f2":range(18,24)}

def read_xyz(p):
    L=Path(p).read_text(encoding="utf-8").splitlines(); n=int(L[0]); syms=[]; xyz=[]
    for l in L[2:2+n]:
        q=l.split(); syms.append(q[0]); xyz.append(q[1:4])
    return syms,xyz

def main():
    src=sys.argv[1] if len(sys.argv)>1 else str(RES/"p1_trimer_abb_opt"/"job.xyz")
    syms,xyz=read_xyz(src)
    assert len(syms)==24,(len(syms),src)
    base="p1_trimer_abb"
    sb0=(JOBS/"tet_water_opt__0"/"run.sbatch").read_text(encoding="utf-8")
    made=[]
    for tag,idx in [("f0",FR["f0"]),("f1",FR["f1"]),("f2",FR["f2"]),
                    ("f0f1",list(FR["f0"])+list(FR["f1"])),("f0f2",list(FR["f0"])+list(FR["f2"])),
                    ("f1f2",list(FR["f1"])+list(FR["f2"]))]:
        name=f"{base}__{tag}"
        d=JOBS/name; d.mkdir(parents=True,exist_ok=True)
        lines=[str(len(idx)),name]+[f"{syms[i]:2s} {xyz[i][0]:>14s} {xyz[i][1]:>14s} {xyz[i][2]:>14s}" for i in idx]
        (d/"job.xyz").write_text("\n".join(lines)+"\n",encoding="utf-8")
        (d/"job.inp").write_text("! r2SCAN-3c TightSCF\n%maxcore 2000\n%pal nprocs 4 end\n* xyzfile 0 1 job.xyz\n",encoding="utf-8")
        (d/"run.sbatch").write_text(sb0.replace("tet_water_opt__0",name).replace("--time=02:00:00","--time=00:40:00"),encoding="utf-8")
        made.append(name)
    print("made",len(made),"fragment jobs from",src)
    for m in made: print(" ",m)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
