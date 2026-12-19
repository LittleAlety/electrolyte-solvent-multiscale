#!/usr/bin/env python3
"""Add L0c endpoint features (eps_lo, eps_hi sorted unique values) to the
synergy table so the L0-vs-L1 test uses real pure-liquid information.

Note: design06 eps_a/eps_b order is not always aligned with ik_a/ik_b in the
stored rows (verified for ethanolamine+formamide and EG+formamide). We therefore
take the sorted set of the two endpoint values, which is order-invariant.
"""
from __future__ import annotations
import gzip, json
from pathlib import Path
import pandas as pd
from rdkit import Chem

WS=Path(__file__).resolve().parents[4]; REPO=WS/"05_code/electrolyte-solvent-multiscale"
EVID=WS/"08_evidence/07_分子间相互作用"
NAMES={"water":"O","dmso":"CS(C)=O","formamide":"NC=O","dmf":"CN(C)C=O","dme":"COCCOC",
 "ethanol":"CCO","acetonitrile":"CC#N","ethanolamine":"NCCO","ethylene_glycol":"OCCO",
 "nitroethane":"CC[N+](=O)[O-]"}

def main() -> int:
    syn=pd.read_csv(EVID/"U11_C10_SYNERGY_VS_NONIDEALITY.csv")
    ik={k:Chem.MolToInchiKey(Chem.MolFromSmiles(v)) for k,v in NAMES.items()}
    with gzip.open(REPO/"outputs/design06/data/points.csv.gz","rt",encoding="utf-8") as f: d=pd.read_csv(f)
    d=d.dropna(subset=["eps_meas","eps_a","eps_b"])
    lo,hi=[],[]
    for p in syn.pair:
        a,b=p.split("+")
        sub=d[((d.ik_a==ik[a])&(d.ik_b==ik[b]))|((d.ik_a==ik[b])&(d.ik_b==ik[a]))]
        if len(sub)==0: lo.append(None); hi.append(None); continue
        vals=sorted({round(float(v),2) for v in list(sub.eps_a)+list(sub.eps_b)})
        lo.append(vals[0]); hi.append(vals[-1] if len(vals)>1 else vals[0])
    syn["eps_lo"]=lo; syn["eps_hi"]=hi
    syn.to_csv(EVID/"U11_C10_SYNERGY_VS_NONIDEALITY.csv",index=False)
    print(syn.to_string(index=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
