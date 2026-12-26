#!/bin/bash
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
for name in trans_tzvp_cat trans_tzvp_rad trans_tzvpd_cat trans_tzvpd_rad cis_tzvp_cat cis_tzvp_rad cis_tzvpd_cat cis_tzvpd_rad; do
  mkdir -p "$name"
  cp -f "$name.inp" geom_trans.xyz geom_cis.xyz "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
done
echo "c06 end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H "FINAL SINGLE POINT ENERGY" */*.out | tail -40
