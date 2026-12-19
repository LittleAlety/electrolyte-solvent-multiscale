#!/usr/bin/env python3
"""U11-S13 pilot: a 'twisted' trimer conformer for conformational sensitivity of E3.

Take the optimised AAB trimer, rotate fragment f2 (B) by `theta` degrees about the
COM(f0)-COM(f2) axis (through COM(f2)), and write 4 single-point jobs:
  tri_<name>__AAB_tw<deg>            (the twisted trimer)
  ...__f0f2, ...__f1f2, ...__f2      (the changed rigid fragments)
f0, f1, f0f1 are unchanged and reused from the optimised geometry.
"""
from __future__ import annotations
import json, sys, shutil
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
RUN=WS/"07_runs/06_分子间相互作用/u11_interaction_energies"
RES=RUN/"results/orca_jobs"; JOBS=RUN/"orca_jobs"

def read_xyz(p):
    L=p.read_text(encoding="utf-8").splitlines(); n=int(L[0]); s=[]; x=[]
    for l in L[2:2+n]:
        q=l.split(); s.append(q[0]); x.append([float(v) for v in q[1:4]])
    return s,np.array(x)

def write_xyz(p,s,x):
    p.write_text("\n".join([str(len(s)),"S13 twisted conformer"])+"\n"+"\n".join(f"{a:2s} {b:14.8f} {c:14.8f} {d:14.8f}" for a,(b,c,d) in zip(s,x))+"\n",encoding="utf-8")

def rot(axis,th):
    K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*(K@K)

def main() -> int:
    sysname=sys.argv[1] if len(sys.argv)>1 else "dmso__water"
    deg=float(sys.argv[2]) if len(sys.argv)>2 else 30.0
    man=json.loads((RUN/"trimers/TRIMER_MANIFEST.json").read_text(encoding="utf-8"))
    t=next(x for x in man["trimers"] if x["name"]==f"{sysname}__AAB")
    fr=t["fragment_ranges"]
    base=f"tri_{sysname}__AAB"
    syms,xyz=read_xyz(RES/base/"job.xyz")
    idx={k:list(range(v[0],v[1])) for k,v in zip(["f0","f1","f2"],fr)}
    c0=xyz[idx["f0"]].mean(axis=0); c2=xyz[idx["f2"]].mean(axis=0)
    axis=c2-c0; axis/=np.linalg.norm(axis)
    R=rot(axis,np.deg2rad(deg))
    tw=xyz.copy(); tw[idx["f2"]]=(xyz[idx["f2"]]-c2)@R.T+c2
    SUB=RES  # job dirs for trimer etc are in JOBS; we write new dirs in JOBS
    out={}
    for tag,ii,arr in [("",None,tw),("__f0f2",idx["f0"]+idx["f2"],tw),("__f1f2",idx["f1"]+idx["f2"],tw),("__f2",idx["f2"],tw)]:
        d = JOBS/f"{base}_tw{int(deg)}" if tag=="" else JOBS/f"{base}_tw{int(deg)}{tag}"
        d.mkdir(parents=True,exist_ok=True)
        s=[syms[i] for i in (ii if ii is not None else range(len(syms)))]
        write_xyz(d/"job.xyz",s, arr if ii is None else arr[ii])
        (d/"job.inp").write_text("! r2SCAN-3c TightSCF\n%maxcore 2000\n%pal nprocs 4 end\n* xyzfile 0 1 job.xyz\n",encoding="utf-8")
        sb=(JOBS/"tri_dmso__water__AAB__f0"/"run.sbatch")
        txt=sb.read_text(encoding="utf-8").replace("tri_dmso__water__AAB__f0", d.name)
        (d/"run.sbatch").write_text(txt,encoding="utf-8")
        out[d.name]=d.name
    print("made",len(out),"jobs for",sysname,"twist",deg,"deg")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
