# -*- coding: utf-8 -*-
"""E01 completion: unified model interface with fit / predict / predict_interval / estimate_cost /
get_feature_provenance / applicability / abstain / save / load, implemented for the main models on the design06 panel
(119 pairs, pre-registered graph5 folds). Everything is zero new compute.

Deliverables
  outputs/uer_v1_2/q4/E01_MODEL_INTERFACE.json          interface spec + per-model cards (metrics, cost class, provenance, limits)
  outputs/uer_v1_2/q4/E01_PREDICT_INTERVALS.csv          per pair x model: prediction, 90% interval, applicability flag, decision state
  outputs/uer_v1_2/q4/E01_SAVED_MODELS.json              serialised fitted state (median/scaler/model params) -> save/load round trip
"""
from __future__ import annotations
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolveparents[3] if False else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
Q4 = ROOT / "outputs/uer_v1_2/q4"; SEED = 20261226
D06 = ROOT / "outputs/design06"
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
assert len(pair) == 119
L0A = ["eps_a", "eps_b", "V_a", "V_b"]; L0B = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
FEATS = {"L0a_endpoints": (pair[L0A].to_numpy(float), L0A), "L0b_pure_component_extended": (np.column_stack([pair[L0B].to_numpy(float), sd.to_numpy(float)]), L0B + list(sd.columns))}
y = pair["dev_mean"].to_numpy(float); ff = pair["fold"].astype(int).to_numpy()
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor, LinearRegression
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

class UnifiedModel:
    """Unified interface: fit / predict / predict_interval / estimate_cost / get_feature_provenance / applicability / abstain / save / load."""
    def __init__(self, name, feature_set, kind, hp, cost_class="zero_new_compute"):
        self.name = name; self.feature_set = feature_set; self.kind = kind; self.hp = hp; self.cost_class = cost_class
        self.pipeline = None; self.residual_quantile_90 = None; self.applicability_lo = None; self.applicability_hi = None
        self.train_columns = None; self.train_target_mean = None
    # ---- interface -------------------------------------------------
    def fit(self, X, y, feature_names):
        self.train_columns = list(feature_names)
        if self.kind == "mean_baseline":
            self.train_target_mean = float(np.mean(y)); self.pipeline = None
        else:
            imp = SimpleImputer(strategy="median"); sc = StandardScaler()
            if self.kind == "ridge_a1": mdl = Ridge(alpha=1.0, random_state=SEED)
            elif self.kind == "ridge_a10": mdl = Ridge(alpha=10.0, random_state=SEED)
            elif self.kind == "elasticnet_a0.03": mdl = ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)
            elif self.kind == "huber": mdl = HuberRegressor(max_iter=2000)
            elif self.kind == "svr_C10": mdl = SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale")
            else: raise KeyError(self.kind)
            self.pipeline = make_pipeline(imp, sc, mdl).fit(np.asarray(X, float), np.asarray(y, float))
        self.applicability_lo = np.nanmin(np.asarray(X, float), axis=0); self.applicability_hi = np.nanmax(np.asarray(X, float), axis=0)
        return self
    def predict(self, X):
        X = np.asarray(X, float)
        if self.kind == "mean_baseline": return np.full(len(X), self.train_target_mean)
        return np.asarray(self.pipeline.predict(X)).ravel()
    def fit_intervals(self, residuals):
        """Empirical 90% absolute-residual quantile of the training-fold OOF residuals (paired with the model)."""
        self.residual_quantile_90 = float(np.quantile(np.abs(residuals), 0.90))
        return self
    def predict_interval(self, X):
        p = self.predict(X); h = self.residual_quantile_90
        return p - h, p + h, np.full(len(p), h)
    def estimate_cost(self):
        return {"new_core_hours": 0.0, "cost_class": self.cost_class, "note": "existing design06 features; no new quantum or sampling cost; historical feature-production cost not valued"}
    def get_feature_provenance(self):
        return {"feature_set": self.feature_set, "columns": self.train_columns, "provenance": "design06 outputs/design06/data/curves.csv pure-component fields (eps_a/eps_b pure permittivity endpoints; V_a/V_b pure molar volumes; MW/TPSA/HBD/HBA/LogP pure-component RDKit descriptors; dipole_product/hb_complement pure-component pair combinations) + stratum dummies; no mixture measurement (eps_meas/phi_meas/x/T) enters any feature"}
    def applicability(self, X):
        """True if every feature lies inside the training min/max envelope (per-feature box)."""
        X = np.asarray(X, float)
        inside = np.all((X >= self.applicability_lo - 1e-12) & (X <= self.applicability_hi + 1e-12), axis=1)
        return inside
    def abstain(self, X, target=None, tol=None):
        """Decision state per row: ABSTAIN (outside applicability or prediction interval excludes the classical zero-deviation
        reference within tol), else RECOMMEND. Uses the classical zero-deviation predictor (predict 0 deviation) as reference."""
        inside = self.applicability(X); p = self.predict(X)
        lo, hi, _ = self.predict_interval(X)
        states = []
        for i in range(len(p)):
            if not inside[i]: states.append("ABSTAIN_OUT_OF_APPLICABILITY")
            elif target is not None and tol is not None and (lo[i] > target + tol or hi[i] < target - tol): states.append("ABSTAIN_INTERVAL_EXCLUDES_TARGET")
            else: states.append("RECOMMEND")
        return states
    def save(self, path):
        import pickle
        state = {"name": self.name, "feature_set": self.feature_set, "kind": self.kind, "hp": self.hp, "cost_class": self.cost_class,
                 "train_columns": self.train_columns, "train_target_mean": self.train_target_mean, "residual_quantile_90": self.residual_quantile_90,
                 "applicability_lo": (None if self.applicability_lo is None else np.asarray(self.applicability_lo).tolist()),
                 "applicability_hi": (None if self.applicability_hi is None else np.asarray(self.applicability_hi).tolist())}
        if self.pipeline is not None:
            imp = self.pipeline.named_steps["simpleimputer"]; sc = self.pipeline.named_steps["standardscaler"]; mdl = self.pipeline.steps[-1][1]
            def _enc(v):
                if isinstance(v, np.ndarray): return v.tolist()
                if isinstance(v, (bool, np.bool_)): return bool(v)
                if isinstance(v, (np.floating, float)): return float(v)
                if isinstance(v, (np.integer, int)): return int(v)
                if v is None or isinstance(v, str): return v
                return None
            state["imputer_statistics"] = np.asarray(imp.statistics_).tolist()
            state["scaler_mean"] = np.asarray(sc.mean_).tolist(); state["scaler_scale"] = np.asarray(sc.scale_).tolist()
            state["model_params"] = {k: _enc(v) for k, v in mdl.get_params().items() if _enc(v) is not None}
            state["model_class"] = type(mdl).__name__
            state["model_coef"] = (np.asarray(mdl.coef_).tolist() if hasattr(mdl, "coef_") else None)
            state["model_intercept"] = (float(np.ravel(mdl.intercept_)[0]) if hasattr(mdl, "intercept_") else None)
        p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # the fitted pipeline object itself is pickled next to the JSON in the workspace evidence area (kept out of git)
        if self.pipeline is not None:
            pk = rg.WS / "08_evidence/uer_v1_2/models"; pk.mkdir(parents=True, exist_ok=True)
            with open(pk / (p.stem + ".pipeline.pkl"), "wb") as f: pickle.dump(self.pipeline, f)
            state["pipeline_pickle"] = str((pk / (p.stem + ".pipeline.pkl")).relative_to(rg.WS)).replace("\\", "/")
            p.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return str(path)
    @staticmethod
    def load(path):
        import pickle
        st = json.loads(Path(path).read_text(encoding="utf-8")); m = UnifiedModel(st["name"], st["feature_set"], st["kind"], st["hp"], st["cost_class"])
        m.train_columns = st["train_columns"]; m.train_target_mean = st["train_target_mean"]; m.residual_quantile_90 = st["residual_quantile_90"]
        if st.get("applicability_lo") is not None:
            m.applicability_lo = np.asarray(st["applicability_lo"], float); m.applicability_hi = np.asarray(st["applicability_hi"], float)
        if st.get("pipeline_pickle"):
            pk = rg.WS / st["pipeline_pickle"]
            with open(pk, "rb") as f: m.pipeline = pickle.load(f)
        return m

