# -*- coding: utf-8 -*-
"""G02 RETROSPECTIVE external evaluation (explicitly NOT blind): the only frozen-compatible model that can be applied to the
NMA+DMA external pair without pure-component molar volumes is the eps-endpoints-only Ridge(alpha=1) model trained on all 119
design06 pairs (target dev_mean = mean |eps_mix - [(1-phi)eps_a + phi eps_b]|). The ThermoML file has no density, so V_a/V_b and
hence the full L0a/L0b models cannot be applied (BLOCKER B004). For each of the 10 temperatures we predict the pair-level
dev_mean from (eps_NMA(T), eps_DMA(T)) and compare with the observed mean |dev| of the 9 interior points at that T.
Plan fixed in this script BEFORE computing the external metrics (model spec: Ridge alpha=1, features [eps_a, eps_b], train on all
119 design06 pairs, standardise; baselines: zero deviation and design06 training-mean). Zero new compute.
Outputs outputs/uer_v1_2/external/G02_RETROSPECTIVE_EVAL.csv, G02_RETROSPECTIVE_EVAL.json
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
WS = rg.WS
EXT = ROOT / "outputs/uer_v1_2/external"; Q4 = ROOT / "outputs/uer_v1_2/q4"; D06 = ROOT / "outputs/design06"
SEED = 20261226
PLAN = {"evaluation_type": "RETROSPECTIVE (not blind): external values were inspected in v1.2 rounds 6 and 15",
        "model": "Ridge(alpha=1.0) on features [eps_a, eps_b] (standardised), target dev_mean, trained on all 119 design06 pairs",
        "why_this_model": "the ThermoML file has no density -> V_a, V_b missing -> L0a/L0b models cannot be applied (BLOCKER B004); the eps-endpoints-only model is the only frozen-compatible reduced model",
        "external_inputs": "per temperature T: eps_a = pure NMA (component 1) permittivity at T, eps_b = pure DMA (component 2) permittivity at T, from the pure-component blocks of the same ThermoML file",
        "external_target": "observed mean |dev| over the 9 interior mole-fraction points at each T (analog of design06 dev_mean)",
        "metrics": ["MAE over 10 temperatures", "RMSE", "bias (mean predicted - observed)", "R2 across the 10 temperature means"], "n_external_points": 10}
# design06 training data
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
first = curves.sort_values("curve_id").groupby("pair_key")[["eps_a", "eps_b"]].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
assert len(pair) == 119
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
X = pair[["eps_a", "eps_b"]].to_numpy(float); y = pair["dev_mean"].to_numpy(float)
mdl = make_pipeline(StandardScaler(), Ridge(alpha=1.0, random_state=SEED)); mdl.fit(X, y)
coef = mdl.named_steps["ridge"].coef_.tolist(); intercept = float(mdl.named_steps["ridge"].intercept_); mean_eps = mdl.named_steps["standardscaler"].mean_.tolist(); scale_eps = mdl.named_steps["standardscaler"].scale_.tolist()
train_pred = mdl.predict(X); train_insample = {"r2": round(float(1 - ((y - train_pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - train_pred).mean()), 4)}
# graph5 OOF reference for the same spec (E08 base eps_only, Ridge a1)
oof_r2 = 0.3392
train_mean = float(y.mean()); zero_mae = float(np.abs(y).mean())
# external data
frozen = pd.read_csv(EXT / "G02_NMA_DMA_PERMITTIVITY.csv")
dev = pd.read_csv(EXT / "G01_THERMOML_DEVIATIONS.csv"); dev = dev[dev["doi"] == "10.1021/je9002515"]
pure = frozen[frozen["n_components_in_block"] == 1]
pure_nma = pure[pure["components"].astype(str) == "1"].set_index("temperature_K")["eps_relative"].to_dict()
pure_dma = pure[pure["components"].astype(str) == "2"].set_index("temperature_K")["eps_relative"].to_dict()
rows = []
for T in sorted(pure_nma):
    g = dev[(dev["temperature_K"] == T) & (dev["is_interior"] == True)]
    obs = float(g["dev_mole_fraction_linear"].abs().mean()); obs_signed = float(g["dev_mole_fraction_linear"].mean()); n = int(len(g))
    ea, eb = float(pure_nma[T]), float(pure_dma[T])
    pred = float(mdl.predict(np.array([[ea, eb]]))[0])
    rows.append({"temperature_K": T, "n_interior_points": n, "eps_NMA_pure": ea, "eps_DMA_pure": eb, "observed_dev_mean_abs": round(obs, 4), "observed_dev_mean_signed": round(obs_signed, 4),
                 "predicted_dev_mean_eps_only_ridge_a1": round(pred, 4), "error_pred_minus_obs": round(pred - obs, 4), "abs_error": round(abs(pred - obs), 4),
                 "baseline_zero_pred_abs_error": round(obs, 4), "baseline_design06_mean_pred": round(train_mean, 4), "baseline_design06_mean_abs_error": round(abs(train_mean - obs), 4)})
ev = pd.DataFrame(rows); ev.to_csv(EXT / "G02_RETROSPECTIVE_EVAL.csv", index=False)
obs = ev["observed_dev_mean_abs"].to_numpy(); pred = ev["predicted_dev_mean_eps_only_ridge_a1"].to_numpy()
def met(pp):
    return {"mae": round(float(np.abs(pp - obs).mean()), 4), "rmse": round(float(np.sqrt(((pp - obs) ** 2).mean())), 4), "bias_pred_minus_obs": round(float((pp - obs).mean()), 4),
            "r2_across_T": round(float(1 - ((obs - pp) ** 2).sum() / ((obs - obs.mean()) ** 2).sum()), 4) if ((obs - obs.mean()) ** 2).sum() > 0 else None}
res = {"schema": "uer.v1_2.g02_retrospective_eval/1.0", "generated_at": rg.now_iso(), "plan_fixed_before_metrics": PLAN,
       "training": {"n_pairs": 119, "target_mean": round(train_mean, 4), "in_sample": train_insample, "graph5_oof_r2_reference_E08": oof_r2, "ridge_coef_standardised": [round(c, 4) for c in coef], "ridge_intercept": round(intercept, 4), "scaler_mean": [round(m, 4) for m in mean_eps], "scaler_scale": [round(s, 4) for s in scale_eps]},
       "external_evaluation": {"n_temperatures": int(len(ev)), "model": met(pred), "baseline_zero_deviation": met(np.zeros(len(obs))), "baseline_design06_training_mean": met(np.full(len(obs), train_mean)), "baseline_oracle_constant_observed_T_mean": met(np.full(len(obs), float(obs.mean())))},
       "per_temperature": ev.to_dict("records"),
       "verdict": "RETROSPECTIVE ONLY. The eps-endpoints-only Ridge model (trained on 119 design06 pairs, graph5 OOF R2 0.3392) is applied to the NMA+DMA external pair at 10 temperatures; see metrics. Because the external pair is a strongly non-ideal amide-amide mixture (mean |dev| 7.9-24.5, far outside the design06 dev_mean range up to 17.6 and mostly > 3), and because the model only sees the two pure permittivities, this is a stress test of the reduced model, not a test of the full L0a/L0b models. It is NOT blind and NOT confirmatory.",
       "new_core_hours": 0.0,
       "limitations": ["NOT blind: external values were already inspected in v1.2 rounds 6 and 15.",
                       "Features: design06 eps_a/eps_b are the pure-solvent permittivities tabulated for each pair (mostly ~298 K); the external inputs are pure NMA/DMA permittivities at 303.15-393.15 K, so at T>298 K the feature values are not on the same temperature footing as training (extrapolation in T).",
                       "External target is the mean |dev| over the 9 interior points at each T (analog of dev_mean); the design06 dev_mean is averaged over the measured points of each pair curve (which include different x/T coverage).",
                       "Only the eps-endpoints-only Ridge model is applicable without molar volumes; L0a/L0b/full models are NOT evaluated on this pair (BLOCKER B004).",
                       "Licence not formally cleared; raw data not redistributed."]}
(EXT / "G02_RETROSPECTIVE_EVAL.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(res["training"], ensure_ascii=False)); print(json.dumps(res["external_evaluation"], ensure_ascii=False))
print(ev[["temperature_K", "eps_NMA_pure", "eps_DMA_pure", "observed_dev_mean_abs", "predicted_dev_mean_eps_only_ridge_a1", "abs_error"]].to_string(index=False))
