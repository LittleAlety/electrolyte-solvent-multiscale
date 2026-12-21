#!/usr/bin/env python3
"""EA12 follow-up: prepare gas-phase (no SMD) high-level single points for all four solvents,
at the respective high-level SMD-optimized geometries (same protocol as the +1.176/+0.894/+0.896/+0.760 eV table).

Levels mirror the high-level SMD references exactly:
  acetonitrile, dme : wB97X-D4/def2-TZVPD
  ec, dmc           : wB97X-D4/def2-TZVP   (def2-TZVPD collapsed for these anions)
Only the SMD(acetonitrile) keyword is removed. Charge/multiplicity 0/1 neutral, -1/2 anion.
"""
from __future__ import annotations
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"

SPECS = {
    "acetonitrile": {"basis": "def2-TZVPD", "geom_n": "ea_acetonitrile_neutral", "geom_a": "ea_acetonitrile_anion"},
    "dme": {"basis": "def2-TZVPD", "geom_n": "ea_dme_neutral", "geom_a": "ea_dme_anion"},
    "ec": {"basis": "def2-TZVP", "geom_n": "ea_ec_tzvp_neutral", "geom_a": "ea_ec_tzvp_anion"},
    "dmc": {"basis": "def2-TZVP", "geom_n": "ea_dmc_tzvp_neutral", "geom_a": "ea_dmc_tzvp_anion"},
}
SBATCH = """#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name={name}__0
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time={time}
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd "$SLURM_SUBMIT_DIR" || exit 1
export TMPDIR="$SLURM_SUBMIT_DIR/tmp-${SLURM_JOB_ID}"; mkdir -p "$TMPDIR"
export TMP="$TMPDIR" TEMP="$TMPDIR"
"$ORCA_DIR/orca" job.inp > job.out 2>&1
echo "orca exit=$?"
grep -E "FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY" job.out | tail -2
rm -rf "$TMPDIR"
"""


def main() -> None:
    for sol, sp in SPECS.items():
        for state, charge, mult, geom_key in (("neutral", 0, 1, "geom_n"), ("anion", -1, 2, "geom_a")):
            name = f"ea_gas_hl_{sol}_{state}"
            d = JOBS / name
            d.mkdir(parents=True, exist_ok=True)
            g = RES / sp[geom_key] / "job.xyz"
            assert g.exists(), g
            xyz = g.read_text(encoding="utf-8")
            # keep only the xyz block (count line + comment + atoms)
            lines = xyz.splitlines()
            n = int(lines[0].strip())
            block = "\n".join(lines[: n + 2]) + "\n"
            (d / "job.xyz").write_text(block, encoding="utf-8")
            inp = (f"! wB97X-D4 {sp['basis']} TightSCF SlowConv\n"
                   "%maxcore 2000\n%pal nprocs 4 end\n%scf MaxIter 400 end\n"
                   f"* xyzfile {charge} {mult} job.xyz\n")
            (d / "job.inp").write_text(inp, encoding="utf-8")
            (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", "02:00:00"), encoding="utf-8")
            print("prepared", name, sp["basis"], "from", sp[geom_key], "natoms", n)


if __name__ == "__main__":
    main()
