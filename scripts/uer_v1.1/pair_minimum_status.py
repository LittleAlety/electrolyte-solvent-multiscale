#!/usr/bin/env python3
"""Pair-level minimum verification: a DeltaE_ex pair is fully verified only if
the AB dimer AND both homodimers (AA, BB) are verified minima.
"""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

WS=Path(__file__).resolve().parents[4]
EVID=WS/"08_evidence/07_分子间相互作用"

def main() -> int:
    v=json.loads((EVID/"U11_C09_FREQUENCY_VERIFICATION.json").read_text(encoding="utf-8"))
    vm={r["dimer"]: r["is_verified_minimum"] for r in v["rows"]}
    d=pd.read_csv(EVID/"U11_C10_SYNERGY_VS_NONIDEALITY.csv")
    status=[]
    for p in d.pair:
        a,b=p.split("+")
        ab=vm.get(f"{a}__{b}", vm.get(f"{b}__{a}")); aa=vm.get(f"{a}__{a}"); bb=vm.get(f"{b}__{b}")
        if ab is False or aa is False or bb is False: st="saddle"
        elif ab and aa and bb: st="verified_minimum"
        else: st="pending_freq"
        status.append(st)
    d["pair_minimum_status"]=status
    d.to_csv(EVID/"U11_C10_SYNERGY_VS_NONIDEALITY.csv",index=False)
    print(d[["pair","synergy_kcal","dev_mean","verified_minimum","pair_minimum_status"]].to_string(index=False))
    n=sum(1 for s in status if s=="verified_minimum")
    print("fully verified:",n,"of",len(d))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
