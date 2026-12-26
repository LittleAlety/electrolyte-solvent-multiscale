# -*- coding: utf-8 -*-
"""Parse the ORCA 7.0.0 outputs of the C06 finite-basis audit (WHU-HPC job 5406025) into evidence files.

Reads the downloaded OUT files from work/c06_orca/results/<name>/<name>.out, extracts FINAL SINGLE POINT ENERGY and the
termination banner, computes EA_vert per (state, basis) = E(cation at Rc) - E(radical at Rc) in eV, compares with the frozen
ORCA wB97X-D4/def2-TZVP/SMD reference (C02) and reports the TZVP -> TZVPD change.

Outputs outputs/uer_v1_2/q2/C06_BASIS_AUDIT.csv, C06_BASIS_AUDIT.json
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = ROOT / "work/c06_orca/results"
OUT = ROOT / "outputs/uer_v1_2/q2"
HARTREE_EV = 27.211386245988
REF = {"trans": {"E_plus_Rc_Eh": -692.779593618024, "E0_Rc_Eh": -692.81705319824, "EA_vert_eV": 1.01933},
       "cis": {"E_plus_Rc_Eh": -692.779667861755, "E0_Rc_Eh": -692.818335040122, "EA_vert_eV": 1.05219}}
rows = []
for state in ("trans", "cis"):
    for btag, basis in (("tzvp", "def2-TZVP"), ("tzvpd", "def2-TZVPD")):
        e = {}
        for label, charge, mult in (("cat", 1, 1), ("rad", 0, 2)):
            name = f"{state}_{btag}_{label}"
            p = RES / name / f"{name}.out"
            if not p.exists():
                rows.append({"state": state, "basis": basis, "species": label, "charge": charge, "mult": mult, "E_Eh": None, "terminated_normally": False, "note": "missing output"})
                continue
            txt = p.read_text(encoding="utf-8", errors="replace")
            en = [float(m.group(1)) for m in re.finditer(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)]
            ok = "ORCA TERMINATED NORMALLY" in txt
            scf_ok = "SCF CONVERGED AFTER" in txt or "SCF CONVERGED" in txt
            # wall time: the last 'Timings for individual modules' block -- take total time from the oldest line
            e[label] = en[-1] if en else None
            rows.append({"state": state, "basis": basis, "species": label, "charge": charge, "mult": mult,
                         "E_Eh": en[-1] if en else None, "terminated_normally": ok, "scf_converged": scf_ok,
                         "n_lines": len(txt.splitlines()), "output_file": str(p.relative_to(ROOT)).replace("\\", "/")})
        ea = None
        if e.get("cat") is not None and e.get("rad") is not None:
            ea = (e["cat"] - e["rad"]) * HARTREE_EV
        rows.append({"state": state, "basis": basis, "species": "EA_vert", "charge": None, "mult": None, "E_Eh": None,
                     "terminated_normally": None, "scf_converged": None,
                     "EA_vert_eV": round(ea, 5) if ea is not None else None})
df = pd.DataFrame(rows); df.to_csv(OUT / "C06_BASIS_AUDIT.csv", index=False)
ea = {}
for state in ("trans", "cis"):
    for basis in ("def2-TZVP", "def2-TZVPD"):
        r = df[(df.state == state) & (df.basis == basis) & (df.species == "EA_vert")]
        ea[f"{state}|{basis}"] = float(r.EA_vert_eV.iloc[0]) if len(r) and pd.notna(r.EA_vert_eV.iloc[0]) else None
summary = {"schema": "uer.v1_2.c06_basis_audit/1.0", "wp": "V12-C06", "engine": "ORCA 7.0.0 (WHU-HPC job 5406025)",
           "method": "wB97X-D4/def2-TZVP and wB97X-D4/def2-TZVPD, TightSCF SlowConv, SMD(acetonitrile), %maxcore 3000, frozen wB97X cation geometry Rc, charge/mult: cation +1/1, radical 0/2",
           "definition": "EA_vert = E(cation at Rc) - E(radical at Rc), as in C02",
           "EA_vert_eV": ea,
           "reference_frozen_ORCA_TZVP": {f"{k}|def2-TZVP": v["EA_vert_eV"] for k, v in REF.items()},
           "reproduction_delta_eV": {f"{k}|def2-TZVP": (round(ea.get(f"{k}|def2-TZVP") - REF[k]["EA_vert_eV"], 5) if ea.get(f"{k}|def2-TZVP") is not None else None) for k in ("trans", "cis")},
           "basis_shift_TZVP_to_TZVPD_eV": {k: (round(ea[f"{k}|def2-TZVPD"] - ea[f"{k}|def2-TZVP"], 5) if ea.get(f"{k}|def2-TZVPD") is not None and ea.get(f"{k}|def2-TZVP") is not None else None) for k in ("trans", "cis")},
           "new_core_hours": None, "note": "core-hours are recorded in COMPUTE_LEDGER.csv from the Slurm job accounting"}
(OUT / "C06_BASIS_AUDIT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: summary[k] for k in ("EA_vert_eV", "reproduction_delta_eV", "basis_shift_TZVP_to_TZVPD_eV")}, ensure_ascii=False, indent=1))
print(df.to_string(index=False))
