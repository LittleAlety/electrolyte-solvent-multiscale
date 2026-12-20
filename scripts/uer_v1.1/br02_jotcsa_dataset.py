#!/usr/bin/env python3
"""BR02: normalised independent dataset from Navarkhele & Navarkhele, JOTCSA 2024,
11(3):1017-1024, DOI 10.18596/jotcsa.1349140 (n-propanol + formamide).
Tables 1 (static eps, 3 T), 2 (density, nD, 293.15 K), 4 (V^E, 293.15 K)."""
from __future__ import annotations
import json
import numpy as np, pandas as pd
from pathlib import Path
WS=Path(__file__).resolve().parents[4]
EV=WS/"08_evidence/07_分子间相互作用"
DOI="10.18596/jotcsa.1349140"
x=np.array([0.00,0.07,0.15,0.23,0.32,0.41,0.51,0.62,0.73,0.86,1.00])
eps293=np.array([21.55,29.92,37.77,45.60,54.01,63.68,74.02,84.18,93.80,103.37,112.79])
eps298=np.array([19.88,28.22,35.91,43.56,51.58,60.94,71.15,81.28,90.78,100.17,109.52])
eps303=np.array([18.53,26.75,34.58,42.15,50.32,59.12,69.24,79.30,88.76,98.19,107.35])
rho=np.array([0.8032,0.8362,0.8690,0.9021,0.9350,0.9680,1.0011,1.0341,1.0671,1.1001,1.1333])
nD=np.array([1.3874,1.3933,1.3994,1.4056,1.4119,1.4181,1.4244,1.4307,1.4367,1.4431,1.4495])
VE_tab4=np.array([0.00,-1.25,-2.12,-2.69,-2.96,-2.99,-2.77,-2.35,-1.74,-0.95,0.00])
M_p=60.0952; M_f=45.041
# long format eps
rows=[]
for T,e in [(293.15,eps293),(298.15,eps298),(303.15,eps303)]:
    for xi,ei in zip(x,e): rows.append({"T_K":T,"x_formamide":xi,"eps_static":ei,"source":DOI,"table":"Table 1"})
pd.DataFrame(rows).to_csv(EV/"U11_BR02_PROPANOL_FORMAMIDE_EPS.csv",index=False)
# density-derived
Vm_mix=(x*M_f+(1-x)*M_p)/rho
Vm_f=M_f/rho[-1]; Vm_p=M_p/rho[0]
VE_calc=Vm_mix-(x*Vm_f+(1-x)*Vm_p)
phi=x*Vm_f/(x*Vm_f+(1-x)*Vm_p)   # volume fraction formamide (pure molar volumes)
eps_ideal_vol=phi*eps293[-1]+(1-phi)*eps293[0]
dev=eps293-eps_ideal_vol
eps_ideal_mole=x*eps293[-1]+(1-x)*eps293[0]
epsE=eps293-eps_ideal_mole
df=pd.DataFrame({"x_formamide":x,"eps_293K":eps293,"rho_293K_g_cm3":rho,"nD_293K":nD,
  "Vm_mix_cm3_mol":Vm_mix.round(3),"VE_calc_cm3_mol":VE_calc.round(3),"VE_table4":VE_tab4,
  "phi_formamide_vol":phi.round(4),"eps_ideal_volfraction":eps_ideal_vol.round(3),
  "dev_volfraction":dev.round(3),"eps_ideal_molefrac":eps_ideal_mole.round(3),"epsE_molefrac":epsE.round(3),
  "source":DOI})
df.to_csv(EV/"U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv",index=False)
out={"schema":"uer.u11_br02_dataset/1.0","doi":DOI,"citation":"Navarkhele & Navarkhele, J. Turkish Chem. Soc. A 2024, 11(3), 1017-1024",
 "species":{"A":"1-propanol (n-propanol)","B":"formamide"},"n_compositions":11,"temperatures_K":[293.15,298.15,303.15],
 "pressure":"atmospheric (text: atmospheric pressure; no explicit kPa value in article)","eps_uncertainty":"manufacturer: about ±3% (text)",
 "density_uncertainty":"±0.001 g/cm3 (manufacturer)","nD_uncertainty":"±0.0003","independent_check":{"doi_in_training_normalized":False,"pair_in_design06":0,"design06_pairs_total":124},
 "key_numbers":{"dev_293K_min_max":[round(float(dev.min()),3),round(float(dev.max()),3)],"epsE_molefrac_min_max":[round(float(epsE.min()),3),round(float(epsE.max()),3)],
   "VE_table4_min":float(VE_tab4.min()),"VE_calc_min":round(float(VE_calc.min()),3),"VE_table4_vs_calc_maxabsdiff":round(float(np.abs(VE_tab4-VE_calc).max()),3)},
 "note":"tables transcribed from the JOTCSA PDF (pages 1019-1022); eps are static (frequency-domain reflectometry wet sensor, manufacturer uncertainty ±3%); V^E from Table 4 and independently recomputed from density."}
(EV/"U11_BR02_PROPANOL_FORMAMIDE.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(df.round(3).to_string())
print(json.dumps(out["key_numbers"],indent=1))
