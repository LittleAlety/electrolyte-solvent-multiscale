# -*- coding: utf-8 -*-
"""G04: build a frozen external dataset from the new density-bearing source and run the FIRST external evaluation that
INCLUDES the molar volume (i.e. the full L0a/L0b models) -- the NMA+DMA file could not support this (BLOCKER B004).

Dataset: 10.1021/acs.jced.9b01100 (Gilani & Dafrazi 2020), 8 binary systems of cyclic ketones + C2-C5 alkanediols at 298.15 K.
For every binary: the mixture permittivity grid, the mixture density grid (from which the mixture molar volume follows), and the
two pure-component permittivities/densities/molar volumes.
Target (design06 analogue): for each pair, the mean |dev| where dev(x) = eps_mix(x) - [phi(x) eps_a + (1-phi(x)) eps_b] with
phi(x) = x V_a / (x V_a + (1-x) V_b) computed from the paper's OWN pure-component molar volumes (V = M/rho).
Evaluation (RETROSPECTIVE, clearly not blind): apply the design06-trained models (Ridge alpha=1, ElasticNet 0.03, Huber, SVR C=10 on L0a and L0b,
fixed hyperparameters, trained on the 119 design06 pairs with the UNIT-CORRECTED volumes) to each external pair and compare the
predicted pair-level mean|dev| with the observed one; baselines: zero deviation and the design06 training mean.
Outputs outputs/uer_v1_2/external/G04_EXTERNAL_WITH_V_EVAL.csv, G04_EXTERNAL_WITH_V_SUMMARY.json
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
WS = rg.WS; EXT = ROOT / "outputs/uer_v1_2/external"; Q3 = ROOT / "outputs/uer_v1_2/q3"; OUT = ROOT / "outputs/uer_v1_2/external"
DOI = "10.1021/acs.jced.9b01100"
pure = pd.read_csv(EXT / "G03_JCED9B01100_PURE.csv"); mix = pd.read_csv(EXT / "G03_JCED9B01100_MIXTURE.csv")
# ---- design06 training panel with the unit-corrected volumes ----
D06 = ROOT / "outputs/design06"
curves = pd.read_csv(D06 / "data/curves.csv"); points = pd.read_csv(D06 / "data/points.csv.gz"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
resolved = pd.read_csv(Q3 / "D02_VOLUME_UNITS_RESOLVED.csv")
fac = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in resolved.itertuples()}
cur = curves.copy(); cur["f_a"] = [fac.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]; cur["f_b"] = [fac.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
L0B_E03 = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
pf = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
pf = pf.merge(curves.sort_values("curve_id").groupby("pair_key")[L0B_E03].first().reset_index(), on="pair_key", how="left")
pts = points.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = np.abs(pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b))
train = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(pf, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
train = train[train.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True); train["stratum"] = train.stratum.fillna("unknown")
sd = pd.get_dummies(train["stratum"], prefix="stratum").astype(float)
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=20261226))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=20261226))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
y = train.dev_mean.to_numpy(float)
def feats(rows, with_v, variant):
    eps = rows[["eps_a", "eps_b"]].to_numpy(float)
    if not with_v: return eps
    V = rows[["V_a_L", "V_b_L"]].to_numpy(float) if variant == "resolved" else rows[["V_a", "V_b"]].to_numpy(float)
    return np.column_stack([eps, V])
Xa_ship = feats(train, True, "shipped"); Xa_res = feats(train, True, "resolved")
Xb_ship = np.column_stack([Xa_ship, train[L0B_E03].to_numpy(float), sd.to_numpy(float)])
Xb_res = np.column_stack([Xa_res, train[L0B_E03].to_numpy(float), sd.to_numpy(float)])
MODELS = ["ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"]
fitted = {}
for tag, Xa, Xb in (("shipped", Xa_ship, Xb_ship), ("resolved", Xa_res, Xb_res)):
    for kind in MODELS:
        fitted[(tag, "L0a", kind)] = build(kind).fit(Xa, y)
        fitted[(tag, "L0b", kind)] = build(kind).fit(Xb, y)
train_mean = float(y.mean())
# ---- external pairs ----
P = pure.set_index("reg")
eps_mix = mix[mix.property == "Relative permittivity at zero frequency"]
dens_mix = mix[mix.property == "Mass density, kg/m3"]
rows = []
for (ra, rb), g in eps_mix.groupby(["reg_a", "reg_b"]):
    a = P.loc[ra]; b = P.loc[rb]
    if not np.isfinite(a.V_L_per_mol) or not np.isfinite(b.V_L_per_mol): continue
    gd = dens_mix[(dens_mix.reg_a == ra) & (dens_mix.reg_b == rb)].set_index("x")["value"].to_dict()
    Va, Vb = float(a.V_L_per_mol), float(b.V_L_per_mol)
    # the source's mole-fraction variable refers to a SPECIFIC component (ThermoML VariableID/RegNum): x is the mole fraction of
    # that component. Resolve it per pair from the mixture table; if the reference is component A, x = x_A, otherwise x = 1 - x_B.
    xref = g.x_is_mole_fraction_of_reg.dropna().unique()
    xref = int(xref[0]) if len(xref) else None
    devs = []; rowsx = []
    for r in g.itertuples():
        if r.x is None or not np.isfinite(r.x): continue
        if r.x in (0.0, 1.0): continue          # endpoints are pure components
        x_B = float(r.x) if xref == rb else (1.0 - float(r.x))
        x_A = 1.0 - x_B
        phi = x_A * Va / (x_A * Va + x_B * Vb)
        ref = phi * float(a.eps_pure) + (1 - phi) * float(b.eps_pure)
        dev = float(r.value) - ref
        devs.append(abs(dev)); rowsx.append({"x": r.x, "eps_mix": r.value, "phi": phi, "dev": dev, "eps_unc": r.expanded_uncertainty})
    if len(devs) < 4: continue
    obs = float(np.mean(devs))
    # mixture density (for the mixture molar volume, if available)
    dens = [gd[k] for k in gd if k not in (0.0, 1.0)]
    Vmix = None
    if dens:
        Ma, Mb = float(a.M_g_per_mol), float(b.M_g_per_mol)
        xs = [k for k in gd if k not in (0.0, 1.0)]
        xb_bar = float(np.mean(xs)) if xref == rb else float(np.mean([1.0 - k for k in xs]))
        xa_bar = 1.0 - xb_bar
        rho_bar = float(np.mean(dens)); Mbar = xa_bar * Ma + xb_bar * Mb
        Vmix = Mbar / rho_bar
    rec = {"pair": f"{a['name']} + {b['name']}", "reg_a": int(ra), "reg_b": int(rb), "x_ref_reg": xref, "n_interior_points": len(devs), "T_K": 298.15,
           "eps_a": float(a.eps_pure), "eps_b": float(b.eps_pure), "rho_a": float(a.density_kg_m3), "rho_b": float(b.density_kg_m3),
           "V_a_L": Va, "V_b_L": Vb, "V_mixture_L": Vmix, "observed_mean_abs_dev": round(obs, 4),
           "observed_mean_signed_dev": round(float(np.mean([d["dev"] for d in rowsx])), 4),
           "max_abs_dev": round(float(np.max(devs)), 4), "baseline_zero_dev": 0.0, "baseline_training_mean_dev": round(train_mean, 4)}
    # model predictions (trained on design06, applied here): features must mirror the training feature order
    for variant in ("shipped", "resolved"):
        for fs in ("L0a", "L0b"):
            for kind in MODELS:
                X = np.array([[float(a.eps_pure), float(b.eps_pure)] + ([Va, Vb] if fs == "L0a" else [Va, Vb])], float)
                if fs == "L0b":
                    # the L0b extras are per-solvent descriptors; the external solvents have no RDKit block -> use NaN and let the
                    # imputer handle it (documented limitation)
                    X = np.column_stack([X, np.full((1, len(L0B_E03)), np.nan), np.zeros((1, sd.shape[1]))])
                pred = float(fitted[(variant, fs, kind)].predict(X)[0])
                rec[f"pred_{variant}_{fs}_{kind}"] = round(pred, 4)
                rec[f"err_{variant}_{fs}_{kind}"] = round(pred - obs, 4)
    rows.append(rec)
ev = pd.DataFrame(rows); ev.to_csv(OUT / "G04_EXTERNAL_WITH_V_EVAL.csv", index=False)
# point-wise residuals with the mixture excess-volume diagnostic (composition convention resolved per pair)
pw = []
for (ra, rb), g in eps_mix.groupby(["reg_a", "reg_b"]):
    a = P.loc[ra]; b = P.loc[rb]
    if not np.isfinite(a.V_L_per_mol) or not np.isfinite(b.V_L_per_mol): continue
    gd = dens_mix[(dens_mix.reg_a == ra) & (dens_mix.reg_b == rb)].set_index("x")["value"].to_dict()
    Va, Vb = float(a.V_L_per_mol), float(b.V_L_per_mol)
    xref = g.x_is_mole_fraction_of_reg.dropna().unique(); xref = int(xref[0]) if len(xref) else None
    for r in g.itertuples():
        if r.x is None or not np.isfinite(r.x): continue
        x_B = float(r.x) if xref == rb else (1.0 - float(r.x)); x_A = 1.0 - x_B
        phi = x_A * Va / (x_A * Va + x_B * Vb)
        ref = phi * float(a.eps_pure) + (1 - phi) * float(b.eps_pure)
        rho = gd.get(r.x, np.nan); Vmix = np.nan; Vex = np.nan
        if np.isfinite(rho):
            Mbar = x_A * float(a.M_g_per_mol) + x_B * float(b.M_g_per_mol)
            Vmix = Mbar / rho
            Videal = x_A * Va + x_B * Vb
            Vex = (Vmix - Videal) / Videal
        pw.append({"pair": f"{a['name']} + {b['name']}", "reg_a": int(ra), "reg_b": int(rb), "x_reg": xref, "x": r.x, "x_A": x_A, "x_B": x_B,
                   "eps_mix": r.value, "phi": phi, "dev": float(r.value) - ref, "abs_dev": abs(float(r.value) - ref),
                   "eps_unc": r.expanded_uncertainty, "rho_mix": rho, "V_mix_from_rho": Vmix, "V_excess_rel": Vex,
                   "temperature_K": r.temperature_K, "source": DOI})
pd.DataFrame(pw).to_csv(OUT / "G04_EXTERNAL_POINTWISE.csv", index=False)
def met(col, obscol="observed_mean_abs_dev"):
    e = (ev[col] - ev[obscol]).abs()
    return {"mae": round(float(e.mean()), 4), "rmse": round(float(np.sqrt((e ** 2).mean())), 4), "bias": round(float((ev[col] - ev[obscol]).mean()), 4), "n_pairs": int(len(ev))}
summary = {"schema": "uer.v1_2.g04_external_with_v/1.0", "generated_at": rg.now_iso(), "evaluation_type": "RETROSPECTIVE (the source data were first seen in v1.2 round 37; NOT a blind test)",
           "dataset": {"doi": DOI, "n_binary_pairs": int(len(ev)), "T_K": 298.15, "n_interior_points_per_pair": sorted(set(ev.n_interior_points)) if len(ev) else [],
                       "pure_components_with_density_and_molar_volume": int(len(pure)), "mixture_density_available": bool(ev.V_mixture_L.notna().any()) if len(ev) else False},
           "observed_mean_abs_dev_range": [round(float(ev.observed_mean_abs_dev.min()), 4), round(float(ev.observed_mean_abs_dev.max()), 4)] if len(ev) else None,
           "observed_mean_signed_dev_range": [round(float(ev.observed_mean_signed_dev.min()), 4), round(float(ev.observed_mean_signed_dev.max()), 4)] if len(ev) else None,
           "baselines": {"zero_deviation": met("baseline_zero_dev"), "design06_training_mean": met("baseline_training_mean_dev")} if len(ev) else None,
           "models": {f"{v}|{fs}|{k}": met(f"pred_{v}_{fs}_{k}") for v in ("shipped", "resolved") for fs in ("L0a", "L0b") for k in MODELS} if len(ev) else None,
           "new_core_hours": 0.0,
           "limitations": ["RETROSPECTIVE, not blind: the source was fetched and parsed in v1.2 round 37, i.e. after the models were frozen (the models were frozen in round 1-27 but the source itself was not inspected before this evaluation).",
                           "The external solvents (cyclic ketones + alkanediols) are NOT typical electrolyte solvents and are largely outside the design06 component pool; this is a stress test of extrapolation.",
                           "For the L0b models the RDKit descriptor block is unavailable for these solvents (no SMILES in the source table), so those columns are NaN and are median-imputed inside the pipeline -> the L0b numbers here are eps+V only, and are labelled as such.",
                           "All external pairs sit at 298.15 K, whereas the design06 panel is mostly ~298 K but not exclusively.",
                           "The design06 models are trained on the pair-level target mean|dev|; the external target is computed from the paper's own pure-component molar volumes, i.e. a slightly different (but internally consistent) definition of the reference line."]}
(OUT / "G04_EXTERNAL_WITH_V_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(ev[["pair", "n_interior_points", "observed_mean_abs_dev", "observed_mean_signed_dev", "baseline_zero_dev", "baseline_training_mean_dev"]].to_string(index=False))
print(json.dumps(summary["models"], ensure_ascii=False, indent=1))
print("baselines", json.dumps(summary["baselines"], ensure_ascii=False))
