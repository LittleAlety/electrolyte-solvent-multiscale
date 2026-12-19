#!/usr/bin/env python3
"""EXP07 sampling design: frozen balanced 24-pair panel for DeltaE_ex computation.

Design (per review):
  non-ideality tertile (high/med/low)  x  |L0 residual| (high/low)  x  4 = 24.
L0 residual comes from the L0c-only Ridge LOO prediction of mean|dev|.
Selection uses historical residuals -> this is a DISCOVERY panel; a separate
confirmation panel not using target residuals must be frozen later.

Also reports hydrogen-bond donor/acceptor composition per cell so the panel is
not accidentally all formamide.
"""
from __future__ import annotations
import gzip, json
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from rdkit import Chem
from rdkit.Chem import Descriptors

WS=Path(__file__).resolve().parents[4]; REPO=WS/"05_code/electrolyte-solvent-multiscale"
EVID=WS/"08_evidence/07_分子间相互作用"

def main() -> int:
    with gzip.open(REPO/"outputs/design06/data/points.csv.gz","rt",encoding="utf-8") as f: d=pd.read_csv(f)
    d=d.dropna(subset=["eps_meas","phi_meas","eps_a","eps_b","V_a","V_b"]).copy()
    d["dev"]=d["eps_meas"]-(d["phi_meas"]*d["eps_a"]+(1-d["phi_meas"])*d["eps_b"])
    g=d.groupby(["ik_a","ik_b"]).agg(n=("dev","size"),y=("dev",lambda s:s.abs().mean()),
      eps_a=("eps_a","first"),eps_b=("eps_b","first"),Va=("V_a","first"),Vb=("V_b","first"),
      fam=("family_str","first")).reset_index()
    g=g[g.n>=8].reset_index(drop=True)
    g["eps_mean"]=(g.eps_a+g.eps_b)/2; g["deps"]=(g.eps_a-g.eps_b).abs()
    g["dV"]=(g.Va-g.Vb).abs(); g["n_fam"]=g.fam.str.count(";")+1
    feats=["eps_a","eps_b","deps","eps_mean","Va","Vb","dV","n_fam"]
    X=StandardScaler().fit_transform(g[feats].to_numpy(float)); y=g.y.values
    pred=np.zeros_like(y)
    for i in range(len(y)):
        m=Ridge(alpha=1.0).fit(X[np.arange(len(y))!=i], y[np.arange(len(y))!=i])
        pred[i]=m.predict(X[i:i+1])[0]
    g["l0_pred"]=pred; g["resid"]=y-pred; g["abs_resid"]=g.resid.abs()

    # tertiles of y and median split of |resid|
    g["y_bin"]=pd.qcut(g.y,3,labels=["low","med","high"])
    g["r_bin"]=np.where(g.abs_resid>=g.abs_resid.median(),"high","low")
    # rank within cell by distance to cell centroid for reproducibility
    rng=np.random.default_rng(20261219); chosen=[]
    for yb in ["high","med","low"]:
        for rb in ["high","low"]:
            cell=g[(g.y_bin==yb)&(g.r_bin==rb)].copy()
            cell=cell.sort_values("abs_resid",ascending=False)
            pick=cell.head(4)
            for _,r in pick.iterrows():
                chosen.append({"ik_a":r.ik_a,"ik_b":r.ik_b,"n_points":int(r.n),"y_mean_abs_dev":round(float(r.y),3),
                               "l0_pred":round(float(r.l0_pred),3),"l0_resid":round(float(r.resid),3),
                               "cell":f"{yb}|{rb}","fam":r.fam,"eps_a":float(r.eps_a),"eps_b":float(r.eps_b)})
    panel=pd.DataFrame(chosen)
    panel=panel.drop_duplicates(subset=["ik_a","ik_b"]).reset_index(drop=True)
    # annotate HBD/HBA counts where SMILES known
    m=pd.read_csv(REPO/"outputs/cross_repo_v1/export/MOLECULE_IDENTITY_MASTER.csv")
    ik2sm=dict(zip(m.standard_inchikey,m.parent_smiles))
    def hb(smi):
        mm=Chem.MolFromSmiles(smi) if isinstance(smi,str) else None
        return (Descriptors.NumHDonors(mm),Descriptors.NumHAcceptors(mm)) if mm else (None,None)
    panel["HBD_a"]=[hb(ik2sm.get(k))[0] for k in panel.ik_a]
    panel["HBA_a"]=[hb(ik2sm.get(k))[1] for k in panel.ik_a]
    panel["HBD_b"]=[hb(ik2sm.get(k))[0] for k in panel.ik_b]
    panel["HBA_b"]=[hb(ik2sm.get(k))[1] for k in panel.ik_b]
    out={"schema":"uer.u11_exp07_panel/1.0","panel_type":"DISCOVERY (uses historical L0 residuals)",
      "design":"non-ideality tertile x |L0 residual| median split, 4 per cell",
      "n_pairs":int(len(panel)),"cells":panel.cell.value_counts().to_dict() if "cell" in panel else {},
      "family_mix":panel.fam.value_counts().head(10).to_dict(),
      "pairs_with_SMILES":int(panel.HBD_a.notna().sum()),
      "warning":("Selection uses target residuals => discovery only. A confirmation panel that does "
                 "not use target residuals must be frozen separately before any confirmatory claim."),
      "panel":panel.to_dict("records")}
    (EVID/"U11_EXP07_PANEL24_DISCOVERY.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    panel.to_csv(EVID/"U11_EXP07_PANEL24_DISCOVERY.csv",index=False)
    print(panel[["ik_a","ik_b","y_mean_abs_dev","l0_pred","l0_resid","cell"]].head(24).to_string(index=False))
    print("\nfamily mix:",out["family_mix"])
    print("n=",len(panel),"cells",out["cells"])
    return 0

if __name__=="__main__":
    raise SystemExit(main())
