#!/usr/bin/env python3
"""CFM23/24/25 - L2/L3/L4 incremental information value: data-coverage and identifiability status.

No model is fitted and no R2 is computed. The incremental value
    V_k = L(M_{k-1}) - L(M_k)   (identical test samples, identical split, identical protocol)
is NOT_ESTIMABLE for L2, L3 and L4 on the current frozen dielectric panel because the feature
coverage does not intersect the target panel at the required level. This script only counts
what exists on disk (panel systems, MD summaries, trimer clusters, mixture runs) and writes
  08_evidence/07_分子间相互作用/CFM23_25_INFO_VALUE_STATUS.json
  05_code/electrolyte-solvent-multiscale/docs/CFM23_25_LEVEL_COVERAGE.csv
"""
from __future__ import annotations
import csv
import json
import re
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import inchi

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"
MD = WS / "07_runs/07_液相MD"
PANEL = WS / "06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv"


def norm(k: str) -> str:
    return k.replace("-", "").upper()


panel = list(csv.DictReader(open(PANEL, encoding="utf-8")))
panel_keys = {norm(r["inchikey"]) for r in panel}

# ---- L3 coverage: named solvents with MD summaries ----
SMILES = {"dmso": "CS(C)=O", "acetonitrile": "CC#N", "dmf": "CN(C)C=O", "ethanol": "CCO",
          "ethylene_glycol": "OCCO", "formamide": "NC=O", "methanol": "CO", "water": "O"}
md_pure_dielectric = ["dmso", "acetonitrile", "dmf", "ethanol", "ethylene_glycol", "formamide", "methanol"]
md_overlap = {}
for name in SMILES:
    key = inchi.MolToInchiKey(Chem.MolFromSmiles(SMILES[name]))
    md_overlap[name] = {"inchikey": key, "in_panel": norm(key) in panel_keys, "has_pure_MD_dielectric_summary": name in md_pure_dielectric}
n_md_pure_in_panel = sum(1 for n in md_pure_dielectric if md_overlap[n]["in_panel"])

mix_files = sorted(p.name for p in (MD / "u11_mixture").glob("*.json"))
mixture_runs = {
    "dmso-water": ["x=0.25", "x=0.50", "x=0.75"],
    "dmf-formamide": ["x=0.50"], "ethanol-formamide": ["x=0.50"], "ethylene_glycol-formamide": ["x=0.50"],
}
md_files = sorted(p.name for p in (MD / "u11_dipole").glob("*.json"))

# ---- L2 coverage: trimer clusters ----
tri = sorted([d for d in RES.iterdir() if d.is_dir() and d.name.startswith("tri_")])
parents = [d for d in tri if d.name.count("__") == 2]
def conv(d):
    p = d / "job.out"
    if not p.exists():
        return None
    t = p.read_text(encoding="utf-8", errors="replace")
    return {"has_energy": bool(re.search(r"FINAL SINGLE POINT ENERGY", t)), "terminated_normally": "TERMINATED NORMALLY" in t,
            "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in t, "n_opt_cycles": len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE", t))}
parent_rows = []
for d in parents:
    c = conv(d)
    name = d.name[4:]
    parts = name.split("__")
    parent_rows.append({"cluster": name, "pair": f"{parts[0]}-{parts[1]}", "motif": parts[2], **(c or {})})
n_parents_conv = sum(1 for r in parent_rows if r.get("opt_converged"))
n_parents_energy = sum(1 for r in parent_rows if r.get("has_energy"))
all_tri_energy = sum(1 for d in tri if (conv(d) or {}).get("has_energy"))
pairs_L2 = sorted({r["pair"] for r in parent_rows})
# pure-solvent panel entries that are constituents of any trimer pair (by InChIKey, name map)
pair_solvents = sorted({s for p in pairs_L2 for s in p.split("-")})
l2_constituent_in_panel = [s for s in pair_solvents if s in md_overlap and md_overlap[s]["in_panel"]]

