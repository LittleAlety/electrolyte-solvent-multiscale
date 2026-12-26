# -*- coding: utf-8 -*-
"""E13 remaining (part): worst-family / worst-stratum performance of the main OOF models on the 119-pair design06 panel
(graph5 folds). Groups: pair stratum (protic/aprotic/water) and primary family (first token of family_str).
Zero new compute. Outputs outputs/uer_v1_2/q4/E13_WORST_FAMILY.csv, E13_WORST_FAMILY.json"""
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
assert len(pair) == 119
pair["primary_family"] = pair["family_str"].str.split(";").str[0]
L0A = ["eps_a", "eps_b", "V_a", "V_b"]
L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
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
    if kind == "mean_baseline": return None
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    if kind == "svr_C10": return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
    raise KeyError(kind)
MODELS = ["mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"]
oof = {}
for fs, X in FEATS.items():
    for kind in MODELS:
        pred = np.full(len(y), np.nan)
        for f in sorted(set(folds_arr)):
            tr = folds_arr != f; te = folds_arr == f
            if kind == "mean_baseline": pred[te] = y[tr].mean()
            else:
                mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
        oof[(fs, kind)] = pred

def metric(yy, pp):
    return {"n": int(len(yy)), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4),
            "r2": (round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4) if len(yy) > 1 and ((yy - yy.mean()) ** 2).sum() > 0 else None)}
rows = []
for group_col in ("stratum", "primary_family"):
    for gval, idx in pair.groupby(group_col).groups.items():
        idx = np.array(list(idx)); yy = y[idx]
        for (fs, kind), pred in oof.items():
            m = metric(yy, pred[idx]); m.update({"grouping": group_col, "group": gval, "feature_set": fs, "model": kind}); rows.append(m)
res = pd.DataFrame(rows); res.to_csv(OUT / "E13_WORST_FAMILY.csv", index=False)
# worst stratum/family per model (by MAE)
summary = {"schema": "uer.v1_2.e13_worst_family/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(pair)),
           "stratum_counts": pair["stratum"].value_counts().to_dict(), "primary_family_counts": pair["primary_family"].value_counts().to_dict(),
           "worst_by_model": {}, "new_core_hours": 0.0,
           "limitations": ["Groups are small (primary family counts; water stratum n is tiny) -> per-group R2 can be undefined/very noisy; MAE is the more stable summary.",
                           "Grouping uses pair-level primary family (first token of family_str from curves.csv) and pair stratum; it is descriptive, not a pre-registered worst-family gate.",
                           "Failure-rate/coverage/cost parts of E13 still not done."]}
for (fs, kind), pred in oof.items():
    sub = res[(res.feature_set == fs) & (res.model == kind) & (res.grouping == "primary_family")].sort_values("mae", ascending=False)
    ws = res[(res.feature_set == fs) & (res.model == kind) & (res.grouping == "stratum")].sort_values("mae", ascending=False)
    summary["worst_by_model"][fs + "|" + kind] = {"worst_family_by_mae": {"family": sub.iloc[0]["group"], "n": int(sub.iloc[0]["n"]), "mae": float(sub.iloc[0]["mae"]), "r2": sub.iloc[0]["r2"]},
                                                  "worst_stratum_by_mae": {"stratum": ws.iloc[0]["group"], "n": int(ws.iloc[0]["n"]), "mae": float(ws.iloc[0]["mae"]), "r2": ws.iloc[0]["r2"]}}
(OUT / "E13_WORST_FAMILY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("stratum", summary["stratum_counts"]); print("primary_family", summary["primary_family_counts"])
piv = res[(res.grouping == "primary_family") & (res.feature_set == "L0b_pure_component_extended")].pivot_table(index="group", columns="model", values="mae")
print("MAE by primary family (L0b):"); print(piv.round(4).to_string())
print("worst_by_model sample:", json.dumps(summary["worst_by_model"]["L0b_pure_component_extended|elasticnet_a0.03"], ensure_ascii=False))
print(json.dumps(summary["worst_by_model"]["L0b_pure_component_extended|huber"], ensure_ascii=False))
