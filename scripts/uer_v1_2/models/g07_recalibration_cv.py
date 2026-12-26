# -*- coding: utf-8 -*-
"""G07: can the range compression found in G06 be repaired by a post-hoc recalibration, without losing the ranking?

Design (all zero new compute):
  * outer evaluation = the frozen design06 graph5 folds (5 folds, grouped by component so a component never straddles folds);
  * for each fold: fit the frozen model on the training pairs, predict the held-out pairs, then fit the recalibrator
    ON THE TRAINING PREDICTIONS ONLY (no leakage of the held-out fold) and apply it to the held-out predictions;
  * recalibrators: (a) identity (no recalibration), (b) linear y = a + b*pred fitted on the training predictions,
    (c) isotonic regression (monotone, fitted on the training predictions);
  * metrics: MAE of the pair-level mean|dev| prediction, the slope of predicted-vs-true on the held-out pairs,
    the Pearson r (ranking), and the delta-MAE against the constant training-mean baseline.
Outputs outputs/uer_v1_2/q4/G07_RECALIBRATION_CV.csv, G07_RECALIBRATION_CV.json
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
OUT = ROOT / "outputs/uer_v1_2/q4"; Q3 = ROOT / "outputs/uer_v1_2/q3"
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.isotonic import IsotonicRegression
SEED = 20261226
tr = pd.read_csv(ROOT / "outputs/design06/data/points.csv.gz")
tr["abs_dev"] = (tr.eps_meas - (tr.phi_meas * tr.eps_a + (1 - tr.phi_meas) * tr.eps_b)).abs()
curves = pd.read_csv(ROOT / "outputs/design06/data/curves.csv")
folds = pd.read_csv(ROOT / "outputs/design06/folds/main_folds.csv")
resolved = pd.read_csv(Q3 / "D02_VOLUME_UNITS_RESOLVED.csv")
fac = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in resolved.itertuples()}
cur = curves.copy(); cur["f_a"] = [fac.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]; cur["f_b"] = [fac.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
L0B_E03 = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
base = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
base = base.merge(cur.sort_values("curve_id").groupby("pair_key")[L0B_E03].first().reset_index(), on="pair_key", how="left")
pts = tr.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = (pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b)).abs()
pair = pts.groupby("pair_key").agg(dev_mean=("dev", "mean"), n_points=("dev", "size")).reset_index().merge(base, on="pair_key", how="left")
pair["stratum"] = pair.stratum.fillna("unknown")
pair = pair[pair.dev_mean.notna()].merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair = pair[pair.fold.notna()].sort_values("pair_key").reset_index(drop=True)
# stratum dummies are built ONCE on the full pair set so train and test blocks have identical columns
_sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
pair = pd.concat([pair.reset_index(drop=True), _sd.reset_index(drop=True)], axis=1)
STRATUM_COLS = list(_sd.columns)
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
def design(rows, variant, fs):
    eps = rows[["eps_a", "eps_b"]].to_numpy(float)
    V = rows[["V_a_L", "V_b_L"]].to_numpy(float) if variant == "resolved" else rows[["V_a", "V_b"]].to_numpy(float)
    X = np.column_stack([eps, V])
    if fs == "L0b":
        X = np.column_stack([X, rows[L0B_E03].to_numpy(float), rows[STRATUM_COLS].to_numpy(float)])
    return X
rows_out = []
for variant in ("shipped", "resolved"):
    for fs in ("L0a", "L0b"):
        for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
            for fold in sorted(pair.fold.unique()):
                trn = pair[pair.fold != fold]; tst = pair[pair.fold == fold]
                if len(tst) < 3: continue
                ytr = trn.dev_mean.to_numpy(float)
                m = build(kind).fit(design(trn, variant, fs), ytr)
                ptr_tr = m.predict(design(trn, variant, fs)); ptr_te = m.predict(design(tst, variant, fs))
                base_const = float(ytr.mean())
                recal = {"identity": (lambda p: p),
                         "linear": (lambda p, a=ptr_tr, b=ytr: np.polyval(np.polyfit(a, b, 1), p)),
                         "isotonic": (lambda p, a=ptr_tr, b=ytr: IsotonicRegression(out_of_bounds="clip").fit(a, b).predict(p))}
                for cname, fn in recal.items():
                    p_te = np.asarray(fn(ptr_te), float)
                    y_te = tst.dev_mean.to_numpy(float)
                    for pk, pv, yt in zip(tst.pair_key, p_te, y_te):
                        rows_out.append({"variant": variant, "feature_set": fs, "model": kind, "fold": int(fold), "recalibration": cname,
                                         "pair_key": pk, "true_mean_abs_dev": float(yt), "prediction": float(pv),
                                         "prediction_raw": float(ptr_te[list(tst.pair_key).index(pk)]),
                                         "baseline_training_mean": base_const, "n_train": int(len(trn))})
res = pd.DataFrame(rows_out); res.to_csv(OUT / "G07_RECALIBRATION_CV.csv", index=False)
def summarize(df):
    e_raw = (df.prediction_raw - df.true_mean_abs_dev).abs(); e_cal = (df.prediction - df.true_mean_abs_dev).abs()
    e_base = (df.baseline_training_mean - df.true_mean_abs_dev).abs()
    out = {"n": int(len(df)), "mae_raw": round(float(e_raw.mean()), 4), "mae_calibrated": round(float(e_cal.mean()), 4),
           "mae_baseline": round(float(e_base.mean()), 4)}
    try:
        out["slope_calibrated"] = round(float(np.polyfit(df.prediction, df.true_mean_abs_dev, 1)[0]), 4)
        out["pearson_r_calibrated"] = round(float(np.corrcoef(df.prediction, df.true_mean_abs_dev)[0, 1]), 4)
        out["pearson_r_raw"] = round(float(np.corrcoef(df.prediction_raw, df.true_mean_abs_dev)[0, 1]), 4)
    except Exception:
        out["slope_calibrated"] = None; out["pearson_r_calibrated"] = None; out["pearson_r_raw"] = None
    out["mae_delta_vs_baseline"] = round(out["mae_calibrated"] - out["mae_baseline"], 4)
    return out
table = {}
for (variant, fs, kind), g in res.groupby(["variant", "feature_set", "model"]):
    for cname, gc in g.groupby("recalibration"):
        table[f"{variant}|{fs}|{kind}|{cname}"] = summarize(gc)
base_by = res.groupby(["variant", "feature_set", "model"]).apply(lambda g: round(float((g.baseline_training_mean - g.true_mean_abs_dev).abs().mean()), 4), include_groups=False).to_dict()
# ---- bin-wise OUT-OF-FOLD behaviour (does the low-end over-prediction survive out-of-fold?) ----
EDGES = [0.0, 0.5, 1.5, 3.0, 6.0, 10.0, 1e9]; LABELS = ["0-0.5", "0.5-1.5", "1.5-3", "3-6", "6-10", ">10"]
_id = res[res.recalibration == "identity"].copy()
_id["bin"] = pd.cut(_id.true_mean_abs_dev, bins=EDGES, labels=LABELS, right=False)
oof_bins = {}
for (variant, fs, kind), g in _id.groupby(["variant", "feature_set", "model"]):
    oof_bins[f"{variant}|{fs}|{kind}"] = {b: {"n": int((g.bin == b).sum()),
                                              "true_mean": round(float(g[g.bin == b].true_mean_abs_dev.mean()), 4) if (g.bin == b).any() else None,
                                              "pred_mean": round(float(g[g.bin == b].prediction_raw.mean()), 4) if (g.bin == b).any() else None,
                                              "bias": round(float((g[g.bin == b].prediction_raw - g[g.bin == b].true_mean_abs_dev).mean()), 4) if (g.bin == b).any() else None}
                                          for b in LABELS if (g.bin == b).any()}
oof_slopes = {}
for (variant, fs, kind), g in _id.groupby(["variant", "feature_set", "model"]):
    oof_slopes[f"{variant}|{fs}|{kind}"] = {"slope": round(float(np.polyfit(g.prediction_raw, g.true_mean_abs_dev, 1)[0]), 4),
                                            "pearson_r": round(float(np.corrcoef(g.prediction_raw, g.true_mean_abs_dev)[0, 1]), 4),
                                            "intercept": round(float(np.polyfit(g.prediction_raw, g.true_mean_abs_dev, 1)[1]), 4)}
summary = {"schema": "uer.v1_2.g07_recalibration_cv/1.0", "generated_at": rg.now_iso(),
           "question": "can a post-hoc recalibration (fitted on the training predictions only) repair the range compression found in G06 without destroying the ranking?",
           "design": {"outer": "frozen design06 graph5 folds (grouped by component), 5 folds", "recalibrators": ["identity", "linear", "isotonic"],
                      "leakage_control": "the recalibrator is fitted on the TRAINING fold predictions only and applied to the held-out fold",
                      "pairs": int(pair.pair_key.nunique()), "fold_sizes": {int(k): int(v) for k, v in pair.groupby("fold").pair_key.nunique().items()}},
           "out_of_fold_bins": oof_bins, "out_of_fold_slopes": oof_slopes,
           "results": table, "baseline_mae_by_model": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in base_by.items()},
           "new_core_hours": 0.0,
           "limitations": ["The recalibrator is fitted on only ~4/5 of the pairs (~90-100), so the slope estimates are noisy.",
                           "Isotonic regression cannot extrapolate beyond the training prediction range (clipped) - exactly the regime where the external set lives (small true deviations), so isotonic will mostly reproduce the identity there.",
                           "This is a post-hoc repair, not a new model: it does not change what information the features carry, and it does not address the unit-scale artefact in the features themselves.",
                           "The MAE here is the pair-level target (mean|dev|), so the numbers are not comparable with the G04 external MAE (which used a different reference definition).",
                           "No external data was used, so this cannot by itself license external deployment."]}
(OUT / "G07_RECALIBRATION_CV.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
keys = [k for k in table if k.startswith("shipped|L0b|huber|")]
for k in sorted(keys): print(f"{k:48s} {table[k]}")
print("---- L0a ridge shipped")
for k in sorted(k for k in table if k.startswith("shipped|L0a|ridge_a1|")): print(f"{k:48s} {table[k]}")
