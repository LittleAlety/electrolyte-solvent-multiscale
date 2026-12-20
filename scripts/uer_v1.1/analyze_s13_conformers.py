#!/usr/bin/env python3
"""U11-S13: compute E(3) for twisted AAB trimer conformers (twist of fragment f2)."""
from __future__ import annotations
import json, re
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EVID=next((WS/"08_evidence").glob("07_*"))
FIN=re.compile(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)")
H2K=627.5094740631

def E(d):
    f=RES/d/"job.out"
    if not f.exists(): return None
    t=f.read_text(encoding="utf-8",errors="replace"); m=FIN.findall(t)
    return float(m[-1]) if m and "ORCA TERMINATED NORMALLY" in t else None

def main() -> int:
    rows=[]
    for sysname in ["dmso__water","ethanol__formamide","formamide__dmf","ethylene_glycol__formamide"]:
        base=f"tri_{sysname}__AAB"
        e={k:E(f"{base}__{k}") for k in ["f0","f1","f2","f0f1","f0f2","f1f2"]}; e["ABC"]=E(base)
        if any(v is None for v in e.values()): continue
        E3_0=e["ABC"]-(e["f0f1"]+e["f0f2"]+e["f1f2"])+(e["f0"]+e["f1"]+e["f2"])
        for deg in [30,60]:
            tb=f"{base}_tw{deg}"
            t={k:E(f"{tb}__{k}") for k in ["f0f2","f1f2","f2"]}; t["ABC"]=E(tb)
            if any(v is None for v in t.values()): continue
            E3_tw=t["ABC"]-(e["f0f1"]+t["f0f2"]+t["f1f2"])+(e["f0"]+e["f1"]+t["f2"])
            rows.append({"system":sysname,"twist_deg":deg,"E3_optimised_kcal":round(E3_0*H2K,3),
                         "E3_twisted_kcal":round(E3_tw*H2K,3),"delta_E3_kcal":round((E3_tw-E3_0)*H2K,3),
                         "rel_change_pct":round(100*(E3_tw-E3_0)/E3_0,1)})
    out={"schema":"uer.u11_s13_conformer/1.0","rows":rows,
         "note":"rigid twist of fragment f2 about COM(f0)-COM(f2) axis; SP r2SCAN-3c; not relaxed"}
    (EVID/"U11_S13_CONFORMER_PILOT.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    for r in rows: print(r)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
