# -*- coding: utf-8 -*-
"""E08 (partial): physics-information block ablation on the L0 features available in design06 (119 pairs, target dev_mean,
pre-registered graph5 folds). Blocks: eps endpoints, molar volume, classical descriptors, H-bond/composition pair descriptors,
GFN2 electronic descriptors, ORCA single-point descriptors, stratum dummies. Models: Ridge(alpha=1) primary, Huber secondary.
Runs: endpoints-only base; add-one-block; full = all blocks; leave-one-block-out from full; reference L0a/L0b sets.
Missing values are imputed with the training-fold median inside each fold (no leakage). Zero new compute.
Outputs outputs/uer_v1_2/q4/E08_BLOCK_ABLATION.csv, E08_BLOCK_ABLATION.json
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
OUT = ROOT / "outputs/uer_v1_2/q4"
SEED = 20261226
D06 = ROOT / "outputs/design06"
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
BLOCKS = {
 "eps_endpoints": ["eps_a", "eps_b"],
 "molar_volume": ["V_a", "V_b"],
 "classical_descriptors": ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBD_diff", "HBA_mean", "HBA_diff", "LogP_mean", "LogP_diff", "RotB_mean", "RotB_diff", "Rings_mean", "Rings_diff", "Fsp3_mean", "Fsp3_diff", "Heavy_mean", "Heavy_diff"],
 "hbond_pair_descriptors": ["hb_complement", "hb_sum", "hba_sum", "size_ratio", "logp_diff", "charge_polarity_diff"],
 "gfn2_electronic": ["gfn2_dipole_D_mean", "gfn2_dipole_D_diff", "gfn2_polarizability_au_mean", "gfn2_polarizability_au_diff", "gfn2_homo_ev_mean", "gfn2_homo_ev_diff", "gfn2_lumo_ev_mean", "gfn2_lumo_ev_diff", "gfn2_gap_ev_mean", "gfn2_gap_ev_diff", "gfn2_D_orb_gas_ev_mean", "gfn2_D_orb_gas_ev_diff", "gfn2_D_IP_gas_ev_mean", "gfn2_D_IP_gas_ev_diff", "gfn2_environment_amp_free_ev_mean", "gfn2_environment_amp_free_ev_diff"],
 "orca_sp_electronic": ["orca_sp_dipole_D_mean", "orca_sp_dipole_D_diff", "orca_sp_polarizability_au_mean", "orca_sp_polarizability_au_diff", "orca_sp_gap_ev_mean", "orca_sp_gap_ev_diff"],
 "stratum": ["stratum"],
}
allcols = [c for b in BLOCKS.values() for c in b]
first = curves.sort_values("curve_id").groupby("pair_key")[allcols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold", "component"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
assert len(pair) == 119
y = pair["dev_mean"].to_numpy(float); folds_arr = pair["fold"].astype(int).to_numpy()
# stratum dummies
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
RAW = {b: pair[cols].to_numpy(float) for b, cols in BLOCKS.items() if b != "stratum"}
RAW["stratum"] = sd.to_numpy(float)
COVER = {b: {"n_features": int(X.shape[1]), "feature_value_missing_fraction": round(float(np.isnan(X).mean()), 4), "n_pairs_any_missing": int(np.isnan(X).any(axis=1).sum())} for b, X in RAW.items()}
from sklearn.linear_model import Ridge, HuberRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=3000))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, __import__("sklearn.linear_model", fromlist=["ElasticNet"]).ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    raise KeyError(kind)
def metrics(yy, pp):
    return {"r2": round(float(1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(yy - pp).mean()), 4), "rmse": round(float(np.sqrt(((yy - pp) ** 2).mean())), 4)}
def run(Xcols, kind):
    X = np.column_stack([RAW[b] for b in Xcols]) if Xcols else np.zeros((len(y), 0))
    pred = np.full(len(y), np.nan)
    for f in sorted(set(folds_arr)):
        tr = folds_arr != f; te = folds_arr == f
        mdl = build(kind); mdl.fit(X[tr], y[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
    return metrics(y, pred)
B = ["eps_endpoints", "molar_volume", "classical_descriptors", "hbond_pair_descriptors", "gfn2_electronic", "orca_sp_electronic", "stratum"]
rows = []
for kind in ("ridge_a1", "huber", "elasticnet_a0.03"):
    # base: eps endpoints only
    m = run(["eps_endpoints"], kind); m.update({"model": kind, "protocol": "base_eps_only", "blocks": "eps_endpoints"}); rows.append(m)
    m = run(["eps_endpoints", "molar_volume"], kind); m.update({"model": kind, "protocol": "reference_L0a_endpoints+volume", "blocks": "eps_endpoints+molar_volume"}); rows.append(m)
    m = run(["eps_endpoints", "molar_volume", "classical_descriptors", "hbond_pair_descriptors"], kind); m.update({"model": kind, "protocol": "reference_L0b_no_stratum", "blocks": "eps_endpoints+molar_volume+classical_descriptors+hbond_pair_descriptors"}); rows.append(m)
    # add-one from base
    for b in B[1:]:
        m = run(["eps_endpoints", b], kind); m.update({"model": kind, "protocol": "add_one_from_eps_base", "blocks": "eps_endpoints+" + b}); rows.append(m)
    # full and leave-one-out
    mfull = run(B, kind); mfull.update({"model": kind, "protocol": "full_all_blocks", "blocks": "+".join(B)}); rows.append(mfull)
    for b in B:
        cols = [x for x in B if x != b]
        m = run(cols, kind); m.update({"model": kind, "protocol": "leave_one_block_out_from_full", "blocks": "full_minus_" + b}); rows.append(m)
res = pd.DataFrame(rows); res.to_csv(OUT / "E08_BLOCK_ABLATION.csv", index=False)
def get(kind, proto, blocks=None):
    r = res[(res.model == kind) & (res.protocol == proto) & ((res.blocks == blocks) if blocks else True)]
    return r.iloc[0].to_dict() if len(r) else None
summary = {"schema": "uer.v1_2.e08_block_ablation/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": int(len(y)), "blocks": BLOCKS, "coverage": COVER,
           "base": {k: get(k, "base_eps_only", "eps_endpoints") for k in ("ridge_a1", "huber", "elasticnet_a0.03")},
           "reference_L0a": {k: get(k, "reference_L0a_endpoints+volume", "eps_endpoints+molar_volume") for k in ("ridge_a1", "huber", "elasticnet_a0.03")},
           "reference_L0b_no_stratum": {k: get(k, "reference_L0b_no_stratum", "eps_endpoints+molar_volume+classical_descriptors+hbond_pair_descriptors") for k in ("ridge_a1", "huber", "elasticnet_a0.03")},
           "add_one_from_eps_base": {k: {r["blocks"]: {"r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"]} for r in res[(res.model == k) & (res.protocol == "add_one_from_eps_base")].to_dict("records")} for k in ("ridge_a1", "huber", "elasticnet_a0.03")},
           "full_all_blocks": {k: get(k, "full_all_blocks", "+".join(B)) for k in ("ridge_a1", "huber", "elasticnet_a0.03")},
           "leave_one_block_out_from_full": {k: {r["blocks"]: {"r2": r["r2"], "mae": r["mae"], "rmse": r["rmse"]} for r in res[(res.model == k) & (res.protocol == "leave_one_block_out_from_full")].to_dict("records")} for k in ("ridge_a1", "huber", "elasticnet_a0.03")},
           "new_core_hours": 0.0,
           "limitations": ["Only feature blocks available in design06 curves.csv are tested; there are no conformer-ensemble, explicit-solvent, L1 exchange-energy, L2 many-body, L3 collective or L4 measurement blocks for these 119 pairs (L1 9/124, L2 4/124).",
                           "GFN2/ORCA single-point descriptor columns are missing for a fraction of pairs (see coverage) and are median-imputed inside each training fold; constructed-zero columns dipole_product/polarizability_product were NOT used as a separate electronic block.",
                           "Blocks differ in dimension (eps 2, volume 2, classical ~18, hbond 6, gfn2 16, orca 6, stratum dummies); add-one deltas therefore mix information content and dimensionality (no noise/dimension-matched controls here).",
                           "Hyperparameters fixed a priori (no nested tuning); graph5 folds only (grouped redraws / LOFO from E10 show L0b-family sensitivity)."]}
(OUT / "E08_BLOCK_ABLATION.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("coverage:"); print(pd.DataFrame(COVER).T.to_string())
for k in ("ridge_a1", "huber", "elasticnet_a0.03"):
    print("==", k)
    print(res[res.model == k][["protocol", "blocks", "r2", "mae", "rmse"]].to_string(index=False))
