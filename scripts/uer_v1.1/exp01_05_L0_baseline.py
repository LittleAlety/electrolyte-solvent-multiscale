#!/usr/bin/env python3
"""EXP01-05: L0 strong-baseline audit for dielectric non-ideality (zero new compute).

EXP01 target-construction audit + negative controls
EXP02 model comparison (Ridge / GPR / tree / kNN) under the same LOOCV
EXP03 leave-one-solvent-out validation
EXP04 family-grouped validation
EXP05 L0a (structure) / L0b (isolated-molecule physics) / L0c (pure-liquid
      experimental) nested ablation
"""
from __future__ import annotations
import gzip, json
from pathlib import Path
import numpy as np, pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors
from sklearn.linear_model import Ridge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

WS=Path(__file__).resolve().parents[4]; REPO=WS/"05_code/electrolyte-solvent-multiscale"
EVID=WS/"08_evidence/07_分子间相互作用"

def load_pairs():
    with gzip.open(REPO/"outputs/design06/data/points.csv.gz","rt",encoding="utf-8") as f:
        d=pd.read_csv(f)
    d=d.dropna(subset=["eps_meas","phi_meas","eps_a","eps_b","V_a","V_b"]).copy()
    d["dev"]=d["eps_meas"]-(d["phi_meas"]*d["eps_a"]+(1-d["phi_meas"])*d["eps_b"])
    d["eps_mix"]=d["eps_meas"]
    g=d.groupby(["ik_a","ik_b"]).agg(n=("dev","size"),y=("dev",lambda s:s.abs().mean()),
        y_rel=("dev",lambda s:(s.abs()/d.loc[s.index,"eps_mix"]).mean()),
        eps_a=("eps_a","first"),eps_b=("eps_b","first"),Va=("V_a","first"),Vb=("V_b","first"),
        fam=("family_str","first")).reset_index()
    g=g[g.n>=8].copy()
    return g

def rdkit_desc(smi):
    m=Chem.MolFromSmiles(smi) if isinstance(smi,str) else None
    if m is None: return {}
    return {"MW":Descriptors.MolWt(m),"TPSA":Descriptors.TPSA(m),
            "HBD":Descriptors.NumHDonors(m),"HBA":Descriptors.NumHAcceptors(m),
            "RotB":Descriptors.NumRotatableBonds(m),"AromR":Descriptors.NumAromaticRings(m),
            "LogP":Descriptors.MolLogP(m),"FracCSP3":Descriptors.FractionCSP3(m)}

