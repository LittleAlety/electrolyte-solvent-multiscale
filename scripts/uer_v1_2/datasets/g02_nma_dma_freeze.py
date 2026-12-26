# -*- coding: utf-8 -*-
"""G01->G02 preparation: freeze the new external ThermoML dataset (10.1021/je9002515, NMA+DMA) as a documented data dictionary
with duplicate/provenance audit, and characterise its non-ideality by Redlich-Kister fits per temperature.
Zero new compute (network already done in round 6; this only reads parsed outputs). Outputs:
  outputs/uer_v1_2/external/G02_NMA_DMA_PERMITTIVITY.csv (frozen tidy rows: mixture + pure endpoints at same T)
  outputs/uer_v1_2/external/G02_NMA_DMA_RK_FITS.csv
  outputs/uer_v1_2/external/G02_NMA_DMA_DATASET.json
"""
from __future__ import annotations
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
OUT = ROOT / "outputs/uer_v1_2/external"
DOI = "10.1021/je9002515"
tidy = pd.read_csv(OUT / "G01_THERMOML_TIDY.csv")
ret = json.loads((OUT / "G01_THERMOML_RETRIEVAL.json").read_text(encoding="utf-8"))
dev = pd.read_csv(OUT / "G01_THERMOML_DEVIATIONS.csv")
meta = ret["files"][DOI]
perm = tidy[(tidy["doi"] == DOI) & (tidy["property"].str.contains("ermittivity", case=False, na=False))]
# build frozen tidy table: mixture points + pure endpoints
rows = []
for r in perm.itertuples():
    rows.append({"doi": r.doi, "property": r.property, "method": r.method, "phase": r.phase, "n_components_in_block": int(r.n_components_in_block), "components": r.components,
                 "temperature_K": float(r.temperature_K), "x_component": ("" if pd.isna(r.x_component) else str(int(float(r.x_component)))), "x_mole_fraction": ("" if pd.isna(r.x_value) else float(r.x_value)),
                 "eps_relative": float(r.value), "expanded_uncertainty": ("" if pd.isna(r.expanded_uncertainty) else float(r.expanded_uncertainty))})
