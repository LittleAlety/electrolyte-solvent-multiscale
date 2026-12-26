# -*- coding: utf-8 -*-
"""E13 remaining (failure rate / coverage / cost) + formal GATE-4 check using the frozen acquisition thresholds:
  gate4_main_effect: relative MAE or RMSE improvement >= 0.10; 95% CI excludes zero; independent source or component
  extrapolation; single-component-removal reversal forbidden.
Models: the 7 main OOF models x 2 feature sets (L0a/L0b) from E14_OOF_PREDICTIONS.csv (graph5 folds). We add:
  * cluster bootstrap over the 34 graph components (B=2000) of the relative MAE and relative RMSE improvement vs mean baseline;
  * per-pair failure rate = fraction of pairs where the model's |error| exceeds the mean-baseline |error|;
    pairwise win rate; descriptive coverage = fraction of pairs with |error| <= 1.0 and <= mean-baseline MAE;
  * LOSO (leave-one-solvent-out, 73 solvents) and LOCO (34 components) relative improvement; LOFO/remove-formamide/drop-largest
    from E10_GROUPED_GENERALISATION.json; cost = 0.0 new core-h for all.
Zero new compute. Outputs outputs/uer_v1_2/q4/E13_FAILURE_COVERAGE_GATE4.csv, E13_FAILURE_COVERAGE_GATE4.json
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
Q4 = ROOT / "outputs/uer_v1_2/q4"; D06 = ROOT / "outputs/design06"; SEED = 20261226; B = 2000
oof = pd.read_csv(Q4 / "E14_OOF_PREDICTIONS.csv")
e13ci = pd.read_csv(Q4 / "E13_CLUSTER_BOOTSTRAP_CI.csv")
e10 = json.loads((Q4 / "E10_GROUPED_GENERALISATION.json").read_text(encoding="utf-8"))
MODELS = ["mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10", "random_forest", "extra_trees"]
FS = ["L0a_endpoints", "L0b_pure_component_extended"]
# design06 data for LOSO
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
L0A = ["eps_a", "eps_b", "V_a", "V_b"]; L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FE = {"L0a_endpoints": pair[L0A].to_numpy(float), "L0b_pure_component_extended": np.column_stack([pair[L0B].to_numpy(float), sd.to_numpy(float)])}
y = pair["dev_mean"].to_numpy(float); ik = pair["pair_key"].str.split("|"); pair["ik_a"] = ik.str[0]; pair["ik_b"] = ik.str[1]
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
    if kind == "random_forest": return make_pipeline(imp, sc, RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=SEED, n_jobs=1))
    if kind == "extra_trees": return make_pipeline(imp, sc, ExtraTreesRegressor(n_estimators=300, min_samples_leaf=2, random_state=SEED, n_jobs=1))
    raise KeyError(kind)
solvents = sorted(set(pair["ik_a"]) | set(pair["ik_b"]))
loso_pred = {}
for fs, X in FE.items():
    for kind in MODELS:
        pred = np.full(len(y), np.nan)
        for s in solvents:
            te = ((pair["ik_a"] == s) | (pair["ik_b"] == s)).to_numpy(); tr = ~te
            if te.sum() == 0 or tr.sum() < 10: continue
            if kind == "mean_baseline": pred[te] = y[tr].mean()
            else:
                mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        loso_pred[(fs, kind)] = pred
rng = np.random.default_rng(SEED)
comps = pair["component"].astype(str).to_numpy(); uniq = sorted(set(comps)); comp_idx = {c: np.where(comps == c)[0] for c in uniq}
# pre-draw bootstrap indices
boot_idx = []
for b in range(B):
    cs = rng.choice(uniq, size=len(uniq), replace=True)
    boot_idx.append(np.concatenate([comp_idx[c] for c in cs]))
rows = []
for fs in FS:
    sub = oof[oof.feature_set == fs]
    yy = pair["dev_mean"].to_numpy(float)
    pm = {k: np.zeros(len(yy)) for k in MODELS}
    for r in sub.itertuples():
        i = int(np.where(pair["pair_key"].to_numpy() == r.pair_key)[0][0]); pm[r.model][i] = r.y_pred
    em = np.abs(yy - pm["mean_baseline"])
    for kind in MODELS:
        p = pm[kind]; e = np.abs(yy - p)
        mae = float(e.mean()); rmse = float(np.sqrt((e ** 2).mean())); mae_m = float(em.mean()); rmse_m = float(np.sqrt((em ** 2).mean()))
        rel_mae = 1 - mae / mae_m; rel_rmse = 1 - rmse / rmse_m
        # cluster bootstrap of relative improvements
        rmae = []; rrmse = []
        for idx in boot_idx:
            a = float(e[idx].mean()); am = float(em[idx].mean()); rmae.append(1 - a / am)
            r2m = float(np.sqrt((e[idx] ** 2).mean())); r2mm = float(np.sqrt((em[idx] ** 2).mean())); rrmse.append(1 - r2m / r2mm)
        rmae = np.array(rmae); rrmse = np.array(rrmse)
        _ci_name = {"svr_C10": "svr_rbf_C10"}.get(kind, kind)
        ci = e13ci[(e13ci.feature_set == fs) & (e13ci.model == _ci_name)]
        # LOSO
        pl = loso_pred[(fs, kind)]; el = np.abs(yy - pl); elm = np.abs(yy - loso_pred[(fs, "mean_baseline")])
        msk = ~np.isnan(el) & ~np.isnan(elm)
        rel_mae_loso = 1 - float(el[msk].mean()) / float(elm[msk].mean()); rel_rmse_loso = 1 - float(np.sqrt((el[msk] ** 2).mean())) / float(np.sqrt((elm[msk] ** 2).mean()))
        # LOCO / LOFO / sensitivities from E10
        def rel_from(e10key, proto):
            d = e10[e10key].get(fs + "|" + kind); dm = e10[e10key].get(fs + "|mean_baseline")
            if not d or not dm: return None, None
            return round(1 - d["mae"] / dm["mae"], 4), round(1 - d["rmse"] / dm["rmse"], 4) if "rmse" in d and "rmse" in dm else None
        rel_loco_mae, rel_loco_rmse = rel_from("leave_one_component_out", "loco")
        rel_lofo_mae, _ = rel_from("leave_one_family_out", "lofo")
        rel_rmform_mae, _ = rel_from("sensitivity_remove_formamide", "rm")
        rel_drop_mae, _ = rel_from("sensitivity_drop_largest_residual_component", "dl")
        win = float((e < em).mean()); tie = float((e == em).mean()); fail = float((e > em).mean())
        cov10 = float((e <= 1.0).mean()); covmb = float((e <= mae_m).mean())
        C1 = max(rel_mae, rel_rmse) >= 0.10
        own_ci_excl = bool(np.quantile(rmae, 0.025) > 0 or np.quantile(rrmse, 0.025) > 0)
        e13_ci_excl = bool(len(ci) and float(ci.delta_mae_ci95_high.iloc[0]) < 0)
        # conservative conjunction: the pre-existing E13 absolute-delta-MAE cluster bootstrap AND our relative-improvement bootstrap must both exclude zero
        C2 = bool(own_ci_excl and e13_ci_excl)
        C3 = (rel_loco_mae is not None and rel_loco_mae >= 0.10) and (rel_mae_loso >= 0.10) and (rel_lofo_mae is not None and rel_lofo_mae >= 0.10)
        C4 = (rel_rmform_mae is not None and rel_rmform_mae >= 0.10) and (rel_drop_mae is not None and rel_drop_mae >= 0.10)
        rows.append({"feature_set": fs, "model": kind, "mae": round(mae, 4), "rmse": round(rmse, 4), "mean_baseline_mae": round(mae_m, 4), "mean_baseline_rmse": round(rmse_m, 4),
                     "rel_mae_improvement": round(rel_mae, 4), "rel_rmse_improvement": round(rel_rmse, 4),
                     "rel_mae_impr_ci95_low": round(float(np.quantile(rmae, 0.025)), 4), "rel_mae_impr_ci95_high": round(float(np.quantile(rmae, 0.975)), 4),
                     "rel_rmse_impr_ci95_low": round(float(np.quantile(rrmse, 0.025)), 4), "rel_rmse_impr_ci95_high": round(float(np.quantile(rrmse, 0.975)), 4),
                     "e13_delta_mae_ci95_low": (float(ci.delta_mae_ci95_low.iloc[0]) if len(ci) else None), "e13_delta_mae_ci95_high": (float(ci.delta_mae_ci95_high.iloc[0]) if len(ci) else None),
                     "pairwise_win_rate_vs_mean_baseline": round(win, 4), "pairwise_tie_rate": round(tie, 4), "pairwise_failure_rate_worse_than_mean_baseline": round(fail, 4),
                     "coverage_abs_error_le_1.0": round(cov10, 4), "coverage_abs_error_le_mean_baseline_MAE": round(covmb, 4),
                     "loso_rel_mae_improvement": round(rel_mae_loso, 4), "loso_rel_rmse_improvement": round(rel_rmse_loso, 4),
                     "loco_rel_mae_improvement": rel_loco_mae, "loco_rel_rmse_improvement": rel_loco_rmse, "lofo_rel_mae_improvement": rel_lofo_mae,
                     "remove_formamide_rel_mae_improvement": rel_rmform_mae, "drop_largest_residual_rel_mae_improvement": rel_drop_mae,
                     "C1_effect_size_ge_10pct": bool(C1), "own_bootstrap_rel_improvement_CI_excludes_zero": own_ci_excl, "e13_delta_mae_bootstrap_CI_excludes_zero": e13_ci_excl, "C2_bootstrap_CI_excludes_zero_conservative_AND": C2, "C3_component_extrapolation_LOCO_LOSO_LOFO_ge_10pct": bool(C3), "C4_single_component_removal_no_reversal_ge_10pct": bool(C4),
                     "GATE4_PASS": bool(C1 and C2 and C3 and C4), "new_core_hours": 0.0})
res = pd.DataFrame(rows); res.to_csv(Q4 / "E13_FAILURE_COVERAGE_GATE4.csv", index=False)
summary = {"schema": "uer.v1_2.e13_failure_coverage_gate4/1.0", "generated_at": rg.now_iso(), "seed": SEED, "B": B, "n_components": len(uniq), "n_pairs": int(len(yy)),
           "frozen_thresholds": {"source": "configs/uer_v1_2/acquisition.yaml gate4_main_effect (frozen round 12)", "relative_MAE_or_RMSE_improvement_min": 0.10, "ci95_excludes_zero": True, "independent_source_or_component_extrapolation": True, "single_component_removal_reversal_forbidden": True},
           "operationalisation": {"C1": "max(rel MAE improvement, rel RMSE improvement vs mean baseline OOF) >= 0.10", "C2": "CONSERVATIVE CONJUNCTION: (a) E13 absolute delta-MAE cluster bootstrap (34 components, B=2000) 95% CI upper bound < 0, AND (b) this script's relative-improvement cluster bootstrap 95% CI lower bound > 0 for rel MAE or rel RMSE. NOTE: the two bootstrap implementations disagree for L0a/L0b huber and L0a SVR (own relative CI excludes zero, E13 absolute delta-MAE CI includes zero) -> conservative AND used; the disagreement is recorded as a limitation.",
                                   "C3": "rel MAE improvement >= 0.10 under LOCO (34 components), LOSO (73 solvents) and LOFO (7 primary families)", "C4": "rel MAE improvement >= 0.10 after removing the 4 formamide-containing pairs and after removing the largest-residual component (8 pairs)"},
           "models_passing_GATE4": [r["feature_set"] + "|" + r["model"] for r in rows if r["GATE4_PASS"]], "n_models_evaluated": len(rows),
           "per_model": rows, "new_core_hours": 0.0, "bootstrap_disagreement": "own relative-improvement bootstrap CI excludes zero for L0a huber (rel MAE CI [0.0903,0.3932]), L0b huber (rel RMSE CI lower >0) and L0a/L0b SVR, while the pre-existing E13 absolute delta-MAE CI includes zero for all of them (e.g. L0a huber delta MAE -0.3092 CI [-1.0397,0.4101]); conservative AND used so none passes C2",
           "limitations": ["This is an EXPLORATORY application of the frozen GATE-4 thresholds to the 119-pair design06 panel; it is not a confirmatory test (no independent source; all data already used for model development).",
                           "C3 operationalises 'independent source or component extrapolation' as grouped component/solvent/family extrapolation only; no independent external source evaluation exists for these models (NMA+DMA lacks molar volumes).",
                           "C4 operationalises 'single-component removal reversal forbidden' as retention of >=10% relative MAE improvement after the two E10 removals; other single components were not tested one by one.",
                           "Coverage tolerances (|error| <= 1.0 and <= mean-baseline MAE) are descriptive, not frozen thresholds; pairwise failure = model |error| > mean-baseline |error| on the same pair.",
                           "Cost: all evaluated models use 0.0 new core-h (existing data/compute); this does not value the historical cost of the features."]}
(Q4 / "E13_FAILURE_COVERAGE_GATE4.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("models passing GATE4:", summary["models_passing_GATE4"])
print(res[["feature_set", "model", "rel_mae_improvement", "rel_rmse_improvement", "rel_mae_impr_ci95_low", "rel_mae_impr_ci95_high", "pairwise_win_rate_vs_mean_baseline", "pairwise_failure_rate_worse_than_mean_baseline", "coverage_abs_error_le_1.0", "loso_rel_mae_improvement", "loco_rel_mae_improvement", "lofo_rel_mae_improvement", "remove_formamide_rel_mae_improvement", "drop_largest_residual_rel_mae_improvement", "C1_effect_size_ge_10pct", "C2_bootstrap_CI_excludes_zero_conservative_AND", "C3_component_extrapolation_LOCO_LOSO_LOFO_ge_10pct", "C4_single_component_removal_no_reversal_ge_10pct", "GATE4_PASS"]].to_string(index=False))
