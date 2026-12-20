#!/usr/bin/env python3
"""Audit of the n=9 L1 delta-R2 result: exchangeability of pairs sharing components."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from scipy.stats import spearmanr

WS=Path(__file__).resolve().parents[4]
EVID=WS/"08_evidence/07_分子间相互作用"

def loo_r2(X,y,alpha=1.0):
    Xs=StandardScaler().fit_transform(X); pred=np.zeros_like(y,dtype=float)
    for i in range(len(y)):
        msk=np.arange(len(y))!=i
        m=Ridge(alpha=alpha).fit(Xs[msk],y[msk]); pred[i]=m.predict(Xs[i:i+1])[0]
    return float(1-((y-pred)**2).sum()/((y-y.mean())**2).sum())

def main() -> int:
    d=pd.read_csv(EVID/"U11_C10_SYNERGY_VS_NONIDEALITY.csv").dropna(subset=["dev_mean","eps_lo","eps_hi"])
    if "pair_minimum_status" in d.columns:
        d=d[d["pair_minimum_status"]=="verified_minimum"]
    d=d.reset_index(drop=True); d["abs_ex"]=d.synergy_kcal.abs()
    def delta(sub):
        y=sub.dev_mean.values; X0=sub[["eps_lo","eps_hi"]].to_numpy(float); X1=np.column_stack([X0,sub.abs_ex.values])
        return loo_r2(X1,y)-loo_r2(X0,y)
    full=delta(d)
    comps=sorted(set(x for p in d.pair for x in p.split("+")))
    deg={c:int(sum(c in p.split("+") for p in d.pair)) for c in comps}
    rows=[]
    for c in comps:
        sub=d[~d.pair.str.split("+").apply(lambda l: c in l)].reset_index(drop=True)
        if len(sub)>=4:
            r=delta(sub); rho=float(spearmanr(sub.abs_ex,sub.dev_mean)[0])
            rows.append({"drop_component":c,"n_pairs_left":int(len(sub)),"delta_r2":round(r,3),"spearman_rho":round(rho,3)})
        else:
            rows.append({"drop_component":c,"n_pairs_left":int(len(sub)),"delta_r2":None})
    out={"schema":"uer.u11_h01_exchangeability_audit/1.0","n_pairs":int(len(d)),"pairs":d.pair.tolist(),
         "component_degree":deg,"observed_delta_r2":round(full,3),
         "component_deletion_influence":rows,
         "findings":{
           "exchangeability":"NOT satisfied: the 9 pairs share 7 components; max degree dmf=4, ethanolamine=4, formamide=3. The exact permutation test (9!) assumes exchangeable pair labels; its p=0.0055 is therefore NOMINAL/descriptive only.",
           "bootstrap":"the pair bootstrap (2000 resamples) also treated pairs as iid; its interval is descriptive only and underestimates dependence.",
           "model_choice":"Ridge alpha=1.0 fixed a priori (not tuned on y); L0={eps_lo,eps_hi}; L1 adds |DE_ex| only - no panel tuning was done for the n=9 subset (the subset is the frequency-verified minimum subset).",
           "panel_selection":"n=9 is the verified-minimum subset (10/11 pairs); selection is by QC criterion, not by outcome."}}
    (EVID/"U11_H01_EXCHANGEABILITY_AUDIT.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:out[k] for k in ("component_degree","observed_delta_r2","component_deletion_influence")},indent=1))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
