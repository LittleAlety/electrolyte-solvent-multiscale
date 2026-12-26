# -*- coding: utf-8 -*-
"""E07 (first version): RDKit-based structure representations for the design06 binary-mixture panel.

Structure source: outputs/cross_repo_v1/export/MOLECULE_IDENTITY_MASTER.csv (InChIKey -> parent SMILES), 57 of 74 unique
solvents in the 119-pair panel resolved -> 86 of 119 pairs have both components. Representations:
  * rdkit_desc_mean_diff : 2D RDKit descriptors, pair = (mean, |diff|)  (A/B symmetric)
  * maccs_mean           : MACCS keys (167 bits), pair = mean of the two components
  * morgan2_1024_mean    : Morgan count fingerprint (radius 2, 1024 bits), pair = mean of the two components
  * morgan_tanimoto      : Tanimoto similarity of the two Morgan fingerprints (1 feature)
Models: Ridge (alpha 1, 10), ElasticNet(0.03), SVR rbf C=10, RandomForest(300), ExtraTrees(300).
Splits: graph5 folds restricted to the 86-pair subset; LOSO on the same subset; and the L0b feature set on the same 86 pairs
as the common-denominator reference. Zero new compute. Outputs outputs/uer_v1_2/q4/E07_RDKIT_REPRESENTATIONS.csv, E07_SUMMARY.json
"""
from __future__ import annotations
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q4"; OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261226
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors, MACCSkeys, AllChem, DataStructs
RDLogger.DisableLog("rdApp.*")

D06 = ROOT / "outputs/design06"
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
pair["ik_a"] = pair["pair_key"].str.split("|").str[0]; pair["ik_b"] = pair["pair_key"].str.split("|").str[1]

idm = pd.read_csv(ROOT / "outputs/cross_repo_v1/export/MOLECULE_IDENTITY_MASTER.csv").drop_duplicates("standard_inchikey").set_index("standard_inchikey")
DESC_NAMES = ["MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors", "NumRotatableBonds", "RingCount", "NumAromaticRings", "FractionCSP3", "HeavyAtomCount", "NumHeteroatoms",
              "LabuteASA", "BalabanJ", "BertzCT", "HallKierAlpha", "Kappa1", "Kappa2", "Kappa3", "Chi0v", "Chi1v", "Chi2v", "Chi3v", "Chi4v", "Chi0n", "Chi1n", "Chi2n", "Chi3n", "Chi4n",
              "MolMR", "NHOHCount", "NOCount", "NumSaturatedRings", "NumAliphaticRings", "NumAromaticHeterocycles", "NumAliphaticHeterocycles", "NumSaturatedHeterocycles", "NumSpiroAtoms", "NumBridgeheadAtoms", "NumAmideBonds"]

mol_cache = {}; missing = []
for ik in sorted(set(pair["ik_a"]) | set(pair["ik_b"])):
    if ik not in idm.index: missing.append(ik); continue
    smi = str(idm.loc[ik, "parent_smiles"])
    mol = Chem.MolFromSmiles(smi)
    if mol is None: missing.append(ik); continue
    desc = []
    for nm in DESC_NAMES:
        try: desc.append(float(getattr(Descriptors, nm)(mol)))
        except Exception: desc.append(float("nan"))
    fp_m = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)
    fp_c = AllChem.GetHashedMorganFingerprint(mol, 2, nBits=1024)
    maccs = np.array(MACCSkeys.GenMACCSKeys(mol), float)
    mol_cache[ik] = {"desc": np.array(desc, float), "morgan_bit": np.array(fp_m, float), "morgan_cnt": np.array([fp_c[i] for i in range(1024)], float), "maccs": maccs, "smiles": smi}
print("solvents resolved", len(mol_cache), "missing", len(missing))
sub = pair[pair["ik_a"].isin(mol_cache) & pair["ik_b"].isin(mol_cache)].reset_index(drop=True)
print("pairs with both components resolved", len(sub), "of", len(pair))

def pair_feats(df):
    rd, mac, morg, tan = [], [], [], []
    for r in df.itertuples():
        a = mol_cache[r.ik_a]; b = mol_cache[r.ik_b]
        rd.append(np.concatenate([(a["desc"] + b["desc"]) / 2.0, np.abs(a["desc"] - b["desc"])]))
        mac.append((a["maccs"] + b["maccs"]) / 2.0)
        morg.append((a["morgan_cnt"] + b["morgan_cnt"]) / 2.0)
        tan.append(float(DataStructs.TanimotoSimilarity(AllChem.GetMorganFingerprintAsBitVect(Chem.MolFromSmiles(a["smiles"]), 2, nBits=1024), AllChem.GetMorganFingerprintAsBitVect(Chem.MolFromSmiles(b["smiles"]), 2, nBits=1024))))
    return {"rdkit_desc_mean_diff": np.array(rd, float), "maccs_mean": np.array(mac, float), "morgan2_1024_mean": np.array(morg, float), "morgan_tanimoto": np.array(tan, float).reshape(-1, 1)}

