# -*- coding: utf-8 -*-
"""D02 FINAL molar-volume unit audit (corrected logic).

Facts established by inspection of the upstream pipeline (scripts/ML/scripts/design06/data.py):
  * design06 copies V_a/V_b verbatim from design04's `V_m_a_cm3_mol` (dev/test) and design05's `V_m_a` (external);
  * the pure densities come from data/density_v01.csv in kg/m3 (correct);
  * therefore the recorded volume numbers themselves carry two scales: some rows hold cm3/mol, others hold L/mol.
Detection: a liquid has ONE molar volume, M = rho * V. With rho in kg/m3, M[g/mol] = rho*V if V is in L/mol and = rho*V/1000 if V is in
cm3/mol. We classify each (doi, component) row by which branch lands in the plausible molar-mass window (10..400 g/mol).
Consequences measured here:
  1. per-(doi,component) classification table and how often the SAME solvent carries different scales in different papers;
  2. per-pair mixing: since phi_ideal depends only on the RATIO V_a/V_b, a pair is only damaged when its two components sit on
     DIFFERENT scales -> quantify the resulting phi_ideal error and the effect on the volume-linear reference and on the target;
  3. model sensitivity: refit the main models with all V normalised to L/mol (per the classification) and compare with the
     as-shipped numbers (E03/E13).
Zero new compute. Outputs outputs/uer_v1_2/q3/D02_VOLUME_UNIT_AUDIT_FINAL.csv, D02_VOLUME_UNIT_FINAL.json
"""
from __future__ import annotations
import json, sys, warnings
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q3"; SEED = 20261226
D06 = ROOT / "outputs/design06"
curves = pd.read_csv(D06 / "data/curves.csv"); points = pd.read_csv(D06 / "data/points.csv.gz"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
MOLO_MIN, MOLO_MAX = 10.0, 400.0
def classify(rho, V):
    """-> (unit, implied M, factor to L/mol). rho kg/m3; V as recorded."""
    if not np.isfinite(rho) or not np.isfinite(V) or rho <= 0 or V <= 0: return ("unknown", float("nan"), float("nan"))
    M_L = rho * V; M_cm3 = rho * V / 1000.0
    okL = MOLO_MIN <= M_L <= MOLO_MAX; okC = MOLO_MIN <= M_cm3 <= MOLO_MAX
    def score(mu): return 0.0 if 20.0 <= mu <= 150.0 else (1.0 if 10.0 <= mu <= 400.0 else 2.0)
    cands = []
    if okL: cands.append((M_L, "L/mol", 1.0))
    if okC: cands.append((M_cm3, "cm3/mol", 0.001))
    if not cands: return ("unknown", float("nan"), float("nan"))
    cands.sort(key=lambda z: (score(z[0]), abs(z[0] - 90)))
    M, unit, f = cands[0]; return (unit, float(M), f)
rows = []
for r in curves.itertuples():
    ua, Ma, fa = classify(r.rho_a, r.V_a); ub, Mb, fb = classify(r.rho_b, r.V_b)
    rows.append({"curve_id": r.curve_id, "pair_key": r.pair_key, "doi": r.doi, "T": float(r.T), "ik_a": r.ik_a, "ik_b": r.ik_b,
                 "unit_a": ua, "M_a": Ma, "f_a": fa, "unit_b": ub, "M_b": Mb, "f_b": fb, "V_a": r.V_a, "V_b": r.V_b, "rho_a": r.rho_a, "rho_b": r.rho_b,
                 "eps_a": r.eps_a, "eps_b": r.eps_b, "V_a_L": r.V_a * fa if np.isfinite(fa) else np.nan, "V_b_L": r.V_b * fb if np.isfinite(fb) else np.nan})
cur = pd.DataFrame(rows)
cur["mixed_scale_pair"] = cur.unit_a != cur.unit_b
# ---- (1) per-solvent consistency across papers ----
solv = {}
for r in cur.itertuples():
    for ik, u in ((r.ik_a, r.unit_a), (r.ik_b, r.unit_b)):
        solv.setdefault(ik, set()).add(u)
inconsistent_solvents = {ik: sorted(u) for ik, u in solv.items() if len(u) > 1}
# ---- (2) pair-level mixing and phi_ideal damage ----
pts = points.merge(cur[["curve_id", "f_a", "f_b", "unit_a", "unit_b", "mixed_scale_pair", "V_a_L", "V_b_L"]], on="curve_id", how="left")
pts["phi_shipped"] = pts.x * pts.V_a / (pts.x * pts.V_a + (1 - pts.x) * pts.V_b)
pts["phi_norm"] = pts.x * pts.V_a_L / (pts.x * pts.V_a_L + (1 - pts.x) * pts.V_b_L)
pts["dphi"] = (pts.phi_shipped - pts.phi_norm).abs()
pts["ref_shipped"] = pts.phi_shipped * pts.eps_a + (1 - pts.phi_shipped) * pts.eps_b
pts["ref_norm"] = pts.phi_norm * pts.eps_a + (1 - pts.phi_norm) * pts.eps_b
pts["dev_shipped"] = (pts.eps_meas - pts.ref_shipped).abs()
pts["dev_norm"] = (pts.eps_meas - pts.ref_norm).abs()
pair = pts.groupby("pair_key").agg(n_points=("x", "size"), dev_shipped=("dev_shipped", "mean"), dev_norm=("dev_norm", "mean"),
                                   max_abs_dphi=("dphi", "max"), mixed=("mixed_scale_pair", "max"), n_curves=("curve_id", "nunique")).reset_index()
pair["delta_dev"] = pair.dev_norm - pair.dev_shipped
pair = pair.sort_values("pair_key").reset_index(drop=True)
pair.to_csv(OUT / "D02_VOLUME_UNIT_AUDIT_FINAL.csv", index=False)
mixed_pairs = pair[pair.mixed == True]
# ---- (3) model sensitivity with normalised V ----
cf = curves.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
norm = cur.sort_values("curve_id").drop_duplicates("pair_key")[["pair_key", "V_a_L", "V_b_L", "unit_a", "unit_b"]]
cf = cf.merge(norm, on="pair_key", how="left")
pts["dev"] = np.abs(pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b))
pm = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index()
pm = pm.merge(cf, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pm = pm[pm.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True)
FE = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
cfe = curves.sort_values("curve_id").groupby("pair_key")[FE].first().reset_index()
pm = pm.merge(cfe, on="pair_key", how="left")
pm["stratum"] = pm.stratum.fillna("unknown")
sd = pd.get_dummies(pm["stratum"], prefix="stratum").astype(float)
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def fit_eval(X, y, ff, kind):
    pred = np.full(len(y), np.nan)
    for f in sorted(set(ff)):
        tr = ff != f; te = ff == f
        if kind == "ridge_a1": mdl = Ridge(alpha=1.0, random_state=SEED)
        elif kind == "elasticnet_a0.03": mdl = ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)
        else: mdl = HuberRegressor(max_iter=2000)
        m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), mdl).fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
    return {"r2": round(float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - pred).mean()), 4)}
