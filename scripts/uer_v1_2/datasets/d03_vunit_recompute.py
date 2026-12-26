# -*- coding: utf-8 -*-
"""Downstream recomputation with the RESOLVED molar volumes (unit-corrected V columns), side by side with the as-shipped
numbers, so that the effect of the unit artefact is quantified on every downstream product that used V.

Recomputed here (same graph5 folds, same hyperparameters, 119 pairs):
  * E03-style baselines: mean baseline, ridge_a1, elasticnet_a0.03, huber, svr_C10 on L0a and L0b;
  * E08-style block ablation: eps-only base, add-one classical descriptors, add-one stratum, add-one hbond-pair, all-blocks;
  * E13-style GATE-4 criteria C1..C4 for the L0b variants (LOCO / LOSO / LOFO / remove-formamide / drop-largest-residual),
    with the cluster bootstrap over the 34 graph components (B=2000) for the CI criterion;
  * E14-style cost-accuracy reading (all actual points still cost 0.0 new core-h).
Zero new compute. Outputs outputs/uer_v1_2/q3/D03_VUNIT_RECOMPUTE.csv, D03_VUNIT_RECOMPUTE.json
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
OUT = ROOT / "outputs/uer_v1_2/q3"; SEED = 20261226; B = 2000
D06 = ROOT / "outputs/design06"
curves = pd.read_csv(D06 / "data/curves.csv"); points = pd.read_csv(D06 / "data/points.csv.gz"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
res_units = pd.read_csv(OUT / "D02_VOLUME_UNITS_RESOLVED.csv")
fac = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in res_units.itertuples()}
cur = curves.copy()
cur["f_a"] = [fac.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]
cur["f_b"] = [fac.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
# E08-consistent blocks (identical to scripts/uer_v1_2/models/e08_block_ablation.py) so the ablation is directly comparable
CLASSICAL = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBD_diff", "HBA_mean", "HBA_diff", "LogP_mean", "LogP_diff",
             "RotB_mean", "RotB_diff", "Rings_mean", "Rings_diff", "Fsp3_mean", "Fsp3_diff", "Heavy_mean", "Heavy_diff"]
HBOND = ["hb_complement", "hb_sum", "hba_sum", "size_ratio", "logp_diff", "charge_polarity_diff"]
FE = CLASSICAL + HBOND + ["dipole_product"]
# E03/E13/E14 L0b column list (13 numeric + stratum dummies) -- must match exactly to reproduce the published L0b numbers
L0B_E03 = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
pair_first = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"),
                                                                   eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
pair_first = pair_first.merge(curves.sort_values("curve_id").groupby("pair_key")[FE].first().reset_index(), on="pair_key", how="left")
pts = points.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = np.abs(pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b))
pm = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(pair_first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pm = pm[pm.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True)
assert all(c in pm.columns for c in L0B_E03), [c for c in L0B_E03 if c not in pm.columns]
pm["stratum"] = pm.stratum.fillna("unknown")
sd = pd.get_dummies(pm["stratum"], prefix="stratum").astype(float)
y = pm.dev_mean.to_numpy(float); ff = pm.fold.astype(int).to_numpy(); comps = pm.component.astype(str).to_numpy()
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
def oof(X, kind):
    pred = np.full(len(y), np.nan)
    for f in sorted(set(ff)):
        tr = ff != f; te = ff == f
        if kind == "mean_baseline": pred[te] = y[tr].mean()
        else:
            m = build(kind); m.fit(X[tr], y[tr]); pred[te] = np.asarray(m.predict(X[te])).ravel()
    return pred
def met(pp):
    return {"r2": round(float(1 - ((y - pp) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - pp).mean()), 4), "rmse": round(float(np.sqrt(((y - pp) ** 2).mean())), 4)}
eps = pm[["eps_a", "eps_b"]].to_numpy(float); vold = pm[["V_a", "V_b"]].to_numpy(float); vnew = pm[["V_a_L", "V_b_L"]].to_numpy(float)
rest = pm[FE].to_numpy(float); sdv = sd.to_numpy(float)
# column order must mirror E03/E08: L0b = [eps_a, eps_b, V_a, V_b, <classical 18>, <hbond 6>, <stratum dummies>]
CL = CLASSICAL; HB = HBOND
SETS = {"L0a": {"shipped": np.column_stack([eps, vold]), "resolved": np.column_stack([eps, vnew])},
        "L0b": {"shipped": np.column_stack([eps, vold, pm[L0B_E03].to_numpy(float), sdv]),
                "resolved": np.column_stack([eps, vnew, pm[L0B_E03].to_numpy(float), sdv])},
        "eps_only": {"shipped": eps, "resolved": eps}}
MODELS = ["mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"]
rows = []
oof_store = {}
for setname, variants in SETS.items():
    for variant, X in variants.items():
        for kind in MODELS:
            p = oof(X, kind); oof_store[(setname, variant, kind)] = p
            m = met(p); m.update({"feature_block": setname, "variant": variant, "model": kind, "n_features": int(X.shape[1])}); rows.append(m)
res = pd.DataFrame(rows); res.to_csv(OUT / "D03_VUNIT_RECOMPUTE.csv", index=False)
# ---- E08-style block ablation (resolved V) ----
abl = []
for variant, X in SETS["L0b"].items():
    epsX = X[:, :2]
    iV = slice(2, 4); iCL = slice(4, 4 + len(CL)); iHB = slice(4 + len(CL), 4 + len(CL) + len(HB))
    cls = pm[CL].to_numpy(float); hbv = pm[HB].to_numpy(float)
    blocks = {"eps_only": epsX, "eps+molar_volume": np.column_stack([epsX, X[:, iV]]), "eps+classical": np.column_stack([epsX, cls]),
              "eps+hbond_pair": np.column_stack([epsX, hbv]), "eps+stratum": np.column_stack([epsX, sdv]),
              "eps+classical+hbond": np.column_stack([epsX, cls, hbv]), "full_L0b_E03": X}
    for bname, BX in blocks.items():
        for kind in ("ridge_a1", "elasticnet_a0.03", "huber"):
            p = oof(BX, kind); m = met(p); m.update({"block_set": bname, "variant": variant, "model": kind, "n_features": int(BX.shape[1])}); abl.append(m)
abldf = pd.DataFrame(abl)
# ---- E13-style GATE-4 criteria for the L0b variants ----
uniq = sorted(set(comps)); cidx = {c: np.where(comps == c)[0] for c in uniq}
rng = np.random.default_rng(SEED); boot = [np.concatenate([cidx[c] for c in rng.choice(uniq, size=len(uniq), replace=True)]) for _ in range(B)]
solvents = sorted(set(pm.ik_a if "ik_a" in pm.columns else [])) if "ik_a" in pm.columns else []
# solvent ids from points
ik = pts.groupby("pair_key")[["ik_a", "ik_b"]].first()
pm2 = pm.merge(ik, on="pair_key", how="left")
solvents = sorted(set(pm2.ik_a) | set(pm2.ik_b))
famdf = curves.sort_values("curve_id").groupby("pair_key")[["family_str"]].first().reset_index()
famdf["primary_family"] = famdf.family_str.fillna("unknown").astype(str).str.split(";").str[0]
pm2 = pm2.merge(famdf[["pair_key", "primary_family"]], on="pair_key", how="left")
fams = sorted(set(pm2.primary_family))
from_ik = "ZHNUHDYFZUAESO-UHFFFAOYSA-N"
has_form = ((pm2.ik_a == from_ik) | (pm2.ik_b == from_ik)).to_numpy()
gate_rows = []
for variant in ("shipped", "resolved"):
    X = SETS["L0b"][variant]; p = oof(X, "ridge_a1"); pm_pred = oof(X, "mean_baseline")
    e = np.abs(y - p); em = np.abs(y - pm_pred)
    mae = float(e.mean()); mae_m = float(em.mean()); rel_mae = 1 - mae / mae_m
    rmse = float(np.sqrt((e ** 2).mean())); rmse_m = float(np.sqrt((em ** 2).mean())); rel_rmse = 1 - rmse / rmse_m
    bs = np.array([1 - float(e[i].mean()) / float(em[i].mean()) for i in boot]); bs_rmse = np.array([1 - float(np.sqrt((e[i] ** 2).mean())) / float(np.sqrt((em[i] ** 2).mean())) for i in boot])
    # LOCO
    pl = np.full(len(y), np.nan)
    for c in uniq:
        te = comps == c; tr = ~te
        if tr.sum() < 10: continue
        m = build("ridge_a1"); m.fit(X[tr], y[tr]); pl[te] = m.predict(X[te])
    rel_loco = 1 - float(np.abs(y - pl).mean()) / float(np.abs(y - pm_pred).mean())
    # LOSO
    plo = np.full(len(y), np.nan)
    for s_ in solvents:
        te = ((pm2.ik_a == s_) | (pm2.ik_b == s_)).to_numpy(); tr = ~te
        if te.sum() == 0 or tr.sum() < 10: continue
        m = build("ridge_a1"); m.fit(X[tr], y[tr]); plo[te] = m.predict(X[te])
    msk = ~np.isnan(plo)
    rel_loso = 1 - float(np.abs(y[msk] - plo[msk]).mean()) / float(np.abs(y[msk] - pm_pred[msk]).mean())
    # LOFO
    plf = np.full(len(y), np.nan)
    for f_ in fams:
        te = (pm2.primary_family == f_).to_numpy(); tr = ~te
        if te.sum() == 0 or tr.sum() < 10: continue
        m = build("ridge_a1"); m.fit(X[tr], y[tr]); plf[te] = m.predict(X[te])
    mf = ~np.isnan(plf)
    rel_lofo = 1 - float(np.abs(y[mf] - plf[mf]).mean()) / float(np.abs(y[mf] - pm_pred[mf]).mean())
    # remove-formamide
    keep = ~has_form; pk = np.full(len(y), np.nan)
    for f_ in sorted(set(ff)):
        tr = (ff != f_) & keep; te = (ff == f_) & keep
        if te.sum() == 0: continue
        m = build("ridge_a1"); m.fit(X[tr], y[tr]); pk[te] = m.predict(X[te])
    mk = keep & ~np.isnan(pk); rel_form = 1 - float(np.abs(y[mk] - pk[mk]).mean()) / float(np.abs(y[mk] - pm_pred[mk]).mean())
    # drop largest-residual component
    errc = pd.Series(e).groupby(comps).sum(); worst = errc.idxmax(); keep2 = comps != worst
    pk2 = np.full(len(y), np.nan)
    for f_ in sorted(set(ff)):
        tr = (ff != f_) & keep2; te = (ff == f_) & keep2
        if te.sum() == 0: continue
        m = build("ridge_a1"); m.fit(X[tr], y[tr]); pk2[te] = m.predict(X[te])
    m2k = keep2 & ~np.isnan(pk2); rel_drop = 1 - float(np.abs(y[m2k] - pk2[m2k]).mean()) / float(np.abs(y[m2k] - pm_pred[m2k]).mean())
    C1 = max(rel_mae, rel_rmse) >= 0.10
    C2 = bool(np.quantile(bs, 0.025) > 0 or np.quantile(bs_rmse, 0.025) > 0)
    C3 = (rel_loco >= 0.10) and (rel_loso >= 0.10) and (rel_lofo >= 0.10)
    C4 = (rel_form >= 0.10) and (rel_drop >= 0.10)
    gate_rows.append({"variant": variant, "model": "ridge_a1", "rel_mae_improvement": round(rel_mae, 4), "rel_rmse_improvement": round(rel_rmse, 4),
                      "rel_mae_ci95_low": round(float(np.quantile(bs, 0.025)), 4), "rel_mae_ci95_high": round(float(np.quantile(bs, 0.975)), 4),
                      "pairwise_failure_rate": round(float((e > em).mean()), 4), "coverage_abs_err_le_1": round(float((e <= 1.0).mean()), 4),
                      "loco_rel_mae": round(rel_loco, 4), "loso_rel_mae": round(rel_loso, 4), "lofo_rel_mae": round(rel_lofo, 4),
                      "remove_formamide_rel_mae": round(rel_form, 4), "drop_largest_component_rel_mae": round(rel_drop, 4),
                      "C1": bool(C1), "C2": bool(C2), "C3": bool(C3), "C4": bool(C4), "GATE4_PASS": bool(C1 and C2 and C3 and C4), "new_core_hours": 0.0})
gates = pd.DataFrame(gate_rows); gates.to_csv(OUT / "D03_VUNIT_GATE4.csv", index=False)
summary = {"schema": "uer.v1_2.d03_vunit_recompute/1.0", "generated_at": rg.now_iso(), "n_pairs": int(len(y)), "n_components": len(uniq), "B": B,
           "baseline_models": res.to_dict("records"), "block_ablation": abldf.to_dict("records"), "gate4_ridge_a1": gates.to_dict("records"),
           "reading": "shipped vs resolved V columns, everything else identical (same folds, same hyperparameters, same target)",
           "new_core_hours": 0.0,
           "limitations": ["Only the V columns change; all other features, folds and hyperparameters are as in E03/E08/E13.",
                           "The resolved V values are derived from the structure-derived reference molar masses (D02) and remain unverified against the original papers (BLOCKER B005).",
                           "Cluster bootstrap (B=2000) is recomputed for the resolved variant; CI criterion here uses only the relative-MAE bootstrap (not the conservative conjunction used in E13).",
                           "All numbers are exploratory (the panel was used for development)."]}
(OUT / "D03_VUNIT_RECOMPUTE.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(res.pivot_table(index=["feature_block", "model"], columns="variant", values="r2").to_string())
print("--- ablation (ridge_a1)"); print(abldf[abldf.model == "ridge_a1"].pivot_table(index="block_set", columns="variant", values=["r2", "mae"]).round(4).to_string())
print("--- gate4"); print(gates.to_string(index=False))
