#!/usr/bin/env python3
"""Sensitivity of the L0->L1 information-gain test to a richer L0 feature set.

Does the |DE_ex| increment survive adding HBD/HBA/TPSA/MW descriptors to the
L0 baseline?  Same 9 fully verified pairs, same LOO protocol.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np, pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

WS=Path(__file__).resolve().parents[4]; EVID=WS/"08_evidence/07_分子间相互作用"
NAMES={"water":"O","dmso":"CS(C)=O","formamide":"NC=O","dmf":"CN(C)C=O","dme":"COCCOC",
 "ethanol":"CCO","ethanolamine":"NCCO","ethylene_glycol":"OCCO"}

def desc(s):
    m=Chem.MolFromSmiles(s)
    return Descriptors.NumHDonors(m), Descriptors.NumHAcceptors(m), Descriptors.TPSA(m), Descriptors.MolWt(m)

def main() -> int:
    d=pd.read_csv(EVID/"U11_C10_SYNERGY_VS_NONIDEALITY.csv")
    d=d[d.pair_minimum_status=="verified_minimum"].dropna(subset=["dev_mean"]).reset_index(drop=True)
    rows=[]
    for p in d.pair:
        a,b=p.split("+"); da,db=desc(NAMES[a]),desc(NAMES[b])
        rows.append({"HBD_tot":da[0]+db[0],"HBA_tot":da[1]+db[1],"TPSA_tot":da[2]+db[2],"MW_tot":da[3]+db[3]})
    d=pd.concat([d,pd.DataFrame(rows)],axis=1)
    y=d.dev_mean.values; d["abs_ex"]=d.synergy_kcal.abs()
    def loo(X):
        Xs=StandardScaler().fit_transform(X); pr=np.zeros_like(y)
        for i in range(len(y)):
            mk=np.arange(len(y))!=i
            pr[i]=Ridge(alpha=1.0).fit(Xs[mk],y[mk]).predict(Xs[i:i+1])[0]
        return float(1-((y-pr)**2).sum()/((y-y.mean())**2).sum())
    sets={"eps_only":["eps_lo","eps_hi"],"eps+HBD":["eps_lo","eps_hi","HBD_tot"],
          "eps+HBA":["eps_lo","eps_hi","HBA_tot"],"eps+HBD+HBA":["eps_lo","eps_hi","HBD_tot","HBA_tot"],
          "eps+TPSA":["eps_lo","eps_hi","TPSA_tot"],"eps+MW":["eps_lo","eps_hi","MW_tot"]}
    out={"schema":"uer.u11_h01_sensitivity/1.0","n_pairs":int(len(d)),"pairs":d.pair.tolist(),
         "results":{}}
    for k,cols in sets.items():
        r0=loo(d[cols].to_numpy(float))
        r1=loo(np.column_stack([d[cols].to_numpy(float),d.abs_ex.values]))
        out["results"][k]={"loo_r2_L0":round(r0,3),"loo_r2_L0_plus_L1":round(r1,3),"delta":round(r1-r0,3)}
    (EVID/"U11_H01_INFO_GAIN_SENSITIVITY.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out["results"],indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
