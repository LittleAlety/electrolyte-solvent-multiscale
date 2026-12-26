# -*- coding: utf-8 -*-
"""D03 (first version): stratified candidate pool for expanding the common L1/L2/L3 sample, with budget scenarios
(planning numbers only, NOT quoted prices) and effective-sample/power mapping from A06. Zero new compute."""
from __future__ import annotations
import csv, json, sys
from collections import Counter
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
Q3 = ROOT / "outputs/uer_v1_2/q3"
OUT = Q3 / "D03_SAMPLING_DESIGN.json"
rows = list(csv.DictReader(open(Q3 / "D01_PAIR_MASTER.csv", encoding="utf-8")))
assert len(rows) == 124
with_target = [r for r in rows if r["dev_mean_molar_linear"] != ""]
dvals = sorted(float(r["dev_mean_molar_linear"]) for r in with_target)
n = len(dvals)
q1 = dvals[n // 3]; q2 = dvals[2 * n // 3]
def tertile(v): return "high" if v >= q2 else ("mid" if v >= q1 else "low")
# current coverage from RCI12 evidence
cov = {"L1": sum(1 for r in rows if r["L1_exchange"] == "yes"), "L2": 4, "L3_both_endpoints": 6, "common_L1_L2_L3_L4": 2, "L0": 124, "L4": 124}
pool = []
for r in rows:
    has_target = r["dev_mean_molar_linear"] != ""
    v = float(r["dev_mean_molar_linear"]) if has_target else None
    t = tertile(v) if has_target else "no_target"
    ea = float(r["eps_a"]); eb = float(r["eps_b"])
    contrast = abs(ea - eb)
    l1 = r["L1_exchange"] == "yes"
    # priority for a NEW L1 dimer calculation: no L1 yet, well-measured target (n_points_with_target>=10), high non-ideality tertile
    pri = "P1_high_nonideality_no_L1" if (has_target and not l1 and t == "high" and int(r["n_points_with_target"]) >= 10) else \
          ("P2_mid_or_low_no_L1" if (has_target and not l1) else ("already_L1" if l1 else "no_target"))
    pool.append({"pair_key": r["pair_key"], "family_str": r["family_str"], "stratum": r["stratum"], "eps_a": ea, "eps_b": eb, "eps_contrast": round(contrast, 3),
                 "T_min": r["T_min"], "T_max": r["T_max"], "n_points_with_target": r["n_points_with_target"], "n_curves": r["n_curves"],
                 "dev_mean_molar_linear": r["dev_mean_molar_linear"], "nonideality_tertile": t, "has_L1": ("yes" if l1 else "no"), "has_target": ("yes" if has_target else "no"),
                 "priority_for_new_L1": pri})
with open(Q3 / "D03_CANDIDATE_POOL.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(pool[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(pool)

by_family = Counter((r["family_str"], r["nonideality_tertile"]) for r in pool)
by_pri = Counter(r["priority_for_new_L1"] for r in pool)
need_L1 = [30 - cov["L1"], 50 - cov["L1"]]
need_L2 = [15 - cov["L2"], 25 - cov["L2"]]
need_L3 = [12 - cov["L3_both_endpoints"], 20 - cov["L3_both_endpoints"]]
need_common = [12 - cov["common_L1_L2_L3_L4"], 20 - cov["common_L1_L2_L3_L4"]]
budget = {"note": "per-pair dimer cost values are SCENARIO assumptions for planning only (no quoted price, no new compute submitted); one 'pair' may need several dimer minima + conformer prescreen, so real cost is higher and must be measured in a pilot",
          "L1_new_pairs_needed": need_L1, "scenario_core_h_per_pair": [1.5, 3.0, 6.0],
          "scenario_total_core_h_for_L1": {str(c): [round(need_L1[0] * c, 1), round(need_L1[1] * c, 1)] for c in (1.5, 3.0, 6.0)},
          "batch_ceilings_core_h": {"batch1": 50, "batch2_cumulative": 200, "batch3_cumulative": 500},
          "implication": "Reaching L1 = 30 pairs needs +21 pairs: at 1.5 core-h/pair that is 31.5 core-h (fits batch1); at 3 core-h/pair 63 core-h (exceeds batch1, needs batch2 authorization); at 6 core-h/pair 126 core-h (exceeds batch2 cumulative? no, within 200, but far beyond batch1). These are planning ceilings only."}
# effective sample under clustering for planned L1 sizes
de = {}
for nn in (30, 40, 50):
    de[str(nn)] = {str(rho): round(nn / (1 + (119 / 36 - 1) * rho), 1) for rho in (0.0, 0.1, 0.2)}
a06 = json.loads((ROOT / "outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.json").read_text(encoding="utf-8"))
power_by_n = {int(k): v["power_at_delta_0.10"] for k, v in a06["summary"]["by_n"].items()}
out = {"schema": "uer.v1_2.d03_sampling_design/1.0", "generated_at": rg.now_iso(), "n_pairs_pool": len(pool), "n_pairs_with_target": n,
       "tertile_cutpoints_dev_mean": {"q1": q1, "q2": q2}, "current_coverage_RCI12": cov,
       "gaps_to_D03_targets": {"L1_pairs_needed_for_30": need_L1[0], "L1_pairs_needed_for_50": need_L1[1], "L2_needed_for_15": need_L2[0], "L2_needed_for_25": need_L2[1],
                                "L3_needed_for_12": need_L3[0], "L3_needed_for_20": need_L3[1], "common_L0_L4_needed_for_12": need_common[0], "common_L0_L4_needed_for_20": need_common[1]},
       "priority_counts": dict(by_pri), "family_x_tertile_counts": {"|".join(k): v for k, v in sorted(by_family.items())},
       "budget_scenarios": budget, "effective_sample_at_planned_L1_sizes": {"n_eff": de, "assumed_mean_cluster_size": round(119 / 36, 2),
                                                                           "power_at_deltaR2_0.10_by_n_from_A06": power_by_n,
                                                                           "note": "power values are from A06 simulated i.i.d. designs at n=9/20/30/50; clustered n_eff values should be mapped to the nearest simulated n as an upper-bound approximation"},
       "selection_rule_for_priority_P1": "has target AND no L1 yet AND nonideality tertile == high AND n_points_with_target >= 10; uses only already-published design06 measurements for sampling stratification (not a held-out test label)",
       "new_core_hours": 0.0,
       "limitations": ["Candidate pool is design06 pairs only; new solvent pairs outside design06 are not enumerated here.",
                       "The pool does not know which pairs are computationally cheap (no dimer feasibility/geometry pre-screen yet); D04 prescreen is needed before committing compute.",
                       "Budget numbers are scenarios, not prices or authorizations.",
                       "L2/L3 gaps use RCI12 aggregate counts; per-pair L2/L3 availability lists are not in v1.1 evidence."]}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("pool", len(pool), "with target", n, "q1/q2", round(q1, 4), round(q2, 4))
print("priority", dict(by_pri))
print("family x tertile:", dict(sorted(by_family.items())))
print("gaps:", out["gaps_to_D03_targets"])
print("budget:", budget["scenario_total_core_h_for_L1"])
print("n_eff:", de)
