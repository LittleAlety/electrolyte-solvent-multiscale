#!/usr/bin/env python3
"""EA12 R3 supplementary: gas-phase stability of the reduced Li(0)-solvent adducts.

At the r2SCAN-3c/SMD-optimized geometries of the reduced neutral complexes (charge 0, mult 2),
compute gas-phase (no SMD) r2SCAN-3c single points for:
  - the full Li-solvent adduct (charge 0, mult 2),
  - the solvent fragment alone at the same geometry (charge 0, mult 1),
  - the Li atom alone (charge 0, mult 2).
Provides an electronic Li(0)-solvent binding energy D_e = E(Li) + E(solvent) - E(adduct) at that
geometry (no BSSE correction, no ZPE, geometry not re-optimized in gas phase).
"""
from __future__ import annotations
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"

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

INP = """! r2SCAN-3c TightSCF SlowConv
%maxcore 2000
%pal nprocs 4 end
%scf MaxIter 500 end
* xyzfile {charge} {mult} job.xyz
"""


def read_xyz(path: Path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(L[0].strip())
    out = []
    for l in L[2:2 + n]:
        t = l.split()
        out.append((t[0], float(t[1]), float(t[2]), float(t[3])))
    return out


def write_xyz(path: Path, atoms, comment):
    lines = [str(len(atoms)), comment]
    for el, x, y, z in atoms:
        lines.append(f"{el:2s} {x:16.10f} {y:16.10f} {z:16.10f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_job(name, atoms, charge, mult, time="00:40:00"):
    d = JOBS / name
    d.mkdir(parents=True, exist_ok=True)
    write_xyz(d / "job.xyz", atoms, f"{name}: gas-phase r2SCAN-3c SP")
    (d / "job.inp").write_text(INP.format(charge=charge, mult=mult), encoding="utf-8")
    (d / "run.sbatch").write_text(SBATCH.replace("{name}", name).replace("{time}", time), encoding="utf-8")
    print("prepared", name, "natoms", len(atoms), "charge", charge, "mult", mult)


def main() -> None:
    for sol in ("acetonitrile", "dme", "ec", "dmc"):
        g = RES / f"ea_r3_li_{sol}_radical_opt" / "job.xyz"
        atoms = read_xyz(g)
        write_job(f"ea_r3_gas_adduct_{sol}_sp", atoms, 0, 2)
        solvent = [a for a in atoms if a[0] != "Li"]
        assert len(solvent) == len(atoms) - 1 and any(a[0] == "Li" for a in atoms)
        write_job(f"ea_r3_gas_solvent_{sol}_sp", solvent, 0, 1)
    write_job("ea_r3_gas_li_atom_sp", [("Li", 0.0, 0.0, 0.0)], 0, 2)


if __name__ == "__main__":
    main()
