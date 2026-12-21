#!/usr/bin/env python3
"""EA05: summarize ORCA wavefunction stability analysis (STAB) outputs for the anions."""
from __future__ import annotations
import json, re
from pathlib import Path
WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV=WS/"08_evidence/07_分子间相互作用"
jobs={"acetonitrile":"ea_stab_acetonitrile_anion","dme":"ea_stab_dme_anion","ec":"ea_stab_ec_anion","dmc":"ea_stab_dmc_anion"}
out={"schema":"uer.u11_ea_stab/1.0","level":"same high level as each anion (wB97X-D4/def2-TZVPD for AN,DME; def2-TZVP for EC,DMC), SMD(acetonitrile)",
     "method":"%scf STABPerform true STABRestartUHFifUnstable false STABMaxIter 500; UHF/UKS stability analysis in UHF/UKS space",
     "rows":[]}
for sol,job in jobs.items():
    f=RES/job/"job.out"
    if not f.exists(): out["rows"].append({"solvent":sol,"job":job,"exists":False}); continue
    t=f.read_text(encoding="utf-8",errors="replace")
    m=re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+-]+)\s+indicates that the wavefunction is\s+(\w+)",t)
    e=re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)",t)
    s2=re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)",t)
    out["rows"].append({"solvent":sol,"job":job,"exists":True,"terminated":"ORCA TERMINATED NORMALLY" in t,
        "lowest_stability_eigenvalue":float(m.group(1)) if m else None,
        "wavefunction_stable":(m.group(2)=="stable") if m else None,
        "E_Eh":float(e[-1]) if e else None,"S2_last":float(s2[-1]) if s2 else None})
(EV/"U11_EA_STAB.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
for r in out["rows"]: print(r)