REPS = pair_feats(sub)
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
sd = pd.get_dummies(sub["stratum"], prefix="stratum").astype(float)
REPS["L0b_reference_same86"] = np.column_stack([sub[L0B].to_numpy(float), sd.to_numpy(float)])
y = sub["dev_mean"].to_numpy(float); folds_arr = sub["fold"].astype(int).to_numpy()

from sklearn.linear_model import Ridge, ElasticNet
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "ridge_a10": return make_pipeline(imp, sc, Ridge(alpha=10.0, random_state=SEED))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "svr_C10": return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
    if kind == "random_forest": return make_pipeline(imp, RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=SEED, n_jobs=1))
    if kind == "extra_trees": return make_pipeline(imp, ExtraTreesRegressor(n_estimators=300, min_samples_leaf=2, random_state=SEED, n_jobs=1))
    raise KeyError(kind)

def metrics(yy, pp):
    return {"r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4)}

rows = []
for rep, X in REPS.items():
    for kind in ["ridge_a1", "ridge_a10", "elasticnet_a0.03", "svr_C10", "random_forest", "extra_trees"]:
        if rep == "morgan_tanimoto" and kind in ("random_forest", "extra_trees", "svr_C10"): continue
        pred = np.full(len(y), np.nan)
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            if te.sum() == 0: continue
            mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        m = metrics(y, pred); m.update({"representation": rep, "model": kind, "split": "graph5_subset86", "n_pairs": int(len(y)), "n_features": int(X.shape[1])}); rows.append(m)
# LOSO on the 86-pair subset
for rep in ["rdkit_desc_mean_diff", "maccs_mean", "morgan2_1024_mean", "morgan_tanimoto", "L0b_reference_same86"]:
    X = REPS[rep]
    for kind in ["ridge_a10", "elasticnet_a0.03", "svr_C10", "extra_trees"]:
        if rep == "morgan_tanimoto" and kind in ("svr_C10", "extra_trees"): continue
        pred = np.full(len(y), np.nan)
        for s in sorted(set(sub["ik_a"]) | set(sub["ik_b"])):
            te = ((sub["ik_a"] == s) | (sub["ik_b"] == s)).to_numpy(); tr = ~te
            if te.sum() == 0 or tr.sum() < 10: continue
            mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        mask = ~np.isnan(pred); m = metrics(y[mask], pred[mask]); m.update({"representation": rep, "model": kind, "split": "loso_subset86", "n_pairs": int(mask.sum()), "n_features": int(X.shape[1])}); rows.append(m)
res = pd.DataFrame(rows); res.to_csv(OUT / "E07_RDKIIT_REPRESENTATIONS.csv" if False else OUT / "E07_RDKit_REPRESENTATIONS.csv", index=False)
summary = {"schema": "uer.v1_2.e07_rdkit/1.0", "generated_at": rg.now_iso(), "seed": SEED, "solvents_resolved": len(mol_cache), "solvents_total_unique": int(len(set(pair["ik_a"]) | set(pair["ik_b"]))),
           "solvents_missing": missing, "pairs_both_resolved": int(len(sub)), "pairs_total": int(len(pair)),
           "descriptors_used": DESC_NAMES, "graph5": {r["representation"] + "|" + r["model"]: {"r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"]} for r in res[res.split == "graph5_subset86"].to_dict("records")},
           "loso": {r["representation"] + "|" + r["model"]: {"r2": r["r2"], "mae": r["mae"]} for r in res[res.split == "loso_subset86"].to_dict("records")},
           "new_core_hours": 0.0,
           "limitations": ["Only 86 of 119 pairs have both components' SMILES in MOLECULE_IDENTITY_MASTER.csv (57 of 74 unique InChIKeys); 17 solvents unresolved -> results are on the 86-pair common subset, not the full panel.",
                           "Morgan/MACCS/descriptor models here are pair-symmetric (mean / |diff|) by construction; no atom-pair or 3D conformer descriptors.",
                           "Hyperparameters fixed a priori (Ridge alpha 1/10, ElasticNet 0.03, SVR C=10, RF/ET 300 trees); no nested tuning here.",
                           "SMILES come from the cross_repo_v1 export of the unified repo (parent_smiles), not from a new external structure lookup."]}
(OUT / "E07_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(res[res.split == "graph5_subset86"][["representation", "model", "n_features", "r2", "mae", "rmse"]].to_string(index=False))
print("--- loso"); print(res[res.split == "loso_subset86"][["representation", "model", "r2", "mae"]].to_string(index=False))
