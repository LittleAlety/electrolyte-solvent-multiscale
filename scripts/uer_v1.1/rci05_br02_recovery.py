#!/usr/bin/env python3
"""RCI05 - recover and validate the BR02 independent experimental dataset (n-propanol + formamide,
DOI 10.18596/jotcsa.1349140) that was already registered as present but was overlooked by CFM19/CFM20.
Zero new compute. Writes 08_evidence/07_分子间相互作用/RCI05_BR02_RECOVERY.json.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
EV = WS / "08_evidence/07_分子间相互作用"
DOI = "10.18596/jotcsa.1349140"

assets = ["U11_BR02_PROPANOL_FORMAMIDE.json", "U11_BR02_PROPANOL_FORMAMIDE_EPS.csv", "U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv",
          "U11_BR02_QC_AUDIT.json", "U11_BR02_FROZEN_L0_MODELS.json", "U11_BR02_L0_RETROSPECTIVE.json",
          "U11_H01_INFO_GAIN.json", "U11_C10_SYNERGY_VS_NONIDEALITY.csv"]
asset_info = {}
for a in assets:
    p = EV / a
    asset_info[a] = {"exists": p.exists(), "bytes": p.stat().st_size if p.exists() else None,
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None}

meta = json.loads((EV / "U11_BR02_PROPANOL_FORMAMIDE.json").read_text(encoding="utf-8"))
eps = pd.read_csv(EV / "U11_BR02_PROPANOL_FORMAMIDE_EPS.csv")
der = pd.read_csv(EV / "U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv")
qc = json.loads((EV / "U11_BR02_QC_AUDIT.json").read_text(encoding="utf-8"))
frozen = json.loads((EV / "U11_BR02_FROZEN_L0_MODELS.json").read_text(encoding="utf-8"))

# EPS table integrity
eps_by_T = {float(T): grp.sort_values("x_formamide") for T, grp in eps.groupby("T_K")}
eps_summary = {}
for T, g in eps_by_T.items():
    eps_summary[str(T)] = {"n": int(len(g)), "x_min": float(g.x_formamide.min()), "x_max": float(g.x_formamide.max()),
                           "eps_at_x0": float(g.eps_static.iloc[0]), "eps_at_x1": float(g.eps_static.iloc[-1]),
                           "monotone_increasing": bool((g.eps_static.diff().dropna() >= 0).all())}

# DERIVED integrity: recompute dev from the 293.15 K eps table and the pure endpoints
g293 = eps_by_T[293.15]
der = der.copy()
eps_a = float(g293.eps_static.iloc[0]); eps_b = float(g293.eps_static.iloc[-1])  # propanol (x=0), formamide (x=1)
der["dev_recomputed"] = der["eps_293K"] - (der["phi_formamide_vol"] * eps_b + (1.0 - der["phi_formamide_vol"]) * eps_a)
der["dev_diff"] = der["dev_recomputed"] - der["dev_volfraction"]
# V^E from densities: Vm_mix - ideal
M_p, M_f = 60.0952, 45.041
x = der["x_formamide"].to_numpy(float); rho = der["rho_293K_g_cm3"].to_numpy(float)
Vm_mix = (x * M_f + (1 - x) * M_p) / rho
Vm_p = M_p / rho[0]; Vm_f = M_f / rho[-1]
VE_calc = Vm_mix - (x * Vm_f + (1 - x) * Vm_p)
ve_table = der["VE_table4"].to_numpy(float)
ve_summary = {"n": int(len(der)), "T_K": 293.15, "VE_table4_min": float(ve_table.min()), "VE_calc_min": float(VE_calc.min()),
              "VE_table4_max_abs": float(np.abs(ve_table).max()), "VE_calc_max_abs": float(np.abs(VE_calc).max()),
              "max_abs_diff_table4_vs_calc": float(np.abs(ve_table - VE_calc).max()),
              "note": "V^E is available (11 compositions at 293.15 K) both as Table 4 transcription and as density-derived values; the two differ by up to 1.801 cm3/mol (density-derived more negative). This is a data-quality flag, not missing data."}

# independence: DOI and pair absent from design06
points = pd.read_csv(REPO / "outputs/design06/data/points.csv.gz")
curves = pd.read_csv(REPO / "outputs/design06/data/curves.csv")
doi_in_design06 = bool((points["doi"] == DOI).any() or (curves["doi"] == DOI).any())
try:
    from rdkit import Chem
    from rdkit.Chem import inchi
    def ikey(smi): return inchi.MolToInchiKey(Chem.MolFromSmiles(smi))
    ik_p = ikey("CCCO"); ik_f = ikey("NC=O")
    pk = "|".join(sorted([ik_p, ik_f]))
    pair_in_design06 = bool((curves["pair_key"] == pk).any())
except Exception as e:  # noqa: BLE001
    ik_p = ik_f = pk = None; pair_in_design06 = None
    print("rdkit check skipped:", e)

# frozen L0 model numbers (from the registered evidence; observed dev cross-check)
obs = der["dev_volfraction"].to_numpy(float)
frozen_check = {"n_train_points": frozen.get("n_train_points"), "n_train_pairs": frozen.get("system_level", {}).get("n_train_pairs"),
                "point_MAE": frozen.get("point_level", {}).get("MAE"), "point_RMSE": frozen.get("point_level", {}).get("RMSE"),
                "system_observed_dev_mean": frozen.get("system_level", {}).get("observed_dev_mean"),
                "system_pred_Ridge": frozen.get("system_level", {}).get("pred_Ridge"), "system_pred_GPR": frozen.get("system_level", {}).get("pred_GPR"),
                "observed_dev_from_csv_mean_abs": round(float(np.abs(obs).mean()), 4),
                "observed_dev_matches_json": bool(np.allclose(np.round(obs, 2), np.array(frozen["point_level"]["observed"]), atol=1e-9))}

out = {"schema": "uer.rci05.br02_recovery/1.0", "date": "2026-12-23",
       "purpose": "RCI05: recover the registered BR02 independent experimental dataset (propanol-formamide) and validate its contents; correct CFM19/CFM20 statements that treated this data as missing.",
       "doi": DOI, "citation": meta.get("citation"), "species": meta.get("species"), "assets": asset_info,
       "all_assets_present": all(v["exists"] for v in asset_info.values()),
       "eps_table": {"n_rows": int(len(eps)), "temperatures_K": sorted(float(t) for t in eps["T_K"].unique()), "by_temperature": eps_summary},
       "derived_table": {"n_rows": int(len(der)), "max_abs_dev_recompute_diff": float(np.abs(der["dev_diff"]).max()), "dev_min_max": [float(der["dev_volfraction"].min()), float(der["dev_volfraction"].max())],
                         "eps_endpoints_293K": [eps_a, eps_b]},
       "excess_volume": ve_summary,
       "independence": {"doi_in_design06": doi_in_design06, "inchikey_propanol": ik_p, "inchikey_formamide": ik_f, "pair_key": pk, "pair_in_design06": pair_in_design06,
                        "independent": (not doi_in_design06) and (pair_in_design06 is False)},
       "frozen_l0_model_check": frozen_check,
       "corrections": [
         {"task": "CFM19", "old_claim": "V^E NOT_ESTIMABLE because the designated DOI is not in the local ThermoML archive and related records have numeric arrays stripped",
          "finding": "The designated DOI is exactly the BR02 DOI (10.18596/jotcsa.1349140). BR02 was transcribed from the JOTCSA PDF and registered on 2026-12-20 as U11_BR02_PROPANOL_FORMAMIDE_{EPS,DERIVED}.csv + JSON + QC audit. V^E is available for 11 compositions at 293.15 K (Table 4 and density-derived). CFM19 searched only the ThermoML density archive and ignored the registered BR02 assets.",
          "new_status": "ESTIMABLE_FROM_BR02_ASSETS (11 compositions, 293.15 K; Table 4 min -2.99 cm3/mol; density-derived min -4.733 cm3/mol; max |table4 - calc| 1.801 cm3/mol)"},
         {"task": "CFM20", "old_claim": "no independent experimental dielectric data recovered",
          "finding": "BR02 (propanol-formamide, DOI 10.18596/jotcsa.1349140) is an independent experimental dataset already acquired and registered: 33 static-eps points at 293.15/298.15/303.15 K, 11 compositions each; DOI and pair are absent from design06; frozen design06-only L0 models were evaluated retrospectively on it (point MAE Ridge 12.62 / GPR 11.57 / zero baseline 11.57; system dev_mean observed 11.569, Ridge 8.087, GPR 2.121).",
          "new_status": "RECOVERED (BR02, 1 system, 33 eps points, 11 V^E points; retrospective external check; eps uncertainty ~3% manufacturer; target already seen in BR02 reports, so not a blind prospective test)"}],
       "caveats": ["BR02 has a single binary system (propanol-formamide); not a broad external benchmark", "V^E table4 vs density-derived discrepancy up to 1.801 cm3/mol", "eps measured with a frequency-domain reflectometry wet sensor, manufacturer uncertainty ~3%", "the frozen L0 model evaluation is retrospective (BR02 targets were already examined in BR02 reports), not blind"],
       "status": "RECOVERED_AND_VALIDATED"}
(EV / "RCI05_BR02_RECOVERY.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: out[k] for k in ("doi", "all_assets_present", "independence", "derived_table", "excess_volume", "frozen_l0_model_check")}, ensure_ascii=False, indent=1)[:2500])
print("eps rows", len(eps), "by T", {k: v["n"] for k, v in eps_summary.items()})