frozen = pd.DataFrame(rows).sort_values(["n_components_in_block", "temperature_K", "x_mole_fraction" if False else "x_component", "x_mole_fraction"]).reset_index(drop=True)
frozen_path = OUT / "G02_NMA_DMA_PERMITTIVITY.csv"; frozen.to_csv(frozen_path, index=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# pure endpoint sanity: IP = pure component 1 (NMA), DMA = pure component 2
pure = frozen[frozen["n_components_in_block"] == 1]
mixed = frozen[frozen["n_components_in_block"] == 2]
pure_nma = pure[pure["components"].astype(str) == "1"].set_index("temperature_K")["eps_relative"].to_dict()
pure_dma = pure[pure["components"].astype(str) == "2"].set_index("temperature_K")["eps_relative"].to_dict()
# endmembers in the mixture block (x=0 / x=1) consistency check vs pure blocks
xvals = mixed["x_mole_fraction"].dropna()
end_pts = []
for r in mixed.itertuples():
    if pd.isna(r.x_mole_fraction): continue
    if float(r.x_mole_fraction) in (0.0, 1.0):
        T = float(r.temperature_K); x = float(r.x_mole_fraction)
        exp = pure_nma[T] if x == 1.0 else pure_dma[T]
        end_pts.append({"T": T, "x": x, "eps_mixblock": float(r.eps_relative), "eps_pure_block": exp, "abs_diff": abs(float(r.eps_relative) - exp)})
end_pt_max = max(e["abs_diff"] for e in end_pts) if end_pts else None

# Redlich-Kister fit of delta-eps = eps_mix - [(1-x_DMA? ) ...]; x = mole fraction of NMA (component 1)
# dev = x*(1-x) * sum_{k=0..K} A_k (2x-1)^k
rk_rows = []; all_rmse = []
for T, g in dev[dev["doi"] == DOI].groupby("temperature_K"):
    g = g[(g["x_mole_fraction"] > 0) & (g["x_mole_fraction"] < 1)].copy()
    x = g["x_mole_fraction"].to_numpy(float)   # mole fraction of NMA (component 1)
    y = g["dev_mole_fraction_linear"].to_numpy(float)
    # x_component may be "1" (NMA) or "2"; if "2", then x is DMA fraction -> use xNMA=1-x
    if str(g["x_component"].iloc[0]) == "2": x = 1.0 - x
    K = 2
    X = np.column_stack([x * (1 - x) * (2 * x - 1) ** k for k in range(K + 1)])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ coef; rmse = float(np.sqrt(np.mean((y - pred) ** 2)))
    rk_rows.append({"doi": DOI, "temperature_K": float(T), "n_interior_points": int(len(x)), "A0": round(float(coef[0]), 4), "A1": round(float(coef[1]), 4), "A2": round(float(coef[2]), 4),
                    "rk_rmse_eV_units": rmse, "mean_dev": round(float(y.mean()), 4), "mae_zero_baseline": round(float(np.abs(y).mean()), 4)})
    all_rmse.append(rmse)
rk = pd.DataFrame(rk_rows); rk.to_csv(OUT / "G02_NMA_DMA_RK_FITS.csv", index=False)

# duplicate / independence audit against design06
dcur = pd.read_csv(ROOT / "outputs/design06/data/curves.csv")
design06_dois = set(dcur["doi"].astype(str).str.lower())
keys06 = set(dcur["ik_a"].dropna()) | set(dcur["ik_b"].dropna())
comp = {c["name"]: c for c in meta["compounds"]}
nma = comp.get("N-methylacetamide", {}); dma = [c for c in meta["compounds"] if "dimethyl" in c["name"].lower() or "dimethylethanamide" in c["name"].lower()]
dma = dma[0] if dma else {}
ds = {"schema": "uer.v1_2.g02_external_dataset/1.0", "generated_at": rg.now_iso(), "dataset_id": "G02-EXT-NMA-DMA",
      "status": "FROZEN_RETROSPECTIVE_EXTERNAL_CANDIDATE (values already inspected during v1.2 round 6; NOT a blind test set)",
      "source": {"doi": DOI, "title": meta["sTitle"], "authors": meta["authors"], "journal": meta["journal"], "year": meta["year"], "url": ret["fetch"][0]["url"], "raw_file": ret["fetch"][0]["saved_to"], "raw_sha256": ret["fetch"][0]["sha256"], "raw_bytes": ret["fetch"][0]["bytes"], "publisher_record": "NIST ThermoML XML (header: Generated by the NIST Thermodynamics Research Center)"},
      "licence": {"status": "not_formally_cleared", "note": "the file is publicly served by NIST TRC as ThermoML; the reuse terms of the underlying ACS JCED article were NOT reviewed. The raw XML stays in the local workspace 08_evidence/uer_v1_2/external/raw; do not redistribute the raw file until licence terms are checked."},
      "contents": {"compounds": meta["compounds"], "n_permittivity_rows": int(len(perm)), "n_pure_endpoint_rows": int(len(pure)), "n_mixture_rows": int(len(mixed)),
                   "n_mixture_rows_with_x": int(mixed["x_mole_fraction"].notna().sum()), "n_interior_points": int(((dev["doi"] == DOI) & (dev["x_mole_fraction"] > 0) & (dev["x_mole_fraction"] < 1)).sum()),
                   "temperatures_K": meta["permittivity_temperatures_K"], "property": "Relative permittivity at zero frequency", "method": "Parallel plate capacitor (per ThermoML Property-MethodID)",
                   "units": "dimensionless relative permittivity; T in K; x in mole fraction of N-methylacetamide (component 1); uncertainty = expanded uncertainty as given in ThermoML (95% level per CombinedUncertainty metadata)",
                   "x_component": "1 = N-methylacetamide (NMA, InChIKey OHLUUHNLEMFGTQ-UHFFFAOYSA-N); 2 = N,N-dimethylacetamide (DMA, InChIKey FXHOOIRPVKKKFG-UHFFFAOYSA-N)"},
      "frozen_files": {"G02_NMA_DMA_PERMITTIVITY.csv": sha(frozen_path), "G02_NMA_DMA_RK_FITS.csv": sha(OUT / "G02_NMA_DMA_RK_FITS.csv")},
      "consistency_checks": {"pure_endpoints_present_every_T": bool(set(pure_nma) == set(pure_dma) == set(meta["permittivity_temperatures_K"])),
                             "mixture_block_endmember_points_vs_pure_blocks_max_abs_diff": end_pt_max, "n_endmember_points": len(end_pts),
                             "note": "mixture-block x=0/1 endpoints are compared with the pure-component blocks at the same T"},
      "duplicate_audit": {"doi_in_design06_37_dois": DOI.lower() in design06_dois, "doi_in_br02": DOI.lower() == "10.18596/jotcsa.1349140",
                          "NMA_in_design06_components": nma.get("inchikey", "") in keys06, "DMA_in_design06_components": dma.get("inchikey", "") in keys06,
                          "verdict": "NEW DOI and NEW binary mixture (NMA + DMA); however DMA (FXHOOIRPVKKKFG) already appears as a component in design06 pairs, NMA may also appear -> component-level overlap exists; the mixture pair and this DOI are new"},
      "nonideality_summary": {"definition": "dev = eps_mix - [(1-x_NMA) eps_DMA + x_NMA eps_NMA] with same-T pure endpoints from the same file",
                              "n_interior_points": int(len(dev[(dev["doi"] == DOI) & (dev["x_mole_fraction"] > 0) & (dev["x_mole_fraction"] < 1)])),
                              "mean_dev": round(float(dev[(dev["doi"] == DOI) & (dev["x_mole_fraction"] > 0) & (dev["x_mole_fraction"] < 1)]["dev_mole_fraction_linear"].mean()), 4),
                              "all_dev_negative": bool((dev[(dev["doi"] == DOI) & (dev["x_mole_fraction"] > 0) & (dev["x_mole_fraction"] < 1)]["dev_mole_fraction_linear"] < 0).all()),
                              "rk_fit_K2_mean_RMSE": round(float(np.mean(all_rmse)), 4), "rk_fit_K2_max_RMSE": round(float(np.max(all_rmse)), 4), "rk_fit_K2_min_RMSE": round(float(np.min(all_rmse)), 4),
                              "rk_zero_baseline_MAE": round(float(rk["mae_zero_baseline"].mean()), 4), "rk_A0_range": [round(float(rk["A0"].min()), 4), round(float(rk["A0"].max()), 4)]},
      "use_in_G02": {"not_blind": True, "reason": "raw values were parsed and deviations computed in v1.2 round 6 before any model was frozen for this dataset; any evaluation on it is RETROSPECTIVE, not a blind external test. A true blind test would require a dataset not yet looked at (none such exists in v1.2 so far).",
                     "what_can_be_done": "retrospective evaluation of frozen models against this dataset is allowed only if reported as retrospective; the zero-deviation physics baseline MAE is 14.8971 (mean |dev|).",
                     "blocker": "L0a/L0b models require pure-component molar volumes V_a, V_b; the ThermoML file gives no density -> V for NMA and DMA must be sourced separately before the frozen pair-level models can be applied to this external pair."},
      "new_core_hours": 0.0}
(OUT / "G02_NMA_DMA_DATASET.json").write_text(json.dumps(ds, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("frozen rows", len(frozen), "pure", len(pure), "mix", len(mixed), "with x", int(mixed["x_mole_fraction"].notna().sum()))
print("endmember max abs diff", end_pt_max, "n", len(end_pts))
print("duplicate:", ds["duplicate_audit"])
print("nonideality:", ds["nonideality_summary"])
print(rk.to_string(index=False))
