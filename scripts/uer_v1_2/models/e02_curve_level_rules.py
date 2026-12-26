# -*- coding: utf-8 -*-
"""E02 completion: classical physics and empirical baselines at CURVE level (pair level was done in E02/E03):
  molar-linear (in x), volume-linear (phi_ideal), Lichtenecker, Looyenga, Clausius-Mossotti, Kirkwood-Frohlich,
  Redlich-Kister RK1/RK2/RK3 on the permittivity excess, and a Box-Cox variant of the pair target.
Evaluation: curve-level RMSE of predicted eps_mix against eps_meas, and the deviation from the measured-phi linear reference
(same reference as the pair-level target). Zero new compute.
Outputs outputs/uer_v1_2/q4/E02_CURVE_LEVEL_RULES.csv, E02_CURVE_LEVEL_RULES.json
"""
from __future__ import annotations
import json, math, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
Q4 = ROOT / "outputs/uer_v1_2/q4"; OUT = ROOT / "outputs/uer_v1_2/q3"
D06 = ROOT / "outputs/design06"
KB = 1.380649e-23; NA = 6.02214076e23; EPS0 = 8.8541878128e-12
pts = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv")
pts["phi_ideal"] = pts["x"] * pts["V_a"] / (pts["x"] * pts["V_a"] + (1 - pts["x"]) * pts["V_b"])
pts["eps_ref_meas_phi"] = pts["phi_meas"] * pts["eps_a"] + (1 - pts["phi_meas"]) * pts["eps_b"]
pts["eps_ref_ideal_phi"] = pts["phi_ideal"] * pts["eps_a"] + (1 - pts["phi_ideal"]) * pts["eps_b"]
# pure properties per curve
pure_cols = ["curve_id", "rho_a", "rho_b", "eta_a_pure", "eta_b_pure", "mu_a_D", "mu_b_D", "alpha_a_au", "alpha_b_au", "gap_a_ev", "gap_b_ev", "orca_mu_a_D"]
cp = curves[pure_cols].drop_duplicates("curve_id")
pts = pts.merge(cp, on="curve_id", how="left")
def debye_to_SI(mu_D): return mu_D * 1e-21 / (4.602e-30 * 1e-2) if False else (mu_D * 3.33564e-30)  # 1 D = 3.33564e-30 C m
def alpha_SI(alpha_au): return alpha_au * 1.648777e-41  # a.u. (bohr^3) -> C m^2 / V
RULES = {}
RULES["molar_linear_x"] = lambda d: d.eps_a + d.x * (d.eps_b - d.eps_a)
RULES["volume_linear_phi_ideal"] = lambda d: d.eps_ref_ideal_phi
RULES["molar_linear_x_zero"] = lambda d: d.eps_ref_meas_phi          # reference: measured-phi linear
RULES["lichtenecker"] = lambda d: np.exp(d.phi_meas * np.log(d.eps_a) + (1 - d.phi_meas) * np.log(d.eps_b))
RULES["looyenga"] = lambda d: (d.phi_meas * d.eps_a ** (1 / 3) + (1 - d.phi_meas) * d.eps_b ** (1 / 3)) ** 3
RULES["claudius_mossotti"] = lambda d: (d.phi_meas * (d.eps_a - 1) / (2 * d.eps_a + 1) + (1 - d.phi_meas) * (d.eps_b - 1) / (2 * d.eps_b + 1)) * 2 + 1
KB_CGS = 1.380649e-16          # erg/K
NA_CGS = 6.02214076e23         # 1/mol
def _eps_from_A(A):
    """Invert the molar-polarization relation A = (eps-1)(2eps+1)/(9 eps) -> eps."""
    A = np.asarray(A, float); disc = (1 - 9 * A) ** 2 + 8
    return (-(1 - 9 * A) + np.sqrt(disc)) / 4.0
def _A_measured(eps):
    eps = np.asarray(eps, float)
    return (eps - 1) * (2 * eps + 1) / (9 * eps)
