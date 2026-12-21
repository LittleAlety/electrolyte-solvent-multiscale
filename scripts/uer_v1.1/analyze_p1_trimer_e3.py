#!/usr/bin/env python3
"""P1: E(3) of the propanol + 2 formamide (ABB) trimer from rigid-fragment SPs."""
from __future__ import annotations
import json, re
from pathlib import Path
WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV=WS/"08_evidence/07_分子间相互作用"
H2K=627.5094740631
FIN=re.compile(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)")
def E(name):
    f=RES/name/"job.out"
    if not f.exists(): return None
    t=f.read_text(encoding="utf-8",errors="replace"); m=FIN.findall(t)
    return float(m[-1]) if m and "ORCA TERMINATED NORMALLY" in t else None
def main():
    base="p1_trimer_abb"
    e={k:E(f"{base}__{k}") for k in ["f0","f1","f2","f0f1","f0f2","f1f2"]}
    e["ABC"]=E(base+"_opt2") or E(base+"_opt")
    if any(v is None for v in e.values()):
        print("missing fragments:",{k:v for k,v in e.items() if v is None}); return 1
    d01=(e["f0f1"]-e["f0"]-e["f1"])*H2K
    d02=(e["f0f2"]-e["f0"]-e["f2"])*H2K
    d12=(e["f1f2"]-e["f1"]-e["f2"])*H2K
    E3=(e["ABC"]-(e["f0f1"]+e["f0f2"]+e["f1f2"])+(e["f0"]+e["f1"]+e["f2"]))*H2K
    out={"schema":"uer.u11_p1_trimer_e3/1.0","system":"propanol+2formamide (ABB)","level":"r2SCAN-3c TightSCF, rigid fragments from same optimised trimer",
      "E_ABC_Eh":e["ABC"],"E_fragments_Eh":{k:e[k] for k in ["f0","f1","f2","f0f1","f0f2","f1f2"]},
      "dE_f0f1_kcal":round(d01,3),"dE_f0f2_kcal":round(d02,3),"dE_f1f2_kcal":round(d12,3),
      "sum_pairs_kcal":round(d01+d02+d12,3),"E3_kcal":round(E3,3),"E3_over_sum_pairs":round(E3/(d01+d02+d12),3),
      "note":"f0=propanol, f1,f2=formamide; compare with the 16 existing E3 values (all negative, -0.35..-4.80 kcal/mol)."}
    (EV/"U11_P1_TRIMER_E3.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:out[k] for k in ("dE_f0f1_kcal","dE_f0f2_kcal","dE_f1f2_kcal","E3_kcal","E3_over_sum_pairs")},indent=1))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