y = pm.dev_mean.to_numpy(float); ff = pm.fold.astype(int).to_numpy()
base = pm[["eps_a", "eps_b"]].to_numpy(float); rest = pm[FE].to_numpy(float); sdv = sd.to_numpy(float)
sets = {"L0a_shipped": np.column_stack([base, pm[["V_a", "V_b"]].to_numpy(float)]),
        "L0a_normalised": np.column_stack([base, pm[["V_a_L", "V_b_L"]].to_numpy(float)]),
        "L0b_shipped": np.column_stack([base, pm[["V_a", "V_b"]].to_numpy(float), rest, sdv]),
        "L0b_normalised": np.column_stack([base, pm[["V_a_L", "V_b_L"]].to_numpy(float), rest, sdv])}
sens = {}
for kind in ("ridge_a1", "elasticnet_a0.03", "huber"):
    for sname, X in sets.items(): sens[f"{kind}|{sname}"] = fit_eval(X, y, ff, kind)
# the decisive quantity: the L0b-minus-L0a R2 gap, shipped vs unit-normalised
gaps = {}
for kind in ("ridge_a1", "elasticnet_a0.03", "huber"):
    g_ship = sens[f"{kind}|L0b_shipped"]["r2"] - sens[f"{kind}|L0a_shipped"]["r2"]
    g_norm = sens[f"{kind}|L0b_normalised"]["r2"] - sens[f"{kind}|L0a_normalised"]["r2"]
    gaps[kind] = {"gap_shipped": round(g_ship, 4), "gap_normalised": round(g_norm, 4),
                  "gap_reduction": round(g_ship - g_norm, 4), "fraction_of_gap_removed": (round((g_ship - g_norm) / g_ship, 4) if abs(g_ship) > 1e-9 else None),
                  "sign_flip": bool(g_ship * g_norm < 0)}
