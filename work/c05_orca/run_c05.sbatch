#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=c05ndo
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=12:00:00
#SBATCH --output=%x-%j.out
# C05: wB97X-level NDO completion for DME CN=2 and n=1 (UER v1.2, new compute)
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
if [ -d "/scratch/$USER" ] && [ -w "/scratch/$USER" ]; then TMP_BASE="/scratch/$USER"; else TMP_BASE="$HOME/project"; fi
export TMPDIR="$(mktemp -d "$TMP_BASE/tmp-${SLURM_JOB_ID:?}-XXXXXXXX")" || exit 1
export TMP="$TMPDIR" TEMP="$TMPDIR"
echo "c05 start $(date +%Y-%m-%dT%H:%M:%S) host=$(hostname) ntasks=$SLURM_NTASKS"
for name in dme_n2_cn2_relaxed_rad dme_n2_cn2_relaxed_cat dme_n1_cn2_relaxed_rad dme_n1_cn2_relaxed_cat dme_n1_cn2_vertical_rad dme_n1_cn2_vertical_cat; do
  st=$(echo "$name" | sed -e 's/_rad$//' -e 's/_cat$//')
  mkdir -p "$name"
  cp -f "$name.inp" "geom_$st.xyz" "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
  ( cd "$name" && "$ORCA_DIR/orca_2mkl" "$name" -molden > /dev/null 2>&1 ; echo "$name molden=$? " )
done
echo "c05 end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H "FINAL SINGLE POINT ENERGY" */*.out | tail -20
