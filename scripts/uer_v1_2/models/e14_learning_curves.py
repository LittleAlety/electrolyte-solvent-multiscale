# -*- coding: utf-8 -*-
"""E14/E12 (partial): learning curves on the 119-pair design06 panel. For each pre-registered graph5 fold, train on a random
subsample (fraction f of the training-fold pairs; 20 seeds), evaluate on the held-out fold; pool OOF predictions over folds and
report R2/MAE/RMSE per (feature_set, model, fraction) as mean +/- SD over seeds (and the full-data point). Zero new compute.
Models: mean_baseline, ridge_a1, elasticnet_a0.03, huber, svr_C10 on L0a/L0b. Outputs outputs/uer_v1_2/q4/E14_LEARNING_CURVES.csv,
E14_LEARNING_CURVES.json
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
Q4 = ROOT / "outputs/uer_v1_2/q4"; SEED = 20261226
D06 = ROOT / "outputs/design06"
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
L0A = ["eps_a", "eps_b", "V_a", "V_b"]; L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FEATS = {"L0a_endpoints": pair[L0A].to_numpy(float), "L0b_pure_component_extended": np.column_stack([pair[L0B].to_numpy(float), sd.to_numpy(float)])}
y = pair["dev_mean"].to_numpy(float); folds_arr = pair["fold"].astype(int).to_numpy()
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    if kind == "svr_C10": return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
    raise KeyError(kind)
MODELS = ["mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"]
FRACS = [0.2, 0.4, 0.6, 0.8, 1.0]; NSEEDS = 20
def metrics(yy, pp):
    return {"r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4)}
rows = []
for fs, X in FEATS.items():
    for kind in MODELS:
        for frac in FRACS:
            nseeds = 1 if frac == 1.0 else NSEEDS
            r2s = []; maes = []; rmses = []
            for s in range(nseeds):
                rng = np.random.default_rng(SEED + 1000 * s + int(frac * 100))
                pred = np.full(len(y), np.nan)
                for f in sorted(set(folds_arr)):
                    tr_all = np.where(folds_arr != f)[0]; te = folds_arr == f
                    n_tr = max(4, int(round(frac * len(tr_all))))
                    tr = np.sort(rng.choice(tr_all, size=min(n_tr, len(tr_all)), replace=False))
                    if kind == "mean_baseline": pred[te] = y[tr].mean()
                    else:
                        mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
                m = metrics(y, pred); r2s.append(m["r2"]); maes.append(m["mae"]); rmses.append(m["rmse"])
            rows.append({"feature_set": fs, "model": kind, "train_fraction": frac, "n_train_pairs_per_fold_approx": int(round(frac * 0.8 * len(y))), "n_seeds": nseeds,
                         "r2_mean": round(float(np.mean(r2s)), 4), "r2_sd": round(float(np.std(r2s, ddof=1)), 4) if nseeds > 1 else 0.0, "r2_min": round(float(np.min(r2s)), 4), "r2_max": round(float(np.max(r2s)), 4),
                         "mae_mean": round(float(np.mean(maes)), 4), "mae_sd": round(float(np.std(maes, ddof=1)), 4) if nseeds > 1 else 0.0,
                         "rmse_mean": round(float(np.mean(rmses)), 4), "rmse_sd": round(float(np.std(rmses, ddof=1)), 4) if nseeds > 1 else 0.0})
lc = pd.DataFrame(rows); lc.to_csv(Q4 / "E14_LEARNING_CURVES.csv", index=False)
summary = {"schema": "uer.v1_2.e14_learning_curves/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(y)), "n_components": int(pair["component"].nunique()) if "component" in pair.columns else None,
           "train_fractions": FRACS, "n_seeds": NSEEDS, "note": "training subsampling is uniform over pairs within the 4 training folds (not grouped by component); the full-data point (fraction 1.0) is deterministic and equals the E14 OOF metrics",
           "curves": {fs + "|" + k: {str(r["train_fraction"]): {"r2_mean": r["r2_mean"], "r2_sd": r["r2_sd"], "mae_mean": r["mae_mean"], "mae_sd": r["mae_sd"]} for r in lc[(lc.feature_set == fs) & (lc.model == k)].to_dict("records")} for fs in FEATS for k in MODELS},
           "new_core_hours": 0.0,
           "limitations": ["Learning curves are for the L0 feature sets only; no curves for structure representations or electronic blocks.",
                           "Subsampling is random at pair level within training folds (can split a component's pairs across train), so the curve mixes 'more pairs' with 'more components'.",
                           "20 seeds per fraction (fraction 1.0 deterministic); small training sizes (<30 pairs) show large seed variance; R2 of pooled OOF predictions."]}
(Q4 / "E14_LEARNING_CURVES.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
piv = lc.pivot_table(index=["feature_set", "model"], columns="train_fraction", values="r2_mean")
print(piv.round(3).to_string())
print("MAE:"); print(lc.pivot_table(index=["feature_set", "model"], columns="train_fraction", values="mae_mean").round(3).to_string())
