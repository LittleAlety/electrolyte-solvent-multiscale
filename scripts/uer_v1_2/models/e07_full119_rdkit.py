# -*- coding: utf-8 -*-
"""E07 follow-up: resolve the 17 missing solvent SMILES via PubChem PUG REST (InChIKey -> SMILES, structure identifier only),
then re-run the E07 structure-representation models on ALL 119 pairs to test whether the coverage bias (86-pair subset much
harder than 119) disappears. Network: 17 PubChem requests, cached to 08_evidence/uer_v1_2/external/raw/pubchem_smiles_lookup.json.
Zero new quantum compute. Outputs outputs/uer_v1_2/q4/E07_FULL119_REPRESENTATIONS.csv, E07_FULL119_SUMMARY.json, E07_PUBCHEM_SMILES.csv
"""
from __future__ import annotations
import csv, json, sys, time, urllib.request, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
RAW = WS / "08_evidence/uer_v1_2/external/raw"; RAW.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "outputs/uer_v1_2/q4"; OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261226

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
allkeys = sorted(set(pair["ik_a"]) | set(pair["ik_b"]))
smiles = {ik: str(idm.loc[ik, "parent_smiles"]) for ik in allkeys if ik in idm.index}
missing = [ik for ik in allkeys if ik not in smiles]
cache_path = RAW / "pubchem_smiles_lookup.json"
cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
new_fetch = 0
for ik in missing:
    if ik in cache and cache[ik].get("smiles"): continue
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/inchikey/{ik}/property/CanonicalSMILES,IsomericSMILES/JSON"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (UER-v1.2 structure lookup)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode())
        props = d.get("PropertyTable", {}).get("Properties", [{}])[0]
        cache[ik] = {"cid": props.get("CID"), "smiles": props.get("ConnectivitySMILES") or props.get("SMILES"), "raw_smiles": props.get("SMILES"), "source": "PubChem PUG REST (InChIKey -> SMILES)", "url": url, "fetched_at": rg.now_iso()}
        new_fetch += 1
    except Exception as e:
        cache[ik] = {"cid": None, "smiles": None, "error": f"{type(e).__name__}: {str(e)[:120]}", "source": "PubChem PUG REST", "url": url, "fetched_at": rg.now_iso()}
    time.sleep(0.35)
cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
with open(OUT / "E07_PUBCHEM_SMILES.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["inchikey", "cid", "smiles", "source", "url", "fetched_at"])
    for ik in missing:
        c = cache.get(ik, {}); w.writerow([ik, c.get("cid", ""), c.get("smiles", ""), c.get("source", ""), c.get("url", ""), c.get("fetched_at", "")])
        smiles[ik] = c["smiles"]
print("new fetches", new_fetch, "resolved via PubChem", sum(1 for ik in missing if cache.get(ik, {}).get("smiles")), "of", len(missing))

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, MACCSkeys, AllChem, DataStructs
RDLogger.DisableLog("rdApp.*")
DESC_NAMES = ["MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors", "NumRotatableBonds", "RingCount", "NumAromaticRings", "FractionCSP3", "HeavyAtomCount", "NumHeteroatoms",
              "LabuteASA", "BalabanJ", "BertzCT", "HallKierAlpha", "Kappa1", "Kappa2", "Kappa3", "Chi0v", "Chi1v", "Chi2v", "Chi3v", "Chi4v", "Chi0n", "Chi1n", "Chi2n", "Chi3n", "Chi4n",
              "MolMR", "NHOHCount", "NOCount", "NumSaturatedRings", "NumAliphaticRings", "NumAromaticHeterocycles", "NumAliphaticHeterocycles", "NumSaturatedHeterocycles", "NumSpiroAtoms", "NumBridgeheadAtoms", "NumAmideBonds"]
mol_cache = {}
for ik in allkeys:
    smi = smiles.get(ik)
    if not smi: continue
    mol = Chem.MolFromSmiles(smi)
    if mol is None: print("bad smiles", ik, smi); continue
    desc = []
    for nm in DESC_NAMES:
        try: desc.append(float(getattr(Descriptors, nm)(mol)))
        except Exception: desc.append(float("nan"))
    mol_cache[ik] = {"desc": np.array(desc, float), "maccs": np.array(MACCSkeys.GenMACCSKeys(mol), float), "morgan_cnt": np.array([AllChem.GetHashedMorganFingerprint(mol, 2, nBits=1024)[i] for i in range(1024)], float), "morgan_bit": AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024), "smiles": smi}
