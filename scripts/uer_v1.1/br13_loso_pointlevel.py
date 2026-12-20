#!/usr/bin/env python3
"""BR13 (point level): grouped leave-one-solvent-out at the POINT level (dev per composition),
kept separate from the system-level dev_mean analysis."""
from __future__ import annotations
import json, numpy as np, pandas as pd, gzip
from pathlib import Path
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
WS=Path(__file__).resolve().parents[4]; REPO=Path(__file__).resolve().parents[2]; EV=WS/"08_evidence/07_分子间相互作用"
with gzip.open(REPO/"outputs/design06/data/points.csv.gz","rt") as f: d=pd.read_csv(f)
d=d.dropna(subset=["eps_meas","phi_meas","eps_a","eps_b"]).copy()
d["dev"]=d.eps_meas-(d.phi_meas*d.eps_a+(1-d.phi_meas)*d.eps_b)
# map inchikey -> short name using the synergy csv pairs (best effort)
syn=pd.read_csv(EV/"U11_C10_SYNERGY_VS_NONIDEALITY.csv")
name={}
for _,r in syn.iterrows():
    a,b=r["pair"].split("+"); name[a]=a; name[b]=b
ik=set(d.ik_a)|set(d.ik_b)
print("solvents in design06:",len(ik))
rows=[]
for s in sorted(ik):
    mask=(d.ik_a==s)|(d.ik_b==s)
    te=d[mask] if False else d[(d.ik_a==s)|(d.ik_b==s)]
    tr=d[~mask] if False else d[~((d.ik_a==s)|(d.ik_b==s))]
    if len(te)<20 or len(tr)<200: continue
    Xtr=tr[["eps_a","eps_b"]].to_numpy(float); Xte=te[["eps_a","eps_b"]].to_numpy(float)
    sc=StandardScaler().fit(Xtr); m=Ridge(alpha=1.0).fit(sc.transform(Xtr),tr.dev.to_numpy())
    pr=m.predict(sc.transform(Xte)); obs=te.dev.to_numpy()
    rows.append({"held_out":s,"n_test":int(len(te)),"MAE":round(float(np.abs(pr-obs).mean()),3),
                 "obs_mean_abs":round(float(np.abs(obs).mean()),3),"pred_mean":round(float(pr.mean()),3),
                 "obs_mean":round(float(obs.mean()),3)})
mae=np.array([r["MAE"] for r in rows]); zero=np.array([r["obs_mean_abs"] for r in rows])
out={"schema":"uer.u11_br13_loso_pointlevel/1.0","level":"point-level dev (composition points)","n_groups":len(rows),
 "overall_MAE":round(float(mae.mean()),3) if rows else None,
 "overall_zero_baseline_MAE":round(float(zero.mean()),3) if rows else None,
 "rows":rows,"note":"L0 endpoint-only Ridge; grouped by solvent; zero-baseline = predicting 0 deviation."}
(EV/"U11_BR13_LOSO_POINTLEVEL.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print("groups",len(rows),"mean MAE",out["overall_MAE"],"zero-baseline",out["overall_zero_baseline_MAE"])
for r in sorted(rows,key=lambda x:-x["MAE"])[:8]: print(r)
