#!/usr/bin/env python3
"""U11-L3 cross-solvent description: g_K vs molecular descriptors, MD dipole, eps."""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
from rdkit import Chem
from rdkit.Chem import Descriptors
from scipy.stats import spearmanr

WS=Path(__file__).resolve().parents[4]
E=WS/"07_runs/07_液相MD/u11_dipole"
OUT=WS/"08_evidence/07_分子间相互作用"
SMI={"acetonitrile":"CC#N","dmso":"CS(C)=O","dmf":"CN(C)C=O","methanol":"CO","ethanol":"CCO",
     "ethylene_glycol":"OCCO","formamide":"NC=O"}
EXP={"acetonitrile":35.9,"dmso":46.7,"dmf":36.7,"methanol":32.7,"ethanol":24.3,"ethylene_glycol":37.0,"formamide":109.5}
DB=3.33564e-30

def main() -> int:
    rows=[]
    for s,smi in SMI.items():
        d=json.loads((E/f"U11_D04_{s}_dipole_decomp.json").read_text(encoding="utf-8"))
        m=Chem.MolFromSmiles(smi)
        rows.append({"solvent":s,"g_k":d["kirkwood_g"],"mu_rms_D":round(math.sqrt(d["mean_mu2_per_molecule"])/DB,2),
                     "eps_md":d["epsilon_same_run"],"eps_exp":EXP[s],
                     "MW":round(Descriptors.MolWt(m),2),"TPSA":round(Descriptors.TPSA(m),1),
                     "HBD":Descriptors.NumHDonors(m),"HBA":Descriptors.NumHAcceptors(m),
                     "rotB":Descriptors.NumRotatableBonds(m)})
    keys=["g_k","mu_rms_D","eps_md","eps_exp","MW","TPSA","HBD","HBA","rotB"]
    arr={k:np.array([r[k] for r in rows],float) for k in keys}
    cor={}
    for k in keys[1:]:
        rho,p=spearmanr(arr["g_k"],arr[k]); cor[k]={"rho":round(float(rho),3),"p":round(float(p),3)}
    out={"schema":"uer.u11_l3_gk_cross_solvent/1.0","n_solvents":len(rows),"rows":rows,
         "spearman_gk_vs":cor,"note":"n=7, single short runs, not converged; descriptive only"}
    (OUT/"U11_L3_GK_CROSS_SOLVENT.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    for r in rows: print(r)
    print(json.dumps(cor,indent=1))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
