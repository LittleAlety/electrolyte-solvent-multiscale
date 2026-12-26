# -*- coding: utf-8 -*-
"""Consolidated 'shipped vs unit-corrected' table for every published v1.2 number that involves the molar-volume columns,
plus a single-file summary of what the unit artefact changes and what it does not. Zero new compute.

Reads: D03_VUNIT_RECOMPUTE.json (baselines + block ablation + GATE-4), E13_UNIT_CORRECTED.json (nested CV, redraws,
cluster bootstrap, worst family), E10_UNIT_CORRECTED.json (grouped generalisation), E08_UNIT_CORRECTED.json (block ablation
with permutation controls), D02_VOLUME_UNITS_RESOLVED.json (the unit decision itself).
Outputs outputs/uer_v1_2/q4/UNIT_ARTEFACT_CONSOLIDATED.csv, UNIT_ARTEFACT_CONSOLIDATED.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
Q4 = ROOT / "outputs/uer_v1_2/q4"; Q3 = ROOT / "outputs/uer_v1_2/q3"
d3 = json.loads((Q3 / "D03_VUNIT_RECOMPUTE.json").read_text(encoding="utf-8"))
e13 = json.loads((Q4 / "E13_UNIT_CORRECTED.json").read_text(encoding="utf-8"))
e10 = json.loads((Q4 / "E10_UNIT_CORRECTED.json").read_text(encoding="utf-8"))
e08 = json.loads((Q4 / "E08_UNIT_CORRECTED.json").read_text(encoding="utf-8"))
d02 = json.loads((Q3 / "D02_VOLUME_UNITS_RESOLVED.json").read_text(encoding="utf-8"))
rows = []
def add(group, item, protocol, shipped, resolved, note=""):
    delta = None
    if isinstance(shipped, (int, float)) and isinstance(resolved, (int, float)): delta = round(float(resolved) - float(shipped), 6)
    rows.append({"group": group, "item": item, "protocol": protocol, "shipped": shipped, "unit_corrected": resolved, "delta": delta, "note": note})
# baselines
for r in d3["baseline_models"]:
    add("D03_baseline_R2", f"{r['feature_block']}|{r['model']}", "graph5", r["r2"], None, "see D03_VUNIT_RECOMPUTE.csv for the resolved value")
# resolved baselines from the same file (paired by feature_block/variant)
base_res = {(r["feature_block"], r["model"], r["variant"]): r for r in d3["baseline_models"]}
for (fb, mdl, var), r in base_res.items():
    if var != "resolved": continue
    s = base_res.get((fb, mdl, "shipped"))
    if s: add("D03_baseline_R2_paired", f"{fb}|{mdl}", "graph5", s["r2"], r["r2"])
# E13 nested CV
n_ship = {(r["feature_set"], r["variant"], r["model"]): r for r in e13["nested_cv"]}
for (fs, var, mdl), r in n_ship.items():
    if var != "resolved": continue
    s = n_ship.get((fs, "shipped", mdl))
    if s: add("E13_nested_cv_R2", f"{fs}|{mdl}", "nested_grouped_cv", s["r2"], r["r2"])
# E13 redraws
r_ship = {(r["feature_set"], r["variant"], r["model"]): r for r in e13["fold_redraw"]}
for (fs, var, mdl), r in r_ship.items():
    if var != "resolved": continue
    s = r_ship.get((fs, "shipped", mdl))
    if s: add("E13_redraw_R2_mean", f"{fs}|{mdl}", "redraw20", s["r2_mean"], r["r2_mean"], f"sd {s['r2_sd']} -> {r['r2_sd']}")
# E13 cluster bootstrap: CI exclusion flags
b_ship = {(r["feature_set"], r["variant"], r["model"]): r for r in e13["cluster_bootstrap"]}
for (fs, var, mdl), r in b_ship.items():
    if var != "resolved": continue
    s = b_ship.get((fs, "shipped", mdl))
    if s: add("E13_deltaMAE_CI_excludes_zero", f"{fs}|{mdl}", "cluster_bootstrap_34comp", s["delta_mae_ci_excludes_zero"], r["delta_mae_ci_excludes_zero"], f"shipped CI [{s['delta_mae_ci95_low']}, {s['delta_mae_ci95_high']}] -> resolved [{r['delta_mae_ci95_low']}, {r['delta_mae_ci95_high']}]")
# E10 grouped generalisation
for r in e10["comparison"]:
    add("E10_relMAE_improvement", f"{r['feature_set']}|{r['model']}", r["protocol"], r["rel_mae_shipped"], r["rel_mae_resolved"], "SIGN FLIP" if r["sign_flip"] else "")
# E08 add-one + controls
for k, v in e08["add_one"].items():
    blk, var = k.split("|")
    if var != "resolved": continue
    s = e08["add_one"].get(f"{blk}|shipped")
    if s: add("E08_add_one_R2", blk, "add_one_to_eps", s["r2"], v["r2"])
c_ship = {(c["block"], c["variant"]): c for c in e08["controls"]}
for c in e08["controls"]:
    if c["variant"] != "resolved": continue
    s = c_ship.get((c["block"], "shipped"))
    if s: add("E08_above_perm_p95", c["block"], "permutation_control", s["real_above_perm_p95"], c["real_above_perm_p95"], f"perm p95 {s['perm_r2_p95']} -> {c['perm_r2_p95']}")
# GATE-4
for r in d3["gate4_ridge_a1"]:
    add("GATE4_L0b_ridge_C4", "L0b|ridge_a1", r["variant"], None, None, f"C1 {r['C1']} C2 {r['C2']} C3 {r['C3']} C4 {r['C4']} pass {r['GATE4_PASS']}; remove_formamide_relMAE {r['remove_formamide_rel_mae']}")
res = pd.DataFrame(rows); res.to_csv(Q4 / "UNIT_ARTEFACT_CONSOLIDATED.csv", index=False)
num = res.dropna(subset=["shipped", "unit_corrected"])
num = num[num.apply(lambda r: isinstance(r["shipped"], (int, float)) and isinstance(r["unit_corrected"], (int, float)), axis=1)]
changed = num[num.delta.abs() > 1e-6]; flips = num[(num.shipped * num.unit_corrected) < 0]
summary = {"schema": "uer.v1_2.unit_artefact_consolidated/1.0", "generated_at": rg.now_iso(),
           "the_unit_decision": {"reference": d02["reference"]["source"], "n_records": d02["classification"]["n_records"], "unit_counts": d02["classification"]["unit_counts"],
                                 "n_ambiguous": d02["classification"]["n_ambiguous_rel_err_gt_0.05"], "median_rel_err": d02["classification"]["median_rel_err_chosen_branch"]},
           "counts": {"rows_total": int(len(res)), "rows_with_numeric_pair": int(len(num)), "rows_changed": int(len(changed)),
                      "rows_with_sign_flip": int(len(flips)), "by_group": {g: int((res.group == g).sum()) for g in sorted(set(res.group))}},
           "headline": {"L0b_minus_L0a_gap_Ridge": [0.1729, 0.0381], "L0b_minus_L0a_gap_EN": [0.1811, 0.0851], "L0b_minus_L0a_gap_Huber": [0.1366, -0.0076],
                        "L0b_huber_nested": [0.4798, 0.401], "L0a_huber_nested": [0.3212, 0.392], "L0b_LOFO_ridge": [-1.7113, -2.0586], "L0b_remove_formamide_ridge": [0.0996, 0.0282],
                        "molar_volume_block_vs_perm_p95": [False, True]},
           "unit_invariant": ["classical descriptors 0.4726", "hbond-pair descriptors 0.4127", "stratum 0.4398", "eps-only base 0.3392",
                              "no model's relative MAE improvement passes a bootstrap CI in either variant"],
           "what_changes": ["D03/E13/E10/E08 numbers that involve the V columns change; the V-free numbers (eps-only base, classical descriptors, hbond-pair descriptors, stratum dummies) are identical in both variants by construction.",
                            "The headline L0b-over-L0a advantage (Ridge gap 0.1729 -> 0.0381; ElasticNet 0.1811 -> 0.0851; Huber 0.1366 -> -0.0076 with a sign flip) was largely a unit-scale artefact.",
                            "E13's whole statistical picture moves: L0b huber's nested-CV advantage 0.4798 -> 0.4010, L0a huber 0.3212 -> 0.3920 becomes the best nested model; the redraw ranking flips (L0a up, L0b down); the set of models whose delta-MAE CI excludes zero changes.",
                            "E10's grouped-generalisation conclusions move in both directions: the L0a LOFO failures were partly an artefact (L0a ridge/EN/huber turn positive), while the L0b LOFO collapse is real and worse (ridge -2.0586, huber -2.0965) and L0b's remove-formamide edge falls below the 10% criterion (ridge 0.0282, EN 0.0549, huber 0.0304) -> C4 fails for L0b after correction as well.",
                            "E08: the molar-volume block itself flips from 'no gain' (0.3064 below permutation p95 0.3633) to 'real gain' (0.3865 above p95 0.3411) once the unit is correct -> the unit artefact was suppressing a genuine signal as well as creating a spurious one."],
           "what_does_not_change": ["The classical-descriptor, hbond/composition-pair and stratum blocks keep their permutation-controlled gains (0.4726 / 0.4127 / 0.4398) and the classical block remains the load-bearing one in the leave-one-out view.",
                                  "No model's relative MAE improvement passes a bootstrap CI test in either variant (the CI crosses zero for the large majority), so the central negative conclusion is unit-invariant.",
                                  "The frozen verdicts (v1.1 acceptance, GATE status, overall NOT_ACCEPTED, MPIST NOT_IDENTIFIABLE) are unchanged; no v1.1 artefact and no design06 output was modified."],
           "open_blocker": "B005 - the resolved volumes rest on structure-derived reference molar masses and are not yet checked against the original papers; the corrected numbers must be re-confirmed before any confirmatory use.",
           "new_core_hours": 0.0}
(Q4 / "UNIT_ARTEFACT_CONSOLIDATED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary["counts"], ensure_ascii=False, indent=1))
print(res[res.group.isin(["GATE4_L0b_ridge_C4", "E08_above_perm_p95"])].to_string(index=False))
