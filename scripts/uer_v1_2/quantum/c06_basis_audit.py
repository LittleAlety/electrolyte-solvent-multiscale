# -*- coding: utf-8 -*-
"""C06 (first NEW-compute job, authorised by the user on 2026-12-26): finite-basis audit of the vertical electron attachment
of the EC2 (ethylene carbonate + 2 Li) states using PySCF.

Definition (same as C02): at the frozen wB97X cation geometry Rc,
    EA_vert = E(cation, charge +1, singlet) - E(radical, charge 0, doublet)   [both at Rc, same method]
This script runs UKS wB97X (PySCF built-in functional) in the GAS phase (no SMD, no D4: the point is a controlled
basis-set comparison at one fixed level, not a reproduction of the ORCA/SMD number).

Usage: python c06_basis_audit.py <state> <basis> [--charge0] [--timing]
  state  : trans | cis
  basis  : def2-svp | def2-tzvp | def2-tzvpd
Outputs appended to outputs/uer_v1_2/q2/C06_BASIS_AUDIT.csv
"""
from __future__ import annotations
import json, os, sys, time
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
os.environ.setdefault("OMP_NUM_THREADS", "8")
from pyscf import gto, dft, lib
lib.num_threads(int(os.environ.get("OMP_NUM_THREADS", "8")))
ROOT = Path(__file__).resolve().parents[3]
WS = ROOT.parents[0] / ".."
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
ORCA = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
GEOM = {"trans": "rci13_ec2_trans_wb97x_cation_opt2", "cis": "rci13_ec2_cis_wb97x_cation_opt"}
OUT = ROOT / "outputs/uer_v1_2/q2"
HARTREE_EV = 27.211386245988
BASES = {"def2-svp": "def2-svp", "def2-tzvp": "def2-tzvp", "def2-tzvpd": "def2-tzvpd", "def2-svpd": "def2-svpd"}


def read_xyz(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    n = int(lines[0].strip()); out = []
    for l in lines[2:2 + n]:
        p = l.split(); out.append((p[0], float(p[1]), float(p[2]), float(p[3])))
    return out


def run_sp(atoms, charge, spin, basis, xc="wb97x", conv_tol=1e-9, max_cycle=200, verbose=0):
    mol = gto.M(atom=[(a, (x, y, z)) for a, x, y, z in atoms], basis=basis, charge=charge, spin=spin,
                unit="Angstrom", verbose=verbose, max_memory=12000)
    mf = dft.UKS(mol).newton() if False else dft.UKS(mol)
    mf.xc = xc
    mf.conv_tol = conv_tol
    mf.max_cycle = max_cycle
    mf.verbose = verbose
    mf.kernel()
    return mf


if __name__ == "__main__":
    state = sys.argv[1]; basis = BASES[sys.argv[2]]
    tag = sys.argv[3] if len(sys.argv) > 3 else "full"
    atoms = read_xyz(ORCA / GEOM[state] / "job.xyz")
    t0 = time.time()
    # cation: charge +1, singlet (spin 0); radical: charge 0, doublet (spin 1)
    mf_c = run_sp(atoms, +1, 0, basis)
    e_c = float(mf_c.e_tot); conv_c = bool(mf_c.converged)
    t1 = time.time()
    mf_r = run_sp(atoms, 0, 1, basis)
    e_r = float(mf_r.e_tot); conv_r = bool(mf_r.converged)
    if state == "trans":
        # canonical cation reference energy from the frozen ORCA wB97X-D4/def2-TZVP/SMD run
        ref = -692.779593618024 if basis == "def2-tzvp" else None
    else:
        ref = -692.779667861755 if basis == "def2-tzvp" else None
    ea_vert = (e_c - e_r) * HARTREE_EV
    rec = {"state": state, "basis": basis, "xc": "wb97x", "phase": "gas", "charge_cation": 1, "charge_radical": 0,
           "E_cation_Eh": e_c, "E_radical_Eh": e_r, "EA_vert_eV": round(ea_vert, 5),
           "converged_cation": conv_c, "converged_radical": conv_r,
           "n_ao_cation": int(mf_c.mol.nao_nr()), "wall_s_cation": round(t1 - t0, 1), "wall_s_radical": round(time.time() - t1, 1),
           "wall_s_total": round(time.time() - t0, 1), "cores": int(os.environ.get("OMP_NUM_THREADS", "8")),
           "core_hours": round((time.time() - t0) * int(os.environ.get("OMP_NUM_THREADS", "8")) / 3600.0, 4),
           "orca_wb97x_d4_smd_tzvp_EA_vert_ref_eV": (1.01933 if state == "trans" else 1.05219) if basis == "def2-tzvp" else None,
           "geometry": GEOM[state], "note": "PySCF UKS wB97X gas phase; no SMD and no D4 -> the absolute value is NOT expected to match the ORCA/SMD reference; the basis-set difference is the quantity of interest"}
    csvp = OUT / "C06_BASIS_AUDIT.csv"
    import csv
    exists = csvp.exists()
    with open(csvp, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rec.keys()))
        if not exists: w.writeheader()
        w.writerow(rec)
    print(json.dumps(rec, ensure_ascii=False, indent=1))
