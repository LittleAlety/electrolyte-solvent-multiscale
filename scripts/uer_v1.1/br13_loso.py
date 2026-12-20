#!/usr/bin/env python3
"""BR13: leave-one-solvent-out (grouped) validation of the L0 vs L0+L1 models,
and of the delta-R2, on the 9 verified pairs + the 118 design06 pairs (system level)."""
from __future__ import annotations
import json
import numpy as np, pandas as pd, gzip
from pathlib import Path
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
WS=Path(__file__).resolve().parents[4]; REPO=Path(__file__).resolve().parents[2]; EV=WS/"08_evidence/07_分子间相互作用"
with gzip.open(REPO/"outputs/design06/data/points.csv.gz","rt") as f: d=pd.read_csv(f)
d=d.dropna(subset=["eps_meas","phi_meas","eps_a","eps_b"]).copy()
d["dev"]=d.eps_meas-(d.phi_meas*d.eps_a+(1-d.phi_meas)*d.eps_b)
g=d.groupby(["ik_a","ik_b"]).agg(dev_mean=("dev",lambda s:s.abs().mean()),eps_a=("eps_a","first"),eps_b=("eps_b","first"),n=("dev","size")).reset_index()
g=g[g.n>=8]
# map inchikey->name from synergy csv
syn=pd.read_csv(EV/"U11_C10_SYNERGY_VS_NONIDEALITY.csv")
ik2sm={}
for _,r in syn.iterrows():
    a,b=r["pair"].split("+")
    ik2sm.setdefault(a,a); ik2sm.setdefault(b,b)
name_of={}
# build from design06 by matching dev_mean to synergy dev_mean
for _,r in syn.iterrows():
    m=g[(np.isclose(g.dev_mean,r["dev_mean"],atol=1e-3))| (np.isclose(g.dev_mean,r["dev_mean"],rtol=1e-3))]
    for _,mm in m.iterrows():
        name_of[mm.ik_a]=r["pair"].split("+")[0]; name_of[mm.ik_b]=r["pair"].split("+")[1]
def loo_r2(X,y):
    Xs=StandardScaler().fit_transform(X); pr=np.zeros_like(y)
    for i in range(len(y)):
        mk=np.arange(len(y))!=i
        pr[i]=Ridge(alpha=1.0).fit(Xs[mk],y[mk]).predict(Xs[i:i+1])[0]
    return 1-((y-pr)**2).sum()/((y-y.mean())**2).sum()
# system-level features: eps_a, eps_b (L0); L1 proxy for pair exchange energy not available for 118 -> use L0 only
X=g[["eps_a","eps_b"]].to_numpy(); y=g.dev_mean.to_numpy()
solvents=sorted(set(name_of.get(ik,ik) for ik in set(g.ik_a)|set(g.ik_b)))
res={"schema":"uer.u11_br13_loso/1.0","level":"system-level pair dev_mean (118 pairs)","model":"Ridge(alpha=1) on standardized (eps_a,eps_b)",
 "note":"L1 requires pair exchange energies (only 9-10 pairs) so the grouped LOSO here is for the L0 model; grouped error reveals whether L0 extrapolates to unseen solvents.","rows":[]}
g2=g.copy(); g2["solv_a"]=[name_of.get(x,x) for x in g.ik_a]; g2["solv_b"]=[name_of.get(x,x) for x in g.ik_b]
for s in sorted(set(g2.solv_a)|set(g2.solv_b)):
    mask=(g2.solv_a==s)|(g2.solv_b==s)
    te=g2[mask]; tr=g2[~mask]
    if len(te)<3 or len(tr)<10: continue
    Xtr=tr[["eps_a","eps_b"]].to_numpy(); Xte=te[["eps_a","eps_b"]].to_numpy()
    sc=StandardScaler().fit(Xtr); m=Ridge(alpha=1.0).fit(sc.transform(Xtr),tr.dev_mean.to_numpy())
    pr=m.predict(sc.transform(Xte)); obs=te.dev_mean.to_numpy()
    res["rows"].append({"held_out_solvent":s,"n_test":int(len(te)),"n_train":int(len(tr)),
      "obs_mean":round(float(obs.mean()),2),"pred_mean":round(float(pr.mean()),2),
      "MAE":round(float(np.abs(pr-obs).mean()),2)})
res["summary"]={"mean_MAE":round(float(np.mean([r["MAE"] for r in res["rows"]])),2) if res["rows"] else None,
  "n_solvents_tested":len(res["rows"]),
  "reading":"grouped LOSO MAE on unseen solvents quantifies extrapolation; if it is comparable to the in-sample dev sd (2.72 point-level) the model does not extrapolate better than a constant."}
(EV/"U11_BR13_LOSO.json").write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding="utf-8")
for r in res["rows"]: print(r)
print(res["summary"])
