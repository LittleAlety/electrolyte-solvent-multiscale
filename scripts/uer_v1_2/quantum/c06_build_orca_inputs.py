# -*- coding: utf-8 -*-
"""C06 first NEW-compute job on WHU-HPC: build ORCA 7.0.0 input files for the finite-basis audit of the EC2 vertical
electron attachment, at exactly the frozen level of theory (wB97X-D4/SMD(acetonitrile), TightSCF SlowConv, maxcore 3000).

For each state (trans, cis) and each basis (def2-TZVP = frozen reference level, def2-TZVPD = augmented) two single points
at the frozen wB97X cation geometry Rc:
  cation : charge +1, multiplicity 1
  radical: charge  0, multiplicity 2
EA_vert(base) = E(cation at Rc) - E(radical at Rc)   (as in C02).

Writes work/c06_orca/{geom_trans.xyz, geom_cis.xyz, <name>.inp x8, run_c06.sbatch} to be uploaded with hpc put.
"""
from __future__ import annotations
import shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
ORCA = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
STAGE = ROOT / "work/c06_orca"
STAGE.mkdir(parents=True, exist_ok=True)
GEOM = {"trans": "rci13_ec2_trans_wb97x_cation_opt2", "cis": "rci13_ec2_cis_wb97x_cation_opt"}
for st, d in GEOM.items():
    shutil.copy(ORCA / d / "job.xyz", STAGE / f"geom_{st}.xyz")

TMPL = """! wB97X-D4 {basis} TightSCF SlowConv SMD(acetonitrile)
%maxcore 3000
%pal nprocs 8 end
%scf MaxIter 250 end
* xyzfile {charge} {mult} geom_{state}.xyz
"""
names = []
for state in ("trans", "cis"):
    for basis, btag in (("def2-TZVP", "tzvp"), ("def2-TZVPD", "tzvpd")):
        for label, charge, mult in (("cat", 1, 1), ("rad", 0, 2)):
            name = f"{state}_{btag}_{label}"
            (STAGE / f"{name}.inp").write_text(TMPL.format(basis=basis, charge=charge, mult=mult, state=state), encoding="utf-8")
            names.append(name)

SBATCH = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=c06basis
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=06:00:00
#SBATCH --output=%x-%j.out
# C06 finite-basis audit (UER v1.2, first new-compute job). Runs 8 ORCA 7.0.0 single points sequentially.
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
if [ -d "/scratch/$USER" ] && [ -w "/scratch/$USER" ]; then TMP_BASE="/scratch/$USER"; else TMP_BASE="$HOME/project"; fi
export TMPDIR="$(mktemp -d "$TMP_BASE/tmp-${SLURM_JOB_ID:?}-XXXXXXXX")" || exit 1
export TMP="$TMPDIR" TEMP="$TMPDIR"
echo "c06 start $(date +%Y-%m-%dT%H:%M:%S) host=$(hostname) ntasks=$SLURM_NTASKS"
for name in __NAMES__; do
  mkdir -p "$name"
  cp -f "$name.inp" geom_trans.xyz geom_cis.xyz "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
done
echo "c06 end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H "FINAL SINGLE POINT ENERGY" */*.out | tail -40
""".replace("__NAMES__", " ".join(names))
(STAGE / "run_c06.sbatch").write_text(SBATCH, encoding="utf-8")
print("staged", len(names), "inputs + sbatch in", STAGE)
for n in names: print("  ", n)
