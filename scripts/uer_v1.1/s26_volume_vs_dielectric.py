#!/usr/bin/env python3
"""S26: does the measured volume change (excess molar volume) explain part of the
dielectric non-ideality of the n-propanol + formamide pair?

Three volume-fraction conventions are compared:
 (a) phi_pureV : pure molar volumes (V_i = M_i/rho_i)
 (b) phi_actual: actual mixture volume (V_mix = M/rho_mix), i.e. includes V^E
 (c) dev from each, and the 'volume effect' = dev_a - dev_b
"""
from __future__ import annotations
import json, numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr
WS=Path(__file__).resolve().parents[4]; EV=WS/"08_evidence/07_分子间相互作用"
d=pd.read_csv(EV/"U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv")
x=d.x_formamide.to_numpy(); eps=d.eps_293K.to_numpy(); rho=d.rho_293K_g_cm3.to_numpy()
M_p=60.0952; M_f=45.041
Vf=M_f/rho[-1]; Vp=M_p/rho[0]
Vm=d.Vm_mix_cm3_mol.to_numpy()
phi_pure=x*Vf/(x*Vf+(1-x)*Vp)
phi_act =x*Vf/Vm
eps_f=eps[-1]; eps_p=eps[0]
dev_pure=eps-(phi_pure*eps_f+(1-phi_pure)*eps_p)
dev_act =eps-(phi_act*eps_f+(1-phi_act)*eps_p)
vol_effect=dev_pure-dev_act
VE=d.VE_calc_cm3_mol.to_numpy()
out={"schema":"uer.u11_s26_volume_vs_dielectric/1.0","pair":"n-propanol+formamide","T_K":293.15,"n":int(len(x)),
 "Vf_cm3_mol":round(float(Vf),3),"Vp_cm3_mol":round(float(Vp),3),
 "tables":{"x":x.tolist(),"phi_pureV":np.round(phi_pure,4).tolist(),"phi_actual":np.round(phi_act,4).tolist(),
   "VE_cm3_mol":np.round(VE,3).tolist(),"dev_pureV":np.round(dev_pure,3).tolist(),"dev_actualV":np.round(dev_act,3).tolist(),
   "volume_effect":np.round(vol_effect,3).tolist()},
 "summary":{"mean_abs_dev_pureV":round(float(np.abs(dev_pure).mean()),3),
   "mean_abs_dev_actualV":round(float(np.abs(dev_act).mean()),3),
   "mean_abs_volume_effect":round(float(np.abs(vol_effect).mean()),3),
   "fraction_of_dev_explained_by_volume":round(float(1-np.abs(dev_act).mean()/np.abs(dev_pure).mean()),3),
   "max_VE":round(float(VE.min()),3)},
 "correlations":{"VE_vs_dev_pureV":{k:round(float(v),3) for k,v in zip(("rho","p"),spearmanr(np.abs(VE),np.abs(dev_pure)))},
   "VE_vs_volume_effect":{k:round(float(v),3) for k,v in zip(("rho","p"),spearmanr(np.abs(VE),np.abs(vol_effect)))}},
 "note":"descriptive single pair; volume effect is small vs the chemical (dipole/H-bond) non-ideality."}
(EV/"U11_S26_VOLUME_VS_DIELECTRIC.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
for k,v in out["summary"].items(): print(k,v)
print(out["correlations"])
print("VE",out["tables"]["VE_cm3_mol"]); print("dev_pure",out["tables"]["dev_pureV"]); print("vol_effect",out["tables"]["volume_effect"])
