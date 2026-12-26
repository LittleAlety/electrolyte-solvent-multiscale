# -*- coding: utf-8 -*-
"""E04-E06 model families (kernel, trees, small-sample physics models) under the same design06 protocol as E03
(119 pairs, target dev_mean, pre-registered graph5 folds; LOSO for a subset), plus E13 cluster bootstrap CIs
(resampling the 36 graph components) for R2/MAE and paired differences vs the mean baseline. Zero new compute.
Outputs outputs/uer_v1_2/q4/E04_E07_MODEL_FAMILIES.csv, E13_CLUSTER_BOOTSTRAP_CI.csv, E04_E07_E13_SUMMARY.json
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
SEED = 20261226
D06 = ROOT / "outputs/design06"
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean())), n_points=("dev", "size")).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component", "doi"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True)
pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
assert len(pair) == 119
pair["ik_a"] = pair["pair_key"].str.split("|").str[0]; pair["ik_b"] = pair["pair_key"].str.split("|").str[1]
L0A = ["eps_a", "eps_b", "V_a", "V_b"]
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
stratum_dummies = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FEATS = {"L0a_endpoints": (pair[L0A].to_numpy(float), L0A),
         "L0b_pure_component_extended": (np.column_stack([pair[L0B].to_numpy(float), stratum_dummies.to_numpy(float)]), L0B + list(stratum_dummies.columns))}
y = pair["dev_mean"].to_numpy(float); folds_arr = pair["fold"].astype(int).to_numpy(); comps = pair["component"].astype(str).to_numpy()

from sklearn.kernel_ridge import KernelRidge
from sklearn.svm import SVR
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel, DotProduct
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge, HuberRegressor
from sklearn.preprocessing import StandardScaler, SplineTransformer, PolynomialFeatures
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
import xgboost as xgb

def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "kernel_ridge_rbf_a1": return ("kernel_ridge_rbf_a1", "E04", make_pipeline(imp, sc, KernelRidge(alpha=1.0, kernel="rbf", gamma=0.25)))
    if kind == "kernel_ridge_linear_a1": return ("kernel_ridge_linear_a1", "E04", make_pipeline(imp, sc, KernelRidge(alpha=1.0, kernel="linear")))
    if kind == "svr_rbf_C10": return ("svr_rbf_C10", "E04", make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale")))
    if kind == "gp_rbf_white": return ("gp_rbf_white", "E04", make_pipeline(imp, sc, GaussianProcessRegressor(kernel=ConstantKernel(1.0) * RBF(length_scale=2.0) + WhiteKernel(noise_level=1.0), normalize_y=True, random_state=SEED, n_restarts_optimizer=0)))
    if kind == "random_forest": return ("random_forest", "E05", make_pipeline(imp, RandomForestRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)))
    if kind == "extra_trees": return ("extra_trees", "E05", make_pipeline(imp, ExtraTreesRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)))
    if kind == "gradient_boosting": return ("gradient_boosting", "E05", make_pipeline(imp, GradientBoostingRegressor(n_estimators=200, learning_rate=0.05, max_depth=2, random_state=SEED)))
    if kind == "hist_gbr": return ("hist_gbr", "E05", make_pipeline(imp, HistGradientBoostingRegressor(max_iter=300, learning_rate=0.06, random_state=SEED)))
    if kind == "xgboost": return ("xgboost", "E05", make_pipeline(imp, xgb.XGBRegressor(n_estimators=300, learning_rate=0.05, max_depth=3, subsample=0.8, colsample_bytree=0.8, random_state=SEED, n_jobs=2, verbosity=0)))
    if kind == "spline_additive_ridge": return ("spline_additive_ridge", "E06", make_pipeline(imp, SplineTransformer(n_knots=4, degree=3, include_bias=False), Ridge(alpha=1.0, random_state=SEED)))
    if kind == "poly2_ridge": return ("poly2_ridge", "E06", make_pipeline(imp, sc, PolynomialFeatures(degree=2, include_bias=False), Ridge(alpha=10.0, random_state=SEED)))
    raise KeyError(kind)

def metrics(yy, pp):
    return {"r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4)}

rows = []; oof_store = {}
for fs, (X, cols) in FEATS.items():
    for kind in ["kernel_ridge_rbf_a1", "kernel_ridge_linear_a1", "svr_rbf_C10", "gp_rbf_white", "random_forest", "extra_trees", "gradient_boosting", "hist_gbr", "xgboost", "spline_additive_ridge", "poly2_ridge"]:
        name, cls, mdl = build(kind)
        pred = np.full(len(y), np.nan)
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        m = metrics(y, pred); m.update({"model": name, "class": cls, "feature_set": fs, "split": "graph5", "n_scored": int(len(y))})
        rows.append(m); oof_store[(fs, name)] = pred
# LOSO subset
for fs, (X, cols) in FEATS.items():
    for kind in ["kernel_ridge_rbf_a1", "svr_rbf_C10", "gp_rbf_white", "extra_trees", "xgboost", "spline_additive_ridge"]:
        name, cls, mdl = build(kind)
        pred = np.full(len(y), np.nan)
        for s in sorted(set(pair["ik_a"]) | set(pair["ik_b"])):
            te = ((pair["ik_a"] == s) | (pair["ik_b"] == s)).to_numpy(); tr = ~te
            if te.sum() == 0 or tr.sum() < 10: continue
            mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        mask = ~np.isnan(pred); m = metrics(y[mask], pred[mask]); m.update({"model": name, "class": cls, "feature_set": fs, "split": "loso", "n_scored": int(mask.sum())})
        rows.append(m)
res = pd.DataFrame(rows); res.to_csv(OUT / "E04_E07_MODEL_FAMILIES.csv", index=False)

# ---------- E13 cluster bootstrap CI on OOF predictions (resample the 36 graph components) ----------
# add reference E03 OOF predictions by refitting the linear models here (deterministic)
from sklearn.linear_model import ElasticNet
ref_models = {"mean_baseline": None, "ridge_a1": lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0, random_state=SEED)),
              "elasticnet_a0.03": lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)),
              "huber": lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), HuberRegressor(max_iter=2000))}
for fs, (X, cols) in FEATS.items():
    for nm, fac in ref_models.items():
        pred = np.full(len(y), np.nan)
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            if fac is None: pred[te] = y[tr].mean()
            else:
                mdl = fac(); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        oof_store[(fs, nm)] = pred
uniq = sorted(set(comps)); rng = np.random.default_rng(SEED); B = 2000
def boot_metric(pred, kind):
    out = []
    for _ in range(B):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([np.where(comps == c)[0] for c in pick])
        yy = y[idx]; pp = pred[idx]
        if kind == "r2": out.append(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum())
        else: out.append(np.abs(yy - pp).mean())
    return np.array(out)
ci_rows = []
for (fs, nm), pred in oof_store.items():
    if (fs, nm) not in oof_store: continue
    r2 = boot_metric(pred, "r2"); mae = boot_metric(pred, "mae")
    base = oof_store[(fs, "mean_baseline")] if (fs, "mean_baseline") in oof_store else None
    if base is None and fs == "L0b_pure_component_extended":
        # mean baseline OOF is identical across feature sets (training mean)
        base = oof_store.get(("L0a_endpoints", "mean_baseline"))
    dmae = boot_metric(pred, "mae") - boot_metric(base, "mae") if base is not None else None
    dmae_pt = float(np.abs(y - pred).mean() - np.abs(y - base).mean()) if base is not None else None
    ci_rows.append({"feature_set": fs, "model": nm, "r2_point": round(float(metrics(y, pred)["r2"]), 4), "mae_point": round(float(metrics(y, pred)["mae"]), 4),
                    "r2_ci95_low": round(float(np.quantile(r2, 0.025)), 4), "r2_ci95_high": round(float(np.quantile(r2, 0.975)), 4),
                    "mae_ci95_low": round(float(np.quantile(mae, 0.025)), 4), "mae_ci95_high": round(float(np.quantile(mae, 0.975)), 4),
                    "delta_mae_vs_mean_baseline": (round(dmae_pt, 4) if dmae_pt is not None else ""),
                    "delta_mae_ci95_low": (round(float(np.quantile(dmae, 0.025)), 4) if dmae is not None else ""),
                    "delta_mae_ci95_high": (round(float(np.quantile(dmae, 0.975)), 4) if dmae is not None else ""),
                    "n_components": len(uniq), "n_pairs": len(y), "B": B})
ci = pd.DataFrame(ci_rows); ci.to_csv(OUT / "E13_CLUSTER_BOOTSTRAP_CI.csv", index=False)

summary = {"schema": "uer.v1_2.e04_e07_e13/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(y)), "n_components": len(uniq),
           "graph5": {r["feature_set"] + "|" + r["model"]: {"class": r["class"], "r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"]} for r in res[res.split == "graph5"].to_dict("records")},
           "loso": {r["feature_set"] + "|" + r["model"]: {"r2": r["r2"], "mae": r["mae"]} for r in res[res.split == "loso"].to_dict("records")},
           "E13_bootstrap": {"method": "cluster bootstrap over the 36 graph components of the OOF predictions (B=2000); OOF predictions held fixed", "note": "CI reflects sampling variability of the metric given fixed OOF predictions; it does not include fold-definition variability or model-selection variability"},
           "best_graph5_by_class": {c: res[(res.split == "graph5") & (res["class"] == c)].sort_values("mae").iloc[0][["feature_set", "model", "r2", "mae"]].to_dict() for c in ("E04", "E05", "E06")},
           "new_core_hours": 0.0,
           "limitations": ["E07 (Morgan/RDKit/pretrained representations) not run yet: design06 curves.csv does not carry SMILES/InChI for the pair components in the columns used here.",
                           "XGBoost available and run; LightGBM and CatBoost are not installed in this environment.",
                           "Hyperparameters are fixed a priori, not nested-tuned; GP kernel hyperparameters are optimised inside each training fold by sklearn.",
                           "Cluster bootstrap holds OOF predictions fixed; fold re-drawing variability is not included."]}
(OUT / "E04_E07_E13_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(res[res.split == "graph5"][["feature_set", "model", "class", "r2", "mae", "rmse"]].to_string(index=False))
print("--- loso"); print(res[res.split == "loso"][["feature_set", "model", "r2", "mae"]].to_string(index=False))
print("--- E13 CI"); print(ci[["feature_set", "model", "r2_point", "r2_ci95_low", "r2_ci95_high", "mae_point", "mae_ci95_low", "mae_ci95_high", "delta_mae_vs_mean_baseline", "delta_mae_ci95_low", "delta_mae_ci95_high"]].to_string(index=False))
print("best by class:", json.dumps(summary["best_graph5_by_class"], ensure_ascii=False))