rho_scale = 1e-3   # design06 rho_a/rho_b are in kg/m3 -> g/cm3
def _kf_g1(d):
    """Kirkwood-Frohlich / Debye molar polarization with correlation factor g = 1 (no orientational correlation).
    P_m = (4 pi / 3) N_A g mu^2 / (3 k_B T) in cgs (mu in Debye -> esu: 1 D = 1e-18 statC cm); A_i = P_m / M_i with
    M_i = rho_i * V_i (g/mol). Mixture: A_mix = phi A_a + (1-phi) A_b; eps_mix from A_mix."""
    eps_a = np.asarray(d.eps_a, float); eps_b = np.asarray(d.eps_b, float); phi = np.asarray(d.phi_meas, float)
    T = np.asarray(d["T"], float); rho_a = np.asarray(d.rho_a, float); rho_b = np.asarray(d.rho_b, float)
    Va = np.asarray(d.V_a, float); Vb = np.asarray(d.V_b, float)
    mu_a = np.asarray(d.mu_a_D, float); mu_b = np.asarray(d.mu_b_D, float)
    Ma = rho_a * Va; Mb = rho_b * Vb                      # g/mol (rho in kg/m3, V in L/mol -> M in g/mol)
    def A_kf(mu_D, M, rho_ref):
        mu_esu = np.asarray(mu_D, float) * 1e-18
        n_cm3 = (np.asarray(rho_ref, float) * rho_scale * NA_CGS / M)   # number density per cm3 (rho kg/m3 -> g/cm3)
        Pm = (4 * np.pi / 3) * n_cm3 * (mu_esu ** 2) / (3 * KB_CGS * T)   # cm3/mol
        return Pm / M
    Aa = A_kf(mu_a, Ma, rho_a); Ab = A_kf(mu_b, Mb, rho_b)
    bad = (~np.isfinite(Aa)) | (~np.isfinite(Ab)) | (~np.isfinite(Ma)) | (~np.isfinite(Mb)) | (Ma <= 0) | (Mb <= 0)
    Aa = np.where(bad, _A_measured(eps_a), Aa); Ab = np.where(bad, _A_measured(eps_b), Ab)
    A_mix = phi * Aa + (1 - phi) * Ab
    return _eps_from_A(A_mix)
RULES["kirkwood_frohlich_g1"] = _kf_g1
RULES["kirkwood_frohlich_no_dipole"] = lambda d: _eps_from_A(d.phi_meas * _A_measured(d.eps_a) + (1 - d.phi_meas) * _A_measured(d.eps_b))
def _implied_g(d):
    """Implied Kirkwood correlation factor per component: A_measured / A_KF(g=1)."""
    eps_a = np.asarray(d.eps_a, float); eps_b = np.asarray(d.eps_b, float)
    T = np.asarray(d["T"], float); rho_a = np.asarray(d.rho_a, float); rho_b = np.asarray(d.rho_b, float)
    Va = np.asarray(d.V_a, float); Vb = np.asarray(d.V_b, float)
    mu_a = np.asarray(d.mu_a_D, float); mu_b = np.asarray(d.mu_b_D, float)
    Ma = rho_a * Va; Mb = rho_b * Vb
    def g_of(eps, mu_D, M, rho_ref):
        mu_esu = np.asarray(mu_D, float) * 1e-18
        n_cm3 = np.asarray(rho_ref, float) * rho_scale * NA_CGS / M
        Pm = (4 * np.pi / 3) * n_cm3 * (mu_esu ** 2) / (3 * KB_CGS * T)
        Akf = Pm / M
        with np.errstate(divide="ignore", invalid="ignore"):
            g = _A_measured(eps) / Akf
        return np.where((Akf > 0) & np.isfinite(g), g, np.nan)
    return np.nanmean(np.vstack([g_of(eps_a, mu_a, Ma, rho_a), g_of(eps_b, mu_b, Mb, rho_b)]), axis=0)
# ---- Redlich-Kister on the excess (curve level, per (pair,T) curve) ----
def rk_basis(x, K):
    x = np.asarray(x, float); z = 2 * x - 1
    return np.column_stack([x * (1 - x) * z ** j for j in range(K)])
def rk_predict(d, K, fit_on="interior"):
    """Fit A_k on the measured excess of the curve (E = eps_meas - reference) and predict the curve's excess."""
    out = np.full(len(d), np.nan)
    for cid, g in d.groupby("curve_id"):
        g = g.sort_values("x"); x = g["x"].to_numpy(float); eps = g.eps_meas.to_numpy(float)
        ref = g.eps_ref_meas_phi.to_numpy(float); E = eps - ref
        interior = (x > 0.01) & (x < 0.99)
        if interior.sum() < K + 1: continue
        X = rk_basis(x[interior], K)
        coef, *_ = np.linalg.lstsq(X, E[interior], rcond=None)
        Xall = rk_basis(x, K)
        out[g.index] = ref + Xall @ coef
    return out
# ---- Box-Cox on the pair target (dev_mean) with classical predictors ----
def boxcox_transform(v, lam):
    v = np.asarray(v, float)
    if lam == 0: return np.log(v)
    return (v ** lam - 1) / lam
def boxcox_inverse(z, lam):
    z = np.asarray(z, float)
    if lam == 0: return np.exp(z)
    return np.maximum(z * lam + 1, 1e-12) ** (1 / lam)
