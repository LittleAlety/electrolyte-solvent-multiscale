# -*- coding: utf-8 -*-
"""G08: does the recalibration that helps out-of-fold on design06 (G07) actually help on the EXTERNAL set (G04)?

Procedure:
 1. build the design06 training predictions OUT-OF-FOLD (frozen graph5 folds) for the pair-level target mean|dev|;
 2. fit the recalibrator (linear / isotonic) on those out-of-fold training predictions -> no in-sample optimism, no leakage;
 3. apply the same recalibrator to the EXTERNAL predictions produced by G04 (models trained on the full design06 panel);
 4. report the external MAE / bias before and after recalibration, against the same two constant baselines.
Outputs outputs/uer_v1_2/external/G08_EXTERNAL_RECALIBRATED.csv, G08_EXTERNAL_RECALIBRATED.json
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
EXT = ROOT / "outputs/uer_v1_2/external"; Q3 = ROOT / "outputs/uer_v1_2/q3"; OUT = EXT
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.isotonic import IsotonicRegression
SEED = 20261226
tr = pd.read_csv(ROOT / "outputs/design06/data/points.csv.gz")
tr["abs_dev"] = (tr.eps_meas - (tr.phi_meas * tr.eps_a + (1 - tr.phi_meas) * tr.eps_b)).abs()
curves = pd.read_csv(ROOT / "outputs/design06/data/curves.csv"); folds = pd.read_csv(ROOT / "outputs/design06/folds/main_folds.csv")
resolved = pd.read_csv(Q3 / "D02_VOLUME_UNITS_RESOLVED.csv")
fac = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in resolved.itertuples()}
cur = curves.copy(); cur["f_a"] = [fac.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]; cur["f_b"] = [fac.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
L0B_E03 = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
base = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
base = base.merge(cur.sort_values("curve_id").groupby("pair_key")[L0B_E03].first().reset_index(), on="pair_key", how="left")
pts = tr.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = (pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b)).abs()
pair = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(base, on="pair_key", how="left")
pair["stratum"] = pair.stratum.fillna("unknown")
pair = pair[pair.dev_mean.notna()].merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair = pair[pair.fold.notna()].sort_values("pair_key").reset_index(drop=True)
_sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float); STRATUM_COLS = list(_sd.columns)
pair = pd.concat([pair.reset_index(drop=True), _sd.reset_index(drop=True)], axis=1)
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
    if fs == "L0b": X = np.column_stack([X, rows[L0B_E03].to_numpy(float), rows[STRATUM_COLS].to_numpy(float)])
    return X
# external evaluation table (G04): predictions already computed by models trained on the FULL design06 panel
ev = pd.read_csv(EXT / "G04_EXTERNAL_WITH_V_EVAL.csv")
# external pure-component table (G03) to rebuild the external feature rows
pure = pd.read_csv(EXT / "G03_JCED9B01100_PURE.csv"); P = pure.set_index("reg")
MODELS = ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10")
rows = []
for variant in ("shipped", "resolved"):
    for fs in ("L0a", "L0b"):
        for kind in MODELS:
            # (a) out-of-fold design06 predictions -> recalibrator training data
            oof_pred, oof_true = [], []
            for fold in sorted(pair.fold.unique()):
                trn = pair[pair.fold != fold]; tst = pair[pair.fold == fold]
                if len(tst) < 3: continue
                m = build(kind).fit(design(trn, variant, fs), trn.dev_mean.to_numpy(float))
                oof_pred += list(m.predict(design(tst, variant, fs))); oof_true += list(tst.dev_mean.to_numpy(float))
            oof_pred = np.asarray(oof_pred, float); oof_true = np.asarray(oof_true, float)
            lin = np.polyfit(oof_pred, oof_true, 1)
            iso = IsotonicRegression(out_of_bounds="clip").fit(oof_pred, oof_true)
            # (b) full-panel model -> external predictions (recomputed here to be self-contained)
            full = build(kind).fit(design(pair, variant, fs), pair.dev_mean.to_numpy(float))
            train_mean = float(pair.dev_mean.mean())
            for r in ev.itertuples():
                a = P.loc[int(r.reg_a)]; b = P.loc[int(r.reg_b)]
                Va = float(a.V_L_per_mol); Vb = float(b.V_L_per_mol)
                Xa = np.array([[float(a.eps_pure), float(b.eps_pure)] + ([Va, Vb])], float)
                Xb = np.column_stack([Xa, np.full((1, len(L0B_E03)), np.nan), np.zeros((1, len(STRATUM_COLS)))])
                X = Xa if fs == "L0a" else Xb
                p = float(full.predict(X)[0])
                rows.append({"variant": variant, "feature_set": fs, "model": kind, "pair": r.pair,
                             "observed_mean_abs_dev": float(r.observed_mean_abs_dev), "prediction_raw": p,
                             "prediction_linear": float(np.polyval(lin, p)), "prediction_isotonic": float(iso.predict([p])[0]),
                             "baseline_zero": 0.0, "baseline_training_mean": train_mean})
res = pd.DataFrame(rows); res.to_csv(OUT / "G08_EXTERNAL_RECALIBRATED.csv", index=False)
def met(df, col):
    e = (df[col] - df.observed_mean_abs_dev).abs()
    return {"mae": round(float(e.mean()), 4), "bias": round(float((df[col] - df.observed_mean_abs_dev).mean()), 4),
            "rmse": round(float(np.sqrt(((df[col] - df.observed_mean_abs_dev) ** 2).mean())), 4), "n": int(len(df))}
summary = {"schema": "uer.v1_2.g08_external_recalibrated/1.0", "generated_at": rg.now_iso(),
           "question": "does the recalibration that helps out-of-fold on design06 also improve the EXTERNAL (G04) predictions?",
           "procedure": "recalibrator fitted on the OUT-OF-FOLD design06 predictions (no leakage), applied to the external predictions of the full-panel model",
           "n_external_pairs": int(res.pair.nunique()),
           "results": {f"{v}|{fs}|{k}": {c: met(g, c) for c in ("prediction_raw", "prediction_linear", "prediction_isotonic", "baseline_zero", "baseline_training_mean")}
                       for (v, fs, k), g in res.groupby(["variant", "feature_set", "model"])},
           "new_core_hours": 0.0,
           "limitations": ["The external set has 8 pairs, so the external MAE differences of a few hundredths are not statistically meaningful; this is a direction check, not a test.",
                           "Isotonic regression clips outside the training prediction range, and the external predictions (about 1-2) sit at the LOW end of the design06 prediction range, so the isotonic map is evaluated exactly where it is least constrained.",
                           "The recalibrator is fitted on the design06 pair-level target while the external target is defined from the paper's own pure-component molar volumes - internally consistent but not identical definitions.",
                           "Recalibration is a post-hoc map; it cannot create information the features do not carry, and it does not address the volume-unit artefact inside the features.",
                           "No external data was used to fit anything in this round; the external set was used only for evaluation."]}
(OUT / "G08_EXTERNAL_RECALIBRATED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for key in ("shipped|L0a|svr_C10", "shipped|L0b|huber", "resolved|L0b|huber", "shipped|L0a|ridge_a1"):
    v = summary["results"][key]
    print(f"{key:28s} raw MAE {v['prediction_raw']['mae']:7.4f} bias {v['prediction_raw']['bias']:+7.4f} | linear {v['prediction_linear']['mae']:7.4f} | iso {v['prediction_isotonic']['mae']:7.4f} | const {v['baseline_training_mean']['mae']:7.4f}")
