#!/usr/bin/env python3
"""U11-S06/S07/S08 pilot: rigid orientation (twist) and distance scans on an
optimised dimer geometry.  Single points at r2SCAN-3c TightSCF, 4 cores.

twist scan: rotate fragment B about the COM(A)-COM(B) axis by theta
distance scan: translate fragment B along the COM-COM axis by delta r
Fragments are read from the optimised dimer job.xyz (atoms ordered A then B).
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
RUN=WS/"07_runs/06_分子间相互作用/u11_interaction_energies"
RES=RUN/"results/orca_jobs"; JOBS=RUN/"orca_jobs"

def read_xyz(p):
    L=p.read_text(encoding="utf-8").splitlines()
    n=int(L[0]); syms=[]; xyz=[]
    for l in L[2:2+n]:
        q=l.split(); syms.append(q[0]); xyz.append([float(x) for x in q[1:4]])
    return syms, np.array(xyz)

def write_xyz(p,syms,xyz):
    lines=[str(len(syms)),"rigid scan geometry"]+[f"{s:2s} {x:14.8f} {y:14.8f} {z:14.8f}" for s,(x,y,z) in zip(syms,xyz)]
    p.write_text("\n".join(lines)+"\n",encoding="utf-8")

def rot(axis,theta):
    axis=axis/np.linalg.norm(axis); K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+np.sin(theta)*K+(1-np.cos(theta))*(K@K)

SBATCH="""#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time=00:40:00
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
INPUT="! r2SCAN-3c TightSCF\n%maxcore 2000\n%pal nprocs 4 end\n* xyzfile 0 1 job.xyz\n"

def main() -> int:
    name=sys.argv[1] if len(sys.argv)>1 else "formamide__formamide"
    # atom order: A atoms first, then B
    man=json.loads((RUN/"DIMER_GEOMETRY_MANIFEST.json").read_text(encoding="utf-8",errors="replace").replace("\\","/"))
    # note: manifest may contain invalid unicode escapes -> fallback counts from known names
    counts={"water":3,"dmso":10,"formamide":6,"dmf":12,"dme":15,"ethanol":9,"ethanolamine":10,"ethylene_glycol":10,"acetonitrile":6,"nitroethane":11}
    a,b=name.split("__"); na=counts[a]; nb=counts[b]
    syms,xyz=read_xyz(RES/f"dimer_{name}"/"job.xyz")
    assert len(syms)==na+nb, (len(syms),na+nb)
    xa=xyz[:na]; xb=xyz[na:]
    ca=xa.mean(axis=0); cb=xb.mean(axis=0)
    axis=cb-ca; axis=axis/np.linalg.norm(axis)
    made=[]
    # twist scan 0..330 step 30 (0 is the original geometry)
    for deg in range(0,360,30):
        th=np.deg2rad(deg)
        xb2=(xb-cb)@rot(axis,th).T+cb
        tag=f"twist_{deg:03d}"
        jd=JOBS/f"scan_{name}__{tag}"; jd.mkdir(parents=True,exist_ok=True)
        write_xyz(jd/"job.xyz",syms,np.vstack([xa,xb2]))
        (jd/"job.inp").write_text(INPUT,encoding="utf-8")
        (jd/"run.sbatch").write_text(SBATCH.format(name=f"scan_{name}__{tag}"),encoding="utf-8")
        made.append(tag)
    # distance scan: move B along axis by delta (A)
    for dr in [-0.4,-0.2,0.0,0.2,0.4,0.8,1.2,1.6,2.0,2.4]:
        xb2=xb+axis*dr   # coords are in Angstrom; dr in Angstrom
        tag=f"dist_{dr:+.1f}"
        jd=JOBS/f"scan_{name}__{tag}"; jd.mkdir(parents=True,exist_ok=True)
        write_xyz(jd/"job.xyz",syms,np.vstack([xa,xb2]))
        (jd/"job.inp").write_text(INPUT,encoding="utf-8")
        (jd/"run.sbatch").write_text(SBATCH.format(name=f"scan_{name}__{tag}"),encoding="utf-8")
        made.append(tag)
    print("made",len(made),"scan jobs for",name, "atoms", len(syms))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