pair_rows = []
pts = pts.sort_values(["curve_id", "x"]).reset_index(drop=True)
pred_cols = {}
for name, fn in RULES.items():
    try:
        pred_cols[name] = fn(pts)
    except Exception as e:
        print("rule failed", name, e); pred_cols[name] = np.full(len(pts), np.nan)
for K in (1, 2, 3):
    pred_cols[f"redlich_kister_K{K}"] = rk_predict(pts, K)
# evaluation per curve (only curves with >= 4 interior points and finite reference)
rows = []
for cid, g in pts.groupby("curve_id"):
    interior = ((g["x"] > 0.01) & (g["x"] < 0.99)).to_numpy()
    if interior.sum() < 4: continue
    ref = g.eps_ref_meas_phi.to_numpy(float); eps = g.eps_meas.to_numpy(float); dev = eps - ref
    for name, p in pred_cols.items():
        pv = np.asarray(p[g.index], float)
        ok = interior & np.isfinite(pv)
        if ok.sum() < 4: continue
        rows.append({"curve_id": cid, "pair_key": g.pair_key.iloc[0], "doi": g.doi.iloc[0], "T": float(g["T"].iloc[0]), "rule": name, "n_interior": int(ok.sum()),
                     "has_both_dipoles": bool(g[["mu_a_D", "mu_b_D"]].notna().all(axis=1).any()), "has_both_eta": bool(g[["eta_a_pure", "eta_b_pure"]].notna().all(axis=1).any()),
                     "rmse_eps": round(float(np.sqrt(np.mean((pv[ok] - eps[ok]) ** 2))), 4), "mae_eps": round(float(np.abs(pv[ok] - eps[ok]).mean()), 4),
                     "rmse_dev_vs_linear_ref": round(float(np.sqrt(np.mean((pv[ok] - ref[ok]) ** 2))), 4),
                     "mean_signed_dev": round(float(np.mean(pv[ok] - ref[ok])), 4), "mean_abs_dev": round(float(np.mean(np.abs(pv[ok] - ref[ok]))), 4),
                     "bias_correction_minus_measured_dev": round(float(np.mean(pv[ok] - ref[ok]) - np.mean(dev[ok])), 4)})
ev = pd.DataFrame(rows); ev.to_csv(Q4 / "E02_CURVE_LEVEL_RULES.csv", index=False)
# aggregate per rule over all curves (curve-level RMSE) and comparison against the linear reference
agg = ev.groupby("rule").agg(n_curves=("curve_id", "nunique"), mean_curve_rmse_eps=("rmse_eps", "mean"), median_curve_rmse_eps=("rmse_eps", "median"),
                              mean_curve_rmse_dev_vs_linear=("rmse_dev_vs_linear_ref", "mean"), mean_abs_dev=("mean_abs_dev", "mean"),
                              mean_signed_dev=("mean_signed_dev", "mean"), mean_bias_correction=("bias_correction_minus_measured_dev", "mean")).reset_index()
agg = agg.sort_values("mean_curve_rmse_dev_vs_linear").reset_index(drop=True)
# KF with dipoles only, on the dipole-available subset
kf_dip = ev[(ev["rule"] == "kirkwood_frohlich_g1") & (ev["has_both_dipoles"] == True)]
kf_nodip = ev[(ev["rule"] == "kirkwood_frohlich_g1") & (ev["has_both_dipoles"] == False)]
kf_eta = ev[ev["rule"] == "kirkwood_frohlich_g1"]
kf_subset = {"dipole_available_curves": int(kf_dip["curve_id"].nunique()), "dipole_subset_mean_rmse_dev_vs_linear": round(float(kf_dip["rmse_dev_vs_linear_ref"].mean()), 4),
             "no_dipole_curves": int(kf_nodip["curve_id"].nunique()), "no_dipole_subset_mean_rmse_dev_vs_linear": round(float(kf_nodip["rmse_dev_vs_linear_ref"].mean()), 4),
             "g1_rule_curves": int(kf_eta["curve_id"].nunique()), "g1_rule_mean_rmse_dev_vs_linear": round(float(kf_eta["rmse_dev_vs_linear_ref"].mean()), 4)}
# implied Kirkwood g factor per curve (component mean)
g_implied = []
for cid, g in pts.groupby("curve_id"):
    gi = _implied_g(g)
    if np.isfinite(gi).any():
        g_implied.append({"curve_id": cid, "implied_g": round(float(np.nanmean(gi)), 4)})
