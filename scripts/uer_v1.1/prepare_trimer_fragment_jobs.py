#!/usr/bin/env python3
"""Stage 2 of the 3-body decomposition: rigid fragment single points from the
*optimised trimer geometry* (avoids mixing relaxation into E(3)).

For each AAB trimer: 3 dimers (f0f1, f0f2, f1f2) + 3 monomers (f0, f1, f2).
All energies at r2SCAN-3c TightSCF, same geometry as the parent trimer.
"""
from __future__ import annotations
import json, shutil
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
RUN=WS/"07_runs/06_分子间相互作用/u11_interaction_energies"
RES=RUN/"results/orca_jobs"; JOBS=RUN/"orca_jobs"
MAN=json.loads((RUN/"trimers/TRIMER_MANIFEST.json").read_text(encoding="utf-8"))

def read_xyz(p):
    lines=p.read_text(encoding="utf-8").splitlines()
    n=int(lines[0].strip()); syms=[]; xyz=[]
    for l in lines[2:2+n]:
        parts=l.split(); syms.append(parts[0]); xyz.append([float(x) for x in parts[1:4]])
    return syms, np.array(xyz)

def write_xyz(p,syms,xyz,comment="fragment of trimer"):
    lines=[str(len(syms)),comment]+[f"{s:2s} {x:14.8f} {y:14.8f} {z:14.8f}" for s,(x,y,z) in zip(syms,xyz)]
    p.write_text("\n".join(lines)+"\n",encoding="utf-8")

SBATCH="""#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time=02:00:00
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

def main() -> int:
    made=[]
    for t in MAN["trimers"]:
        if t["composition"] not in ("AAB","ABB","AAA","BBB"): continue
        name=t["name"]; src=RES/f"tri_{name}"/"job.xyz"
        if not src.exists(): continue
        syms,xyz=read_xyz(src)
        fr=t["fragment_ranges"]
        combos={"f0f1":[0,1],"f0f2":[0,2],"f1f2":[1,2],"f0":[0],"f1":[1],"f2":[2]}
        for tag,idx in combos.items():
            jd=JOBS/f"tri_{name}__{tag}"; jd.mkdir(parents=True,exist_ok=True)
            ii=[]; 
            for k in idx: ii += list(range(fr[k][0],fr[k][1]))
            write_xyz(jd/"job.xyz",[syms[i] for i in ii],xyz[ii],f"{name} {tag} rigid cut")
            (jd/"job.inp").write_text("! r2SCAN-3c TightSCF\n%maxcore 2000\n%pal nprocs 4 end\n* xyzfile 0 1 job.xyz\n",encoding="utf-8")
            (jd/"run.sbatch").write_text(SBATCH.format(name=f"tri_{name}__{tag}"),encoding="utf-8")
            made.append(f"tri_{name}__{tag}")
    print("made",len(made),"fragment SP jobs")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
