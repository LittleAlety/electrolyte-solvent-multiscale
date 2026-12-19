#!/usr/bin/env python3
"""U11-C09 L2 extension: non-additive cluster DIPOLE from the same trimers.

Δμ = μ_ABC − (μ_AB + μ_AC + μ_BC) + (μ_A + μ_B + μ_C)   (vectors, a.u.)
using the Total Dipole Moment printed by ORCA for each rigid fragment single
point (same trimer geometry).  Reports |Δμ| in Debye.
"""
from __future__ import annotations
import json, re
from pathlib import Path
import numpy as np, pandas as pd

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EVID=WS/"08_evidence/07_分子间相互作用"
VEC=re.compile(r"Total Dipole Moment\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)")
AU_TO_D=2.541746473

def vec(d):
    f=d/"job.out"
    if not f.exists(): return None
    m=VEC.findall(f.read_text(encoding="utf-8",errors="replace"))
    return np.array([float(x) for x in m[-1]]) if m else None

def main() -> int:
    rows=[]
    for d in sorted(RES.glob("tri_*__AAB")):
        name=d.name[len("tri_"):-len("__AAB")]
        base=RES/f"tri_{name}__AAB"
        mu=vec(base)
        fr={t:vec(RES/f"tri_{name}__AAB__{t}") for t in ["f0f1","f0f2","f1f2","f0","f1","f2"]}
        if mu is None or any(v is None for v in fr.values()):
            rows.append({"system":name,"status":"missing"}); continue
        dmu=mu-(fr["f0f1"]+fr["f0f2"]+fr["f1f2"])+(fr["f0"]+fr["f1"]+fr["f2"])
        rows.append({"system":name,"mu_ABC_au":mu.tolist(),
                     "dmu_au":dmu.tolist(),"dmu_magnitude_D":float(np.linalg.norm(dmu)*AU_TO_D),
                     "mu_ABC_magnitude_D":float(np.linalg.norm(mu)*AU_TO_D)})
    out={"schema":"uer.u11_trimer_dipole_nonadditivity/1.0",
         "definition":"Δμ = μ_ABC - μ_AB - μ_AC - μ_BC + μ_A + μ_B + μ_C (vectors, same trimer geometry)",
         "n_done":sum(1 for r in rows if r.get("status")!="missing"),
         "rows":rows,
         "note":"dipole in a.u. -> Debye by 2.541746; all fragments neutral so origin independent"}
    (EVID/"U11_C09_TRIMER_DIPOLE_NONADDITIVITY.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    for r in rows:
        if r.get("status")!="missing":
            print(f"{r['system']:30s} |dmu| = {r['dmu_magnitude_D']:.3f} D   |mu_ABC| = {r['mu_ABC_magnitude_D']:.3f} D")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
