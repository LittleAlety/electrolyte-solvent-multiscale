# -*- coding: utf-8 -*-
"""G12: two follow-ups to G11 (tetraglyme + carbonate external evaluation).

 (a) LOW-DEVIATION REGIME: is the G11 failure a range floor of the models, or the same low-deviation over-prediction seen
     out-of-fold on design06? Uses the G07 out-of-fold predictions for the unit-corrected (resolved) variants.
 (b) RECALIBRATION ON G11: does the recalibration fitted on design06 OOF predictions (G08) rescue the carbonate set?
     Applies linear / isotonic recalibrators fitted on the G07 OOF predictions to the G11 model predictions.
Outputs outputs/uer_v1_2/external/G12_LOW_DEVIATION_REGIME.json, G12_G11_RECALIBRATED.csv
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
EXT = ROOT / "outputs/uer_v1_2/external"; Q4 = ROOT / "outputs/uer_v1_2/q4"
g7 = pd.read_csv(Q4 / "G07_RECALIBRATION_CV.csv")
g7 = g7[g7.recalibration == "identity"].copy()
g11 = pd.read_csv(EXT / "G11_EXTERNAL_TETRAGLYME_EVAL.csv")
g11["observed_mean_abs_dev"] = g11["observed_mean_abs_dev"].astype(float)
# ---- (a) low-deviation regime out-of-fold ----
regime = {}
for key in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
    for fs in ("L0a", "L0b"):
        s = g7[(g7.variant == "resolved") & (g7.feature_set == fs) & (g7.model == key)]
        low = s[s.true_mean_abs_dev < 0.5]; mid = s[(s.true_mean_abs_dev >= 0.5) & (s.true_mean_abs_dev < 1.5)]; high = s[s.true_mean_abs_dev >= 1.5]
        regime[f"{fs}|{key}"] = {
            "oof_pred_min": round(float(s.prediction_raw.min()), 3), "oof_pred_median": round(float(s.prediction_raw.median()), 3), "oof_pred_max": round(float(s.prediction_raw.max()), 3),
            "true_min": round(float(s.true_mean_abs_dev.min()), 4),
            "low_true_lt_0.5": {"n": int(len(low)), "true_mean": round(float(low.true_mean_abs_dev.mean()), 4), "pred_mean": round(float(low.prediction_raw.mean()), 4),
                                "bias": round(float((low.prediction_raw - low.true_mean_abs_dev).mean()), 4)},
            "mid_0.5_1.5": {"n": int(len(mid)), "true_mean": round(float(mid.true_mean_abs_dev.mean()), 4), "pred_mean": round(float(mid.prediction_raw.mean()), 4),
                            "bias": round(float((mid.prediction_raw - mid.true_mean_abs_dev).mean()), 4)},
            "high_ge_1.5": {"n": int(len(high)), "true_mean": round(float(high.true_mean_abs_dev.mean()), 4), "pred_mean": round(float(high.prediction_raw.mean()), 4),
                            "bias": round(float((high.prediction_raw - high.true_mean_abs_dev).mean()), 4)},
        }
true_all = g7[g7.feature_set == "L0a"][["true_mean_abs_dev"]].drop_duplicates()
share_low = float((true_all.true_mean_abs_dev < 0.37).mean())
# ---- (b) recalibration on G11 ----
rows = []
for fs in ("L0a", "L0b"):
    for key in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
        s = g7[(g7.variant == "resolved") & (g7.feature_set == fs) & (g7.model == key)]
        oof_p = s.prediction_raw.to_numpy(float); oof_y = s.true_mean_abs_dev.to_numpy(float)
        lin = np.polyfit(oof_p, oof_y, 1)
        iso = IsotonicRegression(out_of_bounds="clip").fit(oof_p, oof_y)
        col = f"pred_{fs}_{key}"
        p = g11[col].to_numpy(float); y = g11.observed_mean_abs_dev.to_numpy(float)
        for cname, pv in (("raw", p), ("linear", np.polyval(lin, p)), ("isotonic", iso.predict(p))):
            e = np.abs(pv - y)
            rows.append({"feature_set": fs, "model": key, "recalibration": cname, "mae": round(float(e.mean()), 4), "bias": round(float((pv - y).mean()), 4), "n": int(len(y))})
res = pd.DataFrame(rows); res.to_csv(EXT / "G12_G11_RECALIBRATED.csv", index=False)
zero_mae = round(float(np.abs(g11.observed_mean_abs_dev).mean()), 4)
best = {f"{fs}|{k}": {r.recalibration: r.mae for r in res[(res.feature_set == fs) & (res.model == k)].itertuples()} for fs in ("L0a", "L0b") for k in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10")}
any_better = {k: v for k, v in best.items() if min(v.values()) < zero_mae}
summary = {"schema": "uer.v1_2.g12_low_deviation_regime/1.0", "generated_at": rg.now_iso(),
           "part_a_low_deviation_regime_out_of_fold": regime,
           "design06_share_true_below_0.37": round(share_low, 4),
           "part_b_recalibration_on_g11": best, "zero_deviation_baseline_mae": zero_mae,
           "models_beating_zero_after_recalibration": any_better,
           "new_core_hours": 0.0,
           "verdict": "the G11 failure is NOT a hard prediction-range floor (the out-of-fold predictions of the same models reach near zero or negative) but the SAME low-deviation over-prediction seen out-of-fold on design06: for the 44 pairs with true mean|dev| < 0.5 the models predict 0.60-0.74 on average (bias +0.34 to +0.48) and for the 32 with true >= 1.5 they under-predict (bias -1.37 to -2.23); 23.5% of design06 targets are below 0.37. Applying the design06-fitted recalibrators to G11 still does not beat the zero-deviation baseline (0.3295) for any model/recalibration combination, but isotonic recalibration brings the best L0b models close: ElasticNet 0.5484 -> 0.3422 (4% above zero), ridge 0.4877 -> 0.3641, huber 0.6180 -> 0.4656, SVR 1.3750 -> 1.1118; for L0a isotonic is neutral-to-worse; linear improves two L0b models (elasticnet -> 0.4146, ridge -> 0.4590) but worsens every L0a model",
           "limitations": ["G07 out-of-fold predictions come from 5-fold grouped CV with ~90-100 training pairs per fold, so the bin means are noisy.",
                           "The G11 external predictions come from models trained on the full design06 panel, while the recalibrators are fitted on out-of-fold predictions -> a slight mismatch in the prediction distribution.",
                           "n=10 external conditions; differences of a few hundredths are not meaningful."]}
(EXT / "G12_LOW_DEVIATION_REGIME.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("share of design06 targets below 0.37:", round(share_low, 4), "| zero-deviation baseline MAE:", zero_mae)
for k, v in regime.items():
    print(f"{k:26s} low(true {v['low_true_lt_0.5']['true_mean']:.3f}, pred {v['low_true_lt_0.5']['pred_mean']:.3f}, bias {v['low_true_lt_0.5']['bias']:+.3f})  high(bias {v['high_ge_1.5']['bias']:+.3f})")
print("models beating zero after recalibration:", any_better)
print(res[res.feature_set == "L0a"].to_string(index=False))
