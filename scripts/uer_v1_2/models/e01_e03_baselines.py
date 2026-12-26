# -*- coding: utf-8 -*-
"""E01-E03 (first version): unified model interface + classical baselines (E02) + linear/sparse models (E03)
on the design06 pair-level panel (target dev_mean; 119 pairs with target), under the pre-registered 5 graph-component folds
(reproduction of RCI10) and an additional leave-one-solvent-out (LOSO) diagnostic. Zero new compute.
Outputs outputs/uer_v1_2/q4/E02_E03_BASELINES.csv, E02_E03_SUMMARY.json, E01_MODEL_CARDS.json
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
OUT = ROOT / "outputs/uer_v1_2/q4"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261226

D06 = ROOT / "outputs/design06"
points = pd.read_csv(D06 / "data/points.csv.gz")
curves = pd.read_csv(D06 / "data/curves.csv")
folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean())), n_points=("dev", "size")).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component", "doi"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown")
pair = pair.sort_values("pair_key").reset_index(drop=True)
pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
assert len(pair) == 119
pair["ik_a"] = pair["pair_key"].str.split("|").str[0]; pair["ik_b"] = pair["pair_key"].str.split("|").str[1]
L0A = ["eps_a", "eps_b", "V_a", "V_b"]
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
stratum_dummies = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FEATS = {"L0a_endpoints": (pair[L0A].to_numpy(float), L0A),
         "L0b_pure_component_extended": (np.column_stack([pair[L0B].to_numpy(float), stratum_dummies.to_numpy(float)]), L0B + list(stratum_dummies.columns))}
y = pair["dev_mean"].to_numpy(float)
folds_arr = pair["fold"].astype(int).to_numpy()

from sklearn.linear_model import Ridge, ElasticNet, LinearRegression, HuberRegressor, BayesianRidge, ARDRegression
from sklearn.cross_decomposition import PLSRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.dummy import DummyRegressor

def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "mean_baseline": return ("mean_baseline", make_pipeline(imp, DummyRegressor(strategy="mean")), "E02", "classical/empirical baseline: training mean")
    if kind == "zero_deviation_classical": return ("zero_deviation_classical", None, "E02", "classical mixing rules (molar linear, volume linear, Lichtenecker, Looyenga) predict zero pair-level deviation; identical predictor at pair level")
    table = {
        "ols": ("ols", make_pipeline(imp, sc, LinearRegression()), "E03", "OLS"),
        "ridge_a0.1": ("ridge_a0.1", make_pipeline(imp, sc, Ridge(alpha=0.1, random_state=SEED)), "E03", "Ridge alpha=0.1"),
        "ridge_a1": ("ridge_a1", make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED)), "E03", "Ridge alpha=1 (RCI10 reference)"),
        "ridge_a10": ("ridge_a10", make_pipeline(imp, sc, Ridge(alpha=10.0, random_state=SEED)), "E03", "Ridge alpha=10"),
        "elasticnet_a0.03": ("elasticnet_a0.03", make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)), "E03", "ElasticNet alpha=0.03 l1=0.5 (RCI10 reference)"),
        "elasticnet_a0.1": ("elasticnet_a0.1", make_pipeline(imp, sc, ElasticNet(alpha=0.1, l1_ratio=0.5, max_iter=5000, random_state=SEED)), "E03", "ElasticNet alpha=0.1 l1=0.5"),
        "pls2": ("pls2", make_pipeline(imp, sc, PLSRegression(n_components=2)), "E03", "PLS 2 components"),
        "huber": ("huber", make_pipeline(imp, sc, HuberRegressor(max_iter=2000)), "E03", "HuberRegressor"),
        "bayesian_ridge": ("bayesian_ridge", make_pipeline(imp, sc, BayesianRidge()), "E03", "BayesianRidge"),
        "ard": ("ard", make_pipeline(imp, sc, ARDRegression(max_iter=500)), "E03", "ARDRegression"),
    }
    return table[kind]

def metrics(yy, pp):
    r2 = float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum())
    return {"r2": round(r2, 4), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4)}

def cv(X, kind, split):
    name, mdl, cls, desc = build(kind)
    pred = np.full(len(y), np.nan)
    if split == "graph5":
        groups = folds_arr
        for f in sorted(set(groups)):
            tr = groups != f; te = groups == f
            if mdl is None: pred[te] = 0.0
            else: mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
    elif split == "loso":
        for s in sorted(set(pair["ik_a"]) | set(pair["ik_b"])):
            te = (pair["ik_a"] == s).to_numpy() | (pair["ik_b"] == s).to_numpy(); tr = ~te
            if te.sum() == 0 or tr.sum() < 5: continue
            if mdl is None: pred[te] = 0.0
            else: mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
    mask = ~np.isnan(pred)
    m = metrics(y[mask], pred[mask]); m.update({"model": name, "class": cls, "description": desc, "feature_set": fs, "split": split, "n_scored": int(mask.sum())})
    return m, pred

rows = []; oof = {}
for fs, (X, cols) in FEATS.items():
    for kind in ["mean_baseline", "zero_deviation_classical", "ols", "ridge_a0.1", "ridge_a1", "ridge_a10", "elasticnet_a0.03", "elasticnet_a0.1", "pls2", "huber", "bayesian_ridge", "ard"]:
        m, pred = cv(X, kind, "graph5"); rows.append(m); oof[(fs, kind)] = pred
# LOSO on the endpoint feature set for a representative subset + both feature sets for ridge/elasticnet/ols/mean/zero
for fs, (X, cols) in FEATS.items():
    for kind in ["mean_baseline", "zero_deviation_classical", "ols", "ridge_a1", "elasticnet_a0.03", "pls2"]:
        m, pred = cv(X, kind, "loso"); rows.append(m)
res = pd.DataFrame(rows)
res.to_csv(OUT / "E02_E03_BASELINES.csv", index=False)

def get(fs, kind, split):
    r = res[(res.feature_set == fs) & (res.model == kind) & (res.split == split)]
    return r.iloc[0].to_dict() if len(r) else None

# reproduction check vs RCI10 (graph5, L0a, n=119)
rci10_ref = {"mean_baseline": (None, 1.3651), "ridge_a1": (0.3064, 1.2707), "elasticnet_a0.03": (0.3079, 1.2624)}
repro = {}
for k, (r2ref, maeref) in rci10_ref.items():
    g = get("L0a_endpoints", k, "graph5")
    repro[k] = {"ours_r2": g["r2"], "ours_mae": g["mae"], "rci10_mae": maeref, "rci10_r2": r2ref, "mae_abs_diff": round(abs(g["mae"] - maeref), 4)}
best_graph = res[res.split == "graph5"].sort_values("mae").iloc[0].to_dict()
summary = {"schema": "uer.v1_2.e02_e03/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(pair)), "n_folds_graph": int(pair["fold"].nunique()), "n_solvents_loso": int(len(set(pair["ik_a"]) | set(pair["ik_b"]))),
           "target": "pair dev_mean = mean(|eps_meas - (phi_meas eps_a + (1-phi_meas) eps_b)|)", "feature_sets": {fs: cols for fs, (X, cols) in FEATS.items()},
           "reproduction_of_RCI10": repro, "best_graph5_by_mae": {k: best_graph[k] for k in ("model", "feature_set", "class", "r2", "mae", "rmse")},
           "E02_classical_baselines_note": "At pair level every classical mixing rule that assumes ideal mixing (molar linear, volume linear, Lichtenecker, Looyenga) predicts zero deviation; they are one and the same zero predictor for dev_mean and score r2 <= 0. They are reported as the physics-null baseline, not as competitive models.",
           "LOSO_note": "Leave-one-solvent-out: every pair containing the held-out solvent is in the test set; shared-solvent leakage of the graph5 protocol is thereby removed. Pairs with no held-out solvent in a fold are still scored once per solvent; n_scored is reported.",
           "new_core_hours": 0.0,
           "limitations": ["119 pairs, 36 graph components: R2 estimates are noisy; no confidence intervals yet (E13).",
                           "Hyperparameters fixed a priori (no nested tuning yet) -> E13 will add nested grouped CV.",
                           "Only L0 feature sets; L1/L2/L3 blocks not present for these 119 pairs (coverage: L1 9/124, L2 4/124).",
                           "LOSO folds overlap in training sets (a pair with two solvents is tested twice) -> scores are per (pair, held-out solvent) predictions, not independent replicates."]}
rg.atomic_write_json(OUT / "E02_E03_SUMMARY.json", summary, allow_overwrite=True)
cards = {"schema": "uer.v1_2.e01_model_cards/1.0", "interface": ["fit", "predict", "estimate_cost", "get_feature_provenance", "save", "load"], "models": [
    {"name": k, "class": build(k)[2], "description": build(k)[3], "cost_class": "zero_new_compute", "feature_provenance": "design06 curves.csv pure-component descriptors; no mixture measurement in features"} for k in ["mean_baseline", "zero_deviation_classical", "ols", "ridge_a0.1", "ridge_a1", "ridge_a10", "elasticnet_a0.03", "elasticnet_a0.1", "pls2", "huber", "bayesian_ridge", "ard"]]}
rg.atomic_write_json(OUT / "E01_MODEL_CARDS.json", cards, allow_overwrite=True)
print("repro:", json.dumps(repro, ensure_ascii=False))
print("best graph5 by MAE:", summary["best_graph5_by_mae"])
print(res[res.split == "graph5"][["feature_set", "model", "r2", "mae", "rmse"]].to_string(index=False))
print("--- LOSO:")
print(res[res.split == "loso"][["feature_set", "model", "r2", "mae", "rmse", "n_scored"]].to_string(index=False))
