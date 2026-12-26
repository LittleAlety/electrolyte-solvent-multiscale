# -*- coding: utf-8 -*-
"""E08 follow-up: (A) dimension-matched random-noise and row-permutation controls for each block added to eps endpoints;
(B) complete-case sub-block ablations on the pairs where an electronic sub-block is fully observed (no imputation);
(C) missing-indicator control. Ridge(alpha=1) primary, graph5 folds, 119 pairs, target dev_mean. Zero new compute.
Outputs outputs/uer_v1_2/q4/E08_CONTROLS.csv, E08_CONTROLS.json, E08_COMPLETE_CASE.csv, E08_FOLLOWUP_SUMMARY.json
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
B = {
 "eps_endpoints": ["eps_a", "eps_b"],
 "molar_volume": ["V_a", "V_b"],
 "classical_descriptors": ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBD_diff", "HBA_mean", "HBA_diff", "LogP_mean", "LogP_diff", "RotB_mean", "RotB_diff", "Rings_mean", "Rings_diff", "Fsp3_mean", "Fsp3_diff", "Heavy_mean", "Heavy_diff"],
 "hbond_pair_descriptors": ["hb_complement", "hb_sum", "hba_sum", "size_ratio", "logp_diff", "charge_polarity_diff"],
 "gfn2_electronic": ["gfn2_dipole_D_mean", "gfn2_dipole_D_diff", "gfn2_polarizability_au_mean", "gfn2_polarizability_au_diff", "gfn2_homo_ev_mean", "gfn2_homo_ev_diff", "gfn2_lumo_ev_mean", "gfn2_lumo_ev_diff", "gfn2_gap_ev_mean", "gfn2_gap_ev_diff", "gfn2_D_orb_gas_ev_mean", "gfn2_D_orb_gas_ev_diff", "gfn2_D_IP_gas_ev_mean", "gfn2_D_IP_gas_ev_diff", "gfn2_environment_amp_free_ev_mean", "gfn2_environment_amp_free_ev_diff"],
 "orca_sp_electronic": ["orca_sp_dipole_D_mean", "orca_sp_dipole_D_diff", "orca_sp_polarizability_au_mean", "orca_sp_polarizability_au_diff", "orca_sp_gap_ev_mean", "orca_sp_gap_ev_diff"],
 "stratum": ["stratum"],
}
SUBS = {"gfn2_dipole": ["gfn2_dipole_D_mean", "gfn2_dipole_D_diff"], "gfn2_polarizability": ["gfn2_polarizability_au_mean", "gfn2_polarizability_au_diff"],
        "gfn2_frontier": ["gfn2_homo_ev_mean", "gfn2_homo_ev_diff", "gfn2_lumo_ev_mean", "gfn2_lumo_ev_diff", "gfn2_gap_ev_mean", "gfn2_gap_ev_diff"],
        "gfn2_D_orb_IP": ["gfn2_D_orb_gas_ev_mean", "gfn2_D_orb_gas_ev_diff", "gfn2_D_IP_gas_ev_mean", "gfn2_D_IP_gas_ev_diff"],
        "gfn2_environment_amp": ["gfn2_environment_amp_free_ev_mean", "gfn2_environment_amp_free_ev_diff"],
        "orca_sp_dipole": ["orca_sp_dipole_D_mean", "orca_sp_dipole_D_diff"], "orca_sp_polarizability": ["orca_sp_polarizability_au_mean", "orca_sp_polarizability_au_diff"], "orca_sp_gap": ["orca_sp_gap_ev_mean", "orca_sp_gap_ev_diff"]}
allcols = [c for v in B.values() for c in v] + [c for v in SUBS.values() for c in v]
first = curves.sort_values("curve_id").groupby("pair_key")[sorted(set(allcols))].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
assert len(pair) == 119
y = pair["dev_mean"].to_numpy(float); folds_arr = pair["fold"].astype(int).to_numpy()
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
RAW = {b: pair[c].to_numpy(float) for b, c in B.items() if b != "stratum"}; RAW["stratum"] = sd.to_numpy(float)
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def ridge():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0, random_state=SEED))
def cv_r2mae(X, yy, ff):
    pred = np.full(len(yy), np.nan)
    for f in sorted(set(ff)):
        tr = ff != f; te = ff == f
        if te.sum() == 0: continue
        mdl = ridge(); mdl.fit(X[tr], yy[tr]); pred[te] = np.asarray(mdl.predict(X[te])).ravel()
    r2 = float(1 - ((yy - pred) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()); mae = float(np.abs(yy - pred).mean())
    return round(r2, 4), round(mae, 4), round(float(np.sqrt(((yy - pred) ** 2).mean())), 4)
base_r2, base_mae, base_rmse = cv_r2mae(RAW["eps_endpoints"], y, folds_arr)
rng = np.random.default_rng(SEED)
control_rows = []
for b in ["molar_volume", "classical_descriptors", "hbond_pair_descriptors", "gfn2_electronic", "orca_sp_electronic", "stratum"]:
    Xb = RAW[b]; k = Xb.shape[1]
    rr, rm, _ = cv_r2mae(np.column_stack([RAW["eps_endpoints"], Xb]), y, folds_arr)
    noise = []; perm = []
    for rep in range(20):
        N = rng.standard_normal((len(y), k))
        a, c, _ = cv_r2mae(np.column_stack([RAW["eps_endpoints"], N]), y, folds_arr); noise.append((a, c))
        Xp = Xb[rng.permutation(len(y)), :]
        a, c, _ = cv_r2mae(np.column_stack([RAW["eps_endpoints"], Xp]), y, folds_arr); perm.append((a, c))
    noise = np.array(noise); perm = np.array(perm)
    control_rows.append({"block": b, "k_features": int(k), "base_eps_r2": base_r2, "real_add_one_r2": rr, "real_add_one_mae": rm,
                         "noise_r2_mean": round(float(noise[:, 0].mean()), 4), "noise_r2_sd": round(float(noise[:, 0].std(ddof=1)), 4), "noise_mae_mean": round(float(noise[:, 1].mean()), 4),
                         "perm_r2_mean": round(float(perm[:, 0].mean()), 4), "perm_r2_sd": round(float(perm[:, 0].std(ddof=1)), 4), "perm_r2_p95": round(float(np.quantile(perm[:, 0], 0.95)), 4),
                         "perm_mae_mean": round(float(perm[:, 1].mean()), 4), "real_r2_minus_noise_mean": round(rr - float(noise[:, 0].mean()), 4), "real_r2_minus_perm_mean": round(rr - float(perm[:, 0].mean()), 4),
                         "real_r2_above_perm_p95": bool(rr > float(np.quantile(perm[:, 0], 0.95))), "real_r2_above_perm_max": bool(rr > float(perm[:, 0].max())),
                         "n_noise_rep": 20, "n_perm_rep": 20})
ct = pd.DataFrame(control_rows); ct.to_csv(OUT / "E08_CONTROLS.csv", index=False)
# (C) missing-indicator control: eps + indicator columns of gfn2 columns (missing=1)
ind_cols = [c for c in B["gfn2_electronic"] if c in pair.columns]
MISS = np.column_stack([pair[c].isna().to_numpy(float) for c in ind_cols])
m_r2, m_mae, m_rmse = cv_r2mae(np.column_stack([RAW["eps_endpoints"], MISS]), y, folds_arr)
# (B) complete-case sub-block ablations
cc_rows = []
for name, cols in [("gfn2_full", B["gfn2_electronic"]), ("orca_sp_full", B["orca_sp_electronic"])] + list(SUBS.items()):
    ok = pair[cols].notna().all(axis=1).to_numpy() & pair[["eps_a", "eps_b"]].notna().all(axis=1).to_numpy()
    ns = int(ok.sum()); yy = y[ok]; ff = folds_arr[ok]; Xe = RAW["eps_endpoints"][ok]; Xc = np.column_stack([Xe, RAW["molar_volume"][ok]])
    r2_e, mae_e, rm_e = cv_r2mae(Xe, yy, ff)
    r2_c, mae_c, rm_c = cv_r2mae(Xc, yy, ff)
    r2_s, mae_s, rm_s = cv_r2mae(np.column_stack([Xc, pair.loc[ok, cols].to_numpy(float)]), yy, ff)
    r2_es, mae_es, _ = cv_r2mae(np.column_stack([Xe, pair.loc[ok, cols].to_numpy(float)]), yy, ff)
    cc_rows.append({"subblock": name, "k_features": len(cols), "n_complete_pairs": ns, "folds_present": int(len(set(ff))), "eps_only_r2": r2_e, "eps_only_mae": mae_e,
                    "eps+volume_r2": r2_c, "eps+volume_mae": mae_c, "eps+volume+subblock_r2": r2_s, "eps+volume+subblock_mae": mae_s,
                    "eps+subblock_r2": r2_es, "eps+subblock_mae": mae_es, "delta_r2_subblock_vs_epsvol": round(r2_s - r2_c, 4), "delta_mae_subblock_vs_epsvol": round(mae_s - mae_c, 4)})
cc = pd.DataFrame(cc_rows); cc.to_csv(OUT / "E08_COMPLETE_CASE.csv", index=False)
summary = {"schema": "uer.v1_2.e08_followup/1.0", "generated_at": rg.now_iso(), "seed": SEED, "n_pairs": 119, "base_eps_only": {"r2": base_r2, "mae": base_mae, "rmse": base_rmse},
           "missing_indicator_control": {"n_indicator_features": len(ind_cols), "eps+missing_indicators_r2": m_r2, "mae": m_mae, "rmse": m_rmse},
           "complete_case_counts": {"gfn2_electronic_all16_complete": int((pair[B["gfn2_electronic"]].notna().all(axis=1)).sum()), "orca_sp_electronic_all6_complete": int((pair[B["orca_sp_electronic"]].notna().all(axis=1)).sum()),
                                    "subblocks": {k: int(pair[v].notna().all(axis=1).sum()) for k, v in SUBS.items()}},
           "controls": ct.to_dict("records"), "complete_case_ablations": cc.to_dict("records"), "new_core_hours": 0.0,
           "limitations": ["Complete-case electronic subsets are tiny (gfn2 all16 complete: 9 pairs; orca all6 complete: 27 pairs; sub-blocks 15-78 pairs) -> R2/MAE are unstable and graph5 folds may have empty test folds (skipped); reported as exploratory.",
                           "Noise/permutation controls use 20 replicates and Ridge alpha=1 only; permutation preserves each block's missingness pattern and marginal distribution but breaks its association with the target.",
                           "The median imputer still trains on the training folds only; complete-case ablations are on the same pairs for eps-only and eps+block comparisons (common denominator)."]}
(OUT / "E08_FOLLOWUP_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("base eps", base_r2, base_mae, base_rmse, "| missing indicators:", m_r2, m_mae, m_rmse)
print(ct.to_string(index=False))
print(cc.to_string(index=False))
print(summary["complete_case_counts"])
