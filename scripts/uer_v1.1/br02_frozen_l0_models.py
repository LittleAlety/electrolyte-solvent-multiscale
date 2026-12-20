#!/usr/bin/env python3
"""P0: frozen L0 models trained ONLY on historical design06 data, evaluated retrospectively on BR02.
Point-level (dev) and system-level (pair dev_mean) are kept separate."""
from __future__ import annotations
import json, hashlib, subprocess
from pathlib import Path
import numpy as np, pandas as pd, gzip
from sklearn.linear_model import Ridge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.preprocessing import StandardScaler

WS=Path(__file__).resolve().parents[4]; REPO=Path(__file__).resolve().parents[2]; EV=WS/"08_evidence/07_分子间相互作用"
h=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
with gzip.open(REPO/"outputs/design06/data/points.csv.gz","rt") as f: d=pd.read_csv(f)
d=d.dropna(subset=["eps_meas","phi_meas","eps_a","eps_b"]).copy()
d["dev"]=d.eps_meas-(d.phi_meas*d.eps_a+(1-d.phi_meas)*d.eps_b)
X=d[["eps_a","eps_b"]].to_numpy(float); y=d.dev.to_numpy(float)
sc=StandardScaler().fit(X); Xs=sc.transform(X)
models={"Ridge_a1":Ridge(alpha=1.0).fit(Xs,y),
        "GPR_RBF":GaussianProcessRegressor(kernel=ConstantKernel(1.0)*RBF(length_scale=1.0)+WhiteKernel(1e-2),random_state=0,normalize_y=True).fit(Xs,y)}
der=pd.read_csv(EV/"U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv"); eps=der.eps_293K.to_numpy(); obs=der.dev_volfraction.to_numpy()
Xn=sc.transform(np.column_stack([np.full(11,eps.max()),np.full(11,eps.min())]))
res={"schema":"uer.u11_br02_frozen_l0/1.0","training":"design06 points only (no BR02 information used for fitting)",
 "training_file":"outputs/design06/data/points.csv.gz","training_sha256_16":h(REPO/"outputs/design06/data/points.csv.gz"),"n_train_points":int(len(d)),
 "features_L0":["eps_a","eps_b"],"target_point_level":"dev = eps_meas - (phi*eps_a+(1-phi)*eps_b)","target_system_level":"pair dev_mean = mean |dev| (training pairs)",
 "seed":0,"hyperparameters":{"Ridge":{"alpha":1.0,"scaler":"StandardScaler"},"GPR":{"kernel":"Constant*RBF+WhiteKernel(1e-2)","random_state":0,"normalize_y":True}},
 "code_commit":"see git log for scripts/uer_v1.1/br02_frozen_l0_models.py",
 "protocol":"fit on train only; predict new pair at its 11 compositions (features eps endpoints constant) -> retrospective external check (target already seen; NOT blind)",
 "point_level":{"observed":np.round(obs,2).tolist(),"MAE":{},"RMSE":{},"pred":{}}}
for k,m in models.items():
    pr=m.predict(Xn); res["point_level"]["pred"][k]=np.round(pr,2).tolist()
    res["point_level"]["MAE"][k]=round(float(np.abs(pr-obs).mean()),2); res["point_level"]["RMSE"][k]=round(float(np.sqrt(((pr-obs)**2).mean())),2)
res["point_level"]["MAE"]["zero_baseline"]=round(float(np.abs(obs).mean()),2)
# system level
g=d.groupby(["ik_a","ik_b"]).agg(dev_mean=("dev",lambda s:s.abs().mean()),eps_a=("eps_a","first"),eps_b=("eps_b","first"),n=("dev","size")).reset_index()
g=g[g.n>=8]
Xs2=StandardScaler().fit(g[["eps_a","eps_b"]].to_numpy(float))
rg=Ridge(alpha=1.0).fit(Xs2.transform(g[["eps_a","eps_b"]].to_numpy(float)),g.dev_mean.to_numpy(float))
gg=GaussianProcessRegressor(kernel=ConstantKernel(1.0)*RBF(1.0)+WhiteKernel(1e-2),random_state=0,normalize_y=True).fit(Xs2.transform(g[["eps_a","eps_b"]].to_numpy(float)),g.dev_mean.to_numpy(float))
xn2=Xs2.transform(np.array([[eps.max(),eps.min()]]))
obs_sys=float(np.abs(obs).mean())
res["system_level"]={"n_train_pairs":int(len(g)),"observed_dev_mean":round(obs_sys,3),"pred_Ridge":round(float(rg.predict(xn2)[0]),3),"pred_GPR":round(float(gg.predict(xn2)[0]),3),
 "train_dev_mean_distribution":{"min":round(float(g.dev_mean.min()),3),"median":round(float(g.dev_mean.median()),3),"max":round(float(g.dev_mean.max()),3)}}
res["historical_baseline_reference"]="EXP02 LOO R2 (absolute target): GPR 0.735, kNN5 0.555, Ridge 0.532, RF 0.507, HGB 0.386"
(EV/"U11_BR02_FROZEN_L0_MODELS.json").write_text(json.dumps(res,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in res.items() if k not in ('point_level',)},indent=1)[:1500])
print('point MAE',res['point_level']['MAE'],'RMSE',res['point_level']['RMSE'])
