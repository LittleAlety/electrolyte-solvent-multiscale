# -*- coding: utf-8 -*-
"""C06 part 3 (new compute): does the ~0.09 eV diffuse-basis effect found for EC2 generalise to the DME states?

Same protocol as the C06 basis audit, applied to the two wB97X DME CN=4 states that v1.1 froze at def2-TZVP:
  dme_n2_cn4_relaxed  : geometry cfm08_cn4v_wb97x_radical_freq/job.xyz  (wB97X relaxed CN=4 radical)
  dme_n2_cn4_vertical : geometry cfm08_cn4v_wb97x_cation_opt/job.xyz    (wB97X CN=4 cation)
For each state: cation (+1,1) and radical (0,2) at the SAME geometry, basis def2-TZVPD, wB97X-D4/SMD(acetonitrile).
Comparing with the existing def2-TZVP values (RCI15_NDO_DME_WB97X.json) gives the def2-TZVP -> def2-TZVPD shift.
"""
from __future__ import annotations
import hashlib, json, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
STAGE = ROOT / "work/c06c_orca"
STAGE.mkdir(parents=True, exist_ok=True)
GEOM = {"dme_cn4_relaxed": "cfm08_cn4v_wb97x_radical_freq", "dme_cn4_vertical": "cfm08_cn4v_wb97x_cation_opt"}
meta = {}
for st, d in GEOM.items():
    src = RES / d / "job.xyz"
    shutil.copy(src, STAGE / f"geom_{st}.xyz")
    meta[st] = {"source": d, "sha256": hashlib.sha256((STAGE / f"geom_{st}.xyz").read_bytes()).hexdigest(),
                "n_atoms": int(src.read_text(encoding="utf-8").splitlines()[0])}
TMPL = """! wB97X-D4 def2-TZVPD TightSCF SlowConv SMD(acetonitrile)
%maxcore 3000
%pal nprocs 8 end
%scf MaxIter 250 end
* xyzfile {charge} {mult} geom_{state}.xyz
"""
jobs = []
for st in GEOM:
    for label, ch, mult in (("cat", 1, 1), ("rad", 0, 2)):
        n = f"{st}_{label}"
        (STAGE / f"{n}.inp").write_text(TMPL.format(charge=ch, mult=mult, state=st), encoding="utf-8")
        jobs.append((n, st))
SB = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=c06tzvpd
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=10:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
if [ -d "/scratch/$USER" ] && [ -w "/scratch/$USER" ]; then TMP_BASE="/scratch/$USER"; else TMP_BASE="$HOME/project"; fi
export TMPDIR="$(mktemp -d "$TMP_BASE/tmp-${SLURM_JOB_ID:?}-XXXXXXXX")" || exit 1
export TMP="$TMPDIR" TEMP="$TMPDIR"
echo "c06c start $(date +%Y-%m-%dT%H:%M:%S) host=$(hostname)"
for name in __NAMES__; do
  st=$(echo "$name" | sed -e 's/_cat$//' -e 's/_rad$//')
  mkdir -p "$name"; cp -f "$name.inp" "geom_$st.xyz" "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
done
echo "c06c end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H "FINAL SINGLE POINT ENERGY" */*.out | tail -10
""".replace("__NAMES__", " ".join(n for n, _ in jobs))
(STAGE / "run_c06c.sbatch").write_text(SB, encoding="utf-8")
(STAGE / "c06c_manifest.json").write_text(json.dumps({"schema": "uer.v1_2.c06c_stage/1.0", "geometries": meta,
    "jobs": [n for n, _ in jobs], "purpose": "def2-TZVP -> def2-TZVPD shift for the two DME CN=4 wB97X states (generality of the EC2 basis effect)"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("staged", len(jobs)); [print("  ", n) for n, _ in jobs]
