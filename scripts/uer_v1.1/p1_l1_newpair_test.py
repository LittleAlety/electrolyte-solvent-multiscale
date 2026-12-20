#!/usr/bin/env python3
"""P1: does L1 (|synergy| = |dE_AB - 0.5(dE_AA+dE_BB)|) improve on the failing L0
prediction for the new n-propanol + formamide pair (dev_mean=11.569)?"""
from __future__ import annotations
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
H2K=627.5094740631
WS=Path(__file__).resolve().parents[4]; RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"; EV=WS/"08_evidence/07_分子间相互作用"
def E(d):
    f=RES/d/"job.out"
    if not f.exists(): return None
    t=f.read_text(encoding="utf-8",errors="replace"); m=re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)",t)
    return float(m[-1]) if m and "ORCA TERMINATED NORMALLY" in t else None
def dE(a,b):
    ea,eb,eab=E(f"monomer_{a}"),E(f"monomer_{b}"),E(f"dimer_{a}__{b}") or E(f"dimer_{b}__{a}")
    return None if None in (ea,eb,eab) else (eab-ea-eb)*H2K
# new pair components
ep=E("p1_propanol_monomer_optfreq"); ef=E("monomer_formamide")
dE_AB=(E("p1_propanol_formamide_dimer_opt")-ep-ef)*H2K
dE_AA=(E("p1_propanol_dimer_opt")-2*ep)*H2K
dE_BB=dE("formamide","formamide")
syn_new=dE_AB-0.5*(dE_AA+dE_BB)
# training 9 verified pairs
d=pd.read_csv(EV/"U11_C10_SYNERGY_VS_NONIDEALITY.csv").dropna(subset=["dev_mean","eps_lo","eps_hi"])
if "pair_minimum_status" in d.columns: d=d[d.pair_minimum_status=="verified_minimum"]
y=d.dev_mean.to_numpy(); X0=d[["eps_lo","eps_hi"]].to_numpy(float); X1=np.column_stack([X0,d.synergy_kcal.abs().to_numpy()])
# new pair features: eps_lo/eps_hi = pure eps of the two components (propanol 21.55, formamide 112.79)
eps_new=[21.55,112.79]
sc0=StandardScaler().fit(X0); m0=Ridge(alpha=1.0).fit(sc0.transform(X0),y)
sc1=StandardScaler().fit(X1); m1=Ridge(alpha=1.0).fit(sc1.transform(X1),y)
p0=m0.predict(sc0.transform(np.array([eps_new])))[0]
p1=m1.predict(sc1.transform(np.array([[eps_new[0],eps_new[1],abs(syn_new)]])))[0]
out={"schema":"uer.u11_p1_l1_newpair/1.0","new_pair":"n-propanol+formamide","observed_dev_mean":11.569,
 "energies":{"dE_AB_kcal":round(dE_AB,3),"dE_AA_kcal":round(dE_AA,3),"dE_BB_kcal":round(dE_BB,3) if dE_BB else None,
   "synergy_kcal":round(syn_new,3),"abs_synergy":round(abs(syn_new),3)},
 "training":{"n_pairs":int(len(y)),"abs_synergy_range":[round(float(d.synergy_kcal.abs().min()),3),round(float(d.synergy_kcal.abs().max()),3)]},
 "predictions":{"L0_pred":round(float(p0),3),"L1_pred":round(float(p1),3),
   "L0_error":round(float(p0-11.569),3),"L1_error":round(float(p1-11.569),3),
   "improvement_abs":round(float(abs(p0-11.569)-abs(p1-11.569)),3)},
 "note":"retrospective (labels seen); the new pair's |synergy|=0.14 is small, so L1 is expected to add little."}
(EV/"U11_P1_L1_NEWPAIR.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(out,indent=1))
