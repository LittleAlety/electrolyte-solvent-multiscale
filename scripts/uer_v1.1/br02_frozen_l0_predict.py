#!/usr/bin/env python3
"""BR02 retrospective external check: L0 baseline (eps_lo, eps_hi -> dev).
Ridge(alpha=1) on standardized features, fit on design06 training points (n=5066 dev),
then predict the independent n-propanol+formamide dev curve (293.15 K)."""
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
# restrict to T close to 293.15? use all training (dev in eps units)
X=d[["eps_a","eps_b"]].to_numpy(float); y=d.dev.to_numpy(float)
sc=StandardScaler().fit(X); m=Ridge(alpha=1.0).fit(sc.transform(X),y)
new=pd.read_csv(EV/"U11_BR02_PROPANOL_FORMAMIDE_EPS.csv")
new=new[new.T_K==293.15].reset_index(drop=True)
Xn=np.column_stack([np.full(len(new),new.eps_static.max()),np.full(len(new),new.eps_static.min())])
import pandas as pd2
der=pd.read_csv(EV/"U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv")
obs=der.dev_volfraction.to_numpy()
# training RMSE in-sample as scale
rmse=float(np.sqrt(((m.predict(sc.transform(X))-y)**2).mean()))
pred=m.predict(sc.transform(Xn))
out={"schema":"uer.u11_br02_l0_retrospective/1.0","model":"Ridge(alpha=1) on standardized (eps_a,eps_b) fit on design06 points (n=%d)"%len(d),
 "train_in_sample_rmse":round(rmse,3),"observed_dev":np.round(obs,2).tolist(),"predicted_dev":np.round(pred,2).tolist(),
 "mae":round(float(np.abs(pred-obs).mean()),2),"obs_mean":round(float(obs.mean()),2),"pred_mean":round(float(pred.mean()),2),
 "note":"RETROSPECTIVE external check (target already seen); L0 baseline predicts a nearly composition-independent dev because eps endpoints are fixed for the pair."}
(EV/"U11_BR02_L0_RETROSPECTIVE.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps({k:out[k] for k in ('train_in_sample_rmse','mae','observed_dev','predicted_dev')},indent=1))
