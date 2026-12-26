# -*- coding: utf-8 -*-
"""E08 re-run on the UNIT-CORRECTED panel: do the block-level conclusions (which physics block carries real signal) survive
when the molar volumes are unit-corrected?

Protocols (as in E08): base eps-only; add-one of each block (molar volume, classical descriptors, hbond/composition pair
descriptors, stratum dummies); dimension-matched random-noise (20 reps) and row-permutation (20 reps) controls per block;
full L0b minus each block. Ridge(alpha=1) primary. Shipped vs resolved side by side.
Zero new compute. Outputs outputs/uer_v1_2/q4/E08_UNIT_CORRECTED.csv, E08_UNIT_CORRECTED.json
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
CLASSICAL = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBD_diff", "HBA_mean", "HBA_diff", "LogP_mean", "LogP_diff", "RotB_mean", "RotB_diff", "Rings_mean", "Rings_diff", "Fsp3_mean", "Fsp3_diff", "Heavy_mean", "Heavy_diff"]
HBOND = ["hb_complement", "hb_sum", "hba_sum", "size_ratio", "logp_diff", "charge_polarity_diff"]
pf = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
pf = pf.merge(curves.sort_values("curve_id").groupby("pair_key")[CLASSICAL + HBOND].first().reset_index(), on="pair_key", how="left")
pts = points.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = np.abs(pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b))
pm = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(pf, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pm = pm[pm.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True); pm["stratum"] = pm.stratum.fillna("unknown")
sd = pd.get_dummies(pm["stratum"], prefix="stratum").astype(float)
y = pm.dev_mean.to_numpy(float); ff = pm.fold.astype(int).to_numpy()
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def cv(X):
    pred = np.full(len(y), np.nan)
    for f in sorted(set(ff)):
        tr = ff != f; te = ff == f
        m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0, random_state=SEED)).fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
    return {"r2": round(float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - pred).mean()), 4)}
eps = pm[["eps_a", "eps_b"]].to_numpy(float)
cls = pm[CLASSICAL].to_numpy(float); hb = pm[HBOND].to_numpy(float); sdv = sd.to_numpy(float)
BLOCKS = {"molar_volume": {"shipped": pm[["V_a", "V_b"]].to_numpy(float), "resolved": pm[["V_a_L", "V_b_L"]].to_numpy(float)},
          "classical_descriptors": {"shipped": cls, "resolved": cls}, "hbond_pair_descriptors": {"shipped": hb, "resolved": hb}, "stratum": {"shipped": sdv, "resolved": sdv}}
rows = []; ctrl_rows = []
rng = np.random.default_rng(SEED)
for variant in ("shipped", "resolved"):
    base = cv(eps); rows.append({"protocol": "base_eps_only", "block": "eps_only", "variant": variant, **base})
    for bname, variants in BLOCKS.items():
        Xb = variants[variant]
        real = cv(np.column_stack([eps, Xb])); rows.append({"protocol": "add_one", "block": bname, "variant": variant, **real})
        noise = []; perm = []
        for rep in range(20):
            r2 = rng.standard_normal((len(y), Xb.shape[1]))
            noise.append(cv(np.column_stack([eps, r2])))
            perm.append(cv(np.column_stack([eps, Xb[rng.permutation(len(y)), :]])))
        nz = np.array([n["r2"] for n in noise]); pmv = np.array([p["r2"] for p in perm])
        ctrl_rows.append({"block": bname, "variant": variant, "real_r2": real["r2"], "noise_r2_mean": round(float(nz.mean()), 4), "noise_r2_sd": round(float(nz.std(ddof=1)), 4),
                          "perm_r2_mean": round(float(pmv.mean()), 4), "perm_r2_sd": round(float(pmv.std(ddof=1)), 4), "perm_r2_p95": round(float(np.quantile(pmv, 0.95)), 4),
                          "real_above_perm_p95": bool(real["r2"] > float(np.quantile(pmv, 0.95))), "real_above_perm_max": bool(real["r2"] > float(pmv.max())), "n_reps": 20})
    full = np.column_stack([eps, BLOCKS["molar_volume"][variant], cls, hb, sdv]); rows.append({"protocol": "full_all_blocks", "block": "all", "variant": variant, **cv(full)})
    for bname, variants in BLOCKS.items():
        cols = [eps]
        if bname != "molar_volume": cols.append(BLOCKS["molar_volume"][variant])
        else: pass
        if bname != "classical_descriptors": cols.append(cls)
        if bname != "hbond_pair_descriptors": cols.append(hb)
        if bname != "stratum": cols.append(sdv)
        rows.append({"protocol": "leave_one_out_from_full", "block": bname, "variant": variant, **cv(np.column_stack(cols))})
res = pd.DataFrame(rows); res.to_csv(Q4 / "E08_UNIT_CORRECTED.csv", index=False)
ctrl = pd.DataFrame(ctrl_rows); ctrl.to_csv(Q4 / "E08_UNIT_CORRECTED_CONTROLS.csv", index=False)
summary = {"schema": "uer.v1_2.e08_unit_corrected/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(y)),
           "blocks": {k: int(v["shipped"].shape[1]) for k, v in BLOCKS.items()},
           "base_eps_only": {v: rows[0] if v == "shipped" else [r for r in rows if r["protocol"] == "base_eps_only" and r["variant"] == v][0] for v in ("shipped", "resolved")},
           "add_one": {f"{r['block']}|{r['variant']}": {"r2": r["r2"], "mae": r["mae"]} for r in res[res.protocol == "add_one"].to_dict("records")},
           "controls": ctrl.to_dict("records"), "full": {r["variant"]: {"r2": r["r2"], "mae": r["mae"]} for r in res[res.protocol == "full_all_blocks"].to_dict("records")},
           "leave_one_out": {f"{r['block']}|{r['variant']}": {"r2": r["r2"], "mae": r["mae"]} for r in res[res.protocol == "leave_one_out_from_full"].to_dict("records")},
           "new_core_hours": 0.0,
           "limitations": ["Same folds, model and control design as E08; only the V columns differ between variants.",
                           "The resolved V values rest on structure-derived reference molar masses (D02) and are not yet verified against the original papers (BLOCKER B005).",
                           "Noise/permutation controls are re-drawn per variant (same generator seed), so their sampling differs slightly between variants.",
                           "All comparisons are exploratory (the panel was used for development)."]}
(Q4 / "E08_UNIT_CORRECTED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(res.to_string(index=False)); print(ctrl.to_string(index=False))