def main() -> int:
    g=load_pairs()
    # smiles via identity master
    m=pd.read_csv(REPO/"outputs/cross_repo_v1/export/MOLECULE_IDENTITY_MASTER.csv")
    ik2sm=dict(zip(m.standard_inchikey,m.parent_smiles))
    g["sm_a"]=g.ik_a.map(ik2sm); g["sm_b"]=g.ik_b.map(ik2sm)
    A=pd.DataFrame([rdkit_desc(s) for s in g.sm_a]).add_prefix("a_")
    B=pd.DataFrame([rdkit_desc(s) for s in g.sm_b]).add_prefix("b_")
    g=pd.concat([g,A,B],axis=1)
    L0a=[]
    for k in ["MW","TPSA","HBD","HBA","RotB","AromR","LogP","FracCSP3"]:
        g[f"{k}_mean"]=(g[f"a_{k}"]+g[f"b_{k}"])/2; g[f"{k}_diff"]=(g[f"a_{k}"]-g[f"b_{k}"]).abs()
        L0a += [f"{k}_mean",f"{k}_diff"]
    L0c=["eps_a","eps_b","eps_mean","deps","Va","Vb","dV","n_fam"]
    g["eps_mean"]=(g.eps_a+g.eps_b)/2; g["deps"]=(g.eps_a-g.eps_b).abs(); g["dV"]=(g.Va-g.Vb).abs()
    g["n_fam"]=g.fam.str.count(";")+1
    # L0b (subset coverage)
    fv=pd.read_csv(REPO/"outputs/cross_repo_v1/export/FEATURE_VALUES.csv",dtype=str)
    have={}
    for f in ["core.gfn2_dipole_D","core.gfn2_polarizability_au"]:
        sub=fv[(fv.feature_id==f)&(fv.eligible.str.lower()=="true")]
        have[f]={k:float(v) for k,v in zip(sub.molecule_id,sub.value) if str(v) not in ("nan","")}
    for f,tag in [("core.gfn2_dipole_D","mu"),("core.gfn2_polarizability_au","alpha")]:
        g[tag+"_a"]=("MOL-"+g.ik_a).map(have[f]); g[tag+"_b"]=("MOL-"+g.ik_b).map(have[f])
    g["L0b_ok"]=g[["mu_a","mu_b","alpha_a","alpha_b"]].notna().all(axis=1)

    # drop pairs where L0c has NaN; L0a only on the subset with both SMILES present
    g = g[~g[L0c].isna().any(axis=1)].reset_index(drop=True)
    has_sm = g["a_MW"].notna() & g["b_MW"].notna()
    y=g.y.values; yr=g.y_rel.values
    Xc=g[L0c].to_numpy(float)
    Xa=g.loc[has_sm,L0a].to_numpy(float)
    y_a=g.loc[has_sm,"y"].to_numpy(float)
    out_n = {"n_pairs_L0c": int(len(g)), "n_pairs_with_SMILES_for_L0a": int(has_sm.sum())}

    def loo(model, X, y):
        Xs=StandardScaler().fit_transform(X); pred=np.zeros_like(y)
        for i in range(len(y)):
            msk=np.arange(len(y))!=i
            m=model().fit(Xs[msk],y[msk]); pred[i]=m.predict(Xs[i:i+1])[0]
        return 1-((y-pred)**2).sum()/((y-y.mean())**2).sum(), pred

    out={"schema":"uer.u11_exp01_05/1.0",**out_n}

    # ---------- EXP01 ----------
    r2_abs,_=loo(lambda: Ridge(alpha=1.0), Xc, y)
    r2_rel,_=loo(lambda: Ridge(alpha=1.0), Xc, yr)
    rng=np.random.default_rng(20261219)
    null=[]
    for _ in range(200):
        yp=rng.permutation(y)
        r2p,_=loo(lambda: Ridge(alpha=1.0), Xc, yp)
        null.append(float(r2p))
    null=np.array(null)
    out["EXP01"]={
      "target_definition":"y = mean over pair points of |eps_meas - (phi*eps_a+(1-phi)*eps_b)|",
      "coupling_note":("eps_a, eps_b appear BOTH in the target's ideal-mixing baseline and in "
        "the L0c features -> mathematical coupling. The absolute target is also scaled by the "
        "magnitude of eps, which L0c can predict trivially."),
      "loo_r2_absolute_target":round(float(r2_abs),4),
      "loo_r2_relative_target_absdev_over_eps":round(float(r2_rel),4),
      "permutation_null":{"n":200,"mean":round(float(null.mean()),4),"sd":round(float(null.std()),4),
                          "p95":round(float(np.percentile(null,95)),4),
                          "observed_minus_null_sd":round(float((r2_abs-null.mean())/null.std()),1)},
      "reading":("If the relative target R2 is much lower, part of the 0.53 was scale prediction. "
                 "The permutation null shows what R2 a model can get with no signal.")
    }

    # ---------- EXP02 ----------
    models={
      "Ridge":lambda: Ridge(alpha=1.0),
      "GPR_RBF":lambda: GaussianProcessRegressor(kernel=ConstantKernel()*RBF(length_scale=1.0)+WhiteKernel(1e-2), normalize_y=True),
      "RandomForest":lambda: RandomForestRegressor(n_estimators=300,random_state=0),
      "HistGradientBoosting":lambda: HistGradientBoostingRegressor(random_state=0),
      "kNN5":lambda: KNeighborsRegressor(n_neighbors=5),
    }
    comp={}
    for nm, mk in models.items():
        try:
            r2,_=loo(mk, Xc, y); comp[nm]=round(float(r2),4)
        except Exception as e:
            comp[nm]="FAIL:"+repr(e)[:60]
    out["EXP02_model_comparison_same_LOO"]=comp

    # ---------- EXP03 leave-one-solvent-out ----------
    iki=g.ik_a.values; ikb=g.ik_b.values
    solvents=sorted(set(iki)|set(ikb))
    r2s=[]
    for s in solvents:
        test=np.where((iki==s)|(ikb==s))[0]; train=np.setdiff1d(np.arange(len(y)), test)
        if len(test)<3 or len(train)<20: continue
        sc=StandardScaler().fit(Xc[train])
        m=Ridge(alpha=1.0).fit(sc.transform(Xc[train]), y[train])
        pred=m.predict(sc.transform(Xc[test]))
        r2s.append((s,len(test),float(1-((y[test]-pred)**2).sum()/((y[test]-y[train].mean())**2).sum()) if len(test)>1 else float("nan")))
    r2val=np.array([r[2] for r in r2s if r[2]==r[2]])
    out["EXP03_leave_one_solvent_out"]={
      "n_solvents_tested":len(r2s),
      "mean_r2":round(float(r2val.mean()),4) if len(r2val) else None,
      "median_r2":round(float(np.median(r2val)),4) if len(r2val) else None,
      "fraction_solvents_r2_positive":round(float((r2val>0).mean()),3) if len(r2val) else None,
      "examples":[[a,int(b),round(c,3)] for a,b,c in r2s[:10]],
      "reading":"Extrapolation to a wholly unseen solvent is much harder than LOO; this is the honest transfer test."}

    # ---------- EXP04 family-grouped ----------
    fams=g.fam.values
    r2f=[]
    for f in sorted(set(fams)):
        test=np.where(fams==f)[0]; train=np.setdiff1d(np.arange(len(y)), test)
        if len(test)<3 or len(train)<20: continue
        sc=StandardScaler().fit(Xc[train]); mm=Ridge(alpha=1.0).fit(sc.transform(Xc[train]),y[train])
        pred=mm.predict(sc.transform(Xc[test]))
        r2f.append((f,len(test),float(1-((y[test]-pred)**2).sum()/((y[test]-y[train].mean())**2).sum())))
    out["EXP04_family_grouped"]={
      "n_families":len(r2f),"mean_r2":round(float(np.mean([x[2] for x in r2f])),4) if r2f else None,
      "fraction_positive":round(float(np.mean([x[2]>0 for x in r2f])),3) if r2f else None,
      "examples":[[a,int(b),round(c,3)] for a,b,c in r2f[:8]]}

    # ---------- EXP05 nested ablation ----------
    abl={}
    abl["L0c_only"]=round(float(loo(lambda: Ridge(alpha=1.0), Xc, y)[0]),4)
    abl["L0a_only_subset"]=round(float(loo(lambda: Ridge(alpha=1.0), Xa, y_a)[0]),4)
    abl["L0c_on_same_subset"]=round(float(loo(lambda: Ridge(alpha=1.0), Xc[has_sm.values], y_a)[0]),4)
    abl["L0a_plus_L0c_subset"]=round(float(loo(lambda: Ridge(alpha=1.0), np.column_stack([Xa,Xc[has_sm.values]]), y_a)[0]),4)
    sub=g[g.L0b_ok].reset_index(drop=True)
    if len(sub)>=10:
        yb=sub.y.values
        Xbc=sub[L0c].to_numpy(float); Xba=sub[L0a].to_numpy(float)
        Xbb=np.column_stack([sub.mu_a.values,sub.mu_b.values,np.abs(sub.mu_a-sub.mu_b),
                             sub.alpha_a.values,sub.alpha_b.values,np.abs(sub.alpha_a-sub.alpha_b)])
        abl["L0b_subset_n"]=int(len(sub))
        abl["L0b_only_on_subset"]=round(float(loo(lambda: Ridge(alpha=1.0), Xbb, yb)[0]),4)
        abl["L0c_on_same_subset"]=round(float(loo(lambda: Ridge(alpha=1.0), Xbc, yb)[0]),4)
        abl["L0b_plus_L0c_on_subset"]=round(float(loo(lambda: Ridge(alpha=1.0), np.column_stack([Xbc,Xbb]), yb)[0]),4)
    out["EXP05_nested_ablation"]=abl
    out["definitions"]={"L0a":"RDKit structure descriptors (MW,TPSA,HBD,HBA,RotB,AromR,LogP,FracCSP3) mean+diff",
        "L0b":"gfn2 dipole & polarizability (mean,diff) - only where both molecules present",
        "L0c":"pure-liquid endpoints eps_a,eps_b,mean,diff,Va,Vb,dV,n_family"}
    (EVID/"U11_EXP01_05_L0_BASELINE.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out,indent=2,ensure_ascii=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