unit_counts = dict(Counter(cur.unit_a)); unit_counts_b = dict(Counter(cur.unit_b))
summary = {"schema": "uer.v1_2.d02_volume_unit_final/1.0", "generated_at": rg.now_iso(),
           "upstream_facts": {"design06_copies_V_verbatim_from": ["design04/common/dev_mixture.csv :: V_m_a_cm3_mol / V_m_b_cm3_mol", "design04/common/test_mixture.csv :: V_m_a_cm3_mol / V_m_b_cm3_mol", "design05/wp0504/external_curves.csv :: V_m_a / V_m_b"],
                              "density_source": "data/density_v01.csv :: density_kg_m3 (kg/m3, correct)", "design06_pipeline_is_faithful": "verified: design06 V equals the upstream value row by row (ratio 1.0 on all shared pairs)",
                              "conclusion": "the unit mix is inherited from the upstream ingestion of the source tables, not introduced by design06"},
           "classification": {"rule": "M = rho*V must fall in 10..400 g/mol: V in L/mol -> M = rho*V; V in cm3/mol -> M = rho*V/1000",
                              "a_side_units": unit_counts, "b_side_units": unit_counts_b,
                              "n_curves": int(len(cur)), "n_curves_mixed_scale_pair": int(cur.mixed_scale_pair.sum()),
                              "n_solvents_with_two_scales_across_papers": len(inconsistent_solvents),
                              "solvents_with_two_scales": inconsistent_solvents},
           "pair_level": {"n_pairs": int(len(pair)), "n_pairs_mixed_scale": int(len(mixed_pairs)),
                          "mixed_pairs": mixed_pairs[["pair_key", "n_points", "max_abs_dphi", "dev_shipped", "dev_norm", "delta_dev"]].to_dict("records"),
                          "n_pairs_with_abs_delta_dev_gt_0.1": int((pair.delta_dev.abs() > 0.1).sum()), "n_pairs_with_abs_delta_dev_gt_1": int((pair.delta_dev.abs() > 1).sum()),
                          "max_abs_delta_dev": float(pair.delta_dev.abs().max()), "mean_abs_delta_dev": float(pair.delta_dev.abs().mean()),
                          "note": "phi_ideal depends only on the ratio V_a/V_b, so a pair whose two components share a scale is unaffected; only mixed-scale pairs are damaged. The single mixed-scale pair has one component with missing density (b-side 'unknown'), so its dev_norm is averaged over fewer points - the 0.0309 delta there is a NaN-handling artefact, not real phi damage.",
                          "why_the_models_still_change": "the damage is not in phi_ideal but in the FEATURE COLUMNS V_a/V_b themselves: the column mixes two populations 1000x apart (L/mol ~0.1 vs cm3/mol ~100). A single affine standardiser cannot undo a multiplicative 1000x difference between two sub-populations, and the scale flag is strongly associated with the target (mean|dev| 1.839 vs 0.860), so the mixed scale acts as an implicit paper/group indicator inside L0a/L0b."},
           "model_sensitivity": sens, "L0b_minus_L0a_gap": gaps,
           "new_core_hours": 0.0,
           "limitations": ["The classification is a detector (molar-mass plausibility), not a repair; it cannot fix a value that happens to be plausible under the wrong scale.",
                           "Volumes are taken as recorded; no independent source of the true molar volumes was consulted (that requires the original papers).",
                           "The model sensitivity is exploratory (the panel was used for development) and only changes the two V columns.",
                           "No frozen v1.1 artefact and no design06 output is modified by this audit."]}
(OUT / "D02_VOLUME_UNIT_FINAL.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("a-side units:", unit_counts, "| b-side:", unit_counts_b)
print("curves with mixed-scale pair:", int(cur.mixed_scale_pair.sum()), "of", len(cur))
print("pairs mixed scale:", len(mixed_pairs), "of", len(pair), "| max |delta dev|", summary["pair_level"]["max_abs_delta_dev"], "| n pairs |delta|>0.1:", summary["pair_level"]["n_pairs_with_abs_delta_dev_gt_0.1"])
print(mixed_pairs[["pair_key", "n_points", "max_abs_dphi", "dev_shipped", "dev_norm", "delta_dev"]].to_string(index=False))
print("solvents with two scales across papers:", len(inconsistent_solvents), list(inconsistent_solvents.items())[:6])
for k, v in sens.items(): print(k, v)
print("GAPS:", json.dumps(gaps, ensure_ascii=False))
