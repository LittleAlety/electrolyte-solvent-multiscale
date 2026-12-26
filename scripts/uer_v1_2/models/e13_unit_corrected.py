# -*- coding: utf-8 -*-
"""E13 re-run on the UNIT-CORRECTED panel (resolved molar volumes) -- does the robustness picture change?
Reproduces E13's main analyses with the resolved V columns and compares them with the as-shipped numbers:
  * nested grouped CV (outer = pre-registered graph5 folds; inner grouped 4-fold, MAE selection) for ridge/EN/huber/SVR on L0a/L0b;
  * 20 grouped fold redraws (seed 20261226) -> ranking stability and R2 spread;
  * worst-family / worst-stratum MAE;
  * cluster bootstrap (34 components, B=2000) of the absolute delta-MAE vs mean baseline and of the relative-MAE improvement.
Zero new compute. Outputs outputs/uer_v1_2/q4/E13_UNIT_CORRECTED.csv, E13_UNIT_CORRECTED.json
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
Q4 = ROOT / "outputs/uer_v1_2/q4"; OUT3 = ROOT / "outputs/uer_v1_2/q3"; SEED = 20261226; B = 2000
D06 = ROOT / "outputs/design06"
curves = pd.read_csv(D06 / "data/curves.csv"); points = pd.read_csv(D06 / "data/points.csv.gz"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
res_units = pd.read_csv(OUT3 / "D02_VOLUME_UNITS_RESOLVED.csv")
fac = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in res_units.itertuples()}
cur = curves.copy(); cur["f_a"] = [fac.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]; cur["f_b"] = [fac.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
L0B_E03 = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
pf = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
pf = pf.merge(curves.sort_values("curve_id").groupby("pair_key")[L0B_E03].first().reset_index(), on="pair_key", how="left")
pts = points.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = np.abs(pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b))
pm = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(pf, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pm = pm[pm.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True); pm["stratum"] = pm.stratum.fillna("unknown")
sd = pd.get_dummies(pm["stratum"], prefix="stratum").astype(float)
fam = curves.sort_values("curve_id").groupby("pair_key")[["family_str"]].first().reset_index(); fam["primary_family"] = fam.family_str.fillna("unknown").astype(str).str.split(";").str[0]
pm = pm.merge(fam[["pair_key", "primary_family"]], on="pair_key", how="left")
eps = pm[["eps_a", "eps_b"]].to_numpy(float); rest = pm[L0B_E03].to_numpy(float); sdv = sd.to_numpy(float)
SETS = {"L0a": {"shipped": np.column_stack([eps, pm[["V_a", "V_b"]].to_numpy(float)]), "resolved": np.column_stack([eps, pm[["V_a_L", "V_b_L"]].to_numpy(float)])},
        "L0b": {"shipped": np.column_stack([eps, pm[["V_a", "V_b"]].to_numpy(float), rest, sdv]), "resolved": np.column_stack([eps, pm[["V_a_L", "V_b_L"]].to_numpy(float), rest, sdv])}}
y = pm.dev_mean.to_numpy(float); ff = pm.fold.astype(int).to_numpy(); comps = pm.component.astype(str).to_numpy()
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "elasticnet": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    if kind == "svr": return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
    raise KeyError(kind)
GRID = {"ridge": [0.1, 1, 10, 100], "elasticnet": [0.01, 0.03, 0.1, 0.3], "huber": [0.0001, 0.001, 0.01, 0.1], "svr": [1, 10, 100]}
def make(kind, hp):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge": return make_pipeline(imp, sc, Ridge(alpha=hp, random_state=SEED))
    if kind == "elasticnet": return make_pipeline(imp, sc, ElasticNet(alpha=hp, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(alpha=hp, max_iter=3000))
    return make_pipeline(imp, sc, SVR(C=hp, epsilon=0.1, kernel="rbf", gamma="scale"))
def met(pp):
    return {"r2": round(float(1 - ((y - pp) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - pp).mean()), 4), "rmse": round(float(np.sqrt(((y - pp) ** 2).mean())), 4)}
rows = []
# ---- nested grouped CV ----
for fs, variants in SETS.items():
    for variant, X in variants.items():
        for kind in ("ridge", "elasticnet", "huber", "svr"):
            outer_pred = np.full(len(y), np.nan); sel = []
            for f in sorted(set(ff)):
                tr = np.where(ff != f)[0]; te = np.where(ff == f)[0]
                best = None
                for hp in GRID[kind]:
                    inner = np.full(len(tr), np.nan)
                    for g in sorted(set(ff[tr])):
                        itr = tr[ff[tr] != g]; ite = tr[ff[tr] == g]
                        m = make(kind, hp); m.fit(X[itr], y[itr]); inner[[i for i, v in enumerate(tr) if v in set(ite)]] = m.predict(X[ite])
                    mae_in = float(np.abs(y[tr] - inner).mean())
                    if best is None or mae_in < best[0]: best = (mae_in, hp)
                hp = best[1]; sel.append(hp)
                m = make(kind, hp); m.fit(X[tr], y[tr]); outer_pred[te] = m.predict(X[te])
            m = met(outer_pred); m.update({"analysis": "nested_grouped_cv", "feature_set": fs, "variant": variant, "model": kind, "selected_hp": str(sel)}); rows.append(m)
# ---- fold redraws (20 grouped 5-fold redraws of the 34 components) ----
rng = np.random.default_rng(SEED); uniq = sorted(set(comps)); cidx = {c: np.where(comps == c)[0] for c in uniq}
redraw = []
for fs, variants in SETS.items():
    for variant, X in variants.items():
        for kind, hp in (("ridge", 1), ("elasticnet", 0.03), ("huber", 0.0001), ("svr", 10)):
            r2s = []
            for s_ in range(20):
                rng2 = np.random.default_rng(SEED + s_)
                groups = rng2.permutation(uniq); fold_of = {}
                for i, c in enumerate(groups): fold_of[c] = i % 5
                pred = np.full(len(y), np.nan)
                for k in range(5):
                    te = np.array([i for i, c in enumerate(comps) if fold_of[c] == k]); tr = np.where(~np.isin(np.arange(len(y)), te))[0]
                    if len(tr) < 10: continue
                    m = make(kind, hp); m.fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
                ok = ~np.isnan(pred); r2s.append(float(1 - ((y[ok] - pred[ok]) ** 2).sum() / ((y[ok] - y[ok].mean()) ** 2).sum()))
            redraw.append({"analysis": "fold_redraw", "feature_set": fs, "variant": variant, "model": kind, "r2_mean": round(float(np.mean(r2s)), 4), "r2_sd": round(float(np.std(r2s, ddof=1)), 4), "r2_min": round(float(np.min(r2s)), 4), "r2_max": round(float(np.max(r2s)), 4), "n_redraws": 20})
# ---- cluster bootstrap of absolute delta-MAE and relative improvement ----
boot_idx = []
for b in range(B):
    cs = rng.choice(uniq, size=len(uniq), replace=True); boot_idx.append(np.concatenate([cidx[c] for c in cs]))
boot_rows = []
for fs, variants in SETS.items():
    for variant, X in variants.items():
        for kind, hp in (("ridge", 1), ("elasticnet", 0.03), ("huber", 0.0001), ("svr", 10)):
            pred = np.full(len(y), np.nan)
            for f in sorted(set(ff)):
                tr = ff != f; te = ff == f
                m = make(kind, hp); m.fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
            em = np.full(len(y), np.nan)
            for f in sorted(set(ff)):
                tr = ff != f; te = ff == f; em[te] = y[tr].mean()
            e = np.abs(y - pred); eb = np.abs(y - em)
            d_mae = np.array([float(e[i].mean() - eb[i].mean()) for i in boot_idx])
            rel = np.array([1 - float(e[i].mean()) / float(eb[i].mean()) for i in boot_idx])
            boot_rows.append({"analysis": "cluster_bootstrap", "feature_set": fs, "variant": variant, "model": kind,
                              "delta_mae_point": round(float(e.mean() - eb.mean()), 4), "delta_mae_ci95_low": round(float(np.quantile(d_mae, 0.025)), 4), "delta_mae_ci95_high": round(float(np.quantile(d_mae, 0.975)), 4),
                              "delta_mae_ci_excludes_zero": bool(np.quantile(d_mae, 0.025) > 0 or np.quantile(d_mae, 0.975) < 0),
                              "rel_mae_point": round(float(1 - e.mean() / eb.mean()), 4), "rel_mae_ci95_low": round(float(np.quantile(rel, 0.025)), 4), "rel_mae_ci95_high": round(float(np.quantile(rel, 0.975)), 4),
                              "rel_mae_ci_excludes_zero": bool(np.quantile(rel, 0.025) > 0 or np.quantile(rel, 0.975) < 0)})
# ---- worst family / stratum ----
wf = []
for fs, variants in SETS.items():
    for variant, X in variants.items():
        for kind, hp in (("ridge", 1), ("elasticnet", 0.03), ("huber", 0.0001), ("svr", 10)):
            pred = np.full(len(y), np.nan)
            for f in sorted(set(ff)):
                tr = ff != f; te = ff == f
                m = make(kind, hp); m.fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
            e = np.abs(y - pred)
            gfam = pm.assign(e=e).groupby("primary_family").e.mean().sort_values(ascending=False)
            gstr = pm.assign(e=e).groupby("stratum").e.mean().sort_values(ascending=False)
            wf.append({"analysis": "worst_family", "feature_set": fs, "variant": variant, "model": kind,
                       "worst_family": str(gfam.index[0]), "worst_family_mae": round(float(gfam.iloc[0]), 4), "worst_family_n": int((pm.primary_family == gfam.index[0]).sum()),
                       "worst_stratum": str(gstr.index[0]), "worst_stratum_mae": round(float(gstr.iloc[0]), 4), "worst_stratum_n": int((pm.stratum == gstr.index[0]).sum())})
res = pd.DataFrame(rows + redraw + boot_rows + wf); res.to_csv(Q4 / "E13_UNIT_CORRECTED.csv", index=False)
summary = {"schema": "uer.v1_2.e13_unit_corrected/1.0", "generated_at": rg.now_iso(), "seed": SEED, "B": B, "n_pairs": int(len(y)), "n_components": len(uniq),
           "nested_cv": [r for r in rows], "fold_redraw": redraw, "cluster_bootstrap": boot_rows, "worst_family": wf, "new_core_hours": 0.0,
           "limitations": ["Same folds, hyperparameters and grids as E13; only the V columns differ between the shipped and resolved variants.",
                           "The resolved V values rest on the structure-derived reference molar masses (D02) and are not yet verified against the original papers (BLOCKER B005).",
                           "Nested CV selects hyperparameters inside the training folds only; the redraw analysis uses fixed a-priori hyperparameters (as in E13).",
                           "All comparisons are exploratory (the panel was used for development)."]}
(Q4 / "E13_UNIT_CORRECTED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for r in rows: print("nested", r["feature_set"], r["variant"], r["model"], r["r2"], r["mae"], r["selected_hp"][:40])
for r in redraw: print("redraw", r["feature_set"], r["variant"], r["model"], r["r2_mean"], "+/-", r["r2_sd"])
for r in boot_rows: print("boot", r["feature_set"], r["variant"], r["model"], "dMAE", r["delta_mae_point"], [r["delta_mae_ci95_low"], r["delta_mae_ci95_high"]], "relMAE", r["rel_mae_point"], [r["rel_mae_ci95_low"], r["rel_mae_ci95_high"]])