levels = [
    {"level": "L0", "status": "AVAILABLE", "n_panel_systems_with_features": 100, "coverage_fraction": 1.0,
     "note": "RDKit descriptors + H-bond feature block only (CFM21); no dielectric leakage. Strong baseline: ExtraTrees LOO-family R2 +0.329, linear Ridge -1.745 -> L0 cross-family insufficient."},
    {"level": "L1", "status": "NOT_ESTIMABLE_FOR_MODEL_GAIN", "n_panel_systems_with_features": 0, "coverage_fraction": 0.0,
     "note": "CFM22: pairwise dE exists only for 16 real dimers / 21 pairs (cluster models), not as per-system features for the 100-system pure-liquid panel; historical n=9 mixture-label table absent -> Delta-R2 NOT_ESTIMABLE."},
    {"level": "L2", "status": "NOT_ESTIMABLE_FOR_MODEL_GAIN", "n_panel_systems_with_features": 0, "coverage_fraction": 0.0,
     "n_trimer_parent_clusters": len(parents), "n_trimer_parents_converged": n_parents_conv, "n_trimer_parents_with_energy": n_parents_energy,
     "n_trimer_dirs_with_energy": all_tri_energy, "trimer_pairs": pairs_L2,
     "note": "trimer cluster calculations exist for 4 binary pairs x 6 motifs (24 parents; some twisted scan points not converged) and 144 tri_* directories carry energies; they are cluster models of binary pairs, not per-system many-body features of the 100 pure-liquid panel. V_L2 on identical samples is NOT_ESTIMABLE."},
    {"level": "L3", "status": "NOT_ESTIMABLE_FOR_MODEL_GAIN", "n_panel_systems_with_features": n_md_pure_in_panel,
     "coverage_fraction": round(n_md_pure_in_panel / len(panel), 4), "n_pure_MD_dielectric_solvents": len(md_pure_dielectric),
     "n_MD_solvents_in_panel": sum(1 for n in SMILES if md_overlap[n]["in_panel"]),
     "note": "MD pure-liquid summaries exist for 7 solvents; 6 of them are in the 100-system panel (acetonitrile is not). MD features are NOT_CONVERGED (CFM15: DMSO 5 seeds epsilon 32.52-60.59, mean 44.49, sd 10.82 vs block SE 0.17-0.81; fixed-charge epsilon systematically low) -> cannot be used as validated L3 predictors. Mixture MD covers 4 binary pairs / 6 compositions, while the frozen panel has no mixture targets."},
    {"level": "L4", "status": "NOT_APPLICABLE_ON_FROZEN_PANEL", "n_panel_systems_with_features": 0, "coverage_fraction": 0.0,
     "note": "L4 = measured mixture property at >=1 composition. The frozen panel is pure-liquid static dielectric (100 systems, eps_mean per InChIKey); it contains no mixture-composition targets. Mixture MD runs (6 compositions) are simulations, not measurements. Historical mixture data are not in the frozen panel snapshot."},
]

out = {
    "schema": "uer.u11_cfm23_25_info_value_status/1.0", "date": "2026-12-22",
    "definition": "V_k = L(M_{k-1}) - L(M_k) on identical test samples, identical split, identical model-selection protocol; eta_k = V_k / C_k",
    "target_panel": {"path": "06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv", "n_systems": len(panel), "target": "eps_mean (static dielectric, pure liquids, 293-303 K)", "key": "InChIKey"},
    "levels": levels,
    "md_coverage_by_solvent": md_overlap,
    "md_files": {"u11_dipole_json_count": len(md_files), "u11_mixture_json_count": len(mix_files), "mixture_MD_runs": mixture_runs},
    "trimer_parent_rows": parent_rows,
    "conclusion": "FOR THE FROZEN PURE-LIQUID 100-SYSTEM PANEL ONLY: No incremental information value V_L2, V_L3 or V_L4 can be estimated against the frozen 100-system dielectric panel: L2 exists only as 24 binary-pair cluster motifs, L3 only for 6/100 panel systems (and not converged), L4 has no mixture targets in the panel. No model was fitted and no Delta-R2, p-value or information-gain number is reported. The L0-L4 ordering of incremental value remains NOT_ESTIMABLE for this panel; this is a data-availability result, not evidence that collective or many-body effects are unimportant. RCI07/RCI12 scope correction: on the recovered design06 binary-mixture panel (124 pairs), L1 covers 9/124, L2 4/124, L3 both endpoints 6/124, L4 124/124; common L1-L2-L3-L4 sample is only 2 pairs -> incremental value still NOT_ESTIMABLE because of tiny common sample, not absence of mixture data.",
    "scope_correction_RCI07_RCI12": {"applies_to": "pure-liquid 100-system dielectric panel only", "mixture_panel": "design06 124 pairs: L1 9/124, L2 4/124, L3 6/124, L4 124/124; common sample 2 pairs", "detail": "RCI12_COVERAGE_MATRIX.json / RCI07_PANEL_SEPARATION.md"},
    "what_would_unlock": ["a frozen target panel with measured mixture dielectric properties at specified compositions (for L4) and enough systems with converged MD/MD-derived features (for L3)", "per-system many-body descriptors or a defined composition-resolved target for L2", "converged MD (more seeds/longer runs) for L3 before any incremental-value claim"],
}
(EV / "CFM23_25_INFO_VALUE_STATUS.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
with (DOCS / "CFM23_25_LEVEL_COVERAGE.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["level", "status", "n_panel_systems_with_features", "coverage_fraction", "note"])
    for r in levels:
        w.writerow([r["level"], r["status"], r["n_panel_systems_with_features"], r["coverage_fraction"], r["note"]])
print("panel", len(panel), "| MD pure solvents in panel:", n_md_pure_in_panel, "| trimer parents", len(parents), "converged", n_parents_conv, "with energy", n_parents_energy, "| tri dirs with energy", all_tri_energy)
print("trimer pairs:", pairs_L2, "| constituent pure solvents in panel:", l2_constituent_in_panel)
for n, v in md_overlap.items(): print("  ", n, v["in_panel"], v["has_pure_MD_dielectric_summary"])
