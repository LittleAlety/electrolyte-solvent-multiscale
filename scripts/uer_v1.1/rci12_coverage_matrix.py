#!/usr/bin/env python3
"""RCI12 - real common-sample coverage matrix for L0/L1/L2/L3/L4 on (a) the pure-liquid 100-system panel,
(b) the recovered design06 binary-mixture panel (124 pairs) and (c) BR02 (propanol-formamide).
Zero new compute. Writes 08_evidence/07_分子间相互作用/RCI12_COVERAGE_MATRIX.json and docs/RCI12_COVERAGE_MATRIX.csv.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from rdkit import Chem
from rdkit.Chem import inchi
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"

SM = {"dmso": "CS(C)=O", "dmf": "CN(C)C=O", "acetonitrile": "CC#N", "methanol": "CO", "ethanol": "CCO", "ethylene_glycol": "OCCO",
      "formamide": "NC=O", "water": "O", "propanol": "CCCO", "ethanolamine": "NCCO"}
IK = {k: inchi.MolToInchiKey(Chem.MolFromSmiles(v)) for k, v in SM.items()}
MD_SOLVENTS = ["dmso", "dmf", "acetonitrile", "methanol", "ethanol", "ethylene_glycol", "formamide"]
MD_IK = {IK[k] for k in MD_SOLVENTS}

curves = pd.read_csv(REPO / "outputs/design06/data/curves.csv")
points = pd.read_csv(REPO / "outputs/design06/data/points.csv.gz")
panel = pd.read_csv(WS / "06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv")
panel_ik = set(panel["inchikey"].str.replace("-", "").str.upper())
pairs = set(curves.pair_key)
def pk(a, b): return "|".join(sorted([IK[a], IK[b]]))
L1_PAIRS = {pk(a, b) for a, b in [("dmso", "water"), ("dmf", "formamide"), ("ethanolamine", "formamide"), ("ethylene_glycol", "formamide"), ("dmf", "ethylene_glycol"), ("ethanolamine", "ethylene_glycol"), ("ethanol", "ethanolamine"), ("dmf", "ethanolamine"), ("dmf", "ethanol")]}
L2_PAIRS = {pk(a, b) for a, b in [("dmso", "water"), ("ethanol", "formamide"), ("ethylene_glycol", "formamide"), ("dmf", "formamide")]}
l3_both = {k for k in pairs if all(x in MD_IK for x in k.split("|"))}
l3_one = {k for k in pairs if sum(x in MD_IK for x in k.split("|")) == 1}
# per-pair point counts for coverage weighting
pair_pts = points.groupby("pair_key").size().to_dict()
pair_curves = curves.groupby("pair_key").size().to_dict()

rows = []
for name, S, denom_unit in [("L0_pure_component", pairs, "pairs"), ("L1_pair_exchange_energy", L1_PAIRS & pairs, "pairs"), ("L2_trimer_three_body", L2_PAIRS & pairs, "pairs"), ("L3_MD_pure_solvent_both_endpoints", l3_both, "pairs"), ("L4_mixture_composition_measured", pairs, "pairs")]:
    rows.append({"panel": "design06_mixture", "level": name, "n_covered": len(S), "n_total": len(pairs), "coverage_fraction": round(len(S) / len(pairs), 4),
                 "n_points_covered": int(sum(pair_pts.get(k, 0) for k in S)), "n_points_total": int(len(points)), "n_curves_covered": int(sum(pair_curves.get(k, 0) for k in S)), "n_curves_total": int(len(curves)),
                 "note": {"L0_pure_component": "pure-component endpoint features available for all 124 pairs (extended descriptors have missingness)",
                          "L1_pair_exchange_energy": "|DE_ex| from U11_C10_SYNERGY_VS_NONIDEALITY.csv (9 verified-minimum pairs); 10th row ethanol+formamide is a saddle",
                          "L2_trimer_three_body": "U11_C09_L2_FULL_ANALYSIS / U11_C09_THREE_BODY_E3: 4 binary pairs x 4 motifs = 16 compositions",
                          "L3_MD_pure_solvent_both_endpoints": "MD summaries exist for 7 pure solvents; pair needs both endpoints in this set",
                          "L4_mixture_composition_measured": "design06 target itself (5190 points, 368 curves)"}.get(name, "")})
# pure-liquid 100 panel
for name, ncov, note in [("L0_structure_descriptors", 100, "RDKit + H-bond block (CFM21)"), ("L1_pair_exchange_energy", 0, "no pair features per pure-liquid system"), ("L2_trimer_three_body", 0, "trimer features are binary-pair cluster models, not per-system pure-liquid features"), ("L3_MD_pure_solvent", 6, "MD pure-solvent summaries: dmso, dmf, ethanol, ethylene glycol, formamide, methanol in panel; acetonitrile not in panel (CFM24)"), ("L4_mixture_composition_measured", 0, "pure-liquid panel has no mixture composition targets")]:
    rows.append({"panel": "pure_liquid_100", "level": name, "n_covered": ncov, "n_total": 100, "coverage_fraction": round(ncov / 100, 4), "n_points_covered": None, "n_points_total": None, "n_curves_covered": None, "n_curves_total": None, "note": note})
# BR02
br_cover = {"panel": "BR02_propanol_formamide", "pairs_total": 1, "L0_endpoints": 1, "L1_exchange": 0, "L2_trimer": 0, "L3_MD_endpoints_in_set": int(IK["formamide"] in MD_IK), "L4_measured_compositions": 11,
            "note": "formamide is in the 7-solvent MD set, propanol is not -> L3 pair not fully covered; eps 11 compositions x 3 T (33 points), V^E 11 compositions at 293.15 K"}
# common-sample intersection on design06
inter12 = L1_PAIRS & L2_PAIRS & pairs; inter123 = inter12 & l3_both
inter_all = inter123  # L4 covers all pairs
common = {"design06_L1_and_L2_pairs": len(inter12), "design06_L1_L2_L3both_pairs": len(inter123), "design06_L1_L2_L3_L4_pairs": len(inter_all),
          "design06_common_pairs_list": sorted(inter_all),
          "pure_liquid_common_L1_L2_L3_L4": 0,
          "statement": "On design06, L1 covers 9/124 pairs, L2 4/124, L3 (both endpoints) 6/124; the common sample with L1∩L2∩L3∩L4 is 2 pairs (dmf+formamide, ethylene_glycol+formamide). On the 100-system pure-liquid panel, L1=0, L2=0, L3=6, L4=0. A common-sample incremental-value comparison of L1/L2/L3 against the same target with adequate power is therefore NOT_ESTIMABLE on either panel; only L0 vs L0+L1 exploratory analysis on the 9-pair design06 subset is possible (see RCI06/RCI11)."}

out = {"schema": "uer.rci12.coverage_matrix/1.0", "date": "2026-12-23",
       "purpose": "RCI12: real common-sample coverage matrix for L0-L4 on the pure-liquid 100-system panel, the recovered design06 binary-mixture panel (124 pairs) and BR02.",
       "rows": rows, "br02": br_cover, "common_sample": common,
       "key_finding": common["statement"],
       "note": "Coverage is measured on real samples with actual features/targets; a level is 'covered' only if the feature exists for that sample. L1/L2/L3 features are pair/cluster/pure-solvent summaries, not per-system values for the 100 pure-liquid panel."}
(EV / "RCI12_COVERAGE_MATRIX.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
pd.DataFrame(rows).to_csv(DOCS / "RCI12_COVERAGE_MATRIX.csv", index=False)
for r in rows:
    print(f"{r['panel']:18s} {r['level']:40s} {r['n_covered']:4d}/{r['n_total']:4d} = {r['coverage_fraction']:.4f}")
print("common:", common["design06_L1_and_L2_pairs"], common["design06_L1_L2_L3both_pairs"], common["design06_common_pairs_list"])
