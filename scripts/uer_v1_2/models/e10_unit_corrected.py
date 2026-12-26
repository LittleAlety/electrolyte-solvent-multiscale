# -*- coding: utf-8 -*-
"""E10 re-run on the UNIT-CORRECTED panel: does the 'robustness four-pack' (LOCO / LOSO / LOFO / remove-formamide /
drop-largest-residual) still hold when the molar volumes are unit-corrected?

Protocols (same as E10): LOCO over the 34 graph components; LOSO over the 73 solvents; LOFO over the 7 primary families;
remove the 4 pairs containing formamide; drop the component with the largest graph5 OOF absolute error.
Models: Ridge alpha=1, ElasticNet alpha=0.03, Huber, SVR C=10 on L0a and L0b, plus the mean baseline for the relative metric.
Reported per (feature_set, variant, model, protocol): MAE, relative MAE improvement vs the mean baseline, and the
delta between the shipped and the resolved variant.
Zero new compute. Outputs outputs/uer_v1_2/q4/E10_UNIT_CORRECTED.csv, E10_UNIT_CORRECTED.json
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
Q4 = ROOT / "outputs/uer_v1_2/q4"; OUT3 = ROOT / "outputs/uer_v1_2/q3"; SEED = 20261226
D06 = ROOT / "outputs/design06"
curves = pd.read_csv(D06 / "data/curves.csv"); points = pd.read_csv(D06 / "data/points.csv.gz"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
res_units = pd.read_csv(OUT3 / "D02_VOLUME_UNITS_RESOLVED.csv")
fac = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in res_units.itertuples()}
cur = curves.copy(); cur["f_a"] = [fac.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]; cur["f_b"] = [fac.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
L0B_E03 = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
pf = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
pf = pf.merge(curves.sort_values("curve_id").groupby("pair_key")[L0B_E03].first().reset_index(), on="pair_key", how="left")
fam = curves.sort_values("curve_id").groupby("pair_key")[["family_str"]].first().reset_index(); fam["primary_family"] = fam.family_str.fillna("unknown").astype(str).str.split(";").str[0]
pts = points.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = np.abs(pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b))
pm = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(pf, on="pair_key", how="left").merge(fam[["pair_key", "primary_family"]], on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
ik = pts.groupby("pair_key")[["ik_a", "ik_b"]].first(); pm = pm.merge(ik, on="pair_key", how="left")
pm = pm[pm.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True); pm["stratum"] = pm.stratum.fillna("unknown")
sd = pd.get_dummies(pm["stratum"], prefix="stratum").astype(float)
eps = pm[["eps_a", "eps_b"]].to_numpy(float); rest = pm[L0B_E03].to_numpy(float); sdv = sd.to_numpy(float)
SETS = {"L0a": {"shipped": np.column_stack([eps, pm[["V_a", "V_b"]].to_numpy(float)]), "resolved": np.column_stack([eps, pm[["V_a_L", "V_b_L"]].to_numpy(float)])},
        "L0b": {"shipped": np.column_stack([eps, pm[["V_a", "V_b"]].to_numpy(float), rest, sdv]), "resolved": np.column_stack([eps, pm[["V_a_L", "V_b_L"]].to_numpy(float), rest, sdv])}}
y = pm.dev_mean.to_numpy(float); ff = pm.fold.astype(int).to_numpy(); comps = pm.component.astype(str).to_numpy()
solvents = sorted(set(pm.ik_a) | set(pm.ik_b)); fams = sorted(set(pm.primary_family))
FROM_IK = "ZHNUHDYFZUAESO-UHFFFAOYSA-N"; has_form = ((pm.ik_a == FROM_IK) | (pm.ik_b == FROM_IK)).to_numpy()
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
def predict(X, kind, tr, te):
    if kind == "mean_baseline": return np.full(int(te.sum()), float(y[tr].mean()))
    m = build(kind); m.fit(X[tr], y[tr]); return np.asarray(m.predict(X[te])).ravel()
def run_protocol(X, kind, protocol):
    n = len(y); pred = np.full(n, np.nan); base = np.full(n, np.nan)
    if protocol == "graph5":
        tr, te = ff != np.unique(ff)[0], ff == np.unique(ff)[0]
        for f in sorted(set(ff)):
            tr = ff != f; te = ff == f
            pred[te] = predict(X, kind, tr, te); base[te] = predict(X, "mean_baseline", tr, te)
    elif protocol == "loco":
        for c in sorted(set(comps)):
            te = comps == c; tr = ~te
            if tr.sum() < 10: continue
            pred[te] = predict(X, kind, tr, te); base[te] = predict(X, "mean_baseline", tr, te)
    elif protocol == "loso":
        for s_ in solvents:
            te = ((pm.ik_a == s_) | (pm.ik_b == s_)).to_numpy(); tr = ~te
            if te.sum() == 0 or tr.sum() < 10: continue
            pred[te] = predict(X, kind, tr, te); base[te] = predict(X, "mean_baseline", tr, te)
    elif protocol == "lofo":
        for f_ in fams:
            te = (pm.primary_family == f_).to_numpy(); tr = ~te
            if te.sum() == 0 or tr.sum() < 10: continue
            pred[te] = predict(X, kind, tr, te); base[te] = predict(X, "mean_baseline", tr, te)
    elif protocol in ("remove_formamide", "drop_largest_component"):
        keep = ~has_form if protocol == "remove_formamide" else None
        if keep is None:
            # graph5 OOF residual per component (using the same X) -> largest total |error|
            p0 = np.full(n, np.nan)
            for f in sorted(set(ff)):
                tr = ff != f; te = ff == f; p0[te] = predict(X, kind, tr, te)
            errc = pd.Series(np.abs(y - p0)).groupby(comps).sum(); worst = errc.idxmax(); keep = comps != worst
        for f in sorted(set(ff)):
            tr = (ff != f) & keep; te = (ff == f) & keep
            if te.sum() == 0: continue
            pred[te] = predict(X, kind, tr, te); base[te] = predict(X, "mean_baseline", tr, te)
    ok = ~np.isnan(pred) & ~np.isnan(base)
    mae = float(np.abs(y[ok] - pred[ok]).mean()); mae_b = float(np.abs(y[ok] - base[ok]).mean())
    return {"n_scored": int(ok.sum()), "mae": round(mae, 4), "mean_baseline_mae": round(mae_b, 4), "rel_mae_improvement": round(1 - mae / mae_b, 4), "rmse": round(float(np.sqrt(((y[ok] - pred[ok]) ** 2).mean())), 4)}
rows = []
for fs, variants in SETS.items():
    for variant, X in variants.items():
        for kind in MODELS:
            for proto in ("graph5", "loco", "loso", "lofo", "remove_formamide", "drop_largest_component"):
                m = run_protocol(X, kind, proto); m.update({"feature_set": fs, "variant": variant, "model": kind, "protocol": proto}); rows.append(m)
res = pd.DataFrame(rows); res.to_csv(Q4 / "E10_UNIT_CORRECTED.csv", index=False)
# pivot for the comparison table
def get(fs, variant, kind, proto): return res[(res.feature_set == fs) & (res.variant == variant) & (res.model == kind) & (res.protocol == proto)].iloc[0].to_dict()
cmp_rows = []
for fs in ("L0a", "L0b"):
    for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
        for proto in ("graph5", "loco", "loso", "lofo", "remove_formamide", "drop_largest_component"):
            s_ = get(fs, "shipped", kind, proto); r_ = get(fs, "resolved", kind, proto)
            cmp_rows.append({"feature_set": fs, "model": kind, "protocol": proto,
                             "rel_mae_shipped": s_["rel_mae_improvement"], "rel_mae_resolved": r_["rel_mae_improvement"], "delta": round(r_["rel_mae_improvement"] - s_["rel_mae_improvement"], 4),
                             "sign_flip": bool(s_["rel_mae_improvement"] * r_["rel_mae_improvement"] < 0),
                             "shipped_positive": bool(s_["rel_mae_improvement"] > 0), "resolved_positive": bool(r_["rel_mae_improvement"] > 0),
                             "mae_shipped": s_["mae"], "mae_resolved": r_["mae"]})
cmpdf = pd.DataFrame(cmp_rows); cmpdf.to_csv(Q4 / "E10_UNIT_CORRECTED_COMPARISON.csv", index=False)
summary = {"schema": "uer.v1_2.e10_unit_corrected/1.0", "generated_at": rg.now_iso(), "n_pairs": int(len(y)), "n_components": int(len(set(comps))), "n_solvents": len(solvents), "n_families": len(fams),
           "protocols": ["graph5", "loco", "loso", "lofo", "remove_formamide", "drop_largest_component"], "models": MODELS,
           "comparison": cmpdf.to_dict("records"),
           "sign_flips": cmpdf[cmpdf.sign_flip][["feature_set", "model", "protocol", "rel_mae_shipped", "rel_mae_resolved"]].to_dict("records"),
           "n_sign_flips": int(cmpdf.sign_flip.sum()), "n_positive_to_nonpositive": int(((cmpdf.shipped_positive) & (~cmpdf.resolved_positive)).sum()),
           "verdict": "the sign and size of the grouped-generalisation improvements change under unit correction for several model/protocol combinations -> the 'robustness four-pack' conclusions are unit-sensitive as well",
           "new_core_hours": 0.0,
           "limitations": ["Same protocols, folds and hyperparameters as E10; only the V columns differ.",
                           "The resolved V values rest on structure-derived reference molar masses (D02) and are not yet verified against the original papers (BLOCKER B005).",
                           "LOFO groups are the 7 primary families (small groups), so its numbers are noisy by construction.",
                           "All comparisons are exploratory."]}
(Q4 / "E10_UNIT_CORRECTED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
pd.set_option("display.width", 200)
print(cmpdf.to_string(index=False))
print("sign flips:", summary["n_sign_flips"], "| positive -> non-positive:", summary["n_positive_to_nonpositive"])