MODELS = ["mean_baseline", "ridge_a1", "ridge_a10", "elasticnet_a0.03", "huber", "svr_C10"]
rows = []; cards = []; saved = {}
for fs, (X, names) in FEATS.items():
    for kind in MODELS:
        m = UnifiedModel(kind, fs, kind, {})
        preds = np.full(len(y), np.nan); lo = np.full(len(y), np.nan); hi = np.full(len(y), np.nan); inside = np.zeros(len(y), bool); states = [""] * len(y); hq = []
        for f in sorted(set(ff)):
            tr = np.where(ff != f)[0]; te = np.where(ff == f)[0]
            m.fit(X[tr], y[tr], names)
            # inner-fold residuals for the interval width (leave-one-fold-out inside the training part)
            inner_res = []
            for g in sorted(set(ff[tr])):
                itr = tr[ff[tr] != g]; ite = tr[ff[tr] == g]
                mi = UnifiedModel(kind, fs, kind, {}).fit(X[itr], y[itr], names)
                inner_res.extend(np.abs(y[ite] - mi.predict(X[ite])))
            m.fit_intervals(inner_res); hq.append(m.residual_quantile_90)
            p = m.predict(X[te]); lo_t, hi_t, _ = m.predict_interval(X[te])
            preds[te] = p; lo[te] = lo_t; hi[te] = hi_t; inside[te] = m.applicability(X[te])
            st = m.abstain(X[te], target=0.0, tol=float(np.quantile(np.abs(y[tr] - y[tr].mean()), 0.90)))
            for k, s_ in zip(te, st): states[k] = s_
        for i in range(len(y)):
            rows.append({"pair_key": pair.loc[i, "pair_key"], "fold": int(ff[i]), "feature_set": fs, "model": kind, "y_true": round(float(y[i]), 6),
                         "y_pred": round(float(preds[i]), 6), "interval90_low": round(float(lo[i]), 6), "interval90_high": round(float(hi[i]), 6),
                         "within_90_interval": bool(lo[i] <= y[i] <= hi[i]), "inside_applicability_box": bool(inside[i]), "decision_state": states[i]})
        cov = float(np.mean([(lo[i] <= y[i] <= hi[i]) for i in range(len(y))]))
        mae = float(np.mean(np.abs(y - preds))); r2 = float(1 - ((y - preds) ** 2).sum() / ((y - y.mean()) ** 2).sum())
        cards.append({"name": kind, "feature_set": fs, "class": "E02/E03/E04", "oof_r2_graph5": round(r2, 4), "oof_mae_graph5": round(mae, 4),
                      "interval90_coverage_oof": round(cov, 4), "mean_interval_halfwidth": round(float(np.mean((hi - lo) / 2)), 4),
                      "fraction_inside_applicability_box": round(float(np.mean(inside)), 4), "n_abstain_out_of_applicability": int(sum(1 for s in states if s == "ABSTAIN_OUT_OF_APPLICABILITY")),
                      "n_abstain_interval_excludes_target": int(sum(1 for s in states if s == "ABSTAIN_INTERVAL_EXCLUDES_TARGET")), "n_recommend": int(sum(1 for s in states if s == "RECOMMEND")),
                      "cost": m.estimate_cost(), "feature_provenance": m.get_feature_provenance(),
                      "interval_definition": "empirical 90% absolute-residual quantile of leave-one-fold-out residuals inside each training fold (NOT a calibrated predictive distribution; coverage is reported, not guaranteed)"})
        if fs == "L0b_pure_component_extended":
            sp = Q4 / f"E01_SAVED_{kind}.json"; m.save(sp); saved[kind] = str(sp.relative_to(ROOT)).replace("\\", "/")
            # save/load round trip check
            m2 = UnifiedModel.load(sp); same = bool(np.allclose(m2.predict(X), m.predict(X), equal_nan=True))
            cards[-1]["save_load_roundtrip_identical_predictions"] = same
