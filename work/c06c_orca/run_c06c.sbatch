#!/bin/bash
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
for name in dme_cn4_relaxed_cat dme_cn4_relaxed_rad dme_cn4_vertical_cat dme_cn4_vertical_rad; do
  st=$(echo "$name" | sed -e 's/_cat$//' -e 's/_rad$//')
  mkdir -p "$name"; cp -f "$name.inp" "geom_$st.xyz" "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
done
echo "c06c end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H "FINAL SINGLE POINT ENERGY" */*.out | tail -10
