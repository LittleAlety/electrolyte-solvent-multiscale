#!/usr/bin/env python3
"""BR02 P0 QC audit: point-level vs system-level non-ideality and V^E consistency checks."""
from __future__ import annotations
import json, numpy as np, pandas as pd, gzip
from pathlib import Path
WS=Path(__file__).resolve().parents[4]; EV=WS/"08_evidence/07_分子间相互作用"
d=pd.read_csv(EV/"U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv")
eps=d.eps_293K.to_numpy(); x=d.x_formamide.to_numpy(); phi=d.phi_formamide_vol.to_numpy()
ideal=d.eps_ideal_volfraction.to_numpy()
dev=eps-ideal; rel=dev/ideal
out={}
out["point_level_293K"]={"n":int(len(dev)),"signed_dev_min_max":[round(float(dev.min()),3),round(float(dev.max()),3)],
 "mean_abs_dev":round(float(np.abs(dev).mean()),3),"max_abs_dev":round(float(np.abs(dev).max()),3),
 "mean_abs_relative_dev":round(float(np.abs(rel).mean()),4),"max_abs_relative_dev":round(float(np.abs(rel).max()),4),
 "relative_dev_definition":"dev/eps_ideal_volfraction"}
out["system_level"]={"dev_mean_same_as_training":round(float(np.abs(dev).mean()),3),
 "note":"training dev_mean = mean|dev| over the pair's points; our 293.15K value 11.57 lies inside training pair-level range (0.118..14.909, 10 pairs)"}
# V^E hypotheses
Vm=d.Vm_mix_cm3_mol.to_numpy(); V1_tab=77.292; V2_tab=39.744
VE_tab=d.VE_table4.to_numpy()
M_p=60.0952; M_f=45.041
V1_calc=M_p/d.rho_293K_g_cm3.iloc[0]; V2_calc=M_f/d.rho_293K_g_cm3.iloc[-1]
H={}
H["H0_ideal_pure_density_M_over_rho"]=(Vm-(x*V2_calc+(1-x)*V1_calc))
H["H1_table3_pure_Vm"]=(Vm-(x*V2_tab+(1-x)*V1_tab))
H["H2_volume_fraction_based"]=(Vm-(phi*V2_tab+(1-phi)*V1_tab))
for k,v in H.items():
    out.setdefault("VE_hypotheses",{})[k]={"min":round(float(v.min()),3),"max_absdiff_vs_table4":round(float(np.abs(v-VE_tab).max()),3)}
out["VE_hypotheses"]["H0_ideal_pure_density_M_over_rho"].update({"pure_Vm_propanol_calc":round(V1_calc,3),"pure_Vm_formamide_calc":round(V2_calc,3),
  "table3_pure_Vm_propanol":V1_tab,"table3_pure_Vm_formamide":V2_tab,"implied_MW_propanol_from_table3":round(V1_tab*d.rho_293K_g_cm3.iloc[0],2)})
# composition direction / pure limits
out["composition_check"]={"x_definition":"mole fraction formamide (Table 1 col 'Mole fraction of formamide')","monotone_eps_increasing_x":bool(np.all(np.diff(eps)>0)),
 "pure_limits":{"x=0 propanol eps":float(eps[0]),"x=1 formamide eps":float(eps[-1]),"rho_propanol":float(d.rho_293K_g_cm3.iloc[0]),"rho_formamide":float(d.rho_293K_g_cm3.iloc[-1])}}
(EV/"U11_BR02_QC_AUDIT.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(out,indent=1))
