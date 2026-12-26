# -*- coding: utf-8 -*-
"""E13 (extended): (a) nested grouped CV with inner hyperparameter selection on the pre-registered graph5 outer folds;
(b) fold-redraw variance: 20 random grouped 5-fold splits of the 34 graph components, to separate 'few clusters' from
'model/fold instability'. Zero new compute. Outputs outputs/uer_v1_2/q4/E13_NESTED_CV.csv, E13_FOLD_REDRAW_VARIANCE.csv,
E13_NESTED_REDRAW_SUMMARY.json"""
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
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
assert len(pair) == 119
L0A = ["eps_a", "eps_b", "V_a", "V_b"]
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
stratum_dummies = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FEATS = {"L0a_endpoints": pair[L0A].to_numpy(float), "L0b_pure_component_extended": np.column_stack([pair[L0B].to_numpy(float), stratum_dummies.to_numpy(float)])}
y = pair["dev_mean"].to_numpy(float); folds_arr = pair["fold"].astype(int).to_numpy(); comps = pair["component"].astype(str).to_numpy()

from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

def make_model(kind, hp):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge": return make_pipeline(imp, sc, Ridge(alpha=hp, random_state=SEED))
    if kind == "elasticnet": return make_pipeline(imp, sc, ElasticNet(alpha=hp, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(alpha=hp, max_iter=3000))
    if kind == "svr": return make_pipeline(imp, sc, SVR(C=hp, epsilon=0.1, kernel="rbf", gamma="scale"))
    raise KeyError(kind)

GRIDS = {"ridge": [0.1, 1.0, 10.0, 100.0], "elasticnet": [0.01, 0.03, 0.1, 0.3], "huber": [0.0001, 0.001, 0.01, 0.1], "svr": [1.0, 10.0, 100.0]}

def metrics(yy, pp):
    return {"r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4)}

def grouped_folds(group, k, rng):
    ug = sorted(set(group)); perm = rng.permutation(len(ug)); fold = {}
    for i, gi in enumerate(perm): fold[ug[gi]] = i % k
    return np.array([fold[g] for g in group])

# ---------- (a) nested grouped CV on the pre-registered graph5 outer folds ----------
rng_inner = np.random.default_rng(SEED)
nested_rows = []
for fs, X in FEATS.items():
    for kind in ("ridge", "elasticnet", "huber", "svr"):
        pred = np.full(len(y), np.nan); chosen = []
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            comp_tr = comps[tr]
            n_inner = min(4, len(set(comp_tr)))
            inner = grouped_folds(comp_tr, n_inner, rng_inner)
            best = None
            for hp in GRIDS[kind]:
                pr = np.full(tr.sum(), np.nan)
                for kf in range(n_inner):
                    itr = inner != kf; ite = inner == kf
                    mdl = make_model(kind, hp); mdl.fit(X[tr][itr], y[tr][itr]); pr[ite] = np.asarray(mdl.predict(X[tr][ite])).ravel()
                mae = float(np.abs(y[tr] - pr).mean())
                if best is None or mae < best[1]: best = (hp, mae)
            chosen.append(best[0])
            mdl = make_model(kind, best[0]); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        m = metrics(y, pred); m.update({"feature_set": fs, "model": kind, "selected_hp_per_outer_fold": str(chosen), "selection_metric": "inner grouped-CV MAE", "split": "graph5_outer_nested"})
        nested_rows.append(m)
nested = pd.DataFrame(nested_rows); nested.to_csv(OUT / "E13_NESTED_CV.csv", index=False)

# ---------- (b) fold-redraw variance: 20 random grouped 5-fold splits of components ----------
R = 20
models_fixed = {"mean_baseline": None, "ridge_a1": ("ridge", 1.0), "elasticnet_a0.03": ("elasticnet", 0.03), "huber": ("huber", 0.0001), "svr_C10": ("svr", 10.0)}
# note: sklearn HuberRegressor default alpha=0.0001; E03 used default HuberRegressor(max_iter=2000)
rng = np.random.default_rng(SEED)
redraw = []
for r in range(R):
    rf = grouped_folds(comps, 5, rng)
    for fs, X in FEATS.items():
        for nm, spec in models_fixed.items():
            pred = np.full(len(y), np.nan)
            for f in sorted(set(rf)):
                tr = rf != f; te = rf == f
                if spec is None: pred[te] = y[tr].mean()
                else:
                    mdl = make_model(spec[0], spec[1]); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
            m = metrics(y, pred); redraw.append({"redraw": r, "feature_set": fs, "model": nm, **m})
rd = pd.DataFrame(redraw); rd.to_csv(OUT / "E13_FOLD_REDRAW_VARIANCE.csv", index=False)
agg = rd.groupby(["feature_set", "model"]).agg(r2_mean=("r2", "mean"), r2_sd=("r2", "std"), r2_min=("r2", "min"), r2_max=("r2", "max"), mae_mean=("mae", "mean"), mae_sd=("mae", "std"), mae_min=("mae", "min"), mae_max=("mae", "max")).round(4).reset_index()
agg.to_csv(OUT / "E13_FOLD_REDRAW_SUMMARY.csv", index=False)
# ranking stability across redraws
piv = rd.pivot_table(index=["redraw", "feature_set"], columns="model", values="r2")
rank_checks = {}
for fs in FEATS:
    sub = piv.xs(fs, level="feature_set")
    rank_checks[fs] = {"frac_redraws_svr_gt_ridge": round(float((sub["svr_C10"] > sub["ridge_a1"]).mean()), 3),
                       "frac_redraws_elasticnet_gt_mean": round(float((sub["elasticnet_a0.03"] > sub["mean_baseline"]).mean()), 3),
                       "frac_redraws_svr_gt_elasticnet": round(float((sub["svr_C10"] > sub["elasticnet_a0.03"]).mean()), 3),
                       "mean_r2_ridge": round(float(sub["ridge_a1"].mean()), 4), "mean_r2_svr": round(float(sub["svr_C10"].mean()), 4),
                       "mean_r2_elasticnet": round(float(sub["elasticnet_a0.03"].mean()), 4), "mean_r2_mean_baseline": round(float(sub["mean_baseline"].mean()), 4)}
summary = {"schema": "uer.v1_2.e13_nested_redraw/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(y)), "n_components": int(len(set(comps))), "n_redraws": R,
           "nested_cv_outer": {r["feature_set"] + "|" + r["model"]: {"r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"], "selected_hp": r["selected_hp_per_outer_fold"]} for r in nested.to_dict("records")},
           "fold_redraw_summary": agg.to_dict("records"), "ranking_stability_across_redraws": rank_checks,
           "reading": "Nested inner selection answers whether the a-priori hyperparameters were lucky; fold-redraw variance answers whether the graph5 result is one lucky draw of the component partition.",
           "new_core_hours": 0.0,
           "limitations": ["Redraws reshuffle the 34 components into 5 groups; they do not add new data and do not make the test sets independent of the full dataset.",
                           "Inner selection uses MAE; outer metrics also report R2/RMSE. Grids are small and fixed a priori.",
                           "Huber alpha grid includes the sklearn default 0.0001; E03's 'huber' used default alpha.",
                           "OOF predictions are not shared across redraws, so fold-redraw variance includes both partition and model-refit variability."]}
(OUT / "E13_NESTED_REDRAW_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("--- nested grouped CV (outer graph5):")
print(nested[["feature_set", "model", "r2", "mae", "rmse", "selected_hp_per_outer_fold"]].to_string(index=False))
print("--- fold redraw summary (20 redraws):")
print(agg.to_string(index=False))
print("--- ranking stability:", json.dumps(rank_checks, ensure_ascii=False))