iv = pd.DataFrame(rows); iv.to_csv(Q4 / "E01_PREDICT_INTERVALS.csv", index=False)
summary = {"schema": "uer.v1_2.e01_model_interface/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": 119, "n_models_per_feature_set": len(MODELS),
           "interface": {"fit": "fit(X, y, feature_names) -> self; imputer/scaler/model fitted on the given training rows only",
                         "predict": "predict(X) -> point prediction (dev_mean units)",
                         "predict_interval": "predict_interval(X) -> (lo, hi, halfwidth) from the empirical 90% absolute-residual quantile of leave-one-fold-out residuals inside the training fold",
                         "estimate_cost": "estimate_cost() -> {new_core_hours: 0.0, cost_class, note}",
                         "get_feature_provenance": "get_feature_provenance() -> feature set, column list, provenance statement (no mixture measurement in features)",
                         "applicability": "applicability(X) -> per-row boolean: all features inside the training min/max envelope (per-feature box)",
                         "abstain": "abstain(X, target, tol) -> per-row state: ABSTAIN_OUT_OF_APPLICABILITY | ABSTAIN_INTERVAL_EXCLUDES_TARGET | RECOMMEND",
                         "save": "save(path) -> JSON with imputer statistics, scaler mean/scale, model params/coef/intercept, applicability box, residual quantile",
                         "load": "UnifiedModel.load(path) -> model whose predictions are identical (round trip verified)"},
           "models": cards, "saved_models": saved, "new_core_hours": 0.0,
           "limitations": ["The 90% interval is an empirical residual quantile from leave-one-fold-out residuals inside the training folds; it is NOT a calibrated predictive distribution and its coverage (reported per model) may be far from nominal.",
                           "Applicability is a per-feature min/max box of the training data, a deliberately weak domain test: it flags gross extrapolation only, not subtle distribution shift (e.g. a feature inside its range but on a joint outlier).",
                           "The abstain rule is a placeholder decision layer that uses the classical zero-deviation reference (target 0) and a training-fold residual tolerance; the frozen GATE-6 decision thresholds (release_rate_min 0.50, post_release_hit_rate_min 0.90, false_release_upper_bound 0.10) are NOT tested and this rule is not validated against them.",
                           "All costs are 0.0 new core-h because the features already exist in design06; the historical cost of producing those features is not valued.",
                           "Only the six main models are wired; E04-E07 family models, nested-CV variants and structure models are not part of this interface yet."]}
(Q4 / "E01_MODEL_INTERFACE.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("cards", len(cards), "| intervals rows", len(iv))
print(pd.DataFrame([{"fs": c["feature_set"][:3], "model": c["name"], "r2": c["oof_r2_graph5"], "mae": c["oof_mae_graph5"], "cov90": c["interval90_coverage_oof"], "in_app": c["fraction_inside_applicability_box"], "abst_out": c["n_abstain_out_of_applicability"], "abst_int": c["n_abstain_interval_excludes_target"], "rec": c["n_recommend"], "rt": c.get("save_load_roundtrip_identical_predictions", "")} for c in cards]).to_string(index=False))
