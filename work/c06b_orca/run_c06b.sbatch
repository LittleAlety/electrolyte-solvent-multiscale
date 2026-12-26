#!/bin/bash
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
for name in trans_cat_stab trans_rad_stab cis_cat_stab cis_rad_stab; do
  st=$(echo "$name" | cut -d_ -f1)
  mkdir -p "$name"; cp -f "$name.inp" "geom_$st.xyz" "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
done
echo "c06b end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H -e "FINAL SINGLE POINT ENERGY" -e "stable" -e "STABILITY" */*.out | tail -30
