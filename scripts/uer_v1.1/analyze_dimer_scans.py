#!/usr/bin/env python3
"""U11-S06/S07/S08: read rigid twist / distance scan single points and report
relative energies (kcal/mol) vs the minimum of each scan."""
from __future__ import annotations
import json, re, sys
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
JOBS=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs"
EVID=WS/"08_evidence/07_分子间相互作用"
H2K=627.5094740631
FIN=re.compile(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)")

def main() -> int:
    name=sys.argv[1] if len(sys.argv)>1 else "formamide__formamide"
    out={"schema":"uer.u11_dimer_scan/1.0","dimer":name,"level":"r2SCAN-3c TightSCF single point, rigid fragments",
         "twist":[],"distance":[]}
    tw=[]; ds=[]
    for d in sorted(JOBS.glob(f"scan_{name}__*")):
        tag=d.name.split("__")[-1]
        f=RES/f"{d.name}"/"job.out"
        if not f.exists(): continue
        t=f.read_text(encoding="utf-8",errors="replace")
        fin=FIN.findall(t)
        if not fin or "ORCA TERMINATED NORMALLY" not in t: continue
        e=float(fin[-1])
        if tag.startswith("twist_"): tw.append((int(tag.split("_")[1]),e))
        elif tag.startswith("dist_"):
            v=tag.split("_")[1].replace("p","+")
            ds.append((float(v),e))
    def pack(rows,keyname):
        if not rows: return []
        emin=min(e for _,e in rows)
        return [{keyname:r[0],"E_Eh":r[1],"dE_kcal":round((r[1]-emin)*H2K,3)} for r in sorted(rows)]
    out["twist"]=pack(tw,"theta_deg"); out["distance"]=pack(ds,"delta_r_A")
    (EVID/f"U11_S06_SCAN_{name}.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out,indent=1)[:2000])
    return 0

if __name__=="__main__":
    raise SystemExit(main())
