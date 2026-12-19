#!/usr/bin/env python3
"""H-U11-01: does L1 (pair exchange energy) add information beyond L0 (eps endpoints)?

Pre-registered at n>=9: M0 = {eps_lo, eps_hi} (2 features), M1 = M0 + |DE_ex|.
LOO out-of-sample R2, same pairs for both models. Exact-ish permutation p for
the |DE_ex| coefficient is NOT claimed; we report delta R2 and a permutation
null of the delta (shuffle |DE_ex| across pairs).

Independence caveat: pairs share components, so the effective sample is much
smaller than n. Reported as exploratory evidence, not validation.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

WS=Path(__file__).resolve().parents[4]
EVID=WS/"08_evidence/07_分子间相互作用"

def loo_r2(X,y):
    Xs=StandardScaler().fit_transform(X); pred=np.zeros_like(y,dtype=float)
    for i in range(len(y)):
        msk=np.arange(len(y))!=i
        m=Ridge(alpha=1.0).fit(Xs[msk],y[msk]); pred[i]=m.predict(Xs[i:i+1])[0]
    return float(1-((y-pred)**2).sum()/((y-y.mean())**2).sum())

def main() -> int:
    d=pd.read_csv(EVID/"U11_C10_SYNERGY_VS_NONIDEALITY.csv").dropna(subset=["dev_mean","eps_lo","eps_hi"])
    if "verified_minimum" in d.columns:
        d = d[d["pair_minimum_status"] == "verified_minimum"] if "pair_minimum_status" in d.columns else d[d["verified_minimum"] != False]
    d["abs_ex"]=d.synergy_kcal.abs()
    y=d.dev_mean.values
    X0=d[["eps_lo","eps_hi"]].to_numpy(float)
    X1=np.column_stack([X0,d.abs_ex.values])
    r2_0=loo_r2(X0,y); r2_1=loo_r2(X1,y); delta=r2_1-r2_0
    rng=np.random.default_rng(20261219); null=[]
    for _ in range(2000):
        xp=rng.permutation(d.abs_ex.values)
        null.append(loo_r2(np.column_stack([X0,xp]),y)-r2_0)
    null=np.array(null)
    p=(np.sum(null>=delta)+1)/(len(null)+1)
    shared=d.pair.str.split("+").explode().value_counts()
    out={"schema":"uer.u11_h01_info_gain/1.0","n_pairs":int(len(d)),
      "pairs":d.pair.tolist(),"L0_features":["eps_lo","eps_hi"],"L1_added":"|DE_ex|",
      "loo_r2_L0":round(r2_0,4),"loo_r2_L0_plus_L1":round(r2_1,4),
      "incremental_delta_r2":round(delta,4),
      "permutation_p_delta":round(float(p),4),"n_perm":2000,
      "shared_components":shared[shared>1].to_dict(),
      "independence_caveat":("10 pairs share components heavily; the effective number of "
        "independent systems is much smaller than 10. This is exploratory, not a validated "
        "positive result."),
      "status":"EXPLORATORY_POSITIVE" if delta>0 and p<0.05 else "EXPLORATORY"}
    (EVID/"U11_H01_INFO_GAIN.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out,indent=2,ensure_ascii=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
