#!/usr/bin/env python3
"""U11-S19: decompose the finite-box Kirkwood cumulative factor into intervals
between successive local minima of G(r).

G(r_start) - 1 = sum of increments between local minima (shell boundaries).
All increments sum to g_K - 1.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
OUT=WS/"07_runs/07_液相MD/u11_dipole"

def main() -> int:
    for f in sorted(OUT.glob("U11_S17_*_spatial_time_dipole.json")):
        d=json.loads(f.read_text(encoding="utf-8"))
        r=d["G_r"]["r_angstrom"]; g=d["G_r"]["G"]
        mins=[i for i in range(1,len(g)-1) if g[i]<g[i-1] and g[i]<g[i+1]]
        bounds=[0]+mins+[len(g)-1]
        rows=[]
        for a,b in zip(bounds[:-1],bounds[1:]):
            rows.append({"from_r_A":r[a],"to_r_A":r[b],"increment":round(g[b]-g[a],4),
                         "G_from":g[a],"G_to":g[b]})
        out={"schema":"uer.u11_s19_shell_decomposition/1.0","solvent":d["solvent"],
             "g_kirkwood":d.get("kirkwood_g"),"increments":rows,
             "sum_increments":round(sum(x["increment"] for x in rows),4),
             "note":"first interval [0, first minimum] is the first coordination shell; "
                    "subsequent intervals are successive shells up to the box half-length"}
        (OUT/f"U11_S19_{d['solvent']}_shells.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
        print(d["solvent"], "g=",d.get("kirkwood_g"))
        for x in rows: print(f"  {x['from_r_A']:5.2f} -> {x['to_r_A']:5.2f} A : {x['increment']:+.4f}  (G {x['G_from']:.3f} -> {x['G_to']:.3f})")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
