# -*- coding: utf-8 -*-
"""C05 (second NEW-compute job, user-authorised 2026-12-26): complete the wB97X-level NDO evidence for the DME CN=2 and
n=1 states, which are only available at r2SCAN-3c in v1.1.

Inputs are built to match the v1.1 wB97X NDO jobs exactly:
  ! wB97X-D4 def2-TZVP TightSCF SlowConv SMD(acetonitrile)
  %maxcore 3000 / %pal nprocs 8 / %scf MaxIter 500
  %output Print[P_Overlap] 1 / Print[P_Density] 1 / Print[P_SpinDensity] 1
  * xyzfile <charge> <mult> geom_<state>.xyz
plus a Molden export (orca_2mkl) so the AO -> atom mapping can be recovered for the Li weights.

States (same-geometry radical/cation pairs, geometry taken from the v1.1 r2SCAN NDO job directories):
  dme_n2_cn2_relaxed   (33 atoms)  <- rci15_ndo_dme_cn2r_cation_sp/job.xyz  (== radical geometry)
  dme_n1_cn2_relaxed   (17 atoms)  <- rci15_ndo_dme_n1cn2r_cation_sp/job.xyz
  dme_n1_cn2_vertical  (17 atoms)  <- rci15_ndo_dme_n1v_cation_sp/job.xyz
"""
from __future__ import annotations
import hashlib, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
STAGE = ROOT / "work/c05_orca"
STAGE.mkdir(parents=True, exist_ok=True)
STATES = {
    "dme_n2_cn2_relaxed": ("rci15_ndo_dme_cn2r_cation_sp", "rci15_ndo_dme_cn2r_radical_spin"),
    "dme_n1_cn2_relaxed": ("rci15_ndo_dme_n1cn2r_cation_sp", "rci15_ndo_dme_n1cn2r_radical_spin"),
    "dme_n1_cn2_vertical": ("rci15_ndo_dme_n1v_cation_sp", "rci15_ndo_dme_n1v_radical_spin"),
}
geo_meta = {}
for state, (cat_dir, rad_dir) in STATES.items():
    src_cat = RES / cat_dir / "job.xyz"; src_rad = RES / rad_dir / "job.xyz"
    a = src_cat.read_text(encoding="utf-8").splitlines()[2:]
    b = src_rad.read_text(encoding="utf-8").splitlines()[2:]
    assert a == b, f"geometry mismatch for {state}"
    shutil.copy(src_cat, STAGE / f"geom_{state}.xyz")
    geo_meta[state] = {"source": cat_dir, "n_atoms": int(src_cat.read_text(encoding="utf-8").splitlines()[0]),
                       "sha256": hashlib.sha256((STAGE / f"geom_{state}.xyz").read_bytes()).hexdigest(),
                       "radical_geometry_identical": True}
TMPL = """! wB97X-D4 def2-TZVP TightSCF SlowConv SMD(acetonitrile)
%maxcore 3000
%pal nprocs 8 end
%scf MaxIter 500 end
%output
  Print[P_Overlap] 1
  Print[P_Density] 1
  Print[P_SpinDensity] 1
end
* xyzfile {charge} {mult} geom_{state}.xyz
"""
names = []
for state in STATES:
    for label, ch, mult in (("rad", 0, 2), ("cat", 1, 1)):
        n = f"{state}_{label}"
        (STAGE / f"{n}.inp").write_text(TMPL.format(charge=ch, mult=mult, state=state), encoding="utf-8")
        names.append((n, state))
SB = """#!/bin/bash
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
for name in __NAMES__; do
  st=$(echo "$name" | sed -e 's/_rad$//' -e 's/_cat$//')
  mkdir -p "$name"
  cp -f "$name.inp" "geom_$st.xyz" "$name/"
  ( cd "$name" && "$ORCA_DIR/orca" "$name.inp" > "$name.out" 2>&1 ; echo "$name exit=$? $(date +%H:%M:%S)" )
  ( cd "$name" && "$ORCA_DIR/orca_2mkl" "$name" -molden > /dev/null 2>&1 ; echo "$name molden=$? " )
done
echo "c05 end $(date +%Y-%m-%dT%H:%M:%S)"
grep -H "FINAL SINGLE POINT ENERGY" */*.out | tail -20
""".replace("__NAMES__", " ".join(n for n, _ in names))
(STAGE / "run_c05.sbatch").write_text(SB, encoding="utf-8")
import json
(STAGE / "c05_stage_manifest.json").write_text(json.dumps({"schema": "uer.v1_2.c05_stage/1.0", "states": geo_meta,
    "inputs": [n for n, _ in names], "engine": "ORCA 7.0.0 wB97X-D4/def2-TZVP/SMD(acetonitrile)",
    "method_note": "same input template as the v1.1 wB97X NDO jobs (TightSCF SlowConv, maxcore 3000, Print[P_Overlap]/[P_Density]/[P_SpinDensity], Molden export for the AO->atom map)"},
    ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("staged", len(names), "inputs in", STAGE)
for n, s in names: print("  ", n, "|", s)
