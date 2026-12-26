# -*- coding: utf-8 -*-
"""E14 (partial): assemble the Q4 product bundle from existing v1.2 outputs (zero new compute):
  MODEL_REGISTRY.csv  - every fitted/scored model with class, feature set, split, R2/MAE/RMSE, source table
  OOF_PREDICTIONS.csv - out-of-fold predictions of the 7 main models x 2 feature sets under the pre-registered graph5 folds
  BLOCK_ABLATION.csv  - consolidated E08 block ablation + dimension-matched noise/permutation controls
  MODEL_INFORMATION_INTERACTION.csv - model class x information level x split performance and ranks (rank reversal)
  GROUPED_GENERALIZATION.csv - graph5 / LOCO / LOFO / stratum-out / sensitivity results from E10
  COST_ACCURACY_FRONTIER.csv - accuracy vs compute cost points (all actual costs 0 new core-h; D03 planning ceilings marked)
Outputs outputs/uer_v1_2/q4/E14_*.csv, E14_SUMMARY.json. LEARNING_CURVES not done here.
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
Q4 = ROOT / "outputs/uer_v1_2/q4"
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
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FEATS = {"L0a_endpoints": pair[L0A].to_numpy(float), "L0b_pure_component_extended": np.column_stack([pair[L0B].to_numpy(float), sd.to_numpy(float)])}
y = pair["dev_mean"].to_numpy(float); folds_arr = pair["fold"].astype(int).to_numpy()
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    if kind == "svr_C10": return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
    if kind == "random_forest": return make_pipeline(imp, RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=SEED, n_jobs=1))
    if kind == "extra_trees": return make_pipeline(imp, sc, ExtraTreesRegressor(n_estimators=300, min_samples_leaf=2, random_state=SEED, n_jobs=1))
    raise KeyError(kind)
MODELS = ["mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10", "random_forest", "extra_trees"]
def metrics(yy, pp):
    return {"r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4)}
oof_rows = []
for fs, X in FEATS.items():
    for kind in MODELS:
        pred = np.full(len(y), np.nan)
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            if kind == "mean_baseline": pred[te] = y[tr].mean()
            else:
                mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        for i in range(len(y)):
            oof_rows.append({"pair_key": pair.loc[i, "pair_key"], "component": pair.loc[i, "component"], "fold": int(folds_arr[i]), "feature_set": fs, "model": kind, "y_true": round(float(y[i]), 6), "y_pred": round(float(pred[i]), 6)})
oof = pd.DataFrame(oof_rows); oof.to_csv(Q4 / "E14_OOF_PREDICTIONS.csv", index=False)
# ---------- MODEL_REGISTRY ----------
reg = []
e02 = pd.read_csv(Q4 / "E02_E03_BASELINES.csv"); e04 = pd.read_csv(Q4 / "E04_E07_MODEL_FAMILIES.csv"); e13n = pd.read_csv(Q4 / "E13_NESTED_CV.csv"); e13c = pd.read_csv(Q4 / "E13_CLUSTER_BOOTSTRAP_CI.csv"); e07 = pd.read_csv(Q4 / "E07_FULL119_REPRESENTATIONS.csv"); e10 = pd.read_csv(Q4 / "E10_GROUPED_GENERALISATION.csv")
def add_rows(df, source, hp="see source table", family=None, oof_available=False):
    for r in df.to_dict("records"):
        reg.append({"model_id": f"M{len(reg)+1:03d}", "model": r.get("model", ""), "family": family or r.get("class", ""), "feature_set": r.get("feature_set", r.get("representation", "")), "split": r.get("split", ""), "r2": r.get("r2", r.get("r2_point", "")), "mae": r.get("mae", r.get("mae_point", "")), "rmse": r.get("rmse", ""), "hyperparameters": hp, "source_table": source, "oof_predictions_in_E14": oof_available})
add_rows(e02, "E02_E03_BASELINES.csv")
add_rows(e04, "E04_E07_MODEL_FAMILIES.csv")
add_rows(e07, "E07_FULL119_REPRESENTATIONS.csv", family="structure_representation")
for r in e13n.to_dict("records"):
    reg.append({"model_id": f"M{len(reg)+1:03d}", "model": r["model"], "family": "nested_grouped_CV", "feature_set": r["feature_set"], "split": r["split"], "r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"], "hyperparameters": "inner MAE selection per outer fold: " + str(r["selected_hp_per_outer_fold"]), "source_table": "E13_NESTED_CV.csv", "oof_predictions_in_E14": False})
# add OOF-recomputed main models (graph5) with CI info
for fs in FEATS:
    for kind in MODELS:
        sub = oof[(oof.feature_set == fs) & (oof.model == kind)]; m = metrics(sub.y_true.to_numpy(), sub.y_pred.to_numpy())
        ci = e13c[(e13c.feature_set == fs) & (e13c.model == kind)]
        reg.append({"model_id": f"M{len(reg)+1:03d}", "model": kind, "family": "main_oof_model", "feature_set": fs, "split": "graph5", "r2": m["r2"], "mae": m["mae"], "rmse": m["rmse"],
                    "hyperparameters": {"mean_baseline": "training-fold mean", "ridge_a1": "alpha=1", "elasticnet_a0.03": "alpha=0.03 l1_ratio=0.5", "huber": "sklearn default alpha=0.0001", "svr_C10": "rbf C=10 epsilon=0.1 gamma=scale", "random_forest": "300 trees min_samples_leaf=2", "extra_trees": "300 trees min_samples_leaf=2"}[kind],
                    "source_table": "E14_OOF_PREDICTIONS.csv (recomputed from design06)", "oof_predictions_in_E14": True, "r2_ci95_low": (float(ci.r2_ci95_low.iloc[0]) if len(ci) else ""), "r2_ci95_high": (float(ci.r2_ci95_high.iloc[0]) if len(ci) else ""), "delta_mae_ci95_includes_zero": (bool(ci.delta_mae_ci95_low.iloc[0] <= 0 <= ci.delta_mae_ci95_high.iloc[0]) if len(ci) else "")})
registry = pd.DataFrame(reg); registry.to_csv(Q4 / "E14_MODEL_REGISTRY.csv", index=False)
# ---------- BLOCK ABLATION consolidated ----------
ab = pd.read_csv(Q4 / "E08_BLOCK_ABLATION.csv"); ab["source"] = "E08_BLOCK_ABLATION.csv"; ab["control_noise_r2_mean"] = ""; ab["control_perm_r2_mean"] = ""; ab["control_perm_r2_p95"] = ""; ab["real_above_perm_p95"] = ""
ct = pd.read_csv(Q4 / "E08_CONTROLS.csv"); extra = []
for r in ct.to_dict("records"):
    extra.append({"model": "ridge_a1", "protocol": "add_one_control", "blocks": "eps_endpoints+" + r["block"], "r2": r["real_add_one_r2"], "mae": r["real_add_one_mae"], "rmse": "", "source": "E08_CONTROLS.csv", "control_noise_r2_mean": r["noise_r2_mean"], "control_perm_r2_mean": r["perm_r2_mean"], "control_perm_r2_p95": r["perm_r2_p95"], "real_above_perm_p95": r["real_r2_above_perm_p95"]})
cons = pd.concat([ab, pd.DataFrame(extra)], ignore_index=True); cons.to_csv(Q4 / "E14_BLOCK_ABLATION.csv", index=False)
# ---------- MODEL x INFORMATION INTERACTION ----------
rows = []
for df, src in ((e02, "E02_E03_BASELINES.csv"), (e04, "E04_E07_MODEL_FAMILIES.csv")):
    for r in df.to_dict("records"):
        rows.append({"source": src, "model": r["model"], "family": r["class"], "feature_set": r["feature_set"], "split": r["split"], "r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"]})
mi = pd.DataFrame(rows)
# ranks within each (split, feature_set) by R2 descending
mi["rank_r2_within_split_feature_set"] = mi.groupby(["split", "feature_set"])["r2"].rank(ascending=False, method="min").astype(int)
mi.to_csv(Q4 / "E14_MODEL_INFORMATION_INTERACTION.csv", index=False)
# rank reversal summary: graph5 vs loso for models present in both splits
piv = mi.pivot_table(index=["model"], columns="split", values="r2", aggfunc="max")
rev = []
for mname, r in piv.iterrows():
    if "graph5" in piv.columns and "loso" in piv.columns and pd.notna(r.get("graph5")) and pd.notna(r.get("loso")):
        rev.append({"model": mname, "best_r2_graph5": round(float(r["graph5"]), 4), "best_r2_loso": round(float(r["loso"]), 4)})
# ---------- GROUPED GENERALIZATION ----------
gg = e10.copy(); gg.to_csv(Q4 / "E14_GROUPED_GENERALIZATION.csv", index=False)
# ---------- COST-ACCURACY FRONTIER ----------
front = [
 {"option": "mean_baseline (L0a, graph5)", "new_core_hours": 0.0, "cost_status": "actual", "r2": -0.0277, "mae": 1.3651, "rmse": 2.6884, "note": "zero-information baseline"},
 {"option": "ridge_a1 L0a (graph5)", "new_core_hours": 0.0, "cost_status": "actual", "r2": 0.3064, "mae": 1.2707, "rmse": 2.2087, "note": "classical linear"},
 {"option": "huber L0a (graph5)", "new_core_hours": 0.0, "cost_status": "actual", "r2": 0.3211, "mae": 1.0559, "rmse": 2.1851, "note": "best L0a MAE"},
 {"option": "elasticnet_a0.03 L0b (graph5)", "new_core_hours": 0.0, "cost_status": "actual", "r2": 0.489, "mae": 1.1597, "rmse": 1.8957, "note": "best graph5 R2 (fixed a-priori hp)"},
 {"option": "huber L0b nested (graph5 outer)", "new_core_hours": 0.0, "cost_status": "actual", "r2": 0.4775, "mae": 1.0651, "rmse": 1.9169, "note": "best nested-CV R2"},
 {"option": "SVR C=10 L0a (LOSO)", "new_core_hours": 0.0, "cost_status": "actual", "r2": 0.6981, "mae": 0.8248, "rmse": "", "note": "best LOSO R2; split-type dependent"},
 {"option": "structure-only Morgan ridge_a10 (LOSO, full 119)", "new_core_hours": 0.0, "cost_status": "actual", "r2": 0.5359, "mae": 1.163, "rmse": "", "note": "E07 structure-only; no gain over L0b"},
 {"option": "+21 L1 pairs to reach 30 L1 pairs (scenario 1.5 core-h/pair)", "new_core_hours": 31.5, "cost_status": "planning_ceiling_not_quote_not_authorized", "r2": "", "mae": "", "rmse": "", "note": "accuracy unknown; D03 budget scenario only"},
 {"option": "+21 L1 pairs (scenario 3 core-h/pair)", "new_core_hours": 63.0, "cost_status": "planning_ceiling_not_quote_not_authorized", "r2": "", "mae": "", "rmse": "", "note": "accuracy unknown; D03 budget scenario only"},
 {"option": "+21 L1 pairs (scenario 6 core-h/pair)", "new_core_hours": 126.0, "cost_status": "planning_ceiling_not_quote_not_authorized", "r2": "", "mae": "", "rmse": "", "note": "accuracy unknown; D03 budget scenario only"},
 {"option": "L2/L3 additional pairs", "new_core_hours": "", "cost_status": "not_costed", "r2": "", "mae": "", "rmse": "", "note": "no cost estimate; coverage L2 4/124, L3 unknown"},
 {"option": "fill GFN2/ORCA electronic coverage on 119 pairs", "new_core_hours": "", "cost_status": "not_costed_not_authorized", "r2": "", "mae": "", "rmse": "", "note": "needed for a clean electronic-block test; no cost estimate in v1.2"},
]
front = pd.DataFrame(front); front.to_csv(Q4 / "E14_COST_ACCURACY_FRONTIER.csv", index=False)
summary = {"schema": "uer.v1_2.e14_q4_products/1.0", "generated_at": rg.now_iso(), "n_pairs": 119, "n_components": int(pair["component"].nunique()),
           "n_model_registry_rows": int(len(registry)), "n_oof_rows": int(len(oof)), "n_block_ablation_rows": int(len(cons)), "n_model_information_rows": int(len(mi)), "n_grouped_rows": int(len(gg)), "n_cost_rows": int(len(front)),
           "oof_main_models_graph5": {fs + "|" + k: metrics(oof[(oof.feature_set == fs) & (oof.model == k)].y_true.to_numpy(), oof[(oof.feature_set == fs) & (oof.model == k)].y_pred.to_numpy()) for fs in FEATS for k in MODELS},
           "rank_reversal_graph5_vs_loso": rev, "new_core_hours": 0.0,
           "not_done": ["LEARNING_CURVES (train-size curves) not computed", "PHYSICAL_INFORMATION_VALUE.md narrative lives in docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md §16", "no L1/L2/L3/L4 block ablation possible for the 119 pairs (blocks unavailable)", "E09/E11/E12 parts not covered here"]}
(Q4 / "E14_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registry rows", len(registry), "| oof rows", len(oof), "| block rows", len(cons), "| MI rows", len(mi), "| grouped rows", len(gg), "| cost rows", len(front))
print(json.dumps(summary["oof_main_models_graph5"], ensure_ascii=False, indent=0)[:900])
print("rank reversal pairs:", rev[:12])
print(front[["option", "new_core_hours", "r2", "mae"]].to_string(index=False))