gi_df = pd.DataFrame(g_implied)
g_stats = {"n_curves_with_implied_g": int(len(gi_df)), "median_implied_g": round(float(gi_df["implied_g"].median()), 4) if len(gi_df) else None,
           "mean_implied_g": round(float(gi_df["implied_g"].mean()), 4) if len(gi_df) else None,
           "p10_implied_g": round(float(gi_df["implied_g"].quantile(0.10)), 4) if len(gi_df) else None,
           "p90_implied_g": round(float(gi_df["implied_g"].quantile(0.90)), 4) if len(gi_df) else None,
           "fraction_implied_g_above_1": round(float((gi_df["implied_g"] > 1).mean()), 4) if len(gi_df) else None}
# ---- Box-Cox variant on the pair target: transform dev_mean and compare linear vs boxcox predictions ----
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
L0A = ["eps_a", "eps_b", "V_a", "V_b"]
L0B_EXTRA = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
cur_first = curves.sort_values("curve_id").groupby("pair_key")[L0A + L0B_EXTRA + ["stratum"]].first().reset_index()
pair = pts.groupby("pair_key").agg(dev_mean=("eps_meas", lambda s: 0.0)).reset_index()  # placeholder, replaced below
pts["_dev"] = np.abs(pts.eps_meas - pts.eps_ref_meas_phi)
pair = pts.groupby("pair_key").agg(dev_mean=("_dev", lambda s: float(s.mean()))).reset_index()
pair = pair.merge(cur_first, on="pair_key", how="left"); pair["stratum"] = pair["stratum"].fillna("unknown")
folds = pd.read_csv(D06 / "folds/main_folds.csv"); pair = pair.merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair = pair[pair["dev_mean"].notna()].sort_values("pair_key").reset_index(drop=True)
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
X_a = pair[L0A].to_numpy(float)
X_b = np.column_stack([pair[L0A].to_numpy(float), pair[L0B_EXTRA].to_numpy(float), sd.to_numpy(float)])
y = pair["dev_mean"].to_numpy(float); ff = pair["fold"].astype(int).to_numpy()
bc_rows = []
for feat_set, X in (("L0a", X_a), ("L0b", X_b)):
    for lam in (0.0, 0.25, 0.5, 0.75, 1.0):
        z = boxcox_transform(y, lam)
        pred = np.full(len(y), np.nan)
        for f in sorted(set(ff)):
            tr = ff != f; te = ff == f
            m = make_pipeline(StandardScaler(), Ridge(alpha=1.0, random_state=20261226)).fit(X[tr], z[tr])
            pred[te] = m.predict(X[te])
        pred_y = boxcox_inverse(pred, lam)
        r2 = float(1 - ((y - pred_y) ** 2).sum() / ((y - y.mean()) ** 2).sum()); mae = float(np.abs(y - pred_y).mean())
        bc_rows.append({"feature_set": feat_set, "lambda": lam, "oof_r2": round(r2, 4), "oof_mae": round(mae, 4), "transform": "log" if lam == 0 else f"power {lam}"})
summary = {"schema": "uer.v1_2.e02_curve_level_rules/1.0", "generated_at": rg.now_iso(), "n_curves_evaluated": int(ev["curve_id"].nunique()), "n_rows": int(len(ev)),
           "reference": "measured-phi linear (the pair-level target reference); deviation metrics are |rule - linear reference|",
           "rule_aggregate": agg.to_dict("records"), "kirkwood_frohlich_coverage": kf_subset, "implied_kirkwood_g": g_stats, "boxcox_pair_target": bc_rows,
           "best_rule_by_mean_curve_rmse_dev_vs_linear": agg.iloc[0].to_dict(), "new_core_hours": 0.0,
           "limitations": ["Curve-level rules predict eps_mix directly; the pair-level target (mean |dev|) is a different quantity, so these numbers are NOT comparable with the E03/E13 pair-level R2/MAE values.",
                           "Kirkwood-Frohlich is implemented as the Debye/KF molar-polarization form with the orientational correlation factor g = 1; where a pure-component dipole moment is missing the measured-polarization branch is used instead. The true Kirkwood g factor (g > 1, needs a correlation model) is NOT modelled, but the implied g per curve is reported for diagnosis.",
                           "Redlich-Kister K=1/2/3 is FITTED on the same curve it is evaluated on (in-sample), so its RMSE is optimistic; it measures how well a low-order symmetric excess can represent a curve, not predictive skill.",
                           "Box-Cox on the pair target uses the same graph5 folds and Ridge alpha=1 as E03; lambda is chosen here (exploratory grid) and no preregistered lambda exists -> the best lambda must not be read as a confirmed result.",
                           "Only permittivity rules are implemented; viscosity/density/conductivity mixing rules and CRAFT-eps (which needs the full potential function) are not covered."]}
(Q4 / "E02_CURVE_LEVEL_RULES.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(agg.to_string(index=False)); print("boxcox:", bc_rows)
