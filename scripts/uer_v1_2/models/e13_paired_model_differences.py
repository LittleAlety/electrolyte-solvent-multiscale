# -*- coding: utf-8 -*-
"""E13 last part: paired model-vs-model differences on the 119-pair design06 panel (graph5 OOF predictions from
E14_OOF_PREDICTIONS.csv). For each feature set and each unordered pair of the six fitted main models (ridge_a1, elasticnet_a0.03,
huber, svr_C10, random_forest, extra_trees): delta MAE = MAE_A - MAE_B (negative = A better), delta RMSE, 95% CI from a cluster
bootstrap over the 34 graph components (B=2000, seed 20261226), bootstrap probability that A is better, and the fraction of pairs
on which A has smaller |error| than B. Zero new compute.
Outputs outputs/uer_v1_2/q4/E13_PAIRED_MODEL_DIFFERENCES.csv, E13_PAIRED_MODEL_DIFFERENCES.json
"""
from __future__ import annotations
import json, sys
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
Q4 = ROOT / "outputs/uer_v1_2/q4"; SEED = 20261226; B = 2000
oof = pd.read_csv(Q4 / "E14_OOF_PREDICTIONS.csv")
MODELS = ["ridge_a1", "elasticnet_a0.03", "huber", "svr_C10", "random_forest", "extra_trees"]
FS = ["L0a_endpoints", "L0b_pure_component_extended"]
rng = np.random.default_rng(SEED)
rows = []
for fs in FS:
    sub = oof[oof.feature_set == fs]
    keys = sub[sub.model == "ridge_a1"][["pair_key", "component", "fold", "y_true"]].reset_index(drop=True)
    y = keys.y_true.to_numpy(float); comps = keys.component.astype(str).to_numpy(); uniq = sorted(set(comps)); cidx = {c: np.where(comps == c)[0] for c in uniq}
    boot = [np.concatenate([cidx[c] for c in rng.choice(uniq, size=len(uniq), replace=True)]) for _ in range(B)]
    err = {}
    for m in MODELS:
        p = sub[sub.model == m].set_index("pair_key").loc[keys.pair_key, "y_pred"].to_numpy(float)
        err[m] = np.abs(y - p)
    for a, b in combinations(MODELS, 2):
        ea, eb = err[a], err[b]
        d_mae = float(ea.mean() - eb.mean()); d_rmse = float(np.sqrt((ea ** 2).mean()) - np.sqrt((eb ** 2).mean()))
        bs_mae = np.array([ea[idx].mean() - eb[idx].mean() for idx in boot])
        bs_rmse = np.array([np.sqrt((ea[idx] ** 2).mean()) - np.sqrt((eb[idx] ** 2).mean()) for idx in boot])
        rows.append({"feature_set": fs, "model_a": a, "model_b": b, "mae_a": round(float(ea.mean()), 4), "mae_b": round(float(eb.mean()), 4),
                     "delta_mae_a_minus_b": round(d_mae, 4), "delta_mae_ci95_low": round(float(np.quantile(bs_mae, 0.025)), 4), "delta_mae_ci95_high": round(float(np.quantile(bs_mae, 0.975)), 4),
                     "delta_mae_ci_excludes_zero": bool(np.quantile(bs_mae, 0.025) > 0 or np.quantile(bs_mae, 0.975) < 0),
                     "bootstrap_prob_a_better_mae": round(float((bs_mae < 0).mean()), 4),
                     "delta_rmse_a_minus_b": round(d_rmse, 4), "delta_rmse_ci95_low": round(float(np.quantile(bs_rmse, 0.025)), 4), "delta_rmse_ci95_high": round(float(np.quantile(bs_rmse, 0.975)), 4),
                     "delta_rmse_ci_excludes_zero": bool(np.quantile(bs_rmse, 0.025) > 0 or np.quantile(bs_rmse, 0.975) < 0),
                     "paired_pairwise_win_fraction_a_better": round(float((ea < eb).mean()), 4), "paired_tie_fraction": round(float((ea == eb).mean()), 4), "n_pairs": int(len(y)), "B": B, "new_core_hours": 0.0})
res = pd.DataFrame(rows); res.to_csv(Q4 / "E13_PAIRED_MODEL_DIFFERENCES.csv", index=False)
sig = res[res.delta_mae_ci_excludes_zero]
summary = {"schema": "uer.v1_2.e13_paired_model_differences/1.0", "generated_at": rg.now_iso(), "seed": SEED, "B": B, "n_pairs": 119, "n_components": int(len(set(oof.component))),
           "models": MODELS, "n_pairwise_comparisons": int(len(res)), "n_delta_mae_ci_excluding_zero": int(len(sig)),
           "significant_delta_mae": [{"feature_set": r.feature_set, "model_a": r.model_a, "model_b": r.model_b, "delta_mae_a_minus_b": r.delta_mae_a_minus_b, "ci95": [r.delta_mae_ci95_low, r.delta_mae_ci95_high], "bootstrap_prob_a_better": r.bootstrap_prob_a_better_mae} for r in sig.itertuples()],
           "n_delta_rmse_ci_excluding_zero": int(res.delta_rmse_ci_excludes_zero.sum()),
           "per_pairwise": res.to_dict("records"), "new_core_hours": 0.0,
           "limitations": ["Exploratory: graph5 OOF predictions, fixed a-priori hyperparameters, design06 panel; no multiplicity adjustment across the 30 comparisons (a Bonferroni-type reading would require stronger evidence than a single 95% CI excluding zero).",
                           "Cluster bootstrap resamples the 34 graph components with replacement (pairs within a component kept together); negative delta_mae means model_a has lower MAE than model_b.",
                           "Only the six fitted main models; nested-CV variants, E07 structure models and E08 block models are not part of this paired matrix."]}
(Q4 / "E13_PAIRED_MODEL_DIFFERENCES.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("n comparisons", len(res), "| delta MAE CI excl 0:", len(sig), "| delta RMSE CI excl 0:", int(res.delta_rmse_ci_excludes_zero.sum()))
print(res[["feature_set", "model_a", "model_b", "mae_a", "mae_b", "delta_mae_a_minus_b", "delta_mae_ci95_low", "delta_mae_ci95_high", "delta_mae_ci_excludes_zero", "bootstrap_prob_a_better_mae", "paired_pairwise_win_fraction_a_better"]].round(3).to_string(index=False))
