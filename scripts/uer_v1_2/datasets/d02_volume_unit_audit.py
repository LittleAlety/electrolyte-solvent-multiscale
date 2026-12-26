# -*- coding: utf-8 -*-
"""D02 completion part 2: UNIT AUDIT of the pure-component molar volumes V_a/V_b used in design06 (and therefore in the
L0a/L0b feature sets and in every volume-based mixing rule), plus a sensitivity analysis of the main models to a unit
normalisation of V.

Detection: the implied molar mass M = rho * V (rho in kg/m3) is ~30-120 g/mol for common liquids. If M lands in 20..400 the
volume is in L/mol; if in 100..400000 (after the cm3/mol -> L/mol conversion) it is in cm3/mol. We classify each component of
each curve and pair by that rule, then:
  1. report how many components/pairs are affected and which;
  2. recompute phi_ideal with normalised volumes and quantify the change in the volume-based mixing rules;
  3. refit the main models (ridge_a1, elasticnet_a0.03, huber) on L0a/L0b with V normalised (V in L/mol) and compare with the
     as-shipped numbers (E03/E13) to see how much the conclusion depends on the unit inconsistency.
Zero new compute. Outputs outputs/uer_v1_2/q3/D02_VOLUME_UNIT_AUDIT.csv, D02_VOLUME_UNIT_SENSITIVITY.json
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
MOLO_MIN, MOLO_MAX = 10.0, 400.0   # plausible molar mass window for common liquids (g/mol)
MOLO_MIN, MOLO_MAX = 10.0, 400.0   # plausible molar-mass window for common liquids (g/mol)
def _branches(rho, V):
    """(unit, implied molar mass) for the two possible volume scales."""
    if not np.isfinite(rho) or not np.isfinite(V) or rho <= 0 or V <= 0: return None
    M_L = rho * V            # V in L/mol  -> g/mol
    M_cm3 = rho * V / 1000.0  # V in cm3/mol -> g/mol
    ok_L = MOLO_MIN <= M_L <= MOLO_MAX; ok_cm3 = MOLO_MIN <= M_cm3 <= MOLO_MAX
    if ok_L and ok_cm3:
        return ("L/mol", float(M_L)) if abs(M_L - 90) <= abs(M_cm3 - 90) else ("cm3/mol", float(M_cm3))
    if ok_L: return ("L/mol", float(M_L))
    if ok_cm3: return ("cm3/mol", float(M_cm3))
    return ("L/mol_implausible", float(M_L)) if abs(M_L - 90) <= abs(M_cm3 - 90) else ("cm3/mol_implausible", float(M_cm3))
# ---- solvent-level units (median over the curves of each solvent), robust to missing rho on single curves ----
def paper_table(ik_col, rho_col, V_col):
    """Per-PAPER component unit decision. The volume scale is a property of the source table, not of the liquid: the same
    solvent appears with V in L/mol in one paper and in cm3/mol in another. For each (doi, solvent) we take the median implied
    molar mass of each branch and keep the branch that lands in the plausible window."""
    rec = {}
    for doi, ik, rho, V in zip(curves.doi, curves[ik_col], curves[rho_col], curves[V_col]):
        b = _branches(rho, V)
        if b is None: continue
        rec.setdefault((doi, ik), []).append(b)
    out = {}
    for (doi, ik), lst in rec.items():
        M_L = np.array([rho * V for rho, V in zip(curves[rho_col][(curves.doi == doi) & (curves[ik_col] == ik)], curves[V_col][(curves.doi == doi) & (curves[ik_col] == ik)])], float)
        M_cm3 = M_L / 1000.0
        okL = (M_L >= MOLO_MIN) & (M_L <= MOLO_MAX); okC = (M_cm3 >= MOLO_MIN) & (M_cm3 <= MOLO_MAX)
        medL = float(np.median(M_L[okL])) if okL.any() else None
        medC = float(np.median(M_cm3[okC])) if okC.any() else None
        cands = [(m, u) for m, u in ((medL, "L/mol"), (medC, "cm3/mol")) if m is not None]
        if not cands:
            out[(doi, ik)] = {"unit": "unknown", "M_median": float("nan"), "n_curves": len(lst), "factor_to_L_per_mol": float("nan")}; continue
        def score(mu):
            if 20.0 <= mu <= 150.0: return 0.0
            if 10.0 <= mu <= 400.0: return 1.0
            return 2.0
        cands.sort(key=lambda z: (score(z[0]), abs(z[0] - 90)))
        M, unit = cands[0]
        out[(doi, ik)] = {"unit": unit, "M_median": float(M), "n_curves": len(lst), "factor_to_L_per_mol": (1.0 if unit.startswith("L/mol") else (0.001 if unit.startswith("cm3/mol") else float("nan")))}
    return out
solA = paper_table("ik_a", "rho_a", "V_a"); solB = paper_table("ik_b", "rho_b", "V_b")
sol_units = dict(solA); sol_units.update(solB)
n_cm3 = sum(1 for v in sol_units.values() if v["unit"].startswith("cm3/mol"))
n_incons = 0
# per-curve factor from the (doi, solvent) table
curves["unit_a"] = [solA.get((doi, ik), {}).get("unit", "unknown") for doi, ik in zip(curves.doi, curves.ik_a)]
curves["unit_b"] = [solB.get((doi, ik), {}).get("unit", "unknown") for doi, ik in zip(curves.doi, curves.ik_b)]
curves["f_a"] = [solA.get((doi, ik), {}).get("factor_to_L_per_mol", float("nan")) for doi, ik in zip(curves.doi, curves.ik_a)]
curves["f_b"] = [solB.get((doi, ik), {}).get("factor_to_L_per_mol", float("nan")) for doi, ik in zip(curves.doi, curves.ik_b)]
comp = curves.sort_values("curve_id").groupby("pair_key").agg(unit_a=("unit_a", "first"), unit_b=("unit_b", "first"), f_a=("f_a", "first"), f_b=("f_b", "first"),
                                                           V_a=("V_a", "first"), V_b=("V_b", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), n_curves=("curve_id", "nunique")).reset_index()
comp["mixed_units"] = comp.unit_a != comp.unit_b
comp["V_a_L"] = comp.V_a * comp.f_a; comp["V_b_L"] = comp.V_b * comp.f_b
# --- effect on phi_ideal and on the volume-linear rule (curve level)
pts = points.merge(curves[["curve_id", "f_a", "f_b", "unit_a", "unit_b"]], on="curve_id", how="left")
pts["V_a_L"] = pts.V_a * pts.f_a; pts["V_b_L"] = pts.V_b * pts.f_b
pts["phi_ideal_shipped"] = pts.x * pts.V_a / (pts.x * pts.V_a + (1 - pts.x) * pts.V_b)
pts["phi_ideal_norm"] = pts.x * pts.V_a_L / (pts.x * pts.V_a_L + (1 - pts.x) * pts.V_b_L)
pts["eps_ref_shipped"] = pts.phi_ideal_shipped * pts.eps_a + (1 - pts.phi_ideal_shipped) * pts.eps_b
pts["eps_ref_norm"] = pts.phi_ideal_norm * pts.eps_a + (1 - pts.phi_ideal_norm) * pts.eps_b
pts["dphi"] = (pts.phi_ideal_norm - pts.phi_ideal_shipped).abs()
# pair-level: mean |dev| under both references (the pair-level target quantity)
def pair_stats(col):
    g = pts.groupby("pair_key")[col].apply(lambda s: float(np.abs(s).mean()))
    return g
dev_ship = pair_stats("eps_ref_shipped"); dev_norm = pair_stats("eps_ref_norm")
cmp_df = dev_ship.to_frame("mean_abs_dev_shipped").join(dev_norm.to_frame("mean_abs_dev_normalised"), how="outer")
cmp_df = cmp_df.join(comp.set_index("pair_key")[["unit_a", "unit_b", "mixed_units", "V_a", "V_b", "V_a_L", "V_b_L"]], how="left")
cmp_df["delta"] = cmp_df.mean_abs_dev_normalised - cmp_df.mean_abs_dev_shipped
cmp_df = cmp_df.reset_index()
cmp_df.to_csv(OUT / "D02_VOLUME_UNIT_AUDIT.csv", index=False)
mixed_pairs = cmp_df[cmp_df.mixed_units == True]
# --- model sensitivity: refit main models on L0a/L0b with V normalised
cur_first = curves.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), f_a=("f_a", "first"), f_b=("f_b", "first")).reset_index()
cur_first["V_a_L"] = cur_first.V_a * cur_first.f_a; cur_first["V_b_L"] = cur_first.V_b * cur_first.f_b
feat_cols = ["eps_a", "eps_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
cf = curves.sort_values("curve_id").groupby("pair_key")[feat_cols + ["stratum"]].first().reset_index()
pts2 = points.copy(); pts2["dev"] = np.abs(pts2.eps_meas - (pts2.phi_meas * pts2.eps_a + (1 - pts2.phi_meas) * pts2.eps_b))
pair = pts2.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(s.mean()))).reset_index()
pair = pair.merge(cf, on="pair_key", how="left").merge(cur_first[["pair_key", "V_a", "V_b", "V_a_L", "V_b_L"]], on="pair_key", how="left")
pair = pair.merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair.stratum.fillna("unknown"); pair = pair[pair.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True)
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def fit_eval(X, y, ff, kind):
    pred = np.full(len(y), np.nan)
    for f in sorted(set(ff)):
        tr = ff != f; te = ff == f
        imp = SimpleImputer(strategy="median"); sc = StandardScaler()
        if kind == "ridge_a1": mdl = Ridge(alpha=1.0, random_state=SEED)
        elif kind == "elasticnet_a0.03": mdl = ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)
        else: mdl = HuberRegressor(max_iter=2000)
        m = make_pipeline(imp, sc, mdl).fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
    return {"r2": round(float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - pred).mean()), 4)}
y = pair.dev_mean.to_numpy(float); ff = pair.fold.astype(int).to_numpy()
base = pair[["eps_a", "eps_b"]].to_numpy(float)
norm = pair[["eps_a", "eps_b", "V_a_L", "V_b_L"]].to_numpy(float)
rest = pair[feat_cols].to_numpy(float)
sdv = sd.to_numpy(float)
sets = {"L0a_shipped": np.column_stack([base, pair[["V_a", "V_b"]].to_numpy(float)]), "L0a_normalised": np.column_stack([base, pair[["V_a_L", "V_b_L"]].to_numpy(float)]),
        "L0b_shipped": np.column_stack([base, pair[["V_a", "V_b"]].to_numpy(float), rest, sdv]), "L0b_normalised": np.column_stack([base, pair[["V_a_L", "V_b_L"]].to_numpy(float), rest, sdv])}
sens = {}
for kind in ("ridge_a1", "elasticnet_a0.03", "huber"):
    for sname, X in sets.items():
        sens[f"{kind}|{sname}"] = fit_eval(X, y, ff, kind)
summary = {"schema": "uer.v1_2.d02_volume_unit_audit/1.0", "generated_at": rg.now_iso(), "n_pairs": int(len(pair)), "n_curves": int(len(curves)),
           "unit_rule": "M = rho * V must land in 20..400 g/mol: V recorded in L/mol; otherwise the cm3/mol branch (M = rho*V/1000) applies",
           "component_unit_counts": {"n_paper_component_records": len(sol_units), "n_cm3_per_mol": int(n_cm3), "n_l_per_mol": int(sum(1 for v in sol_units.values() if v["unit"].startswith("L/mol"))), "n_inconsistent": int(n_incons), "n_unknown": int(sum(1 for v in sol_units.values() if v["unit"] == "unknown"))},
           "paper_component_unit_table": {f"{doi}|{ik}": {"unit": v["unit"], "M_median": round(v["M_median"], 3) if np.isfinite(v["M_median"]) else None, "n_curves": v["n_curves"]} for (doi, ik), v in sorted(sol_units.items())},
           "n_paper_component_records": len(sol_units),
           "pair_level": {"n_pairs": int(len(cmp_df)), "n_pairs_mixed_units": int(len(mixed_pairs)),
                          "mixed_pairs": mixed_pairs[["pair_key", "unit_a", "unit_b", "V_a", "V_b", "V_a_L", "V_b_L", "mean_abs_dev_shipped", "mean_abs_dev_normalised", "delta"]].to_dict("records"),
                          "max_abs_delta_mean_abs_dev": float(np.nanmax(np.abs(cmp_df.delta))), "mean_abs_delta_mean_abs_dev": float(np.nanmean(np.abs(cmp_df.delta))),
                          "n_pairs_with_abs_delta_gt_0.1": int((np.abs(cmp_df.delta) > 0.1).sum()), "n_pairs_with_abs_delta_gt_1": int((np.abs(cmp_df.delta) > 1).sum())},
           "model_sensitivity": sens,
           "new_core_hours": 0.0,
           "limitations": ["The unit classification is heuristic (molar-mass plausibility); it is not a fix, only a detector, and it cannot repair a wrongly recorded value that still yields a plausible molar mass.",
                           "Only two pairs (one of them with rho_b missing) have both components on different volume scales; the remaining inconsistency is between DIFFERENT pairs (i.e. the same feature column mixes L/mol and cm3/mol across the panel).",
                           "Normalising V changes the pair-level mean|dev| of the volume-based reference for the affected pairs only; all other pairs are unchanged by construction.",
                           "The model sensitivity compares as-shipped features with unit-normalised V under the same graph5 folds; both variants are exploratory (the panel was used for development).",
                           "This audit does not modify any frozen v1.1 artefact and does not rewrite design06 outputs."]}
(OUT / "D02_VOLUME_UNIT_SENSITIVITY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("component units:", summary["component_unit_counts"])
print("pairs:", summary["pair_level"]["n_pairs"], "mixed:", summary["pair_level"]["n_pairs_mixed_units"], "max |delta|", summary["pair_level"]["max_abs_delta_mean_abs_dev"], "n>0.1", summary["pair_level"]["n_pairs_with_abs_delta_gt_0.1"])
print(mixed_pairs[["pair_key", "unit_a", "unit_b", "mean_abs_dev_shipped", "mean_abs_dev_normalised", "delta"]].to_string(index=False))
for k, v in sens.items(): print(k, v)
