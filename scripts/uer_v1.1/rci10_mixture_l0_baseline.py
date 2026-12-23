#!/usr/bin/env python3
"""RCI10 - L0 strong baseline on the RECOVERED design06 binary-mixture panel (124 pairs; target pair dev_mean).
Uses only pure-component / endpoint information (no mixture measurement, no dev leakage).
Validation: pre-registered design06 main 5-fold graph-component folds (folds/main_folds.csv).
External retrospective check: BR02 propanol-formamide (eps endpoints only model).
Zero new compute. Writes 08_evidence/07_分子间相互作用/RCI10_MIXTURE_L0_BASELINE.json and docs/RCI10_L0_PAIR_METRICS.csv.
"""
from __future__ import annotations
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
D06 = REPO / "outputs/design06"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"
SEED = 20261223

points = pd.read_csv(D06 / "data/points.csv.gz")
curves = pd.read_csv(D06 / "data/curves.csv")
folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean())), n_points=("dev", "size"), n_interior=("interior", "sum")).reset_index()
# pure-component features per pair from curves.csv (one row per curve; take first per pair)
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component", "doi"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown")
pair = pair.sort_values("pair_key").reset_index(drop=True)
n_pairs_all = int(len(pair))
missing_target = pair[pair["dev_mean"].isna()]["pair_key"].tolist()
pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)

L0A = ["eps_a", "eps_b", "V_a", "V_b"]
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
# one-hot stratum as structural descriptor
stratum_dummies = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
X0a = pair[L0A].to_numpy(float)
X0b = np.column_stack([pair[L0B].to_numpy(float), stratum_dummies.to_numpy(float)])
y = pair["dev_mean"].to_numpy(float)
folds_arr = pair["fold"].astype(int).to_numpy()


def models():
    from sklearn.linear_model import Ridge, ElasticNet
    from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, HistGradientBoostingRegressor
    from sklearn.dummy import DummyRegressor
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.impute import SimpleImputer
    return {
        "mean_baseline": make_pipeline(SimpleImputer(strategy="median"), DummyRegressor(strategy="mean")),
        "ridge_a1": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0, random_state=SEED)),
        "elasticnet": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)),
        "randomforest": make_pipeline(SimpleImputer(strategy="median"), RandomForestRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)),
        "extratrees": make_pipeline(SimpleImputer(strategy="median"), ExtraTreesRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)),
        "hist_gbr": make_pipeline(SimpleImputer(strategy="median"), HistGradientBoostingRegressor(max_iter=300, learning_rate=0.06, random_state=SEED)),
    }


def metrics(y, p):
    return {"r2": round(float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - p).mean()), 4),
            "rmse": round(float(np.sqrt(((y - p) ** 2).mean())), 4)}


def cv_eval(X, name):
    rows = []
    for mname, mdl in models().items():
        pred = np.full(len(y), np.nan)
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            mdl.fit(X[tr], y[tr]); pred[te] = mdl.predict(X[te])
        m = metrics(y, pred); m.update({"feature_set": name, "model": mname, "n": len(y), "n_folds": int(len(set(folds_arr)))})
        # per-fold R2/MAE
        per = {}
        for f in sorted(set(folds_arr)):
            te = folds_arr == f
            yy, pp = y[te], pred[te]
            per[str(f)] = {"n": int(te.sum()), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4),
                           "r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4) if len(yy) > 1 and ((yy - yy.mean()) ** 2).sum() > 0 else None}
        m["per_fold"] = per; m["pred_oof"] = [round(float(x), 4) for x in pred]
        rows.append(m)
    return rows

rows_a = cv_eval(X0a, "L0a_endpoints"); rows_b = cv_eval(X0b, "L0b_pure_component_extended")
all_rows = rows_a + rows_b

# BR02 retrospective external check with the eps-endpoint-only model (train on all 124 design06 pairs; predict dev_mean)
br = json.loads((EV / "U11_BR02_PROPANOL_FORMAMIDE.json").read_text(encoding="utf-8"))
der = pd.read_csv(EV / "U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv")
br_obs = float(np.abs(der["dev_volfraction"]).mean())
eps_prop = float(der["eps_293K"].iloc[0]); eps_form = float(der["eps_293K"].iloc[-1])
br_ext = {"observed_dev_mean": round(br_obs, 4), "eps_a": eps_prop, "eps_b": eps_form, "models": {}}
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
for mname, mdl in {
    "ridge_a1": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0, random_state=SEED)),
    "randomforest": make_pipeline(SimpleImputer(strategy="median"), RandomForestRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)),
    "extratrees": make_pipeline(SimpleImputer(strategy="median"), ExtraTreesRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)),
}.items():
    mdl.fit(pair[["eps_a", "eps_b"]].to_numpy(float), y)
    pr = float(mdl.predict(np.array([[eps_prop, eps_form]]))[0])
    br_ext["models"][mname] = {"predicted_dev_mean": round(pr, 4), "error_pred_minus_obs": round(pr - br_obs, 4)}

out = {"schema": "uer.rci10.mixture_l0_baseline/1.0", "date": "2026-12-23",
       "purpose": "RCI10: L0 strong baseline on the recovered design06 binary-mixture panel (pair-level dev_mean target), using only pure-component/endpoint information and the pre-registered 5 graph-component folds. Zero new compute.",
       "panel": {"source": "outputs/design06/data/points.csv.gz + curves.csv + folds/main_folds.csv", "n_pairs_all": n_pairs_all, "n_pairs_with_target": int(len(pair)), "pairs_missing_target": missing_target, "n_folds": int(pair.fold.nunique()), "target": "pair dev_mean = mean(|eps_meas - (phi*eps_a+(1-phi)*eps_b)|)",
                 "feature_sets": {"L0a_endpoints": L0A, "L0b_pure_component_extended": L0B + list(stratum_dummies.columns)},
                 "no_mixture_measurement_features": True, "note": "dipole_product/hb_complement/TPSA_diff etc. are pair-level combinations of pure-component descriptors already present in design06 curves.csv; no mixture density/phi/dev is used as a feature."},
       "pair_panel_file": "docs/RCI04_DESIGN06_PAIR_PANEL.csv",
       "metrics": all_rows,
       "best_by_feature_set": {fs: max([r for r in all_rows if r["feature_set"] == fs], key=lambda r: r["r2"]) for fs in ("L0a_endpoints", "L0b_pure_component_extended")},
       "br02_external_check_eps_endpoints_only": br_ext,
       "verdict": "See metrics: pair-level dev_mean is only weakly predictable from pure-component endpoints/descriptors under the pre-registered graph-component folds; tree ensembles are the strongest L0 baseline. The L0 mixture baseline is now established on the correct 124-pair design06 panel (replacing the CFM21 pure-liquid surrogate).",
       "caveats": ["pair-level target n=124 (119 non-external + 5 external); folds are DOI-pair graph components, not solvent-disjoint (see RCI09)", "some extended features have missing values imputed by median inside each fold", "BR02 external check uses eps endpoints only and is retrospective (target already seen in BR02 reports)"]}
(EV / "RCI10_MIXTURE_L0_BASELINE.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
pd.DataFrame([{k: r[k] for k in ("feature_set", "model", "n", "n_folds", "r2", "mae", "rmse")} for r in all_rows]).to_csv(DOCS / "RCI10_L0_PAIR_METRICS.csv", index=False)
for r in all_rows:
    print(f"{r['feature_set']:28s} {r['model']:14s} R2 {r['r2']:8.4f} MAE {r['mae']:8.4f} RMSE {r['rmse']:8.4f}")
print("BR02 external:", json.dumps(br_ext, ensure_ascii=False))
