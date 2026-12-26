# -*- coding: utf-8 -*-
"""E10 (partial): grouped generalisation on the 119-pair design06 panel for the main models (mean baseline, Ridge a1,
ElasticNet 0.03, Huber, SVR C=10 on L0a/L0b):
  * leave-one-component-out (LOCO): hold out each of the 34 graph components;
  * leave-one-primary-family-out (LOFO): hold out each primary family (n>=4 groups);
  * leave-one-stratum-out: hold out water (3 pairs), aprotic (27), protic (89);
  * remove-formamide: drop all pairs containing formamide and recompute graph5 OOF metrics;
  * drop-largest-residual-component: remove the single component with largest total |error| and recompute.
Zero new compute. Outputs outputs/uer_v1_2/q4/E10_GROUPED_GENERALISATION.csv, E10_GROUPED_GENERALISATION.json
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
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum", "family_str"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair["family_str"] = pair["family_str"].fillna("unknown")
pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
pair["primary_family"] = pair["family_str"].str.split(";").str[0]
pair["ik_a"] = pair["pair_key"].str.split("|").str[0]; pair["ik_b"] = pair["pair_key"].str.split("|").str[1]
L0A = ["eps_a", "eps_b", "V_a", "V_b"]
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FEATS = {"L0a_endpoints": pair[L0A].to_numpy(float), "L0b_pure_component_extended": np.column_stack([pair[L0B].to_numpy(float), sd.to_numpy(float)])}
y = pair["dev_mean"].to_numpy(float); folds_arr = pair["fold"].astype(int).to_numpy(); comps = pair["component"].astype(str).to_numpy()
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "mean_baseline": return None
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    if kind == "svr_C10": return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
    raise KeyError(kind)
MODELS = ["mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"]
def metrics(yy, pp):
    if len(yy) < 2 or ((yy - yy.mean()) ** 2).sum() == 0:
        return {"n": int(len(yy)), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4), "r2": None}
    return {"n": int(len(yy)), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4),
            "r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4)}
def oof_by_group(X, kind, groups):
    pred = np.full(len(y), np.nan); scored = np.zeros(len(y), bool)
    for g in sorted(set(groups)):
        te = groups == g; tr = ~te
        if tr.sum() < 10 or te.sum() == 0: continue
        if kind == "mean_baseline": pred[te] = y[tr].mean()
        else:
            mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        scored[te] = True
    return pred, scored
rows = []
groupings = {"component": comps, "primary_family": pair["primary_family"].to_numpy(), "stratum": pair["stratum"].to_numpy()}
for fs, X in FEATS.items():
    for kind in MODELS:
        for gname, garr in groupings.items():
            pred, scored = oof_by_group(X, kind, garr)
            m = metrics(y[scored], pred[scored]); m.update({"feature_set": fs, "model": kind, "grouping": gname, "protocol": "leave_one_group_out", "n_groups_scored": int(len(set(garr[scored]))), "n_total": len(y)})
            rows.append(m)
# graph5 baseline for reference (same computation as E03/E13)
for fs, X in FEATS.items():
    for kind in MODELS:
        pred = np.full(len(y), np.nan)
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            if kind == "mean_baseline": pred[te] = y[tr].mean()
            else:
                mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        m = metrics(y, pred); m.update({"feature_set": fs, "model": kind, "grouping": "pre_registered_graph5", "protocol": "reference", "n_groups_scored": 5, "n_total": len(y)}); rows.append(m)
        if fs == "L0a_endpoints" and kind in ("ridge_a1", "elasticnet_a0.03", "huber"):
            pass
# sensitivity: remove formamide-containing pairs (formamide SMILES NC=O -> InChIKey AYFVYJQAPQTCCC-GBXIJSLDSA-N)
FROM_IK = "ZHNUHDYFZUAESO-UHFFFAOYSA-N"  # formamide (RDKit InChIKey of NC=O; verified present in design06)
has_form = (pair["ik_a"] == FROM_IK) | (pair["ik_b"] == FROM_IK)
print("pairs containing formamide:", int(has_form.sum()))
sens = []
for fs, X in FEATS.items():
    for kind in MODELS:
        for tag, mask_drop in (("remove_formamide", has_form.to_numpy()), ("drop_largest_residual_component", None)):
            if mask_drop is None:
                # determine largest-residual component from the graph5 OOF predictions
                pred = np.full(len(y), np.nan)
                for f in sorted(set(folds_arr)):
                    tr = folds_arr != f; te = folds_arr == f
                    if kind == "mean_baseline": pred[te] = y[tr].mean()
                    else:
                        mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
                err = pd.Series(np.abs(y - pred)).groupby(comps).sum(); worst = err.idxmax()
                mask_drop = (comps == worst)
                note = f"dropped component {worst} (sum|err| {err.max():.3f})"
            else:
                note = "dropped pairs containing formamide"
            keep = ~mask_drop
            # recompute graph5 OOF only on the kept pairs: fit on kept training points (folds as defined)
            pred = np.full(len(y), np.nan)
            for f in sorted(set(folds_arr)):
                tr = (folds_arr != f) & keep; te = (folds_arr == f) & keep
                if te.sum() == 0: continue
                if kind == "mean_baseline": pred[te] = y[tr].mean()
                else:
                    mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
            m = metrics(y[keep], pred[keep]); m.update({"feature_set": fs, "model": kind, "grouping": "sensitivity", "protocol": tag, "n_total": int(keep.sum()), "note": note}); rows.append(m)
res = pd.DataFrame(rows); res.to_csv(OUT / "E10_GROUPED_GENERALISATION.csv", index=False)
def get(fs, kind, grouping, protocol):
    r = res[(res.feature_set == fs) & (res.model == kind) & (res.grouping == grouping) & (res.protocol == protocol)]
    return r.iloc[0].to_dict() if len(r) else None
summary = {"schema": "uer.v1_2.e10_grouped/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(y)),
           "n_components": int(len(set(comps))), "n_primary_families": int(pair["primary_family"].nunique()), "n_formamide_pairs": int(has_form.sum()),
           "formamide_inchikey": FROM_IK,
           "reference_graph5": {fs + "|" + k: {kk: get(fs, k, "pre_registered_graph5", "reference")[kk] for kk in ("r2", "mae", "rmse")} for fs in FEATS for k in MODELS},
           "leave_one_component_out": {fs + "|" + k: {kk: get(fs, k, "component", "leave_one_group_out")[kk] for kk in ("r2", "mae", "rmse", "n_groups_scored")} for fs in FEATS for k in MODELS},
           "leave_one_family_out": {fs + "|" + k: {kk: get(fs, k, "primary_family", "leave_one_group_out")[kk] for kk in ("r2", "mae", "rmse", "n_groups_scored")} for fs in FEATS for k in MODELS},
           "leave_one_stratum_out": {fs + "|" + k: {kk: get(fs, k, "stratum", "leave_one_group_out")[kk] for kk in ("r2", "mae", "rmse", "n_groups_scored")} for fs in FEATS for k in MODELS},
           "sensitivity_remove_formamide": {fs + "|" + k: {kk: get(fs, k, "sensitivity", "remove_formamide")[kk] for kk in ("r2", "mae", "n_total")} for fs in FEATS for k in MODELS},
           "sensitivity_drop_largest_residual_component": {fs + "|" + k: {kk: get(fs, k, "sensitivity", "drop_largest_residual_component")[kk] for kk in ("r2", "mae", "n_total")} for fs in FEATS for k in MODELS},
           "new_core_hours": 0.0,
           "limitations": ["LOCO/LOFO/stratum-out hold out whole graph components (or families/strata) but the model still sees many structurally related pairs -> grouped extrapolation, not independent-source validation.",
                           "Small groups (e.g., water n=3) give unstable R2; MAE is reported too.",
                           "The 'remove formamide' sensitivity drops 5 pairs (?) and re-fits on the remaining folds; the drop-largest-component sensitivity re-fits after removing the component with the largest graph5 OOF total absolute error.",
                           "Only L0 features; L1/L2/L3 blocks are not present for these 119 pairs (coverage L1 9/124, L2 4/124)."]}
(OUT / "E10_GROUPED_GENERALISATION.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for gname in ("leave_one_component_out", "leave_one_family_out", "leave_one_stratum_out"):
    print("==", gname)
    print(pd.DataFrame(summary[gname]).T[["r2", "mae", "n_groups_scored"]].round(3).to_string())
print("== sensitivity remove_formamide"); print(pd.DataFrame(summary["sensitivity_remove_formamide"]).T[["r2", "mae", "n_total"]].round(3).to_string())
print("== sensitivity drop_largest_residual_component"); print(pd.DataFrame(summary["sensitivity_drop_largest_residual_component"]).T[["r2", "mae", "n_total"]].round(3).to_string())
