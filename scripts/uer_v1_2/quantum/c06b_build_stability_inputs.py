# -*- coding: utf-8 -*-
"""C06 part 2 (new compute on WHU-HPC): SCF stability and alternative-root checks for the EC2 vertical-attachment states.

Closes the two items that kept C06 at PARTIAL:
  (a) SCF stability: `! StabPerform` on the def2-TZVP cation (singlet) and radical (doublet) at the frozen wB97X
      geometry -> ORCA prints whether the converged wavefunction is a minimum or has negative stability eigenvalues;
  (b) root switching / alternative spin solution: re-run the radical as ROKS (spin-restricted open shell) and with a
      different initial-guess strategy, and check that the energy and the UKS/ROKS gap are small (i.e. no competing root).

Same level and geometry as the C06 basis audit so the numbers are directly comparable.
"""
from __future__ import annotations
import hashlib, shutil, sys, json
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
STAGE = ROOT / "work/c06b_orca"
STAGE.mkdir(parents=True, exist_ok=True)
GEOM = {"trans": "rci13_ec2_trans_wb97x_cation_opt2", "cis": "rci13_ec2_cis_wb97x_cation_opt"}
for st, d in GEOM.items():
    shutil.copy(RES / d / "job.xyz", STAGE / f"geom_{st}.xyz")
BASE = """! wB97X-D4 def2-TZVP TightSCF SlowConv SMD(acetonitrile) {extra}
%maxcore 3000
%pal nprocs 8 end
%scf
  MaxIter 500 {scfextra}
end
* xyzfile {charge} {mult} geom_{state}.xyz
"""
jobs = []
# (a) stability analysis for cation and radical, both conformers
for state in ("trans", "cis"):
    for label, ch, mult in (("cat", 1, 1), ("rad", 0, 2)):
        name = f"{state}_{label}_stab"
        (STAGE / f"{name}.inp").write_text(
            BASE.format(extra="", scfextra="\n  STABPERFORM true", charge=ch, mult=mult, state=state), encoding="utf-8")
        jobs.append((name, state))
# (b) ROKS alternative root for the doublet
# ROKS jobs already completed in job 5407055 -> not repeated
SB = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=c06stab
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=08:00:00
#SBATCH --output=%x-%j.out
# C06 part 2: SCF stability (StabPerform) + ROKS alternative-root check for EC2
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
if [ -d "/scratch/$USER" ] && [ -w "/scratch/$USER" ]; then TMP_BASE="/scratch/$USER"; else TMP_BASE="$HOME/project"; fi
export TMPDIR="$(mktemp -d "$TMP_BASE/tmp-${SLURM_JOB_ID:?}-XXXXXXXX")" || exit 1
export TMP="$TMPDIR" TEMP="$TMPDIR"
echo "c06b start $(date +%Y-%m-%dT%H:%M:%S) host=$(hostname)"
for name in __NAMES__; do
  st=$(echo "$name" | cut -d_ -f1)
  mkdir -p "$name"; cp -f "$name.inp" "geom_$st.xyz" "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
done
echo "c06b end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H -e "FINAL SINGLE POINT ENERGY" -e "stable" -e "STABILITY" */*.out | tail -30
""".replace("__NAMES__", " ".join(n for n, _ in jobs))
(STAGE / "run_c06b.sbatch").write_text(SB, encoding="utf-8")
(STAGE / "c06b_manifest.json").write_text(json.dumps({
    "schema": "uer.v1_2.c06b_stage/1.0", "jobs": [n for n, _ in jobs],
    "geometries": {st: {"source": d, "sha256": hashlib.sha256((STAGE / f"geom_{st}.xyz").read_bytes()).hexdigest()} for st, d in GEOM.items()},
    "purpose": "SCF stability (StabPerform) + ROKS alternative-root check, same level/geometry as the C06 basis audit"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("staged", len(jobs), "jobs"); [print("  ", n) for n, _ in jobs]