print("solvents with usable SMILES", len(mol_cache), "of", len(allkeys))
sub = pair[pair["ik_a"].isin(mol_cache) & pair["ik_b"].isin(mol_cache)].reset_index(drop=True)
print("pairs both resolved", len(sub), "of", len(pair))

rd, mac, morg, tan = [], [], [], []
for r in sub.itertuples():
    a = mol_cache[r.ik_a]; b = mol_cache[r.ik_b]
    rd.append(np.concatenate([(a["desc"] + b["desc"]) / 2.0, np.abs(a["desc"] - b["desc"])]))
    mac.append((a["maccs"] + b["maccs"]) / 2.0); morg.append((a["morgan_cnt"] + b["morgan_cnt"]) / 2.0)
    tan.append(float(DataStructs.TanimotoSimilarity(a["morgan_bit"], b["morgan_bit"])))
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
sd = pd.get_dummies(sub["stratum"], prefix="stratum").astype(float)
REPS = {"rdkit_desc_mean_diff": np.array(rd, float), "maccs_mean": np.array(mac, float), "morgan2_1024_mean": np.array(morg, float), "morgan_tanimoto": np.array(tan, float).reshape(-1, 1),
        "L0b_reference_sameN": np.column_stack([sub[L0B].to_numpy(float), sd.to_numpy(float)])}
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
        m = metrics(y, pred); m.update({"representation": rep, "model": kind, "split": "graph5_full119", "n_pairs": int(len(y)), "n_features": int(X.shape[1])}); rows.append(m)
for rep in ["rdkit_desc_mean_diff", "maccs_mean", "morgan2_1024_mean", "morgan_tanimoto", "L0b_reference_sameN"]:
    X = REPS[rep]
    for kind in ["ridge_a10", "elasticnet_a0.03", "svr_C10", "extra_trees"]:
        if rep == "morgan_tanimoto" and kind in ("svr_C10", "extra_trees"): continue
        pred = np.full(len(y), np.nan)
        for s in sorted(set(sub["ik_a"]) | set(sub["ik_b"])):
            te = ((sub["ik_a"] == s) | (sub["ik_b"] == s)).to_numpy(); tr = ~te
            if te.sum() == 0 or tr.sum() < 10: continue
            mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        mask = ~np.isnan(pred); m = metrics(y[mask], pred[mask]); m.update({"representation": rep, "model": kind, "split": "loso_full119", "n_pairs": int(mask.sum()), "n_features": int(X.shape[1])}); rows.append(m)
res = pd.DataFrame(rows); res.to_csv(OUT / "E07_FULL119_REPRESENTATIONS.csv", index=False)
summary = {"schema": "uer.v1_2.e07_full119/1.0", "generated_at": rg.now_iso(), "seed": SEED, "solvents_with_smiles": len(mol_cache), "solvents_total": len(allkeys),
           "n_from_repo_identity_master": len(allkeys) - len(missing), "n_from_pubchem": sum(1 for ik in missing if cache.get(ik, {}).get("smiles")), "n_pairs": int(len(sub)), "n_pairs_total": int(len(pair)),
           "pubchem_cache": str(cache_path).replace("\\", "/"), "graph5": {r["representation"] + "|" + r["model"]: {"r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"]} for r in res[res.split == "graph5_full119"].to_dict("records")},
           "loso": {r["representation"] + "|" + r["model"]: {"r2": r["r2"], "mae": r["mae"]} for r in res[res.split == "loso_full119"].to_dict("records")},
           "coverage_bias_test": {"L0b_ridge_a1_full119_r2": float(res[(res.representation == "L0b_reference_sameN") & (res.model == "ridge_a1") & (res.split == "graph5_full119")]["r2"].iloc[0]),
                                  "L0b_ridge_a1_subset86_r2_from_previous_round": 0.0023,
                                  "note": "if L0b on the now-complete 119 pairs returns to ~0.48, the previous 86-pair drop was a coverage effect of the missing solvents"},
           "new_core_hours": 0.0,
           "limitations": ["17 SMILES come from PubChem PUG REST (InChIKey lookup, structure identifiers only); PubChem entries may represent a neutral tautomer/connectivity, not a specific experimental sample.",
                           "Descriptors/Morgan/MACCS computed from those SMILES; same fixed a-priori hyperparameters as E07 first version.",
                           "No 3D descriptors, no pretrained embeddings, no nested tuning."]}
(OUT / "E07_FULL119_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(res[res.split == "graph5_full119"][["representation", "model", "n_features", "r2", "mae", "rmse"]].to_string(index=False))
print("--- loso"); print(res[res.split == "loso_full119"][["representation", "model", "r2", "mae"]].to_string(index=False))
print("coverage bias test:", summary["coverage_bias_test"])
