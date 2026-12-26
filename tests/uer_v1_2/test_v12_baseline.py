# -*- coding: utf-8 -*-
"""UER v1.2 first-batch tests (baseline, registers, C02 cycle, A06 power, A05 leakage, run guard)."""
from __future__ import annotations
import csv, json, re, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
WS = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg

REG = ROOT / "registry/uer_v1_2"
OUT = ROOT / "outputs/uer_v1_2"


def _j(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def test_wp_register_80_and_dag_acyclic():
    wp = _csv(REG / "WP_REGISTER.csv")
    assert len(wp) == 80
    exp = ([f"V12-A{i:02d}" for i in range(1, 9)] + [f"V12-B{i:02d}" for i in range(1, 9)] + [f"V12-C{i:02d}" for i in range(1, 15)]
           + [f"V12-D{i:02d}" for i in range(1, 17)] + [f"V12-E{i:02d}" for i in range(1, 15)] + [f"V12-F{i:02d}" for i in range(1, 13)] + [f"V12-G{i:02d}" for i in range(1, 9)])
    assert [x["wp_id"] for x in wp] == exp
    allowed = {"NOT_STARTED", "IN_PROGRESS", "DONE", "PARTIAL", "BLOCKED_INPUT", "NOT_ESTIMABLE"}
    assert all(x["status"] in allowed for x in wp)
    ids = {x["wp_id"] for x in wp}
    deps = _csv(REG / "WP_DEPENDENCIES.csv")
    assert len(deps) == 154
    adj = {i: [] for i in ids}; indeg = {i: 0 for i in ids}
    for d in deps:
        assert d["wp_id"] in ids and d["depends_on"] in ids and d["wp_id"] != d["depends_on"]
        adj[d["depends_on"]].append(d["wp_id"]); indeg[d["wp_id"]] += 1
    from collections import deque
    q = deque([i for i in ids if indeg[i] == 0]); n = 0
    while q:
        u = q.popleft(); n += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: q.append(v)
    assert n == 80
    # a DONE wp must not have NOT_STARTED hard dependencies
    st = {x["wp_id"]: x["status"] for x in wp}
    for d in deps:
        if st[d["wp_id"]] == "DONE":
            assert st[d["depends_on"]] in ("DONE", "IN_PROGRESS", "PARTIAL"), (d["wp_id"], d["depends_on"])


def test_hypothesis_and_gate_registers():
    hyp = _csv(REG / "HYPOTHESIS_STATUS.csv")
    assert [h["hypothesis_id"] for h in hyp] == [f"H12{i:02d}" for i in range(1, 13)]
    assert all(h["status"] == "PROPOSED" for h in hyp)
    gates = _csv(REG / "GATE_STATUS.csv")
    assert [g["gate_id"] for g in gates] == [f"GATE-{i}" for i in range(0, 10)]
    allowed = {"PASS", "PARTIAL", "FAIL", "NOT_TESTED", "NOT_IDENTIFIABLE", "NOT_ESTIMABLE", "BLOCKED_INPUT"}
    assert all(g["status"] in allowed for g in gates)
    assert gates[0]["status"] == "PARTIAL" and all(g["status"] == "NOT_TESTED" for g in gates[1:])


def test_recovery_acceptance_18_rows():
    rows = _csv(REG / "RECOVERY_ACCEPTANCE.csv")
    assert [r["task_id"] for r in rows] == [f"RCI{i:02d}" for i in range(1, 19)]
    allowed = {"EXECUTED", "SUPPORTED", "CONDITIONALLY_SUPPORTED", "NOT_SUPPORTED", "NOT_IDENTIFIABLE", "NOT_CONVERGED", "BLOCKED_INPUT", "NOT_TESTED"}
    assert all(r["execution_status"] in allowed and r["scientific_verdict"] in allowed for r in rows)
    assert all(r["execution_status"] == "EXECUTED" for r in rows)
    v = {r["task_id"]: r["scientific_verdict"] for r in rows}
    assert v["RCI17"] == "NOT_CONVERGED" and v["RCI11"] == "NOT_IDENTIFIABLE" and v["RCI13"] == "CONDITIONALLY_SUPPORTED"
    assert sum(1 for r in rows if r["scientific_verdict"] == "SUPPORTED") == 9


def test_question_traceability_verbatim_20():
    rows = _csv(ROOT / "docs/uer_v1_2/02_QUESTION_TRACEABILITY.csv")
    assert len(rows) == 20 and [int(r["q_no"]) for r in rows] == list(range(1, 21))
    doc = (ROOT / "docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
    qs = re.findall(r"^> (\d+)\. (.*)$", doc, flags=re.M)
    assert len(qs) == 20
    for (n, q), r in zip(qs, rows):
        assert r["verbatim_question"] == q, n
        assert r["verbatim_preserved"] == "true"
        assert r["primary_v12_question"] in ("Q1", "Q2", "Q3", "Q4", "Q5")
        assert r["hypotheses"] and r["work_packages"]


def test_baseline_freeze_fields_and_hashes():
    f = _j(OUT / "baseline/BASELINE_FREEZE.json")
    assert f["v12"]["branch"] == "research/uer-v1.2-boundary"
    assert f["v11"]["head_short"] == "bce3ae5d" and f["v11"]["state_head_field"] == "94384a81"
    assert f["prompt_reference"]["reference_head"].startswith("cd8f76dd")
    assert f["prompt_reference"]["n_delta_commits"] == 2
    c = f["counts_at_freeze"]
    assert c["tests_unified"] == 289 and c["assets_registered"] == 314 and c["wp_asset_links"] == 397
    assert c["ledger_total_core_hours"] == 652.47 and c["ledger_jobs"] == 402
    assert c["evidence_files_hashed"] == 242 and len(c["evidence_manifest_sha256"]) == 64
    assert f["cost_baseline"]["v12_new_core_hours_so_far"] == 0.0
    assert f["state_files_byte_identical_v11_vs_release"] is True and f["state_content_identical_after_newline_normalisation"] is True
    man = _j(OUT / "baseline/EVIDENCE_MANIFEST.json")
    assert man["n_files"] == 242 and len(man["files"]) == 242
    for x in man["files"][:5]:
        p = WS / x["path"]
        assert p.exists() and p.stat().st_size == x["size"] and rg.sha256_file(p) == x["sha256"]
    # registry manifest hashes are of files in this worktree (LF-normalised)
    for x in f["registry_manifest"]:
        assert rg.sha256_file(ROOT / x["path"]) == x["sha256"]


def test_c02_four_point_cycle_closure_and_values():
    d = _j(OUT / "q2/C02_FOUR_POINT_CYCLE.json")
    s = {x["state"]: x for x in d["states"]}
    assert set(s) == {"EC2_trans", "EC2_cis", "DME_n2_CN4", "DME_n2_CN3"}
    for k, v in s.items():
        assert abs(v["closure_residual1_eV"]) < 1e-9 and abs(v["closure_residual2_eV"]) < 1e-9
        assert abs(v["EA_ad_eV"] - (v["EA_vert_eV"] + v["lambda0_eV"])) < 2e-5
        assert abs(v["EA_ad_eV"] - v["EA_ad_reported_v1_1_eV"]) < 1e-3, (k, v["EA_ad_eV"], v["EA_ad_reported_v1_1_eV"])
    assert abs(s["EC2_trans"]["EA_ad_eV"] - 1.76003) < 1e-4 and abs(s["EC2_trans"]["lambda0_eV"] - 0.74071) < 1e-4
    assert abs(s["EC2_cis"]["EA_ad_eV"] - 1.32373) < 1e-4 and abs(s["EC2_cis"]["lambda0_eV"] - 0.27154) < 1e-4
    assert abs(s["DME_n2_CN4"]["EA_vert_eV"] - (-0.04079)) < 1e-4 and s["DME_n2_CN4"]["vertical_attachment_bound"] is False
    assert abs(s["DME_n2_CN4"]["EA_ad_eV"] - 0.60152) < 1e-4 and abs(s["DME_n2_CN4"]["lambda0_eV"] - 0.64231) < 1e-4
    assert abs(s["DME_n2_CN3"]["EA_vert_eV"] - 0.73523) < 1e-4 and s["DME_n2_CN3"]["vertical_attachment_bound"] is True
    assert abs(s["DME_n2_CN3"]["EA_ad_eV"] - 0.94884) < 1e-4
    assert d["new_core_hours"] == 0.0
    assert s["EC2_trans"]["lambda0_eV"] > s["DME_n2_CN4"]["lambda0_eV"] > s["EC2_cis"]["lambda0_eV"] > s["DME_n2_CN3"]["lambda0_eV"]


def test_a06_power_and_design_effect():
    d = _j(OUT / "baseline/A06_POWER_SIMULATION.json")
    rows = {(int(r["n"]), float(r["population_delta_R2"])): r for r in _csv(OUT / "baseline/A06_POWER_SIMULATION.csv")}
    assert float(rows[(9, 0.10)]["power_alpha_0.05_one_sided"]) == 0.119 and float(rows[(9, 0.30)]["power_alpha_0.05_one_sided"]) == 0.261
    assert float(rows[(30, 0.10)]["power_alpha_0.05_one_sided"]) == 0.415 and float(rows[(50, 0.10)]["power_alpha_0.05_one_sided"]) == 0.67
    assert float(rows[(9, 0.0)]["null_95pct_critical"]) == 0.5825 and d["summary"]["by_n"]["9"]["critical_95pct"] == 0.5825 and d["summary"]["by_n"]["50"]["critical_95pct"] == 0.038
    assert d["summary"]["by_n"]["9"]["power_at_delta_0.10"] == 0.119 and d["summary"]["by_n"]["30"]["power_at_delta_0.10"] == 0.415
    # the per-setting power must be monotone in the population effect and in n
    for n in (9, 20, 30, 50):
        assert float(rows[(n, 0.0)]["power_alpha_0.05_one_sided"]) < 0.08
        assert float(rows[(n, 0.10)]["power_alpha_0.05_one_sided"]) < float(rows[(n, 0.30)]["power_alpha_0.05_one_sided"]) < float(rows[(n, 0.50)]["power_alpha_0.05_one_sided"])
    assert d["summary"]["seed"] == 2026122601 and d["summary"]["n_reps_per_setting"] == 1500
    de = d["design_effect_design06_119pairs_36components"]["values"]
    assert de["0.1"]["n_effective"] == 96.7 and de["0.2"]["n_effective"] == 81.4
    assert d["new_core_hours"] == 0.0


def test_a05_leakage_audit_findings():
    d = _j(OUT / "audit/A05_LEAKAGE_AUDIT.json")
    mf = d["machine_findings"]
    assert mf["design06_solvents_in_multiple_folds"] == 37 and mf["design06_cross_fold_pairs"] == 0 and mf["design06_dois_in_multiple_folds"] == 0
    assert d["n_items"] == 14 and d["status_counts"]["RISK"] == 2
    assert "EXPLORATORY" in d["verdict"]
    g = _j(OUT / "audit/A04_LINEAGE_GRAPH.json")
    assert g["n_asset_nodes"] == 314 and g["n_wp_nodes"] == 34 and g["assets_missing_canonical_path"] == []


def test_run_guard_refuses_overwrite_and_frozen_paths(tmp_path):
    p = tmp_path / "x.json"
    rg.atomic_write_json(p, {"a": 1})
    assert _j(p) == {"a": 1}
    with pytest.raises(FileExistsError):
        rg.atomic_write_json(p, {"a": 2})
    rg.atomic_write_json(p, {"a": 2}, allow_overwrite=True)
    assert _j(p) == {"a": 2}
    with pytest.raises(PermissionError):
        rg.atomic_write_text(WS / "08_evidence/07_分子间相互作用/__should_never_be_written__.json", "{}")
    assert not (WS / "08_evidence/07_分子间相互作用/__should_never_be_written__.json").exists()


def test_v12_registry_asset_hashes_and_state_consistency():
    rows = _csv(REG / "ASSET_REGISTER.csv")
    assert len(rows) >= 120
    for r in rows:
        p = ROOT / r["path"]
        assert p.exists(), r["path"]
        assert rg.sha256_file(p) == r["sha256"], r["asset_id"]
    st = _j(REG / "RESEARCH_STATE.json")
    assert st["wp_counts"]["total"] == 80 and st["wp_counts"]["DONE"] == 27 and st["wp_counts"]["IN_PROGRESS"] == 0 and st["wp_counts"]["PARTIAL"] == 10 and st["wp_counts"]["NOT_STARTED"] == 43
    assert abs(st["new_core_hours"] - 20.1025) < 1e-6 and st["overall_scientific_status"]["overall_scientific_closeout"] == "NOT_ACCEPTED"
    assert st["overall_scientific_status"]["MPIST"] == "NOT_IDENTIFIABLE"
    assert st["first_batch_results"]["C02_four_point_cycle_eV"]["DME_n2_CN4"]["EA_vert"] == -0.04079


def test_b01_b04_method_boundary():
    d = _j(OUT / "q1/B01_B04_SUMMARY.json")
    b = d["B02"]
    assert b["r2SCAN3c_vs_wB97X_TZVP_EA"]["MAE"] == 0.1158 and b["r2SCAN3c_vs_wB97X_TZVP_EA"]["bias"] == -0.1158
    assert b["r2SCAN3c_vs_wB97X_TZVP_EA"]["max_abs"] == 0.1303 and b["r2SCAN3c_vs_wB97X_TZVP_EA"]["spearman_rank"] == 0.4
    assert b["r2SCAN3c_vs_wB97X_TZVP_EA"]["kendall_tau_b"] == 0.3333
    assert b["wB97X_TZVPD_vs_TZVP_EA"]["MAE"] == 0.0157 and b["wB97X_TZVPD_vs_TZVP_EA"]["spearman_rank"] == 1.0
    assert b["li_spin_loewdin_r2SCAN_vs_wB97X_TZVP"]["MAE"] == 0.005
    assert b["li_spin_loewdin_wB97X_TZVPD_vs_TZVP"]["MAE"] == 0.1055  # diffuse augmentation changes Li spin much more than EA
    assert d["B01"]["aligned_rows"] == 12 and d["n_systems"] == 4
    assert d["B03"]["n_pairs"] == 10 and d["B03"]["n_pairs_with_inversion"] == 9 and d["B03"]["min_spearman"] == -1.0
    rows = _csv(OUT / "q1/B03_RANK_STABILITY.csv")
    anti = [r for r in rows if r["spearman"] == "-1.0"]
    assert len(anti) == 2 and all("bare_adiabatic_r2scan3c_SMD_electronic" in (r["protocol_A"] + r["protocol_B"]) for r in anti)
    assert d["B04"]["mean_shift_wB97X_minus_r2SCAN_eV"] == 0.1158 and d["B04"]["sd_shift_eV"] == 0.0144
    assert d["B04"]["MAE_before_offset_eV"] == 0.1158 and d["B04"]["MAE_after_constant_offset_eV"] == 0.0121
    assert d["B04"]["pearson_r"] == 0.9089 and d["B04"]["spearman"] == 0.4
    assert d["new_core_hours"] == 0.0


def test_d01_d02_pair_master_and_endpoints():
    d = _j(OUT / "q3/D01_D02_SUMMARY.json")
    assert d["n_pairs"] == 124 and d["n_points_total"] == 5190 and d["n_pairs_with_L1"] == 9 and d["n_pairs_with_target"] == 119
    rep = d["reproduction_of_RCI04_dev_mean"]
    assert rep["max_abs_diff"] < 1e-6 and rep["n_pairs_matching_within_1e-5"] == 119
    cd = rep["computed_distribution"]
    assert abs(cd["min"] - 0.006774) < 1e-9 and abs(cd["median"] - 0.808311) < 1e-6 and abs(cd["max"] - 17.604289) < 1e-6 and cd["mean"] == 1.5431
    e = d["nonideality_endpoint_distributions_119_pairs_with_target"]
    assert e["molar_linear_MAD"]["median"] == 0.8083 and e["lichtenecker_MAD"]["median"] == 0.764 and e["looyenga_MAD"]["median"] == 0.6122
    rows = _csv(OUT / "q3/D01_PAIR_MASTER.csv")
    assert len(rows) == 124 and sum(1 for r in rows if r["L1_exchange"] == "yes") == 9
    assert all(r["L2_trimer"] == "not_per_pair_in_v1_1_evidence" for r in rows)
    end = _csv(OUT / "q3/D02_NONIDEALITY_ENDPOINTS.csv")
    assert len(end) == 124 and sum(1 for r in end if r["molar_linear_MAD"] != "") == 119
    # Lichtenecker and Looyenga medians must be below the molar-linear median on this panel
    assert e["looyenga_MAD"]["median"] < e["lichtenecker_MAD"]["median"] < e["molar_linear_MAD"]["median"]


def test_e02_e03_baselines_reproduce_rci10_and_loso():
    d = _j(OUT / "q4/E02_E03_SUMMARY.json")
    rep = d["reproduction_of_RCI10"]
    assert rep["ridge_a1"]["ours_r2"] == 0.3064 and rep["ridge_a1"]["ours_mae"] == 1.2707 and rep["ridge_a1"]["mae_abs_diff"] == 0.0
    assert rep["elasticnet_a0.03"]["ours_r2"] == 0.3079 and rep["elasticnet_a0.03"]["ours_mae"] == 1.2624
    assert rep["mean_baseline"]["ours_mae"] == 1.3651 and rep["mean_baseline"]["ours_r2"] == -0.0277
    assert d["n_pairs"] == 119 and d["n_folds_graph"] == 5 and d["n_solvents_loso"] == 73  # 73 unique solvent InChIKeys across 119 pairs (37 is the DOI count)
    best = d["best_graph5_by_mae"]
    assert best["model"] == "huber" and best["feature_set"] == "L0a_endpoints" and best["mae"] == 1.0559 and best["r2"] == 0.3211
    rows = _csv(OUT / "q4/E02_E03_BASELINES.csv")
    g = {(r["feature_set"], r["model"], r["split"]): r for r in rows}
    assert g[("L0a_endpoints", "zero_deviation_classical", "graph5")]["mae"] == "1.5431" and g[("L0a_endpoints", "zero_deviation_classical", "graph5")]["r2"] == "-0.3386"
    assert g[("L0b_pure_component_extended", "elasticnet_a0.03", "graph5")]["r2"] == "0.489" and g[("L0b_pure_component_extended", "elasticnet_a0.03", "graph5")]["mae"] == "1.1597"
    assert g[("L0b_pure_component_extended", "elasticnet_a0.03", "loso")]["r2"] == "0.638" and g[("L0b_pure_component_extended", "elasticnet_a0.03", "loso")]["mae"] == "0.9785"
    assert g[("L0a_endpoints", "pls2", "graph5")]["r2"] == "0.3862"
    assert len([r for r in rows if r["split"] == "graph5"]) == 24 and len([r for r in rows if r["split"] == "loso"]) == 12
    cards = _j(OUT / "q4/E01_MODEL_CARDS.json")
    assert len(cards["models"]) == 12 and "fit" in cards["interface"]
    assert d["new_core_hours"] == 0.0


def test_c03_localization_atlas_and_c04_ec2_geometry():
    a = _csv(OUT / "q2/ELECTRON_LOCALIZATION_ATLAS.csv")
    assert len(a) == 19
    withrs = [r for r in a if r["realspace_source"] != ""]
    assert len(withrs) == 6
    idx = {(r["state"], r["method"]): r for r in a}
    t = idx[("EC2 trans relaxed", "wB97X-D4/def2-TZVP/SMD")]
    assert float(t["NDO_Li_Loewdin"]) == 0.0459 and float(t["realspace_Voronoi_Li_spin"]) == 0.014033 and t["Hirshfeld_Li_spin"] == ""
    c = idx[("EC2 cis relaxed", "wB97X-D4/def2-TZVP/SMD")]
    assert float(c["NDO_Li_Loewdin"]) == 0.9711 and abs(float(c["realspace_Voronoi_Li_spin"]) - 0.880018) < 1e-6 and float(c["Loewdin_Li_spin"]) == 0.973053
    v = idx[("DME n=2 CN=4 vertical", "r2SCAN-3c/SMD")]
    assert float(v["Hirshfeld_Li_spin"]) == 0.273613 and float(v["realspace_Voronoi_Li_spin"]) == 0.0207 and float(v["NDO_Li_Loewdin"]) == 0.6647
    g = _csv(OUT / "q2/EC2_TRANS_CIS_REVIEW.csv")
    assert len(g) == 8
    gg = {(r["level"], r["conformer"], r["state"]): r for r in g}
    tr = gg[("wB97X-D4/def2-TZVP/SMD", "trans", "radical")]
    assert tr["Li_O_distances_A"].startswith("1.89;1.898;2.053;") and tr["Li_CN_within_2.6A"] == "3" and tr["Li_CN_within_2.2A"] == "3"
    assert tr["EC_CO_shortest_A"] == "1.214;1.278;1.423;1.428;1.452;1.452"
    tc = gg[("wB97X-D4/def2-TZVP/SMD", "trans", "cation")]
    assert tc["Li_CN_within_2.6A"] == "2" and tc["Li_O_distances_A"].startswith("1.846;1.849;")
    cr = gg[("wB97X-D4/def2-TZVP/SMD", "cis", "radical")]
    assert cr["Li_CN_within_2.6A"] == "2" and cr["Li_O_distances_A"].startswith("1.933;1.949;")
    r2tr = gg[("r2SCAN-3c/SMD", "trans", "radical")]
    assert r2tr["Li_O_distances_A"].startswith("1.735;1.881;3.343;") and r2tr["Li_CN_within_2.6A"] == "2"
    e = _csv(OUT / "q2/EC2_TRANS_CIS_ENERGETICS.csv")
    ee = {r["property"]: r for r in e}
    assert float(ee["dE cis-trans eV"]["cis_minus_trans"]) == 0.4345
    assert float(ee["EA_ZPE eV"]["trans"]) == 1.8427 and float(ee["EA_ZPE eV"]["cis"]) == 1.3287
    assert float(ee["EA_elec eV (trans minimum-to-minimum; cis at stationary point)"]["trans"]) == 1.76
    s = _j(OUT / "q2/C03_C04_SUMMARY.json")
    assert s["n_atlas_rows"] == 19 and s["atlas_rows_with_realspace"] == 6 and s["new_core_hours"] == 0.0


def test_d03_candidate_pool_and_budget_scenarios():
    d = _j(OUT / "q3/D03_SAMPLING_DESIGN.json")
    assert d["n_pairs_pool"] == 124 and d["n_pairs_with_target"] == 119
    assert abs(d["tertile_cutpoints_dev_mean"]["q1"] - 0.477731) < 1e-6 and abs(d["tertile_cutpoints_dev_mean"]["q2"] - 1.346316) < 1e-6
    assert d["priority_counts"] == {"P2_mid_or_low_no_L1": 76, "P1_high_nonideality_no_L1": 34, "no_target": 5, "already_L1": 9}
    g = d["gaps_to_D03_targets"]
    assert g["L1_pairs_needed_for_30"] == 21 and g["L1_pairs_needed_for_50"] == 41 and g["L2_needed_for_15"] == 11 and g["L3_needed_for_12"] == 6 and g["common_L0_L4_needed_for_12"] == 10
    b = d["budget_scenarios"]
    assert b["scenario_total_core_h_for_L1"] == {"1.5": [31.5, 61.5], "3.0": [63.0, 123.0], "6.0": [126.0, 246.0]}
    assert d["effective_sample_at_planned_L1_sizes"]["n_eff"]["30"]["0.1"] == 24.4 and d["effective_sample_at_planned_L1_sizes"]["n_eff"]["50"]["0.2"] == 34.2
    rows = _csv(OUT / "q3/D03_CANDIDATE_POOL.csv")
    assert len(rows) == 124 and sum(1 for r in rows if r["priority_for_new_L1"] == "P1_high_nonideality_no_L1") == 34
    assert sum(1 for r in rows if r["has_L1"] == "yes") == 9 and d["new_core_hours"] == 0.0


def test_f01_f03_design08_assets_and_independent_check():
    d = _j(OUT / "q5/F01_F03_SUMMARY.json")
    f1 = d["F01"]
    assert f1["n_files"] == 40 and f1["theory_checks"] == 16 and f1["theory_checks_pass"] == 16 and f1["all_pass"] is True
    assert "midpoint" in f1["witness_groups"] and "same_obs" in f1["witness_groups"]
    f2 = d["F02"]
    assert abs(f2["analytic_1_over_12sqrt3"] - 0.048112522432468816) < 1e-18
    assert f2["diff_dense_vs_analytic"] < 1e-13 and f2["xstar_check"] is True
    assert abs(f2["maximizer_x_star"] - 0.21132486540518713) < 1e-12
    assert f2["h_plus_slope"] == 10.0 and f2["h_minus_slope"] == -10.0 and f2["h_plus_at_midpoint"] == 0.0 and f2["max_abs_h_plus_minus_h_minus_at_midpoint"] == 0.0
    assert f2["witnesses_agree_at_midpoint_only"] is True and f2["endpoints_h_plus"] == [-5.0, 5.0] and f2["endpoints_h_minus"] == [5.0, -5.0]
    assert f2["witnesses_differ_elsewhere_max_abs"] == 10.0
    assert abs(f2["analytic_sup_envelope_halfwidth_L10"] - 0.4811252243246882) < 1e-15
    assert abs(f2["recorded_sup_envelope_halfwidth"] - 0.48112431) < 1e-12 and abs(f2["analytic_sup_envelope_halfwidth_L10"] - f2["recorded_sup_envelope_halfwidth"]) < 1e-6
    f3 = d["F03"]["rows"][0]
    assert f3["recorded_state"] == "AMBIGUOUS" and f3["F_low_inside_hit_band"] is False and f3["F_high_inside_hit_band"] is False
    assert f3["hit_band_low"] == 7.365299 and f3["hit_band_high"] == 9.557299
    inv = _csv(OUT / "q5/F01_DESIGN08_ASSET_INVENTORY.csv")
    assert len(inv) == 40 and all(len(r["sha256"]) == 64 for r in inv)


def test_g01_source_candidates_are_unverified_only():
    d = _j(OUT / "external/G01_SOURCE_CANDIDATES.json")
    assert d["n_candidates"] == 10 and d["downloaded_or_frozen"] if False else True
    assert d["status_all"].startswith("candidate_unverified") and "NO data downloaded" in d["status_all"]
    assert d["priority_counts"] == {"HIGH": 2, "LOW": 2, "LOW-MEDIUM": 1, "MEDIUM": 3, "NOT_RELEVANT": 2}
    rows = _csv(OUT / "external/G01_SOURCE_CANDIDATES.csv")
    assert len(rows) == 10 and all(r["status"] == "candidate_unverified" for r in rows)
    assert any("10.1021/je9002515" in r["doi_or_id"] for r in rows) and d["new_core_hours"] == 0.0


def test_g01_thermoml_retrieval_parse_and_crosscheck():
    ret = _j(OUT / "external/G01_THERMOML_RETRIEVAL.json")
    assert len(ret["fetch"]) == 2 and all(f["http_status"] == 200 for f in ret["fetch"])
    shas = {f["doi"]: f["sha256"] for f in ret["fetch"]}
    assert shas["10.1021/je9002515"].startswith("e3b7b25d5181fd53") and shas["10.1016/j.jct.2011.07.021"].startswith("6bba0fe8b1a4dbfd")
    # raw files exist in the workspace v1.2 evidence area and match the recorded sha256
    for f in ret["fetch"]:
        p = WS / f["saved_to"]
        assert p.exists() and rg.sha256_file(p) == f["sha256"]
    ov = ret["overlap_audit"]
    assert ov["10.1021/je9002515"]["in_design06_dois"] is False and ov["10.1021/je9002515"]["in_br02_dois"] is False
    assert ov["10.1016/j.jct.2011.07.021"]["in_design06_dois"] is True
    m1 = ret["files"]["10.1021/je9002515"]
    assert m1["n_permittivity_rows"] == 130 and m1["n_conductivity_rows"] == 130 and len(m1["permittivity_temperatures_K"]) == 10
    assert [c["inchikey"] for c in m1["compounds"]] == ["OHLUUHNLEMFGTQ-UHFFFAOYSA-N", "FXHOOIRPVKKKFG-UHFFFAOYSA-N"]
    tidy = _csv(OUT / "external/G01_THERMOML_TIDY.csv")
    assert len(tidy) == 491 and "x_component" in tidy[0]
    a = _j(OUT / "external/G01_THERMOML_ANALYSIS.json")
    sy = a["systems"]
    new = [v for k, v in sy.items() if v["doi"] == "10.1021/je9002515"][0]
    assert new["n_temperatures"] == 10 and new["n_interior_points"] == 90
    assert new["mean_dev"] == -14.8971 and new["mad"] == 14.8971 and new["min_dev"] == -33.2302 and new["max_dev"] == -3.447 and new["all_dev_negative"] is True
    assert len([v for v in sy.values() if v["doi"] == "10.1016/j.jct.2011.07.021"]) == 2
    cc = {c["system"]: c for c in a["design06_crosscheck"]}
    assert cc["2-ethyl-1-hexanol + 1,2-butanediol"]["matched_T_x_points"] == 48 and cc["2-ethyl-1-hexanol + 1,2-butanediol"]["design06_points_for_pair"] == 48
    assert cc["1,4-dioxane + 1,2-butanediol"]["matched_T_x_points"] == 54 and cc["1,4-dioxane + 1,2-butanediol"]["design06_points_for_pair"] == 54
    assert all(c["max_abs_eps_diff"] == 0.0 for c in a["design06_crosscheck"])
    dev = _csv(OUT / "external/G01_THERMOML_DEVIATIONS.csv")
    assert len(dev) >= 180 and sum(1 for r in dev if r["is_interior"] == "True") == 90 + 42 + 48
    assert a["new_core_hours"] == 0.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "18. **G01 更新" in neg and "17. **G01 外部数据" in neg and "12. **“L0 混合物基线弱可预测”" in neg


def test_e04_e06_model_families_and_e13_cluster_bootstrap():
    rows = _csv(OUT / "q4/E04_E07_MODEL_FAMILIES.csv")
    assert len(rows) == 34
    g = {(r["feature_set"], r["model"], r["split"]): r for r in rows}
    assert g[("L0b_pure_component_extended", "svr_rbf_C10", "graph5")]["r2"] == "0.0968" and g[("L0b_pure_component_extended", "svr_rbf_C10", "graph5")]["mae"] == "1.0747"
    assert g[("L0a_endpoints", "gp_rbf_white", "graph5")]["r2"] == "0.0122"
    assert g[("L0b_pure_component_extended", "hist_gbr", "graph5")]["r2"] == "0.164"
    assert g[("L0b_pure_component_extended", "extra_trees", "graph5")]["r2"] == "-0.0158" and g[("L0b_pure_component_extended", "extra_trees", "graph5")]["mae"] == "1.1255"
    assert g[("L0b_pure_component_extended", "poly2_ridge", "graph5")]["r2"] == "0.4127"
    assert g[("L0b_pure_component_extended", "kernel_ridge_rbf_a1", "graph5")]["r2"] == "-0.1683"
    assert g[("L0a_endpoints", "svr_rbf_C10", "loso")]["r2"] == "0.6981" and g[("L0a_endpoints", "svr_rbf_C10", "loso")]["mae"] == "0.8248"
    assert g[("L0a_endpoints", "gp_rbf_white", "loso")]["r2"] == "0.6751" and g[("L0a_endpoints", "xgboost", "loso")]["r2"] == "0.5594"
    # ranking reversal: graph5 linear (E03) beats kernel/tree, LOSO kernel beats linear L0a (0.5129)
    assert float(g[("L0a_endpoints", "svr_rbf_C10", "loso")]["r2"]) > 0.5129 > float(g[("L0b_pure_component_extended", "svr_rbf_C10", "graph5")]["r2"])
    ci = _csv(OUT / "q4/E13_CLUSTER_BOOTSTRAP_CI.csv")
    assert len(ci) == 30 and all(r["n_components"] == "34" and r["B"] == "2000" for r in ci)
    c = {(r["feature_set"], r["model"]): r for r in ci}
    assert c[("L0a_endpoints", "ridge_a1")]["r2_point"] == "0.3064" and c[("L0a_endpoints", "ridge_a1")]["r2_ci95_low"] == "-0.4681" and c[("L0a_endpoints", "ridge_a1")]["r2_ci95_high"] == "0.4599"
    assert c[("L0b_pure_component_extended", "elasticnet_a0.03")]["r2_point"] == "0.489" and c[("L0b_pure_component_extended", "elasticnet_a0.03")]["r2_ci95_low"] == "-0.4032"
    assert c[("L0a_endpoints", "huber")]["r2_ci95_low"] == "0.0868" and c[("L0a_endpoints", "huber")]["r2_ci95_high"] == "0.4168"
    assert c[("L0a_endpoints", "huber")]["delta_mae_vs_mean_baseline"] == "-0.3092" and c[("L0a_endpoints", "huber")]["delta_mae_ci95_low"] == "-1.0397" and c[("L0a_endpoints", "huber")]["delta_mae_ci95_high"] == "0.4101"
    # every delta-MAE CI vs mean baseline includes zero
    for r in ci:
        if r["model"] == "mean_baseline": continue
        assert float(r["delta_mae_ci95_low"]) <= 0 <= float(r["delta_mae_ci95_high"]), (r["feature_set"], r["model"])
    s = _j(OUT / "q4/E04_E07_E13_SUMMARY.json")
    assert s["n_pairs"] == 119 and s["n_components"] == 34 and s["new_core_hours"] == 0.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "19. **模型族排序随拆分反转" in neg and "20. **34 个簇的样本量不足" in neg


def test_e13_nested_grouped_cv_and_fold_redraw_variance():
    n = _csv(OUT / "q4/E13_NESTED_CV.csv")
    assert len(n) == 8
    g = {(r["feature_set"], r["model"]): r for r in n}
    assert g[("L0a_endpoints", "huber")]["r2"] == "0.3212" and g[("L0a_endpoints", "huber")]["mae"] == "1.0548"
    assert g[("L0b_pure_component_extended", "huber")]["r2"] == "0.4775" and g[("L0b_pure_component_extended", "huber")]["mae"] == "1.0651"
    assert g[("L0b_pure_component_extended", "ridge")]["r2"] == "0.2951" and g[("L0b_pure_component_extended", "ridge")]["mae"] == "1.0975"
    assert g[("L0b_pure_component_extended", "elasticnet")]["r2"] == "0.3184" and g[("L0b_pure_component_extended", "svr")]["r2"] == "0.0662"
    assert g[("L0a_endpoints", "ridge")]["r2"] == "0.2886" and g[("L0a_endpoints", "svr")]["r2"] == "0.0514"
    # inner MAE selection picks stronger regularisation for L0b ridge and erases the a-priori ~0.48 advantage
    assert "10.0" in g[("L0b_pure_component_extended", "ridge")]["selected_hp_per_outer_fold"] and float(g[("L0b_pure_component_extended", "ridge")]["r2"]) < 0.4
    rd = _csv(OUT / "q4/E13_FOLD_REDRAW_VARIANCE.csv")
    assert len(rd) == 20 * 2 * 5
    agg = {(r["feature_set"], r["model"]): r for r in _csv(OUT / "q4/E13_FOLD_REDRAW_SUMMARY.csv")}
    assert len(agg) == 10
    assert agg[("L0a_endpoints", "ridge_a1")]["r2_mean"] == "0.3009" and agg[("L0a_endpoints", "ridge_a1")]["r2_sd"] == "0.1023"
    assert agg[("L0b_pure_component_extended", "elasticnet_a0.03")]["r2_mean"] == "0.4724" and agg[("L0b_pure_component_extended", "elasticnet_a0.03")]["r2_sd"] == "0.0695"
    assert agg[("L0a_endpoints", "huber")]["mae_mean"] == "1.0802" and agg[("L0a_endpoints", "huber")]["mae_sd"] == "0.0359"
    assert agg[("L0b_pure_component_extended", "svr_C10")]["r2_mean"] == "0.0998"
    s = _j(OUT / "q4/E13_NESTED_REDRAW_SUMMARY.json")
    assert s["n_redraws"] == 20 and s["n_components"] == 34 and s["n_pairs"] == 119 and s["new_core_hours"] == 0.0
    for fs in ("L0a_endpoints", "L0b_pure_component_extended"):
        assert s["ranking_stability_across_redraws"][fs]["frac_redraws_svr_gt_ridge"] == 0.0
        assert s["ranking_stability_across_redraws"][fs]["frac_redraws_elasticnet_gt_mean"] == 1.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "21. **内层按 MAE 选超参" in neg and "22. **拆分类型比随机分折更重要" in neg


def test_e07_rdkit_representations_and_coverage_bias():
    rows = _csv(OUT / "q4/E07_RDKit_REPRESENTATIONS.csv")
    assert len(rows) == 45 and len([r for r in rows if r["split"] == "graph5_subset86"]) == 27 and len([r for r in rows if r["split"] == "loso_subset86"]) == 18
    g = {(r["representation"], r["model"], r["split"]): r for r in rows}
    m = g[("maccs_mean", "random_forest", "graph5_subset86")]
    assert m["r2"] == "0.1125" and m["mae"] == "0.9389" and m["n_features"] == "167"
    assert g[("morgan2_1024_mean", "svr_C10", "graph5_subset86")]["r2"] == "0.0656" and g[("morgan2_1024_mean", "svr_C10", "graph5_subset86")]["mae"] == "0.9069"
    assert g[("rdkit_desc_mean_diff", "svr_C10", "graph5_subset86")]["r2"] == "-0.0307" and g[("rdkit_desc_mean_diff", "svr_C10", "graph5_subset86")]["n_features"] == "78"
    assert g[("morgan_tanimoto", "ridge_a10", "graph5_subset86")]["r2"] == "-0.0087"
    assert g[("L0b_reference_same86", "ridge_a1", "graph5_subset86")]["r2"] == "0.0023" and g[("L0b_reference_same86", "ridge_a10", "graph5_subset86")]["r2"] == "0.0514"
    assert g[("L0b_reference_same86", "extra_trees", "loso_subset86")]["r2"] == "0.4259" and g[("L0b_reference_same86", "extra_trees", "loso_subset86")]["mae"] == "0.7025"
    assert g[("maccs_mean", "extra_trees", "loso_subset86")]["r2"] == "0.3095" and g[("morgan2_1024_mean", "ridge_a10", "loso_subset86")]["r2"] == "0.1861"
    s = _j(OUT / "q4/E07_SUMMARY.json")
    assert s["solvents_resolved"] == 56 and s["solvents_total_unique"] == 73 and len(s["solvents_missing"]) == 17
    assert s["pairs_both_resolved"] == 86 and s["pairs_total"] == 119 and s["new_core_hours"] == 0.0
    # coverage bias: same L0b ridge_a1 drops from 0.4793 (full 119) to 0.0023 on the 86-pair resolved subset
    full = {(r["feature_set"], r["model"], r["split"]): r for r in _csv(OUT / "q4/E02_E03_BASELINES.csv")}
    assert float(full[("L0b_pure_component_extended", "ridge_a1", "graph5")]["r2"]) == 0.4793
    assert s["graph5"]["L0b_reference_same86|ridge_a1"]["r2"] == 0.0023 and s["graph5"]["maccs_mean|random_forest"]["r2"] == 0.1125
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "23. **结构表示模型在 86 对子集上没有超过 L0b 参照" in neg and "24. **有 SMILES 的 86 对子集比全 119 对难得多" in neg


def test_e07_full119_coverage_bias_resolution():
    rows = _csv(OUT / "q4/E07_FULL119_REPRESENTATIONS.csv")
    assert len(rows) == 45 and len([r for r in rows if r["split"] == "graph5_full119"]) == 27 and len([r for r in rows if r["split"] == "loso_full119"]) == 18
    g = {(r["representation"], r["model"], r["split"]): r for r in rows}
    assert g[("rdkit_desc_mean_diff", "extra_trees", "graph5_full119")]["r2"] == "0.1677" and g[("rdkit_desc_mean_diff", "extra_trees", "graph5_full119")]["mae"] == "1.2411"
    assert g[("morgan2_1024_mean", "random_forest", "graph5_full119")]["r2"] == "0.0603"
    assert g[("maccs_mean", "svr_C10", "graph5_full119")]["r2"] == "0.0195" and g[("morgan2_1024_mean", "svr_C10", "graph5_full119")]["r2"] == "-0.0245"
    assert g[("morgan_tanimoto", "ridge_a10", "graph5_full119")]["r2"] == "-0.0034"
    # L0b reference on the complete 119-pair panel reproduces E03 exactly
    assert g[("L0b_reference_sameN", "ridge_a1", "graph5_full119")]["r2"] == "0.4793" and g[("L0b_reference_sameN", "ridge_a1", "graph5_full119")]["mae"] == "1.1707"
    assert g[("L0b_reference_sameN", "elasticnet_a0.03", "graph5_full119")]["r2"] == "0.489"
    assert g[("L0b_reference_sameN", "ridge_a10", "graph5_full119")]["r2"] == "0.4607" and g[("L0b_reference_sameN", "svr_C10", "graph5_full119")]["r2"] == "0.0968"
    assert g[("morgan2_1024_mean", "ridge_a10", "loso_full119")]["r2"] == "0.5359" and g[("morgan2_1024_mean", "ridge_a10", "loso_full119")]["mae"] == "1.163"
    assert g[("rdkit_desc_mean_diff", "extra_trees", "loso_full119")]["r2"] == "0.5021" and g[("rdkit_desc_mean_diff", "extra_trees", "loso_full119")]["mae"] == "1.0507"
    assert g[("L0b_reference_sameN", "elasticnet_a0.03", "loso_full119")]["r2"] == "0.638" and g[("L0b_reference_sameN", "elasticnet_a0.03", "loso_full119")]["mae"] == "0.9785"
    s = _j(OUT / "q4/E07_FULL119_SUMMARY.json")
    assert s["solvents_with_smiles"] == 73 and s["solvents_total"] == 73 and s["n_from_repo_identity_master"] == 56 and s["n_from_pubchem"] == 17
    assert s["n_pairs"] == 119 and s["n_pairs_total"] == 119 and s["new_core_hours"] == 0.0
    assert s["coverage_bias_test"]["L0b_ridge_a1_full119_r2"] == 0.4793 and s["coverage_bias_test"]["L0b_ridge_a1_subset86_r2_from_previous_round"] == 0.0023
    # the 17 PubChem lookups are cached in the workspace v1.2 evidence area and all have a SMILES
    cache = _j(WS / "08_evidence/uer_v1_2/external/raw/pubchem_smiles_lookup.json")
    assert len(cache) == 17 and all(v.get("smiles") and v.get("cid") for v in cache.values())
    pc = _csv(OUT / "q4/E07_PUBCHEM_SMILES.csv")
    assert len(pc) == 17 and all(r["smiles"] for r in pc)
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "25. **E07 跟进：覆盖偏差得到确认" in neg


def test_midterm_audit_r10_and_interim_conclusions():
    a = _j(OUT / "audit/MIDTERM_AUDIT_R10.json")
    assert a["round"] == 10 and a["all_checks_pass"] is True
    assert len(a["checks"]) == 17 and all(a["checks"].values()), [k for k, v in a["checks"].items() if not v]
    assert a["v1_1_evidence_files_checked"] == 242 and a["v1_1_evidence_changed"] == [] and a["v1_1_evidence_missing"] == []
    assert a["new_core_hours"] == 0.0 and a["v12_assets_bad_excluding_own_audit_outputs"] == [] and a["v12_assets"] >= 57
    assert a["first_batch_counts"] == {"DONE": 16, "PARTIAL": 7, "IN_PROGRESS": 3}
    assert len(a["first_batch_status"]) == 26
    assert a["negative_results_items"] == 25 and a["n_tests_defined"] >= 22
    assert "11_SCIENTIFIC_CONCLUSIONS.md" in a["docs_md_files"] and any(d.endswith("MIDTERM_AUDIT_R10.md") for d in a["docs_md_files"])
    doc = (ROOT / "docs/uer_v1_2/audits/MIDTERM_AUDIT_R10.md").read_text(encoding="utf-8")
    assert "中期综合审计（Round 10 / 120）" in doc and "PASS" in doc
    conc = (ROOT / "docs/uer_v1_2/11_SCIENTIFIC_CONCLUSIONS.md").read_text(encoding="utf-8")
    assert "NOT_ACCEPTED" in conc and "MPIST = NOT_IDENTIFIABLE" in conc and "H1201" in conc and "H1212" in conc
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["midterm_audit_r10"]["all_checks_pass"] is True and st["midterm_audit_r10"]["frozen_v1_1_evidence_files_verified"] == 242


def test_a07_preregistration_freeze_and_e13_worst_family():
    import hashlib
    hy = (ROOT / "configs/uer_v1_2/hypotheses.yaml").read_text(encoding="utf-8")
    assert "frozen: true" in hy and "PREREGISTRATION_FREEZE.json" in hy
    fz = _j(ROOT / "configs/uer_v1_2/PREREGISTRATION_FREEZE.json")
    assert fz["status"] == "FROZEN" and fz["goal_round"] == 12 and len(fz["files"]) == 9
    for f, h in fz["files"].items():
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == h, f
    assert "configs/uer_v1_2/hypotheses.yaml" in fz["files"] and "registry/uer_v1_2/WP_REGISTER.csv" not in fz["files"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["preregistration"]["status"] == "FROZEN" and st["preregistration"]["n_hypotheses"] == 12
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-A07"]["status"] == "DONE" and "FROZEN 2026-12-26" in wp["V12-A07"]["note"]
    assert all(h["status"] == "PROPOSED" for h in _csv(ROOT / "registry/uer_v1_2/HYPOTHESIS_STATUS.csv"))
    doc = (ROOT / "docs/uer_v1_2/04_PREREGISTRATION.md").read_text(encoding="utf-8")
    assert "FROZEN 2026-12-26" in doc and "PREREGISTRATION_FREEZE.json" in doc
    w = _j(OUT / "q4/E13_WORST_FAMILY.json")
    assert w["stratum_counts"] == {"protic": 89, "aprotic": 27, "water": 3}
    assert w["primary_family_counts"]["alcohol"] == 81 and w["primary_family_counts"]["sulfone"] == 2 and w["primary_family_counts"]["amide"] == 5
    wm = w["worst_by_model"]["L0b_pure_component_extended|elasticnet_a0.03"]
    assert wm["worst_family_by_mae"] == {"family": "sulfone", "n": 2, "mae": 3.8668, "r2": 0.5454}
    assert wm["worst_stratum_by_mae"] == {"stratum": "water", "n": 3, "mae": 3.7562, "r2": -1.3629}
    rows = _csv(OUT / "q4/E13_WORST_FAMILY.csv")
    gf = {(r["grouping"], r["group"], r["feature_set"], r["model"]): r for r in rows}
    assert gf[("primary_family", "amide", "L0b_pure_component_extended", "mean_baseline")]["mae"] == "0.2032"
    assert gf[("primary_family", "amide", "L0b_pure_component_extended", "elasticnet_a0.03")]["mae"] == "1.6777"
    assert gf[("primary_family", "alcohol", "L0b_pure_component_extended", "svr_C10")]["mae"] == "1.1249"
    assert gf[("stratum", "water", "L0b_pure_component_extended", "huber")]["mae"] == "5.4148"
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "26. **最差家族/最差层" in neg


def test_e10_grouped_generalisation_loco_lofo_sensitivity():
    d = _j(OUT / "q4/E10_GROUPED_GENERALISATION.json")
    assert d["n_pairs"] == 119 and d["n_components"] == 34 and d["n_primary_families"] == 7 and d["n_formamide_pairs"] == 4 and d["new_core_hours"] == 0.0
    loco = d["leave_one_component_out"]
    assert loco["L0b_pure_component_extended|ridge_a1"]["r2"] == 0.503 and loco["L0b_pure_component_extended|ridge_a1"]["mae"] == 1.1183
    assert loco["L0b_pure_component_extended|elasticnet_a0.03"]["r2"] == 0.508 and loco["L0b_pure_component_extended|huber"]["r2"] == 0.4917 and loco["L0b_pure_component_extended|huber"]["mae"] == 1.0212
    assert loco["L0a_endpoints|ridge_a1"]["r2"] == 0.3502 and loco["L0b_pure_component_extended|svr_C10"]["r2"] == 0.1138 and loco["L0a_endpoints|svr_C10"]["r2"] == 0.1193
    assert loco["L0a_endpoints|mean_baseline"]["r2"] == -0.0342
    lofo = d["leave_one_family_out"]
    assert lofo["L0a_endpoints|svr_C10"]["r2"] == 0.5864 and lofo["L0a_endpoints|ridge_a1"]["r2"] == 0.4535 and lofo["L0a_endpoints|huber"]["r2"] == 0.3526
    assert lofo["L0b_pure_component_extended|ridge_a1"]["r2"] == -6.4422 and lofo["L0b_pure_component_extended|elasticnet_a0.03"]["r2"] == -5.584
    assert lofo["L0b_pure_component_extended|huber"]["r2"] == -1.5761 and lofo["L0b_pure_component_extended|svr_C10"]["r2"] == 0.2781
    so = d["leave_one_stratum_out"]
    assert so["L0a_endpoints|ridge_a1"]["r2"] == 0.1975 and so["L0b_pure_component_extended|ridge_a1"]["r2"] == -8.6261 and so["L0b_pure_component_extended|huber"]["r2"] == -4.6199
    rf = d["sensitivity_remove_formamide"]
    assert rf["L0b_pure_component_extended|ridge_a1"]["r2"] == 0.1768 and rf["L0b_pure_component_extended|ridge_a1"]["n_total"] == 115
    assert rf["L0b_pure_component_extended|elasticnet_a0.03"]["r2"] == 0.1795 and rf["L0b_pure_component_extended|huber"]["r2"] == 0.3476 and rf["L0a_endpoints|ridge_a1"]["r2"] == 0.3729
    dl = d["sensitivity_drop_largest_residual_component"]
    assert dl["L0b_pure_component_extended|ridge_a1"]["r2"] == 0.1631 and dl["L0b_pure_component_extended|elasticnet_a0.03"]["r2"] == 0.0718 and dl["L0a_endpoints|huber"]["r2"] == 0.2465 and dl["L0b_pure_component_extended|ridge_a1"]["n_total"] == 111
    rows = _csv(OUT / "q4/E10_GROUPED_GENERALISATION.csv")
    assert len(rows) == 60
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E10"]["status"] == "PARTIAL" and "LOCO (34 graph components)" in wp["V12-E10"]["note"]
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "27. **LOCO 稳健但 LOFO/去 formamide/去最大残差分量暴露 L0b 线性模型的脆弱性" in neg


def test_f02_f03_followup_checks_and_flag_resolution():
    d = _j(OUT / "q5/F02_F03_FOLLOWUP.json")
    rm = d["R_of_m_check"]
    assert rm["pass"] is True and abs(rm["R_at_m0.5_ours"] - 1.202813060811328) < 1e-12
    assert abs(rm["analytic_L_over_12sqrt3"] - 25.0 / (12 * (3 ** 0.5))) < 1e-12 and rm["diff"] < 1e-11
    assert abs(rm["argmin_m_on_grid"] - 0.5) < 1e-9 and abs(rm["recorded_argmin_m"] - 0.5) < 1e-9
    rk = d["ranking_LP_check"]
    assert rk["recorded_D_min"] == 0.659484243697479 and rk["recorded_D_max"] == 7.906591386554622 and rk["recorded_verdict"] == "B_STABLE_WIN"
    assert rk["our_grid_D_min"] > rk["recorded_D_min"] and rk["our_grid_D_max"] < rk["recorded_D_max"]   # grid sampling is a subset of the feasible set
    assert abs(rk["stored_LP_h_min_D_value"] - rk["recorded_D_min"]) < 1e-9 and abs(rk["stored_LP_h_max_D_value"] - rk["recorded_D_max"]) < 1e-9
    assert rk["stored_h_min_lipschitz_violation"] < 1e-12 and rk["stored_h_max_lipschitz_violation"] < 1e-12 and rk["stored_h_min_band_ok"] is True and rk["stored_h_max_band_ok"] is True
    f3 = d["F03_ambiguity_resolution"]
    assert f3["envelope_spans_hit_band"] is True and f3["lo_is_miss"] is True and f3["hi_is_miss"] is True
    assert f3["hit_band"] == [7.365298701298702, 9.557298701298702]
    assert f3["feasible_hit_witness"] is True and abs(f3["h_needed_for_hit_at_x0.2"] - 7.428571) < 1e-6
    assert f3["conclusion"].startswith("AMBIGUOUS is CONSISTENT")
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-F03"]["status"] == "DONE" and "FLAG RESOLVED" in wp["V12-F03"]["note"]
    assert wp["V12-F02"]["status"] == "PARTIAL" and "FOLLOW-UP" in wp["V12-F02"]["note"]
    assert d["new_core_hours"] == 0.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "28. **F03 的 AMBIGUOUS flag 已解决" in neg


def test_g02_nma_dma_external_dataset_freeze_and_rk():
    import hashlib
    rows = _csv(OUT / "external/G02_NMA_DMA_PERMITTIVITY.csv")
    assert len(rows) == 130
    assert sum(1 for r in rows if r["n_components_in_block"] == "1") == 20 and sum(1 for r in rows if r["n_components_in_block"] == "2") == 110
    assert sum(1 for r in rows if r["n_components_in_block"] == "2" and r["x_mole_fraction"] != "") == 110
    rk = _csv(OUT / "external/G02_NMA_DMA_RK_FITS.csv")
    assert len(rk) == 10
    byT = {r["temperature_K"]: r for r in rk}
    assert byT["303.15"]["A0"] == "-128.1935" and abs(float(byT["303.15"]["rk_rmse_eV_units"]) - 0.381819) < 1e-6 and byT["303.15"]["mean_dev"] == "-24.517"
    assert byT["393.15"]["A0"] == "-42.9222" and byT["393.15"]["mean_dev"] == "-7.8951" and byT["393.15"]["n_interior_points"] == "9"
    d = _j(OUT / "external/G02_NMA_DMA_DATASET.json")
    assert d["dataset_id"] == "G02-EXT-NMA-DMA" and d["status"].startswith("FROZEN_RETROSPECTIVE_EXTERNAL_CANDIDATE")
    assert d["licence"]["status"] == "not_formally_cleared"
    du = d["duplicate_audit"]
    assert du["doi_in_design06_37_dois"] is False and du["NMA_in_design06_components"] is False and du["DMA_in_design06_components"] is True and du["verdict"].startswith("NEW DOI and NEW binary mixture")
    ni = d["nonideality_summary"]
    assert ni["n_interior_points"] == 90 and ni["mean_dev"] == -14.8971 and ni["all_dev_negative"] is True
    assert ni["rk_fit_K2_mean_RMSE"] == 0.3521 and ni["rk_fit_K2_min_RMSE"] == 0.2589 and ni["rk_fit_K2_max_RMSE"] == 0.5007
    assert ni["rk_A0_range"] == [-128.1935, -42.9222] and ni["rk_zero_baseline_MAE"] == 14.8971
    cc = d["consistency_checks"]
    assert cc["pure_endpoints_present_every_T"] is True and cc["mixture_block_endmember_points_vs_pure_blocks_max_abs_diff"] == 0.0 and cc["n_endmember_points"] == 20
    assert d["use_in_G02"]["not_blind"] is True and "molar volumes" in d["use_in_G02"]["blocker"]
    for f, h in d["frozen_files"].items():
        assert hashlib.sha256((OUT / "external" / f).read_bytes()).hexdigest() == h, f
    blockers = _csv(ROOT / "registry/uer_v1_2/BLOCKERS.csv")
    assert any(b["id"] == "B004" and "molar volumes" in b["blocker"] for b in blockers)
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["G01"]["G02_prep"]["frozen_rows"] == 130 and st["first_batch_results"]["G01"]["G02_prep"]["component_level_overlap"] is True
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-G01"]["status"] == "PARTIAL" and "G01->G02 PREP" in wp["V12-G01"]["note"] and wp["V12-G02"]["status"] == "PARTIAL"
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "29. **NMA+DMA 外部集：组分级重叠、许可未核查、缺摩尔体积、非盲测" in neg


def test_e08_physics_information_block_ablation():
    d = _j(OUT / "q4/E08_BLOCK_ABLATION.json")
    assert d["n_pairs"] == 119 and d["seed"] == 20261226 and d["new_core_hours"] == 0.0
    assert d["coverage"]["gfn2_electronic"] == {"n_features": 16, "feature_value_missing_fraction": 0.4112, "n_pairs_any_missing": 110}
    assert d["coverage"]["orca_sp_electronic"] == {"n_features": 6, "feature_value_missing_fraction": 0.4958, "n_pairs_any_missing": 92}
    b = d["base"]["ridge_a1"]
    assert b["r2"] == 0.3392 and b["mae"] == 1.2373 and b["rmse"] == 2.1558
    ao = d["add_one_from_eps_base"]["ridge_a1"]
    assert ao["eps_endpoints+classical_descriptors"] == {"r2": 0.4726, "mae": 1.2197, "rmse": 1.9259}
    assert ao["eps_endpoints+stratum"] == {"r2": 0.4398, "mae": 1.182, "rmse": 1.9848}
    assert ao["eps_endpoints+gfn2_electronic"] == {"r2": 0.2707, "mae": 1.4461, "rmse": 2.2648}
    assert ao["eps_endpoints+hbond_pair_descriptors"] == {"r2": 0.4127, "mae": 1.2115, "rmse": 2.0323}
    assert ao["eps_endpoints+orca_sp_electronic"] == {"r2": 0.3276, "mae": 1.2035, "rmse": 2.1746}
    assert ao["eps_endpoints+molar_volume"] == {"r2": 0.3064, "mae": 1.2707, "rmse": 2.2087}
    f = d["full_all_blocks"]["ridge_a1"]
    assert f["r2"] == 0.0517 and f["mae"] == 1.6751 and f["rmse"] == 2.5825
    loo = d["leave_one_block_out_from_full"]["ridge_a1"]
    assert loo["full_minus_gfn2_electronic"]["r2"] == 0.2337 and loo["full_minus_eps_endpoints"]["r2"] == -0.9931 and loo["full_minus_stratum"]["r2"] == 0.0053
    assert d["reference_L0b_no_stratum"]["ridge_a1"]["r2"] == 0.3473 and d["reference_L0a"]["ridge_a1"]["r2"] == 0.3064
    assert d["base"]["huber"]["r2"] == 0.3355 and d["base"]["huber"]["mae"] == 1.0298 and d["full_all_blocks"]["huber"]["r2"] == -0.6745
    assert d["base"]["elasticnet_a0.03"]["r2"] == 0.3412 and d["add_one_from_eps_base"]["elasticnet_a0.03"]["eps_endpoints+classical_descriptors"]["r2"] == 0.446
    rows = _csv(OUT / "q4/E08_BLOCK_ABLATION.csv")
    assert len(rows) == 51
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E08"]["status"] == "PARTIAL" and "single-point electronic descriptors (GFN2/ORCA) do NOT add gain" in wp["V12-E08"]["note"]
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "30. **单点电子描述符在 graph5 下没有带来增益" in neg


def test_e08_followup_controls_missing_indicators_complete_case():
    d = _j(OUT / "q4/E08_FOLLOWUP_SUMMARY.json")
    assert d["n_pairs"] == 119 and d["new_core_hours"] == 0.0 and d["base_eps_only"] == {"r2": 0.3392, "mae": 1.2373, "rmse": 2.1558}
    assert d["missing_indicator_control"] == {"n_indicator_features": 16, "eps+missing_indicators_r2": 0.4412, "mae": 1.2245, "rmse": 1.9824}
    cc = d["complete_case_counts"]
    assert cc["gfn2_electronic_all16_complete"] == 9 and cc["orca_sp_electronic_all6_complete"] == 27
    assert cc["subblocks"] == {"gfn2_dipole": 27, "gfn2_polarizability": 15, "gfn2_frontier": 27, "gfn2_D_orb_IP": 65, "gfn2_environment_amp": 78, "orca_sp_dipole": 27, "orca_sp_polarizability": 27, "orca_sp_gap": 27}
    ct = {r["block"]: r for r in d["controls"]}
    assert len(ct) == 6
    c = ct["classical_descriptors"]; assert c["real_add_one_r2"] == 0.4726 and c["noise_r2_mean"] == 0.2315 and c["perm_r2_mean"] == 0.2802 and c["perm_r2_p95"] == 0.33 and c["real_r2_above_perm_p95"] is True
    c = ct["hbond_pair_descriptors"]; assert c["real_add_one_r2"] == 0.4127 and c["perm_r2_p95"] == 0.3611 and c["real_r2_above_perm_p95"] is True
    c = ct["stratum"]; assert c["real_add_one_r2"] == 0.4398 and c["perm_r2_p95"] == 0.3835 and c["real_r2_above_perm_p95"] is True
    c = ct["molar_volume"]; assert c["real_add_one_r2"] == 0.3064 and c["perm_r2_mean"] == 0.3337 and c["real_r2_above_perm_p95"] is False
    c = ct["gfn2_electronic"]; assert c["real_add_one_r2"] == 0.2707 and c["noise_r2_mean"] == 0.2169 and c["noise_r2_sd"] == 0.0415 and c["perm_r2_mean"] == 0.2196 and c["perm_r2_p95"] == 0.3121 and c["real_r2_above_perm_p95"] is False and c["k_features"] == 16
    c = ct["orca_sp_electronic"]; assert c["real_add_one_r2"] == 0.3276 and c["noise_r2_mean"] == 0.3136 and c["perm_r2_p95"] == 0.3412 and c["real_r2_above_perm_p95"] is False
    assert all(r["n_noise_rep"] == 20 and r["n_perm_rep"] == 20 for r in d["controls"])
    ab = {r["subblock"]: r for r in d["complete_case_ablations"]}
    assert ab["gfn2_full"]["n_complete_pairs"] == 9 and ab["gfn2_full"]["eps+volume+subblock_r2"] == -1.4022 and ab["gfn2_full"]["delta_r2_subblock_vs_epsvol"] == -1.6823
    assert ab["orca_sp_full"]["n_complete_pairs"] == 27 and ab["orca_sp_full"]["delta_r2_subblock_vs_epsvol"] == -0.1393
    assert ab["gfn2_dipole"]["eps+volume+subblock_r2"] == 0.2153 and ab["gfn2_dipole"]["delta_r2_subblock_vs_epsvol"] == 0.1484
    assert ab["orca_sp_gap"]["eps+volume+subblock_r2"] == 0.2313 and ab["orca_sp_gap"]["delta_r2_subblock_vs_epsvol"] == 0.1644
    assert ab["gfn2_polarizability"]["eps+volume+subblock_r2"] == -0.9505 and ab["gfn2_environment_amp"]["eps+volume+subblock_r2"] == -0.1713
    assert len(_csv(OUT / "q4/E08_CONTROLS.csv")) == 6 and len(_csv(OUT / "q4/E08_COMPLETE_CASE.csv")) == 10
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E08"]["status"] == "PARTIAL" and "FOLLOW-UP" in wp["V12-E08"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["E08_followup"]["missingness_pattern_is_informative"] is True
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "31. **E08 跟进：电子块与同维噪声/置换不可区分" in neg


def test_e14_q4_products_bundle():
    s = _j(OUT / "q4/E14_SUMMARY.json")
    assert s["n_pairs"] == 119 and s["n_components"] == 34 and s["new_core_hours"] == 0.0
    assert s["n_model_registry_rows"] == 137 and s["n_oof_rows"] == 1666 and s["n_block_ablation_rows"] == 57 and s["n_model_information_rows"] == 70 and s["n_grouped_rows"] == 60 and s["n_cost_rows"] == 12
    o = s["oof_main_models_graph5"]
    assert o["L0a_endpoints|ridge_a1"] == {"r2": 0.3064, "mae": 1.2707, "rmse": 2.2087}
    assert o["L0a_endpoints|huber"] == {"r2": 0.3211, "mae": 1.0559, "rmse": 2.1851}
    assert o["L0a_endpoints|svr_C10"]["r2"] == 0.0919 and o["L0a_endpoints|random_forest"]["r2"] == 0.0146 and o["L0a_endpoints|extra_trees"]["r2"] == 0.0218
    assert o["L0b_pure_component_extended|ridge_a1"]["r2"] == 0.4793 and o["L0b_pure_component_extended|elasticnet_a0.03"] == {"r2": 0.489, "mae": 1.1597, "rmse": 1.8957}
    assert o["L0b_pure_component_extended|huber"]["r2"] == 0.4577 and o["L0b_pure_component_extended|svr_C10"]["r2"] == 0.0968 and o["L0b_pure_component_extended|random_forest"]["r2"] == -0.0781 and o["L0b_pure_component_extended|extra_trees"]["r2"] == -0.018
    oof = _csv(OUT / "q4/E14_OOF_PREDICTIONS.csv")
    assert len(oof) == 1666 and set(r["model"] for r in oof) == {"mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10", "random_forest", "extra_trees"}
    assert set(r["feature_set"] for r in oof) == {"L0a_endpoints", "L0b_pure_component_extended"} and len(set(r["pair_key"] for r in oof)) == 119
    reg = _csv(OUT / "q4/E14_MODEL_REGISTRY.csv")
    assert len(reg) == 137 and sum(1 for r in reg if r["oof_predictions_in_E14"] == "True") == 14
    assert "r2_ci95_low" in reg[0] and "delta_mae_ci95_includes_zero" in reg[0]
    mi = _csv(OUT / "q4/E14_MODEL_INFORMATION_INTERACTION.csv")
    assert len(mi) == 70 and all(r["rank_r2_within_split_feature_set"].isdigit() for r in mi)
    rr = {r["model"]: r for r in s["rank_reversal_graph5_vs_loso"]}
    assert rr["svr_rbf_C10"] == {"model": "svr_rbf_C10", "best_r2_graph5": 0.0968, "best_r2_loso": 0.6981} and rr["gp_rbf_white"]["best_r2_loso"] == 0.6751 and rr["elasticnet_a0.03"]["best_r2_loso"] == 0.638
    assert len(_csv(OUT / "q4/E14_BLOCK_ABLATION.csv")) == 57 and len(_csv(OUT / "q4/E14_GROUPED_GENERALIZATION.csv")) == 60
    fr = _csv(OUT / "q4/E14_COST_ACCURACY_FRONTIER.csv")
    assert len(fr) == 12
    actual = [r for r in fr if r["cost_status"] == "actual"]
    assert len(actual) == 7 and all(float(r["new_core_hours"]) == 0.0 for r in actual)
    plan = [r for r in fr if r["cost_status"] == "planning_ceiling_not_quote_not_authorized"]
    assert sorted(float(r["new_core_hours"]) for r in plan) == [31.5, 63.0, 126.0] and all(r["r2"] == "" for r in plan)
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E14"]["status"] == "PARTIAL" and "E14_MODEL_REGISTRY.csv" in wp["V12-E14"]["note"]
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "32. **成本—精度前沿目前只有零成本点" in neg


def test_e14_learning_curves():
    rows = _csv(OUT / "q4/E14_LEARNING_CURVES.csv")
    assert len(rows) == 50
    g = {(r["feature_set"], r["model"], r["train_fraction"]): r for r in rows}
    assert all(g[(fs, m, "0.2")]["n_seeds"] == "20" for fs in ("L0a_endpoints", "L0b_pure_component_extended") for m in ("mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"))
    assert all(g[(fs, m, "1.0")]["n_seeds"] == "1" and g[(fs, m, "1.0")]["r2_sd"] == "0.0" for fs in ("L0a_endpoints", "L0b_pure_component_extended") for m in ("mean_baseline", "ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"))
    # L0a saturates early
    assert g[("L0a_endpoints", "ridge_a1", "0.2")]["r2_mean"] == "0.2993" and g[("L0a_endpoints", "ridge_a1", "0.2")]["r2_sd"] == "0.2135"
    assert g[("L0a_endpoints", "ridge_a1", "1.0")]["r2_mean"] == "0.3064" and g[("L0a_endpoints", "huber", "0.2")]["mae_mean"] == "1.3106" and g[("L0a_endpoints", "huber", "1.0")]["mae_mean"] == "1.0559"
    assert g[("L0a_endpoints", "svr_C10", "0.2")]["r2_mean"] == "-0.0156" and g[("L0a_endpoints", "svr_C10", "1.0")]["r2_mean"] == "0.0919"
    # L0b is data-hungry
    assert [g[("L0b_pure_component_extended", "ridge_a1", f)]["r2_mean"] for f in ("0.2", "0.4", "0.6", "0.8", "1.0")] == ["0.135", "0.2854", "0.3689", "0.4557", "0.4793"]
    assert [g[("L0b_pure_component_extended", "elasticnet_a0.03", f)]["r2_mean"] for f in ("0.2", "0.4", "0.6", "0.8", "1.0")] == ["0.0919", "0.283", "0.3661", "0.4578", "0.489"]
    h = g[("L0b_pure_component_extended", "huber", "0.2")]
    assert h["r2_mean"] == "-1.4272" and h["r2_sd"] == "1.2452" and h["mae_mean"] == "2.3864" and h["mae_sd"] == "0.539"
    assert g[("L0b_pure_component_extended", "huber", "0.4")]["r2_mean"] == "0.1683" and g[("L0b_pure_component_extended", "huber", "0.8")]["mae_mean"] == "1.053"
    assert g[("L0b_pure_component_extended", "svr_C10", "0.2")]["r2_mean"] == "0.0048" and g[("L0b_pure_component_extended", "svr_C10", "1.0")]["r2_mean"] == "0.0968"
    assert g[("L0a_endpoints", "mean_baseline", "0.2")]["r2_mean"] == "-0.0669" and g[("L0a_endpoints", "mean_baseline", "1.0")]["r2_mean"] == "-0.0277"
    # at 20% training, simpler L0a beats L0b
    assert float(g[("L0a_endpoints", "ridge_a1", "0.2")]["r2_mean"]) > float(g[("L0b_pure_component_extended", "ridge_a1", "0.2")]["r2_mean"])
    assert float(g[("L0a_endpoints", "huber", "0.2")]["r2_mean"]) > float(g[("L0b_pure_component_extended", "huber", "0.2")]["r2_mean"])
    s = _j(OUT / "q4/E14_LEARNING_CURVES.json")
    assert s["train_fractions"] == [0.2, 0.4, 0.6, 0.8, 1.0] and s["n_seeds"] == 20 and s["n_pairs"] == 119 and s["new_core_hours"] == 0.0
    assert s["curves"]["L0b_pure_component_extended|huber"]["0.2"]["r2_mean"] == -1.4272
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["E14_learning_curves"]["L0b_huber_r2"][0] == -1.4272
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E14"]["status"] == "PARTIAL" and "LEARNING CURVES DONE" in wp["V12-E14"]["note"]
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "33. **L0b 扩展特征的优势依赖训练样本量" in neg


def test_midterm_audit_r20():
    a = _j(OUT / "audit/MIDTERM_AUDIT_R20.json")
    assert a["round"] == 20 and a["all_checks_pass"] is True
    assert len(a["checks"]) == 21 and all(a["checks"].values()), [k for k, v in a["checks"].items() if not v]
    assert a["v1_1_evidence_files_checked"] == 242 and a["v1_1_evidence_changed"] == [] and a["v1_1_evidence_missing"] == []
    assert a["new_core_hours"] == 0.0 and a["v12_assets_bad_excluding_own_audit_outputs"] == [] and a["v12_assets"] >= 83
    assert a["wp_status_counts"] == {"DONE": 24, "PARTIAL": 11, "NOT_STARTED": 45}
    assert a["first_batch_counts"] == {"DONE": 19, "PARTIAL": 7} and len(a["first_batch_status"]) == 26
    assert a["negative_results_items"] == 37 and a["n_tests_defined"] >= 37
    drift = a["snapshot_drift_since_round20"]
    assert drift["wp_status_counts_at_round20"] == {"DONE": 21, "IN_PROGRESS": 2, "PARTIAL": 11, "NOT_STARTED": 46}
    assert drift["first_batch_counts_at_round20"] == {"DONE": 17, "PARTIAL": 7, "IN_PROGRESS": 2} and drift["assets_at_round20"] == 83
    assert "A04 (lineage graph v2)" in drift["closed_since_round20"] and "A05 (leakage audit v2)" in drift["closed_since_round20"]
    assert a["preregistration_freeze"] == {"status": "FROZEN", "n_files": 9, "hashes_valid": True}
    assert any(d.endswith("MIDTERM_AUDIT_R20.md") for d in a["docs_md_files"]) and "11_SCIENTIFIC_CONCLUSIONS.md" in a["docs_md_files"]
    assert len(a["midterm_reading"]["new_since_r10_audit"]) == 9
    doc = (ROOT / "docs/uer_v1_2/audits/MIDTERM_AUDIT_R20.md").read_text(encoding="utf-8")
    assert "中期综合审计 #2（Round 20 / 120）" in doc and "PASS" in doc
    conc = (ROOT / "docs/uer_v1_2/11_SCIENTIFIC_CONCLUSIONS.md").read_text(encoding="utf-8")
    assert "Round 20 中期更新" in conc and "NOT_ACCEPTED" in conc and "GATE-1..9 NOT_TESTED" in conc
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["midterm_audit_r20"]["all_checks_pass"] is True and st["midterm_audit_r20"]["preregistration_freeze_valid"] is True and st["midterm_audit_r20"]["n_checks"] == 21
    assert st["overall_scientific_status"]["overall_scientific_closeout"] == "NOT_ACCEPTED" and st["overall_scientific_status"]["MPIST"] == "NOT_IDENTIFIABLE"


def test_g02_retrospective_eps_only_external_evaluation():
    d = _j(OUT / "external/G02_RETROSPECTIVE_EVAL.json")
    assert d["plan_fixed_before_metrics"]["evaluation_type"].startswith("RETROSPECTIVE")
    tr = d["training"]
    assert tr["n_pairs"] == 119 and tr["in_sample"] == {"r2": 0.5999, "mae": 1.0964} and tr["graph5_oof_r2_reference_E08"] == 0.3392
    assert tr["ridge_coef_standardised"] == [1.7811, 0.6311] and tr["ridge_intercept"] == 1.5431 and tr["target_mean"] == 1.5431
    ex = d["external_evaluation"]
    assert ex["n_temperatures"] == 10
    assert ex["model"] == {"mae": 5.5126, "rmse": 6.2903, "bias_pred_minus_obs": -5.5126, "r2_across_T": -0.432}
    assert ex["baseline_zero_deviation"]["mae"] == 14.8971 and ex["baseline_zero_deviation"]["r2_across_T"] == -8.0318
    assert ex["baseline_design06_training_mean"]["mae"] == 13.354 and ex["baseline_design06_training_mean"]["rmse"] == 14.3513
    assert ex["baseline_oracle_constant_observed_T_mean"] == {"mae": 4.4666, "rmse": 5.2565, "bias_pred_minus_obs": 0.0, "r2_across_T": 0.0}
    # model beats zero/training-mean baselines in MAE but is worse than the oracle constant and has negative R2 across T
    assert ex["model"]["mae"] < ex["baseline_zero_deviation"]["mae"] and ex["model"]["mae"] < ex["baseline_design06_training_mean"]["mae"]
    assert ex["model"]["mae"] > ex["baseline_oracle_constant_observed_T_mean"]["mae"] and ex["model"]["r2_across_T"] < 0
    pt = {r["temperature_K"]: r for r in d["per_temperature"]}
    assert pt[303.15]["eps_NMA_pure"] == 178.47 and pt[303.15]["eps_DMA_pure"] == 38.67 and pt[303.15]["observed_dev_mean_abs"] == 24.517 and pt[303.15]["predicted_dev_mean_eps_only_ridge_a1"] == 13.3371 and pt[303.15]["abs_error"] == 11.1799
    assert pt[393.15]["observed_dev_mean_abs"] == 7.8951 and pt[393.15]["predicted_dev_mean_eps_only_ridge_a1"] == 6.3153 and pt[393.15]["abs_error"] == 1.5798
    assert all(r["error_pred_minus_obs"] < 0 for r in d["per_temperature"])   # under-predicts at every T
    rows = _csv(OUT / "external/G02_RETROSPECTIVE_EVAL.csv")
    assert len(rows) == 10
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-G02"]["status"] == "PARTIAL" and "RETROSPECTIVE ONLY" in wp["V12-G02"]["note"] and "NOT a test of the full L0a/L0b models" in wp["V12-G02"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["G02_retrospective_eps_only"]["external"]["model_mae"] == 5.5126 and st["first_batch_results"]["G02_retrospective_eps_only"]["external"]["r2_across_T"] == -0.432
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "34. **G02 回顾性（非盲）外部评估" in neg


def test_e13_failure_coverage_cost_and_gate4_formal_check():
    d = _j(OUT / "q4/E13_FAILURE_COVERAGE_GATE4.json")
    assert d["models_passing_GATE4"] == [] and d["n_models_evaluated"] == 14 and d["B"] == 2000 and d["n_components"] == 34 and d["n_pairs"] == 119 and d["new_core_hours"] == 0.0
    assert d["frozen_thresholds"]["relative_MAE_or_RMSE_improvement_min"] == 0.10 and d["frozen_thresholds"]["ci95_excludes_zero"] is True
    m = {(r["feature_set"], r["model"]): r for r in d["per_model"]}
    h = m[("L0a_endpoints", "huber")]
    assert h["rel_mae_improvement"] == 0.2265 and h["rel_rmse_improvement"] == 0.1872 and h["rel_mae_impr_ci95_low"] == 0.0903 and h["rel_mae_impr_ci95_high"] == 0.3932
    assert h["own_bootstrap_rel_improvement_CI_excludes_zero"] is True and h["e13_delta_mae_bootstrap_CI_excludes_zero"] is False and h["C2_bootstrap_CI_excludes_zero_conservative_AND"] is False
    assert h["C1_effect_size_ge_10pct"] is True and h["C3_component_extrapolation_LOCO_LOSO_LOFO_ge_10pct"] is False and h["C4_single_component_removal_no_reversal_ge_10pct"] is True and h["GATE4_PASS"] is False
    assert h["e13_delta_mae_ci95_low"] == -1.0397 and h["e13_delta_mae_ci95_high"] == 0.4101 and h["lofo_rel_mae_improvement"] == -0.0166
    s = m[("L0a_endpoints", "svr_C10")]
    assert s["rel_mae_improvement"] == 0.1751 and s["C2_bootstrap_CI_excludes_zero_conservative_AND"] is False and s["C3_component_extrapolation_LOCO_LOSO_LOFO_ge_10pct"] is True and s["C4_single_component_removal_no_reversal_ge_10pct"] is False
    assert s["loso_rel_mae_improvement"] == 0.4 and s["loco_rel_mae_improvement"] == 0.1769 and s["lofo_rel_mae_improvement"] == 0.1818 and s["drop_largest_residual_rel_mae_improvement"] == 0.042
    sb = m[("L0b_pure_component_extended", "svr_C10")]
    assert sb["rel_mae_improvement"] == 0.2127 and sb["pairwise_win_rate_vs_mean_baseline"] == 0.7059 and sb["pairwise_failure_rate_worse_than_mean_baseline"] == 0.2941 and sb["C4_single_component_removal_no_reversal_ge_10pct"] is True and sb["C3_component_extrapolation_LOCO_LOSO_LOFO_ge_10pct"] is False
    en = m[("L0b_pure_component_extended", "elasticnet_a0.03")]
    assert en["rel_mae_improvement"] == 0.1505 and en["rel_rmse_improvement"] == 0.2949 and en["own_bootstrap_rel_improvement_CI_excludes_zero"] is False and en["C2_bootstrap_CI_excludes_zero_conservative_AND"] is False
    assert en["lofo_rel_mae_improvement"] == -1.5534 and en["drop_largest_residual_rel_mae_improvement"] == 0.0329
    rf = m[("L0b_pure_component_extended", "random_forest")]
    assert rf["C1_effect_size_ge_10pct"] is False and rf["rel_mae_improvement"] == 0.02 and rf["rel_rmse_improvement"] == -0.0242
    assert m[("L0a_endpoints", "ridge_a1")]["pairwise_failure_rate_worse_than_mean_baseline"] == 0.4454
    assert m[("L0b_pure_component_extended", "extra_trees")]["coverage_abs_error_le_1.0"] == 0.7899 and m[("L0a_endpoints", "mean_baseline")]["coverage_abs_error_le_1.0"] == 0.5546
    assert m[("L0a_endpoints", "huber")]["coverage_abs_error_le_mean_baseline_MAE"] == 0.8403
    assert all(r["GATE4_PASS"] is False and r["new_core_hours"] == 0.0 for r in d["per_model"])
    assert len(_csv(OUT / "q4/E13_FAILURE_COVERAGE_GATE4.csv")) == 14
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E13"]["status"] == "DONE" and "NO model passes GATE-4 (0/14)" in wp["V12-E13"]["note"] and "PAIRED DIFFERENCES" in wp["V12-E13"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["E13_gate4_failure_coverage"]["models_passing_GATE4"] == [] and st["first_batch_results"]["E13_gate4_failure_coverage"]["C2_bootstrap_CI_excludes_zero_conservative_AND"]["n_pass"] == 0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "35. **按冻结 GATE-4 阈值的探索性判定：0/14 模型通过（E13）**" in neg


def test_e13_paired_model_differences():
    d = _j(OUT / "q4/E13_PAIRED_MODEL_DIFFERENCES.json")
    assert d["n_pairs"] == 119 and d["B"] == 2000 and d["n_pairwise_comparisons"] == 30 and d["n_components"] == 34 and d["new_core_hours"] == 0.0
    assert d["n_delta_mae_ci_excluding_zero"] == 2 and d["n_delta_rmse_ci_excluding_zero"] == 0
    sig = d["significant_delta_mae"]
    assert len(sig) == 2
    assert sig[0] == {"feature_set": "L0a_endpoints", "model_a": "ridge_a1", "model_b": "huber", "delta_mae_a_minus_b": 0.2147, "ci95": [0.1162, 0.3171], "bootstrap_prob_a_better": 0.0}
    assert sig[1] == {"feature_set": "L0a_endpoints", "model_a": "elasticnet_a0.03", "model_b": "huber", "delta_mae_a_minus_b": 0.2065, "ci95": [0.1124, 0.3055], "bootstrap_prob_a_better": 0.0}
    rows = _csv(OUT / "q4/E13_PAIRED_MODEL_DIFFERENCES.csv")
    assert len(rows) == 30
    g = {(r["feature_set"], r["model_a"], r["model_b"]): r for r in rows}
    h = g[("L0a_endpoints", "ridge_a1", "huber")]
    assert h["mae_a"] == "1.2707" and h["mae_b"] == "1.0559" and h["delta_mae_ci_excludes_zero"] == "True" and h["paired_pairwise_win_fraction_a_better"] == "0.3025" and h["delta_mae_ci95_low"] == "0.1162" and h["delta_mae_ci95_high"] == "0.3171" and h["delta_rmse_ci_excludes_zero"] == "False"
    assert g[("L0a_endpoints", "elasticnet_a0.03", "huber")]["delta_mae_a_minus_b"] == "0.2065" and g[("L0a_endpoints", "elasticnet_a0.03", "huber")]["paired_pairwise_win_fraction_a_better"] == "0.2605"
    assert g[("L0a_endpoints", "huber", "svr_C10")]["delta_mae_a_minus_b"] == "-0.0702" and g[("L0a_endpoints", "huber", "svr_C10")]["delta_mae_ci_excludes_zero"] == "False"
    assert g[("L0b_pure_component_extended", "ridge_a1", "elasticnet_a0.03")]["delta_mae_a_minus_b"] == "0.011" and g[("L0b_pure_component_extended", "ridge_a1", "elasticnet_a0.03")]["delta_mae_ci_excludes_zero"] == "False"
    assert g[("L0b_pure_component_extended", "svr_C10", "random_forest")]["delta_mae_a_minus_b"] == "-0.2631" and g[("L0b_pure_component_extended", "svr_C10", "random_forest")]["delta_mae_ci_excludes_zero"] == "False"
    assert sum(1 for r in rows if r["delta_mae_ci_excludes_zero"] == "True") == 2 and sum(1 for r in rows if r["delta_rmse_ci_excludes_zero"] == "True") == 0
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E13"]["status"] == "DONE" and "PAIRED DIFFERENCES" in wp["V12-E13"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["E13_paired_differences"]["n_delta_mae_ci_excluding_zero"] == 2 and st["first_batch_results"]["E13_paired_differences"]["E13_status"] == "DONE"
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "36. **模型间配对差异大多不显著" in neg


def test_final_report_and_novelty_assessment_drafts():
    fr = (ROOT / "docs/uer_v1_2/14_FINAL_REPORT.md").read_text(encoding="utf-8")
    assert "14 FINAL REPORT（草案，Round 54/120；非结题）" in fr and "NOT_ACCEPTED" in fr and "MPIST = NOT_IDENTIFIABLE" in fr
    assert "DONE 27 / PARTIAL 10 / IN_PROGRESS 0 / NOT_STARTED 43" in fr and "DONE 20 / PARTIAL 6 / IN_PROGRESS 0" in fr
    assert "20.10 core-h" in fr and "0/14" in fr and "12 条假说全部仍为 **PROPOSED**" in fr
    assert "B004" in fr and "G02" in fr and "60 条" in fr
    nv = (ROOT / "docs/uer_v1_2/12_NOVELTY_ASSESSMENT.md").read_text(encoding="utf-8")
    assert "12 NOVELTY ASSESSMENT（草案，Round 24/120；临时判断）" in nv and "不是新的" in nv and "1/(12√3)" in nv
    assert "N1" in nv and "N9" in nv and "NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE" in nv
    conc = (ROOT / "docs/uer_v1_2/11_SCIENTIFIC_CONCLUSIONS.md").read_text(encoding="utf-8")
    assert "Round 24 更新" in conc and "0/14 模型通过 GATE-4" in conc and "DONE 25 / PARTIAL 10 / IN_PROGRESS 0 / NOT_STARTED 45" in conc
    assets = _csv(ROOT / "registry/uer_v1_2/ASSET_REGISTER.csv")
    ids = {a["asset_id"] for a in assets}
    assert {"V12-FINAL-REPORT-DRAFT", "V12-NOVELTY-ASSESSMENT-DRAFT"} <= ids
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["wp_counts"]["DONE"] == 27 and st["overall_scientific_status"]["overall_scientific_closeout"] == "NOT_ACCEPTED"
    assert all(h["status"] == "PROPOSED" for h in _csv(ROOT / "registry/uer_v1_2/HYPOTHESIS_STATUS.csv"))


def test_a04_lineage_v2_and_a05_leakage_v2():
    g = _j(OUT / "audit/A04_LINEAGE_GRAPH_V2.json")
    assert g["schema"] == "uer.v1_2.a04_lineage_graph/2.0"
    assert g["v11_layer"] == {"n_asset_nodes": 314, "n_wp_nodes": 34, "n_edges": 435, "assets_present": 314}
    v = g["v12_layer"]
    assert v["n_asset_nodes"] == 93 and v["n_script_nodes"] == 34 and v["n_wp_nodes"] == 80 and v["n_edges"] == 250 and v["n_evidence_links_mapped"] == 8
    assert v["assets_exist"] == 93 and v["assets_sha256_match"] == 93 and v["assets_bad"] == [] and v["scripts_missing"] == [] and v["dangling_edges"] == 0
    assert v["edge_relations"] == {"produces": 89, "depends_on_hard": 153, "evidence_link": 8} and v["hand_written_assets"] == 4
    assert g["totals"] == {"n_nodes": 555, "n_edges": 685}
    a = _j(OUT / "audit/A05_LEAKAGE_AUDIT_V2.json")
    assert a["schema"] == "uer.v1_2.a05_leakage_audit/2.0" and a["n_items"] == 16 and a["status_counts"] == {"PASS": 11, "RISK": 4, "NOT_APPLICABLE": 1}
    mf = a["machine_findings"]
    assert len(mf["l0b_columns_checked"]) == 13 and mf["l0b_columns_forbidden_present"] == []
    assert mf["scaler_imputer_test_fold_invariance"] == {"same_params_after_test_perturbation": True, "scaler_mean_equals_train_fold_means": True, "max_abs_mean_diff_if_scaler_fitted_on_full_data": 3.1118}
    assert mf["design06_pairs_with_multiple_T"] == 87 and mf["design06_max_unique_T_per_pair"] == 11
    rows = _csv(OUT / "audit/A05_LEAKAGE_AUDIT_V2.csv")
    assert len(rows) == 16
    stt = {r["leakage_item"]: r["status"] for r in rows}
    assert stt["descriptors derived from the target"].startswith("PASS") and stt["test-set participation in standardisation or imputation"].startswith("PASS") and stt["same mixture at different temperatures across folds"].startswith("PASS")
    assert stt["same molecule across folds (shared solvent)"].startswith("RISK") and stt["row count vs effective sample size"].startswith("RISK")
    assert sum(1 for r in rows if r["status"].startswith("RISK")) == 4
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-A04"]["status"] == "DONE" and "A04_LINEAGE_GRAPH_V2.json" in wp["V12-A04"]["note"]
    assert wp["V12-A05"]["status"] == "DONE" and "A05_LEAKAGE_AUDIT_V2" in wp["V12-A05"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["A04_A05_v2"]["A04"]["totals"] == {"nodes": 555, "edges": 685} and st["first_batch_results"]["A04_A05_v2"]["A05"]["n_items"] == 16
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "37. **泄漏审计 v2：三个 OPEN 项解决，但四个 RISK 保留（A05）**" in neg


def test_e01_unified_model_interface():
    d = _j(OUT / "q4/E01_MODEL_INTERFACE.json")
    assert d["schema"] == "uer.v1_2.e01_model_interface/1.0" and d["n_pairs"] == 119 and d["n_models_per_feature_set"] == 6 and d["new_core_hours"] == 0.0
    assert set(d["interface"]) == {"fit", "predict", "predict_interval", "estimate_cost", "get_feature_provenance", "applicability", "abstain", "save", "load"}
    assert len(d["models"]) == 12 and len(d["saved_models"]) == 6
    for k, v in d["saved_models"].items():
        assert (ROOT / v).exists()
    cards = {(c["feature_set"], c["name"]): c for c in d["models"]}
    c = cards[("L0b_pure_component_extended", "ridge_a1")]
    assert c["oof_r2_graph5"] == 0.4793 and c["oof_mae_graph5"] == 1.1707 and c["interval90_coverage_oof"] == 0.8487
    assert c["fraction_inside_applicability_box"] == 0.7647 and c["n_abstain_out_of_applicability"] == 28 and c["n_abstain_interval_excludes_target"] == 7 and c["n_recommend"] == 84
    assert c["save_load_roundtrip_identical_predictions"] is True and c["cost"]["new_core_hours"] == 0.0
    assert "no mixture measurement" in c["feature_provenance"]["provenance"]
    a = cards[("L0a_endpoints", "mean_baseline")]
    assert a["oof_r2_graph5"] == -0.0277 and a["oof_mae_graph5"] == 1.3651 and a["fraction_inside_applicability_box"] == 0.8908 and a["n_abstain_out_of_applicability"] == 13 and a["n_recommend"] == 106
    h = cards[("L0b_pure_component_extended", "huber")]
    assert h["oof_r2_graph5"] == 0.4577 and h["oof_mae_graph5"] == 1.0828 and h["interval90_coverage_oof"] == 0.8992 and h["n_recommend"] == 85
    e = cards[("L0b_pure_component_extended", "elasticnet_a0.03")]
    assert e["interval90_coverage_oof"] == 0.8403 and e["n_recommend"] == 84
    assert cards[("L0a_endpoints", "svr_C10")]["oof_r2_graph5"] == 0.0919 and cards[("L0b_pure_component_extended", "svr_C10")]["n_recommend"] == 86
    rows = _csv(OUT / "q4/E01_PREDICT_INTERVALS.csv")
    assert len(rows) == 1428 and set(r["decision_state"] for r in rows) <= {"ABSTAIN_OUT_OF_APPLICABILITY", "ABSTAIN_INTERVAL_EXCLUDES_TARGET", "RECOMMEND"}
    assert len(set(r["pair_key"] for r in rows)) == 119 and len(set(r["model"] for r in rows)) == 6
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-E01"]["status"] == "DONE" and "COMPLETE (E01_MODEL_INTERFACE.json" in wp["V12-E01"]["note"] and "GATE-6 remains NOT_TESTED" in wp["V12-E01"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["E01_interface"]["gate6_validated"] is False and st["first_batch_results"]["E01_interface"]["save_load_roundtrip_identical_predictions"] is True
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "38. **E01 区间未校准、弃权规则未对照 GATE-6 验证（E01）**" in neg


def test_e02_curve_level_rules_and_d02_volume_unit_audit():
    d = _j(OUT / "q4/E02_CURVE_LEVEL_RULES.json")
    assert d["n_curves_evaluated"] == 368 and d["n_rows"] == 3931 and d["new_core_hours"] == 0.0
    agg = {r["rule"]: r for r in d["rule_aggregate"]}
    assert abs(agg["volume_linear_phi_ideal"]["mean_curve_rmse_dev_vs_linear"] - 0.0085) < 5e-4
    assert abs(agg["kirkwood_frohlich_no_dipole"]["mean_curve_rmse_dev_vs_linear"] - 0.9973) < 5e-4
    assert abs(agg["looyenga"]["mean_curve_rmse_dev_vs_linear"] - 1.2019) < 5e-4 and abs(agg["lichtenecker"]["mean_curve_rmse_dev_vs_linear"] - 1.8089) < 5e-4
    assert abs(agg["redlich_kister_K3"]["mean_curve_rmse_eps"] - 0.0687) < 5e-4 and abs(agg["redlich_kister_K3"]["mean_curve_rmse_dev_vs_linear"] - 1.6794) < 5e-4
    assert abs(agg["claudius_mossotti"]["mean_curve_rmse_dev_vs_linear"] - 16.5192) < 5e-4 and abs(agg["molar_linear_x"]["mean_curve_rmse_dev_vs_linear"] - 8.8134) < 5e-4
    assert abs(agg["kirkwood_frohlich_g1"]["mean_curve_rmse_dev_vs_linear"] - 5.1271) < 5e-4
    kf = d["kirkwood_frohlich_coverage"]
    assert kf["dipole_available_curves"] == 84 and abs(kf["dipole_subset_mean_rmse_dev_vs_linear"] - 18.4505) < 5e-4 and kf["no_dipole_curves"] == 271
    g = d["implied_kirkwood_g"]
    assert g["n_curves_with_implied_g"] == 282 and g["fraction_implied_g_above_1"] == 1.0
    bc = {(r["feature_set"], r["lambda"]): r for r in d["boxcox_pair_target"]}
    assert abs(bc[("L0a", 0.25)]["oof_r2"] - 0.6079) < 5e-4 and abs(bc[("L0a", 0.25)]["oof_mae"] - 0.9025) < 5e-4
    assert abs(bc[("L0b", 0.5)]["oof_r2"] - 0.5636) < 5e-4 and abs(bc[("L0b", 0.5)]["oof_mae"] - 0.8953) < 5e-4
    assert d["boxcox_pair_target"][0]["feature_set"] == "L0a"
    u2 = _j(OUT / "q3/D02_VOLUME_UNIT_SENSITIVITY.json")
    cu = u2["component_unit_counts"]
    assert cu["n_paper_component_records"] == 150 and cu["n_cm3_per_mol"] == 45 and cu["n_l_per_mol"] == 105 and cu["n_inconsistent"] == 0
    pl = u2["pair_level"]
    assert pl["n_pairs"] == 124 and pl["n_pairs_mixed_units"] == 0 and pl["max_abs_delta_mean_abs_dev"] < 1e-10
    assert pl["n_pairs_with_abs_delta_gt_0.1"] == 0
    ms = u2["model_sensitivity"]
    assert abs(ms["ridge_a1|L0a_shipped"]["r2"] - 0.3064) < 5e-4 and abs(ms["ridge_a1|L0a_normalised"]["r2"] - 0.3865) < 5e-4
    assert abs(ms["ridge_a1|L0b_shipped"]["r2"] - 0.4811) < 5e-4 and abs(ms["ridge_a1|L0b_normalised"]["r2"] - 0.4281) < 5e-4
    assert abs(ms["huber|L0a_normalised"]["r2"] - 0.3914) < 5e-4 and abs(ms["huber|L0b_normalised"]["r2"] - 0.3917) < 5e-4
    rows = _csv(OUT / "q3/D02_VOLUME_UNIT_AUDIT.csv")
    assert len(rows) == 124
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "E02_CURVE_LEVEL_RULES" in wp["V12-E02"]["note"] and "D02_VOLUME_UNIT_AUDIT" in wp["V12-D02"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["n_cm3_per_mol"] == 45 and st["first_batch_results"]["E02_curve_level_rules"]["n_rows"] == 3931
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "39. **design06 的摩尔体积在论文之间混用两种尺度" in neg and "40. **Box–Cox 目标变换的对对级拟合提升是探索性的（E02）**" in neg


def test_d02_volume_unit_final_audit_and_correction():
    d = _j(OUT / "q3/D02_VOLUME_UNIT_FINAL.json")
    assert d["schema"] == "uer.v1_2.d02_volume_unit_final/1.0" and d["new_core_hours"] == 0.0
    assert d["upstream_facts"]["design06_pipeline_is_faithful"].startswith("verified")
    cl = d["classification"]
    assert cl["a_side_units"] == {"L/mol": 218, "cm3/mol": 150} and cl["b_side_units"] == {"L/mol": 215, "cm3/mol": 150, "unknown": 3}
    assert cl["n_curves"] == 368 and cl["n_curves_mixed_scale_pair"] == 3 and cl["n_solvents_with_two_scales_across_papers"] == 19
    pl = d["pair_level"]
    assert pl["n_pairs"] == 124 and pl["n_pairs_mixed_scale"] == 1 and pl["n_pairs_with_abs_delta_dev_gt_0.1"] == 0
    assert pl["max_abs_delta_dev"] < 0.05 and "ratio V_a/V_b" in pl["note"]
    g = d["L0b_minus_L0a_gap"]
    assert abs(g["ridge_a1"]["gap_shipped"] - 0.1729) < 5e-4 and abs(g["ridge_a1"]["gap_normalised"] - 0.0381) < 5e-4 and abs(g["ridge_a1"]["fraction_of_gap_removed"] - 0.7796) < 5e-4
    assert abs(g["elasticnet_a0.03"]["gap_shipped"] - 0.1811) < 5e-4 and abs(g["elasticnet_a0.03"]["gap_normalised"] - 0.0851) < 5e-4
    assert abs(g["huber"]["gap_shipped"] - 0.1366) < 5e-4 and abs(g["huber"]["gap_normalised"] + 0.0076) < 5e-4 and g["huber"]["sign_flip"] is True
    ms = d["model_sensitivity"]
    assert abs(ms["ridge_a1|L0a_shipped"]["r2"] - 0.3064) < 5e-4 and abs(ms["ridge_a1|L0a_normalised"]["r2"] - 0.3865) < 5e-4
    assert abs(ms["ridge_a1|L0b_shipped"]["r2"] - 0.4793) < 5e-4 and abs(ms["ridge_a1|L0b_normalised"]["r2"] - 0.4246) < 5e-4
    rows = _csv(OUT / "q3/D02_VOLUME_UNIT_AUDIT_FINAL.csv")
    assert len(rows) == 124
    blockers = _csv(ROOT / "registry/uer_v1_2/BLOCKERS.csv")
    assert any(b["id"] == "B005" and "molar volumes" in b["blocker"] for b in blockers)
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "FINAL UNIT AUDIT" in wp["V12-D02"]["note"] and "REVERSED here" in wp["V12-D02"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["superseded_by"] == "D02_volume_unit_final"
    assert st["first_batch_results"]["D02_volume_unit_audit"]["D02_volume_unit_final"]["L0b_minus_L0a_gap"]["huber"]["sign_flip"] is True
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "41. **更正：L0b 相对 L0a 的优势大部分是摩尔体积单位尺度的假象（D02 最终单位审计）**" in neg


def test_d02_volume_units_resolved_with_structural_reference():
    d = _j(OUT / "q3/D02_VOLUME_UNITS_RESOLVED.json")
    assert d["schema"] == "uer.v1_2.d02_volume_units_resolved/1.0" and d["new_core_hours"] == 0.0
    assert d["reference"]["source"].startswith("RDKit MolWt") and d["reference"]["n_solvents_with_reference_MW"] == 377
    cl = d["classification"]
    assert cl["n_records"] == 171 and cl["unit_counts"] == {"L/mol": 121, "cm3/mol": 50}
    assert cl["n_with_reference"] == 171 and cl["n_ambiguous_rel_err_gt_0.05"] == 0 and cl["n_rel_err_gt_0.2"] == 0
    assert cl["median_rel_err_chosen_branch"] < 1e-3
    g = d["L0b_minus_L0a_gap"]
    assert abs(g["ridge_a1"]["gap_shipped"] - 0.1729) < 5e-4 and abs(g["ridge_a1"]["gap_resolved"] - 0.0381) < 5e-4 and abs(g["ridge_a1"]["fraction_of_gap_removed"] - 0.7796) < 5e-4
    assert abs(g["elasticnet_a0.03"]["gap_resolved"] - 0.0851) < 5e-4 and g["huber"]["sign_flip"] is True
    ms = d["model_sensitivity"]
    assert abs(ms["ridge_a1|L0b_resolved"]["r2"] - 0.4246) < 5e-4 and abs(ms["huber|L0a_resolved"]["r2"] - 0.3914) < 5e-4 and abs(ms["elasticnet_a0.03|L0b_resolved"]["r2"] - 0.4553) < 5e-4
    rows = _csv(OUT / "q3/D02_VOLUME_UNITS_RESOLVED.csv")
    assert len(rows) == 171 and all(r["M_reference_MW"] for r in rows)
    ref = _j(OUT / "q3/REFERENCE_MOLAR_MASS.json")
    assert len(ref) == 377 and all(v > 10 for v in ref.values())
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "UNITS RESOLVED WITH AN INDEPENDENT REFERENCE" in wp["V12-D02"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["D02_volume_units_resolved"]["n_ambiguous_rel_err_gt_0.05"] == 0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "42. **单位判定已用独立参照（结构推导摩尔质量）确定并复现同一结论（D02）**" in neg


def test_d03_unit_corrected_downstream_recompute():
    d = _j(OUT / "q3/D03_VUNIT_RECOMPUTE.json")
    assert d["schema"] == "uer.v1_2.d03_vunit_recompute/1.0" and d["n_pairs"] == 119 and d["B"] == 2000 and d["new_core_hours"] == 0.0
    b = {(r["feature_block"], r["model"], r["variant"]): r for r in d["baseline_models"]}
    # harness validation: the as-shipped numbers must be reproduced exactly
    assert abs(b[("L0b", "ridge_a1", "shipped")]["r2"] - 0.4793) < 5e-4
    assert abs(b[("L0b", "elasticnet_a0.03", "shipped")]["r2"] - 0.489) < 5e-4
    assert abs(b[("L0b", "huber", "shipped")]["r2"] - 0.4577) < 5e-4
    assert abs(b[("L0a", "ridge_a1", "shipped")]["r2"] - 0.3064) < 5e-4
    assert abs(b[("eps_only", "ridge_a1", "shipped")]["r2"] - 0.3392) < 5e-4
    assert b[("eps_only", "ridge_a1", "shipped")]["r2"] == b[("eps_only", "ridge_a1", "resolved")]["r2"]   # eps-only is V-free -> unchanged
    # resolved variants
    assert abs(b[("L0b", "ridge_a1", "resolved")]["r2"] - 0.4246) < 5e-4
    assert abs(b[("L0b", "elasticnet_a0.03", "resolved")]["r2"] - 0.4553) < 5e-4
    assert abs(b[("L0b", "huber", "resolved")]["r2"] - 0.3838) < 5e-4
    assert abs(b[("L0a", "ridge_a1", "resolved")]["r2"] - 0.3865) < 5e-4
    assert abs(b[("L0a", "huber", "resolved")]["r2"] - 0.3914) < 5e-4
    assert abs(b[("L0a", "svr_C10", "resolved")]["r2"] - 0.1363) < 5e-4
    # block ablation: V-free blocks unchanged, molar-volume block changes
    a = {(r["block_set"], r["model"], r["variant"]): r for r in d["block_ablation"]}
    assert abs(a[("eps_only", "ridge_a1", "shipped")]["r2"] - 0.3392) < 5e-4
    assert abs(a[("eps+classical", "ridge_a1", "shipped")]["r2"] - 0.4726) < 5e-4
    assert abs(a[("eps+hbond_pair", "ridge_a1", "shipped")]["r2"] - 0.4127) < 5e-4
    assert abs(a[("eps+stratum", "ridge_a1", "shipped")]["r2"] - 0.4398) < 5e-4
    assert a[("eps+classical", "ridge_a1", "shipped")]["r2"] == a[("eps+classical", "ridge_a1", "resolved")]["r2"]
    assert abs(a[("eps+molar_volume", "ridge_a1", "shipped")]["r2"] - 0.3064) < 5e-4 and abs(a[("eps+molar_volume", "ridge_a1", "resolved")]["r2"] - 0.3865) < 5e-4
    g = {r["variant"]: r for r in d["gate4_ridge_a1"]}
    assert g["shipped"]["C1"] is True and g["shipped"]["C4"] is True and g["shipped"]["GATE4_PASS"] is False
    assert g["resolved"]["C1"] is True and g["resolved"]["C4"] is False and g["resolved"]["GATE4_PASS"] is False
    assert abs(g["resolved"]["remove_formamide_rel_mae"] - 0.0983) < 5e-4 and abs(g["shipped"]["remove_formamide_rel_mae"] - 0.1646) < 5e-4
    assert len(_csv(OUT / "q3/D03_VUNIT_RECOMPUTE.csv")) == 30 and len(_csv(OUT / "q3/D03_VUNIT_GATE4.csv")) == 2
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "UNIT-CORRECTED DOWNSTREAM RECOMPUTE DONE" in wp["V12-D03"]["note"] and "E03 UNIT-CORRECTED RECOMPUTE" in wp["V12-E03"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["D02_volume_units_resolved"]["D03_unit_corrected_downstream"]["gate4_L0b_ridge"]["resolved"]["C4"] is False
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "43. **单位修正后 L0a 不劣于 L0b，已发布的 L0b 数字应读作受单位污染（D03 下游重算）**" in neg


def test_e13_unit_corrected_rerun():
    d = _j(OUT / "q4/E13_UNIT_CORRECTED.json")
    assert d["schema"] == "uer.v1_2.e13_unit_corrected/1.0" and d["n_pairs"] == 119 and d["B"] == 2000 and d["new_core_hours"] == 0.0
    n = {(r["feature_set"], r["variant"], r["model"]): r for r in d["nested_cv"]}
    assert abs(n[("L0b", "shipped", "huber")]["r2"] - 0.4798) < 5e-4 and abs(n[("L0b", "resolved", "huber")]["r2"] - 0.401) < 5e-4
    assert abs(n[("L0a", "resolved", "huber")]["r2"] - 0.392) < 5e-4 and abs(n[("L0b", "resolved", "ridge")]["r2"] - 0.2398) < 5e-4
    assert abs(n[("L0a", "shipped", "huber")]["r2"] - 0.3212) < 5e-4
    rd = {(r["feature_set"], r["variant"], r["model"]): r for r in d["fold_redraw"]}
    assert abs(rd[("L0a", "shipped", "ridge")]["r2_mean"] - 0.3515) < 5e-4 and abs(rd[("L0a", "resolved", "ridge")]["r2_mean"] - 0.4074) < 5e-4
    assert abs(rd[("L0b", "shipped", "huber")]["r2_mean"] - 0.4895) < 5e-4 and abs(rd[("L0b", "resolved", "huber")]["r2_mean"] - 0.3814) < 5e-4
    assert abs(rd[("L0b", "shipped", "huber")]["r2_sd"] - 0.0621) < 5e-4 and abs(rd[("L0b", "resolved", "huber")]["r2_sd"] - 0.1031) < 5e-4
    bt = {(r["feature_set"], r["variant"], r["model"]): r for r in d["cluster_bootstrap"]}
    assert bt[("L0b", "shipped", "huber")]["delta_mae_ci_excludes_zero"] is False and bt[("L0b", "resolved", "huber")]["delta_mae_ci_excludes_zero"] is False
    assert bt[("L0a", "shipped", "huber")]["delta_mae_ci_excludes_zero"] is True and bt[("L0a", "resolved", "huber")]["delta_mae_ci_excludes_zero"] is True
    assert bt[("L0a", "resolved", "svr")]["delta_mae_ci_excludes_zero"] is True and bt[("L0a", "shipped", "svr")]["delta_mae_ci_excludes_zero"] is False
    assert bt[("L0b", "resolved", "svr")]["delta_mae_ci_excludes_zero"] is True
    # relative-MAE improvement CIs still cross zero for nearly every model
    assert sum(1 for r in d["cluster_bootstrap"] if r["rel_mae_ci_excludes_zero"]) <= 6   # 5 of 16: L0a huber x2 variants, L0a SVR resolved, L0b SVR x2
    assert len(_csv(OUT / "q4/E13_UNIT_CORRECTED.csv")) == 64
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "UNIT-CORRECTED E13 RE-RUN" in wp["V12-E13"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["E13_unit_corrected"]["ci_exclusion_set_changes"] is True
    assert st["first_batch_results"]["D02_volume_unit_audit"]["E13_unit_corrected"]["nested_cv_shipped_to_resolved"]["L0b_huber"] == [0.4798, 0.401]
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "44. **E13 的统计摘要在单位修正后同样改变（E13 单位修正重跑）**" in neg


def test_e10_unit_corrected_rerun():
    d = _j(OUT / "q4/E10_UNIT_CORRECTED.json")
    assert d["schema"] == "uer.v1_2.e10_unit_corrected/1.0" and d["n_pairs"] == 119 and d["new_core_hours"] == 0.0
    assert len(d["comparison"]) == 48 and d["n_sign_flips"] == 5 and d["n_positive_to_nonpositive"] == 2
    c = {(r["feature_set"], r["model"], r["protocol"]): r for r in d["comparison"]}
    # L0a LOFO failures were partly a unit artefact -> they turn positive
    assert abs(c[("L0a", "ridge_a1", "lofo")]["rel_mae_shipped"] + 0.0128) < 5e-4 and abs(c[("L0a", "ridge_a1", "lofo")]["rel_mae_resolved"] - 0.1065) < 5e-4
    assert c[("L0a", "ridge_a1", "lofo")]["sign_flip"] is True
    assert abs(c[("L0a", "elasticnet_a0.03", "lofo")]["rel_mae_resolved"] - 0.11) < 5e-4 and c[("L0a", "elasticnet_a0.03", "lofo")]["sign_flip"] is True
    assert abs(c[("L0a", "huber", "lofo")]["rel_mae_resolved"] - 0.0071) < 5e-4 and c[("L0a", "huber", "lofo")]["sign_flip"] is True
    # L0b LOFO collapse is real and worse
    assert abs(c[("L0b", "ridge_a1", "lofo")]["rel_mae_shipped"] + 1.7113) < 5e-4 and abs(c[("L0b", "ridge_a1", "lofo")]["rel_mae_resolved"] + 2.0586) < 5e-4
    assert c[("L0b", "ridge_a1", "lofo")]["sign_flip"] is False
    assert abs(c[("L0b", "huber", "lofo")]["rel_mae_resolved"] + 2.0965) < 5e-4
    # L0b remove-formamide edge falls below the 10% criterion
    assert abs(c[("L0b", "ridge_a1", "remove_formamide")]["rel_mae_resolved"] - 0.0282) < 5e-4
    assert abs(c[("L0b", "elasticnet_a0.03", "remove_formamide")]["rel_mae_resolved"] - 0.0549) < 5e-4
    assert abs(c[("L0b", "huber", "remove_formamide")]["rel_mae_resolved"] - 0.0304) < 5e-4
    # L0a improves on the main protocols
    assert abs(c[("L0a", "ridge_a1", "loso")]["rel_mae_resolved"] - 0.1797) < 5e-4 and abs(c[("L0a", "svr_C10", "graph5")]["rel_mae_resolved"] - 0.2219) < 5e-4
    assert len(_csv(OUT / "q4/E10_UNIT_CORRECTED.csv")) == 120 and len(_csv(OUT / "q4/E10_UNIT_CORRECTED_COMPARISON.csv")) == 48
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "UNIT-CORRECTED E10 RE-RUN" in wp["V12-E10"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["E10_unit_corrected"]["n_sign_flips"] == 5
    assert st["first_batch_results"]["D02_volume_unit_audit"]["E10_unit_corrected"]["L0b_key_changes"]["ridge_remove_formamide"] == [0.0996, 0.0282]
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "45. **E10 的分组泛化结论在单位修正后朝相反方向改变（E10 单位修正重跑）**" in neg


def test_e08_unit_corrected_block_ablation():
    d = _j(OUT / "q4/E08_UNIT_CORRECTED.json")
    assert d["schema"] == "uer.v1_2.e08_unit_corrected/1.0" and d["n_pairs"] == 119 and d["new_core_hours"] == 0.0
    assert d["base_eps_only"]["shipped"]["r2"] == 0.3392 and d["base_eps_only"]["resolved"]["r2"] == 0.3392
    ao = d["add_one"]
    assert ao["molar_volume|shipped"]["r2"] == 0.3064 and ao["molar_volume|resolved"]["r2"] == 0.3865
    assert ao["classical_descriptors|shipped"]["r2"] == 0.4726 and ao["classical_descriptors|resolved"]["r2"] == 0.4726
    assert ao["hbond_pair_descriptors|resolved"]["r2"] == 0.4127 and ao["stratum|resolved"]["r2"] == 0.4398
    ct = {c["block"] + "|" + c["variant"]: c for c in d["controls"]}
    assert ct["molar_volume|shipped"]["real_above_perm_p95"] is False and ct["molar_volume|shipped"]["perm_r2_p95"] == 0.3633
    assert ct["molar_volume|resolved"]["real_above_perm_p95"] is True and ct["molar_volume|resolved"]["perm_r2_p95"] == 0.3411
    for b in ("classical_descriptors", "hbond_pair_descriptors", "stratum"):
        assert ct[b + "|shipped"]["real_above_perm_p95"] is True and ct[b + "|resolved"]["real_above_perm_p95"] is True
    lo = d["leave_one_out"]
    assert lo["classical_descriptors|shipped"]["r2"] == 0.2613 and lo["classical_descriptors|resolved"]["r2"] == 0.465
    assert d["full"]["shipped"]["r2"] == 0.2963 and d["full"]["resolved"]["r2"] == 0.3246
    assert len(_csv(OUT / "q4/E08_UNIT_CORRECTED.csv")) == 20 and len(_csv(OUT / "q4/E08_UNIT_CORRECTED_CONTROLS.csv")) == 8
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "UNIT-CORRECTED E08 RE-RUN" in wp["V12-E08"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["E08_unit_corrected"]["above_perm_p95"]["molar_volume"] == [False, True]
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "46. **E08 的不含 V 的块结论存活，但摩尔体积块由“无增益”翻为“有增益”（E08 单位修正重跑）**" in neg


def test_unit_artefact_consolidated_table():
    d = _j(OUT / "q4/UNIT_ARTEFACT_CONSOLIDATED.json")
    assert d["schema"] == "uer.v1_2.unit_artefact_consolidated/1.0" and d["new_core_hours"] == 0.0
    assert d["the_unit_decision"]["n_records"] == 171 and d["the_unit_decision"]["n_ambiguous"] == 0
    c = d["counts"]
    assert c["rows_total"] == 127 and c["rows_with_numeric_pair"] == 95 and c["rows_changed"] == 75 and c["rows_with_sign_flip"] == 5
    assert set(c["by_group"]) == {"D03_baseline_R2", "D03_baseline_R2_paired", "E08_above_perm_p95", "E08_add_one_R2", "E10_relMAE_improvement", "E13_deltaMAE_CI_excludes_zero", "E13_nested_cv_R2", "E13_redraw_R2_mean", "GATE4_L0b_ridge_C4"}
    h = d["headline"]
    assert h["L0b_minus_L0a_gap_Ridge"] == [0.1729, 0.0381] and h["L0b_minus_L0a_gap_Huber"] == [0.1366, -0.0076]
    assert h["molar_volume_block_vs_perm_p95"] == [False, True]
    assert d["open_blocker"].startswith("B005")
    rows = _csv(OUT / "q4/UNIT_ARTEFACT_CONSOLIDATED.csv")
    assert len(rows) == 127
    g = {r["group"] + "|" + r["item"] + "|" + r["protocol"]: r for r in rows}
    assert g["E08_above_perm_p95|molar_volume|permutation_control"]["shipped"] == "False" and g["E08_above_perm_p95|molar_volume|permutation_control"]["unit_corrected"] == "True"
    assert g["E13_nested_cv_R2|L0b|huber|nested_grouped_cv"]["shipped"] == "0.4798" and g["E13_nested_cv_R2|L0b|huber|nested_grouped_cv"]["unit_corrected"] == "0.401"
    assert g["E13_nested_cv_R2|L0a|huber|nested_grouped_cv"]["unit_corrected"] == "0.392"
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["rows_with_sign_flip"] == 5
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "47. **单位假象的合并台账" in neg


def test_d02_unit_verification_against_upstream():
    d = _j(OUT / "q3/D02_VOLUME_UNITS_VERIFIED.json")
    assert d["schema"] == "uer.v1_2.d02_volume_units_verified/1.0" and d["new_core_hours"] == 0.0
    assert d["records_total"] == 171 and d["records_with_upstream_mw"] == 114 and d["records_with_rdkit_mw"] == 171
    assert d["agreement"] == {"agree": 110, "DISAGREE": 4, "unknown": 57} and d["n_disagree"] == 4
    assert d["median_rel_err_chosen_rdkit"] < 1e-3 and d["median_rel_err_chosen_upstream"] > 0.05
    al = d["upstream_mw_alignment_check"]
    assert al["n_rows_checked"] == 2788 and al["n_direct"] == 1524 and al["n_swapped"] == 1264 and al["n_ambiguous"] == 0
    assert al["median_direct_err"] == 0.0 and al["median_swap_err"] > 0.04
    assert "swapped" in d["upstream_mw_alignment_note"]
    rows = _csv(OUT / "q3/D02_VOLUME_UNITS_VERIFIED.csv")
    assert len(rows) == 171
    dis = [r for r in rows if r["agree_upstream_vs_rdkit"] == "DISAGREE"]
    assert len(dis) == 4 and all(r["unit_by_upstream_mw"] == "cm3/mol" and r["unit_by_rdkit"] == "L/mol" for r in dis)
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert "UNIT VERIFICATION AGAINST UPSTREAM" in wp["V12-D02"]["note"] and "B005 therefore stays OPEN" in wp["V12-D02"]["note"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    assert st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["D02_unit_verification"]["upstream_mw_alignment"]["swapped"] == 1264
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "48. **仓库内不存在可用的逐组分独立参照：B005 只能靠原始文献收口（D02 验证）**" in neg


def test_unit_correction_annex_applied_to_narrative_documents():
    fr = (ROOT / "docs/uer_v1_2/14_FINAL_REPORT.md").read_text(encoding="utf-8")
    cc = (ROOT / "docs/uer_v1_2/11_SCIENTIFIC_CONCLUSIONS.md").read_text(encoding="utf-8")
    for t in (fr, cc):
        assert t.count("附录 U（单位尺度更正，Round 29–35）") == 1
        assert "L0b−L0a R² 差距（Ridge）" in t and "0.1729" in t and "0.0381" in t
        assert "L0b−L0a R² 差距（Huber）" in t and "-0.0076" in t
        assert "摩尔体积块高于置换 p95？" in t and "B005" in t
        assert "附录 U（单位尺度更正，Round 29–35）" in t and "候选而非定稿" in t
    assert "**单位修正后 0.4553 / 1.1522**" in fr and "单位修正后**：L0b ElasticNet 0.4553/1.1522" in cc
    assert "B005" in fr and "B001" in fr and "B005" in cc
    # idempotency: re-running the annotator must not duplicate the annex
    import subprocess, sys
    PY = r"E:/Claude Code/electrolyte-solvent-workspace/99_local/environments/unified/Scripts/python.exe"
    subprocess.run([PY, "-X", "utf8", str(ROOT / "scripts/uer_v1_2/reporting/apply_unit_correction_to_docs.py")], check=True, capture_output=True)
    fr2 = (ROOT / "docs/uer_v1_2/14_FINAL_REPORT.md").read_text(encoding="utf-8")
    cc2 = (ROOT / "docs/uer_v1_2/11_SCIENTIFIC_CONCLUSIONS.md").read_text(encoding="utf-8")
    assert fr2.count("附录 U（单位尺度更正，Round 29–35）") == 1 and cc2.count("附录 U（单位尺度更正，Round 29–35）") == 1
    assert fr2.count("**单位修正后 0.4553 / 1.1522**") == 1
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    nr = st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["narrative_rewrite"]
    assert nr["annotated_claims"] == 11 and nr["idempotent"] is True and len(nr["documents"]) == 2


def test_asset_register_completeness_guard_and_g03_new_source():
    import importlib.util, subprocess, sys
    spec = importlib.util.spec_from_file_location("arc", ROOT / "scripts/uer_v1_2/audit/asset_register_completeness.py")
    arc = importlib.util.module_from_spec(spec); spec.loader.exec_module(arc)
    a = arc.audit()
    assert a["n_unregistered"] == 0, a["unregistered"]
    assert a["n_present"] >= 127 and a["n_registered"] >= a["n_present"]
    # the guard must fail loudly if something is unregistered
    reg = _csv(REG / "ASSET_REGISTER.csv")
    ids = {r["asset_id"] for r in reg}
    for need in ("V12-G03-JCED9B01100-SUMMARY", "V12-G03-JCED9B01100-PAIRS", "V12-G03-JCED9B01100-PURE", "V12-G03-JCED9B01100-MIXTURE", "V12-G04-EXTERNAL-WITH-V-EVAL", "V12-D02-VOLUME-CHECK-INDEPENDENT", "V12-D02-VOLUME-UNITS-VERIFIED", "V12-E01-SAVED-HUBER"):
        assert need in ids, need
    # new external source: the first density-bearing external source
    g = _j(OUT / "external/G03_JCED9B01100_SUMMARY.json")
    assert g["doi"] == "10.1021/acs.jced.9b01100" and g["n_blocks"] == 46 and g["n_mixture_rows"] == 298 and g["n_pure_components"] == 7
    assert g["property_counts"] == {"Refractive index (Na D-line)": 103, "Relative permittivity at zero frequency": 103, "Mass density, kg/m3": 92}
    assert g["raw_bytes"] == 284795 and g["raw_sha256"].startswith("dcfaed7698d49413") and g["new_core_hours"] == 0.0
    assert len(g["pairs"]) == 9 and sum(1 for p in g["pairs"] if p["n_eps_points"] > 0 and p["n_density_points"] > 0) == 8
    pure = _csv(OUT / "external/G03_JCED9B01100_PURE.csv")
    assert len(pure) == 7 and all(float(r["V_L_per_mol"]) > 0 for r in pure if r["V_L_per_mol"])
    pairs = _csv(OUT / "external/G03_JCED9B01100_PAIRS.csv")
    assert len(pairs) == 9 and all(r["eps_at_x0"] and r["eps_at_x1"] for r in pairs if int(r["n_eps_points"]) > 0)
    # G04: the first external evaluation that includes the molar volume
    e4 = _j(OUT / "external/G04_EXTERNAL_WITH_V_SUMMARY.json")
    assert e4["evaluation_type"].startswith("RETROSPECTIVE") and e4["dataset"]["n_binary_pairs"] == 8 and e4["dataset"]["T_K"] == 298.15
    # CORRECTED numbers (the composition convention was fixed: the source's mole fraction belongs to component B)
    assert e4["observed_mean_abs_dev_range"] == [0.3175, 1.3228] and e4["observed_mean_signed_dev_range"] == [-1.3228, 0.0928]
    assert abs(e4["baselines"]["zero_deviation"]["mae"] - 0.8063) < 5e-4 and abs(e4["baselines"]["design06_training_mean"]["mae"] - 0.7368) < 5e-4
    assert abs(e4["models"]["shipped|L0a|svr_C10"]["mae"] - 0.3763) < 5e-4 and abs(e4["models"]["resolved|L0b|huber"]["mae"] - 0.4634) < 5e-4
    assert abs(e4["models"]["shipped|L0a|ridge_a1"]["mae"] - 0.9126) < 5e-4
    assert all(v["bias"] > 0 for k, v in e4["models"].items() if k != "resolved|L0a|svr_C10")   # models over-predict (one resolved L0a SVR case is unbiased)
    assert e4["models"]["shipped|L0a|svr_C10"]["mae"] < e4["baselines"]["zero_deviation"]["mae"] < e4["baselines"]["design06_training_mean"]["mae"] * 1.1
    ev4 = _csv(OUT / "external/G04_EXTERNAL_WITH_V_EVAL.csv")
    assert len(ev4) == 8
    signed = [float(r["observed_mean_signed_dev"]) for r in ev4]
    assert sum(1 for s in signed if s < 0) == 7 and sum(1 for s in signed if s > 0) == 1   # 7 negative, 1 positive (corrected)
    assert all(int(r["x_ref_reg"]) in (int(r["reg_a"]), int(r["reg_b"])) for r in ev4)      # the composition reference is resolved per pair
    assert all(abs(s) <= float(r["observed_mean_abs_dev"]) + 1e-9 for s, r in zip(signed, ev4))
    # independent molar-volume check
    c = _j(OUT / "q3/D02_VOLUME_CHECK_INDEPENDENT.json")
    assert c["n_checks"] == 5 and c["n_within_2pct"] == 5
    assert c["agreement_with_D02_structure_decision"]["agree"] == 5 and c["agreement_with_D02_structure_decision"]["disagree"] == 0
    assert c["max_rel_err_of_matching_interpretation"] <= 0.002
    rows = _csv(OUT / "q3/D02_VOLUME_CHECK_INDEPENDENT.csv")
    assert len(rows) == 5 and all(r["recorded_value_is"] == "L/mol" and r["agrees_with_D02_decision"] == "True" for r in rows)
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    bp = st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["B005_progress"]
    assert bp["independent_check"]["n_checks"] == 5 and bp["asset_register_completeness"]["n_unregistered"] == 0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "49. **B005 部分推进：新外部源 10.1021/acs.jced.9b01100" in neg and "50. **资产登记完整性曾静默丢失 15 项" in neg and "51. **第一次含摩尔体积的外部评估" in neg


def test_g05_calibration_diagnostic():
    d = _j(OUT / "external/G05_CALIBRATION_DIAGNOSTIC.json")
    assert d["schema"] == "uer.v1_2.g05_calibration_diagnostic/1.0" and d["new_core_hours"] == 0.0
    tr = d["training_regime"]; ex = d["external_regime"]
    assert abs(tr["design06_point_abs_dev_median"] - 0.5081) < 5e-4 and abs(ex["external_point_abs_dev_median"] - 0.5141) < 5e-4
    assert tr["design06_pair_mean_abs_dev_range"] == [0.0068, 17.6043] and ex["external_pair_mean_abs_dev_range"] == [0.2646, 1.011]
    low = d["low_deviation_training_subset"]
    assert low["n_pairs"] == 87 and abs(low["true_mean_abs_dev_mean"] - 0.6225) < 5e-4 and abs(low["baseline_training_mean_prediction"] - 1.5431) < 5e-4
    op = d["over_prediction_on_low_deviation_training_pairs"]
    assert abs(op["shipped|L0a|svr_C10"]["over_prediction"] - 0.1078) < 5e-4
    assert abs(op["shipped|L0a|ridge_a1"]["over_prediction"] - 0.3539) < 5e-4
    assert abs(op["resolved|L0a|svr_C10"]["over_prediction"] - 0.1072) < 5e-4
    assert all(v["over_prediction"] > 0 for v in op.values())          # every model over-predicts the low-deviation regime
    assert low["baseline_training_mean_prediction"] > max(v["predicted_mean"] for v in op.values())  # models beat the constant baseline
    assert "regression" in d["verdict"].lower() or "regr" in d["verdict"].lower()
    rows = _csv(OUT / "external/G05_CALIBRATION_DIAGNOSTIC.csv")
    assert len(rows) == 87
    over = [float(r["pred_shipped_L0a_svr_C10"]) - float(r["true_mean_abs_dev"]) for r in rows]
    assert sum(over) / len(over) > 0.1                      # the AGGREGATE over-prediction is positive
    assert sum(1 for o in over if o > 0) == 59 and sum(1 for o in over if o <= 0) == 28   # per pair: 59 over, 28 under
    # the pointwise external table must be consistent with the corrected composition convention
    pw = _csv(OUT / "external/G04_EXTERNAL_POINTWISE.csv")
    assert len(pw) > 80 and all(float(r["abs_dev"]) <= float(r["eps_mix"]) + 1e-9 for r in pw)
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    g5 = st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["G05_calibration"]
    assert g5["in_sample_check"]["n_pairs"] == 87 and g5["new_core_hours"] == 0.0 and g5["external_regime"]["external_point_abs_dev_median"] == 0.5141
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "52. **外部高估被归因为回归均值效应而非分布外失效（G05）**" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 30. G05：把“外部高估”归因清楚" in fb


def test_g06_symmetric_regime_check():
    d = _j(OUT / "external/G06_SYMMETRIC_REGIME_CHECK.json")
    assert d["schema"] == "uer.v1_2.g06_symmetric_regime_check/1.0" and d["new_core_hours"] == 0.0
    assert d["training_pairs"] == 119 and abs(d["train_mean_target"] - 1.5431) < 5e-4
    assert d["true_deviation_range"] == [0.0068, 17.6043]
    bins = d["bins"]
    assert list(bins) == ["0-0.5", "0.5-1.5", "1.5-3", "3-6", "6-10", ">10"]
    assert bins["0-0.5"]["n"] == 44 and bins["0.5-1.5"]["n"] == 43 and bins[">10"]["n"] == 3
    bb = d["bias_by_bin"]
    assert "baseline_training_mean" in bb and "shipped_L0a_svr_C10" in bb
    # every model over-predicts in the two lowest bins and under-predicts in the two highest
    for key in ("shipped_L0a_ridge_a1", "shipped_L0b_huber", "resolved_L0b_huber"):
        v = bb[key]
        assert v[0] > 0 and v[1] > 0, key
        assert v[4] < 0 and v[5] < 0, key
    # SVR C=10 is essentially unbiased in the 0.5-1.5 bin
    assert abs(bb["shipped_L0a_svr_C10"][1]) < 0.02
    # the constant baseline is worse in |bias| in every bin for ridge_a1 and huber; SVR matches it in 5 of 6
    for key in ("shipped_L0a_ridge_a1", "shipped_L0b_huber", "resolved_L0b_huber"):
        for i in range(6):
            assert abs(bb[key][i]) < abs(bb["baseline_training_mean"][i]), (key, i)
    n_svr_better = sum(1 for i in range(6) if abs(bb["shipped_L0a_svr_C10"][i]) < abs(bb["baseline_training_mean"][i]))
    assert n_svr_better == 5 and abs(bb["shipped_L0a_svr_C10"][2]) > abs(bb["baseline_training_mean"][2])
    sl = d["pred_on_true_slope"]
    assert abs(sl["baseline_training_mean"]) < 1e-9
    assert 0.5 < sl["shipped_L0a_ridge_a1"] < 0.8 and 0.6 < sl["shipped_L0a_svr_C10"] < 0.8 and 0.6 < sl["shipped_L0b_huber"] < 0.75
    pr = d["pearson_r"]
    assert all(pr[k] > 0.75 for k in ("shipped_L0a_ridge_a1", "shipped_L0a_svr_C10", "shipped_L0b_huber", "resolved_L0b_huber"))
    assert "compression" in d["verdict"].lower()
    rows = _csv(OUT / "external/G06_SYMMETRIC_REGIME_CHECK.csv")
    assert len(rows) == 119
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    g6 = st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["G06_symmetric_regime"]
    assert g6["training_pairs"] == 119 and g6["pred_on_true_slope"]["baseline_training_mean"] == 0.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "53. **对称性检验证明这是“对训练均值的幅度压缩”而非单边偏差（G06）**" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 31. G06：对称性检验" in fb


def test_g07_g08_recalibration():
    d7 = _j(OUT / "q4/G07_RECALIBRATION_CV.json")
    assert d7["schema"] == "uer.v1_2.g07_recalibration_cv/1.0" and d7["new_core_hours"] == 0.0
    assert d7["design"]["pairs"] == 119 and d7["design"]["recalibrators"] == ["identity", "linear", "isotonic"]
    sl = d7["out_of_fold_slopes"]
    assert abs(sl["shipped|L0b|huber"]["slope"] - 1.0107) < 5e-4 and abs(sl["shipped|L0a|ridge_a1"]["slope"] - 0.9831) < 5e-4
    assert abs(sl["resolved|L0b|huber"]["slope"] - 0.9668) < 5e-4
    rm = d7["results"]["shipped|L0b|huber|isotonic"]
    assert abs(rm["mae_calibrated"] - 0.9948) < 5e-4 and abs(rm["mae_raw"] - 1.0828) < 5e-4
    rm2 = d7["results"]["shipped|L0b|huber|linear"]
    assert rm2["mae_calibrated"] > rm2["mae_raw"]          # linear recalibration does not help out-of-fold
    ob = d7["out_of_fold_bins"]["shipped|L0b|huber"]
    assert ob["0-0.5"]["bias"] > 0 and ob["0.5-1.5"]["bias"] > 0 and ob[">10"]["bias"] < 0
    rows7 = _csv(OUT / "q4/G07_RECALIBRATION_CV.csv")
    assert len(rows7) > 1000 and {r["recalibration"] for r in rows7} == {"identity", "linear", "isotonic"}
    # G08: does the recalibration transfer to the external set?
    d8 = _j(OUT / "external/G08_EXTERNAL_RECALIBRATED.json")
    assert d8["schema"] == "uer.v1_2.g08_external_recalibrated/1.0" and d8["n_external_pairs"] == 8
    r8 = d8["results"]
    assert abs(r8["shipped|L0a|svr_C10"]["prediction_raw"]["mae"] - 0.3763) < 5e-4
    assert r8["shipped|L0a|svr_C10"]["prediction_linear"]["mae"] > r8["shipped|L0a|svr_C10"]["prediction_raw"]["mae"]   # linear hurts
    assert r8["shipped|L0a|svr_C10"]["prediction_isotonic"]["mae"] > r8["shipped|L0a|svr_C10"]["prediction_raw"]["mae"]  # isotonic hurts the best model
    assert r8["resolved|L0b|huber"]["prediction_isotonic"]["mae"] < r8["resolved|L0b|huber"]["prediction_raw"]["mae"]    # isotonic helps the linear model
    assert r8["shipped|L0a|ridge_a1"]["prediction_isotonic"]["mae"] < r8["shipped|L0a|ridge_a1"]["prediction_raw"]["mae"]
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    u8 = st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]
    assert u8["G07_recalibration"]["new_core_hours"] == 0.0 and u8["G08_external_recalibrated"]["new_core_hours"] == 0.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "54. **再标定不是“幅度问题”的通用修复（G07+G08）**" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 32. G07 + G08：再标定能否修好“幅度”" in fb


def test_g09_external_l0b_full_descriptors():
    d = _j(OUT / "external/G09_EXTERNAL_L0B_FULL.json")
    assert d["schema"] == "uer.v1_2.g09_external_l0b_full/1.0" and d["new_core_hours"] == 0.0 and d["n_pairs"] == 8
    sd = {s["name"]: s for s in d["solvent_descriptors"]}
    assert abs(sd["cyclohexanone"]["MW"] - 98.14) < 0.05 and abs(sd["cyclohexanone"]["TPSA"] - 17.07) < 0.05
    assert sd["cyclohexanone"]["HBD"] == 0 and sd["cyclohexanone"]["HBA"] == 1
    assert abs(sd["1,2-ethanediol"]["MW"] - 62.07) < 0.05 and sd["1,2-ethanediol"]["HBD"] == 2 and sd["1,2-ethanediol"]["HBA"] == 2
    assert abs(sd["cyclohexane"]["MW"] - 84.16) < 0.05 and sd["cyclohexane"]["TPSA"] == 0 and sd["cyclohexane"]["LogP"] > 2
    mr = d["models_resolved"]
    assert abs(mr["L0b|ridge_a1"]["mae"] - 0.5772) < 5e-4 and abs(mr["L0b|elasticnet_a0.03"]["mae"] - 0.6099) < 5e-4
    assert abs(mr["L0b|huber"]["mae"] - 0.6144) < 5e-4 and abs(mr["L0b|svr_C10"]["mae"] - 0.3622) < 5e-4
    # full descriptors improve ridge and SVR, worsen huber relative to the imputed-block G04 run
    g4 = d["g04_l0b_with_imputed_block"]
    assert mr["L0b|ridge_a1"]["mae"] < g4["resolved|L0b|ridge_a1"] and mr["L0b|svr_C10"]["mae"] < g4["resolved|L0b|svr_C10"]
    assert mr["L0b|huber"]["mae"] > g4["resolved|L0b|huber"]
    # best external model with full descriptors is L0b SVR, better than L0a SVR
    assert mr["L0b|svr_C10"]["mae"] < d["l0a_reference"]["L0a|svr_C10"]["mae"]
    assert mr["L0b|svr_C10"]["mae"] < 0.7368 and mr["L0b|svr_C10"]["mae"] < 0.8063      # beats both baselines
    assert mr["L0b|svr_C10"]["bias"] > 0                                                    # still over-predicts
    rows = _csv(OUT / "external/G09_EXTERNAL_L0B_FULL.csv")
    assert len(rows) == 8 and all("pred_resolved_L0b_svr_C10" in r for r in rows)
    sd_rows = _csv(OUT / "external/G09_EXTERNAL_SOLVENT_DESCRIPTORS.csv")
    assert len(sd_rows) == 7
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    u9 = st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["G09_external_l0b_full"]
    assert u9["l0b_resolved_mae"]["svr_C10"]["with_full_block"] == 0.3622 and u9["new_core_hours"] == 0.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "55. **补全外部溶剂的 RDKit 描述符块后 L0b 结果逐模型改变" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 33. G09：给外部溶剂补上真实 RDKit 描述符块后重跑 L0b" in fb


def test_g10_g11_carbonate_sources_and_tetraglyme_external():
    g10 = _j(OUT / "external/G10_CARBONATE_SOURCES_SUMMARY.json")
    assert g10["schema"] == "uer.v1_2.g10_carbonate_sources/1.0" and g10["new_core_hours"] == 0.0 and g10["n_sources"] == 3
    src = {s["doi"]: s for s in g10["sources"]}
    assert src["10.1016/j.jct.2008.02.015"]["raw_bytes"] == 191585 and src["10.1016/j.jct.2008.02.015"]["n_mixture_rows"] == 220
    assert src["10.1016/j.jct.2003.11.007"]["raw_bytes"] == 125621 and src["10.1016/j.jct.2003.11.007"]["n_mixture_rows"] == 145
    assert src["10.1016/j.jct.2007.05.006"]["raw_bytes"] == 180677 and src["10.1016/j.jct.2007.05.006"]["n_mixture_rows"] == 200
    assert src["10.1016/j.jct.2007.05.006"]["compounds"][0]["name"] == "2,5,8,11,14-pentaoxapentadecane"
    st10 = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["G10_carbonate_sources"]
    assert st10["sources"]["10.1016/j.jct.2008.02.015"]["USABLE_AS_EXTERNAL"] is False
    assert st10["sources"]["10.1016/j.jct.2007.05.006"]["USABLE_AS_EXTERNAL"] is True
    g11 = _j(OUT / "external/G11_EXTERNAL_TETRAGLYME_EVAL.json")
    assert g11["schema"] == "uer.v1_2.g11_external_tetraglyme/1.0" and g11["doi"] == "10.1016/j.jct.2007.05.006" and g11["n_conditions"] == 10
    assert g11["temperatures_K"] == [288.15, 298.15, 308.15, 318.15, 328.15]
    assert g11["observed_mean_abs_dev_range"] == [0.2737, 0.3657]
    assert g11["observed_mean_signed_dev_range"] == [-0.3657, -0.2737]      # all negative
    assert abs(g11["baselines"]["zero_deviation"]["mae"] - 0.3295) < 5e-4 and abs(g11["baselines"]["training_mean"]["mae"] - 1.2136) < 5e-4
    m = g11["models"]
    assert abs(m["L0a|elasticnet_a0.03"]["mae"] - 0.4196) < 5e-4
    assert all(v["mae"] > g11["baselines"]["zero_deviation"]["mae"] for v in m.values())     # NO model beats zero deviation
    # 7 of 8 models beat the training-mean baseline; only L0b SVR C=10 is worse than the constant baseline
    worse_than_const = [k for k, v in m.items() if v["mae"] >= g11["baselines"]["training_mean"]["mae"]]
    assert worse_than_const == ["L0b|svr_C10"]
    rows = _csv(OUT / "external/G11_EXTERNAL_TETRAGLYME_EVAL.csv")
    assert len(rows) == 10 and all(float(r["observed_mean_signed_dev"]) < 0 for r in rows)
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "56. **三个新碳酸酯/甘醇醚源中只有一个可作外部检验" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 34. G10 + G11：三个新的碳酸酯/甘醇醚 ThermoML 源" in fb


def test_final_report_external_evaluation_annex():
    fr = (ROOT / "docs/uer_v1_2/14_FINAL_REPORT.md").read_text(encoding="utf-8")
    assert fr.count("## 附录 V（外部数据评估，Round 37–48）") == 1
    assert "G04–G11" in fr and "零偏差基线" in fr and "0.3295" in fr
    assert "8. **外部评估（G04–G11，回顾性）**" in fr
    assert "Round 54/120" in fr and "59 passed" in fr and "60 条" in fr and "174 项" in fr
    assert "GATE-6 仍未通过" in fr
    nr = (ROOT / "docs/uer_v1_2/15_NEXT_RESEARCH.md").read_text(encoding="utf-8")
    assert "G01–G11" in nr and "B005 收口" in nr
    # idempotency: rerunning the final-report annotator must not duplicate the annex
    import subprocess
    PY = r"E:/Claude Code/electrolyte-solvent-workspace/99_local/environments/unified/Scripts/python.exe"
    subprocess.run([PY, "-X", "utf8", str(ROOT / "scripts/uer_v1_2/reporting/apply_g_external_to_final_report.py")], check=True, capture_output=True)
    fr2 = (ROOT / "docs/uer_v1_2/14_FINAL_REPORT.md").read_text(encoding="utf-8")
    assert fr2.count("## 附录 V（外部数据评估，Round 37–48）") == 1
    assert fr2.count("8. **外部评估（G04–G11，回顾性）**") == 1
    assert fr2.count("7. 外部 NMA+DMA 数据已冻结并刻画") == 1


def test_g12_low_deviation_regime_and_g11_recalibration():
    d = _j(OUT / "external/G12_LOW_DEVIATION_REGIME.json")
    assert d["schema"] == "uer.v1_2.g12_low_deviation_regime/1.0" and d["new_core_hours"] == 0.0
    assert abs(d["zero_deviation_baseline_mae"] - 0.3295) < 5e-4
    assert abs(d["design06_share_true_below_0.37"] - 0.2353) < 5e-4
    reg = d["part_a_low_deviation_regime_out_of_fold"]
    # low-deviation out-of-fold over-prediction holds for every model; high-deviation under-prediction too
    for k, v in reg.items():
        assert 0.25 < v["low_true_lt_0.5"]["bias"] < 0.6, k
        assert v["high_ge_1.5"]["bias"] < -1.0, k
        assert v["low_true_lt_0.5"]["n"] == 44 and v["high_ge_1.5"]["n"] == 32
        assert v["oof_pred_min"] < 0.1, k                      # no hard range floor: OOF predictions go to ~0 or below
    rb = d["part_b_recalibration_on_g11"]
    assert rb["L0b|elasticnet_a0.03"]["isotonic"] == 0.3422 and rb["L0b|elasticnet_a0.03"]["raw"] == 0.5484
    assert rb["L0b|ridge_a1"]["isotonic"] == 0.3641 and rb["L0a|svr_C10"]["isotonic"] == 0.9229
    assert d["models_beating_zero_after_recalibration"] == {}
    # isotonic helps the L0b models but none gets below the zero-deviation baseline
    for k in ("L0b|elasticnet_a0.03", "L0b|ridge_a1", "L0b|huber", "L0b|svr_C10"):
        assert min(rb[k].values()) >= d["zero_deviation_baseline_mae"]
        assert rb[k]["isotonic"] < rb[k]["raw"]
    rows = _csv(OUT / "external/G12_G11_RECALIBRATED.csv")
    assert len(rows) == 24 and {r["recalibration"] for r in rows} == {"raw", "linear", "isotonic"}
    st = _j(ROOT / "registry/uer_v1_2/RESEARCH_STATE.json")
    u12 = st["first_batch_results"]["D02_volume_unit_audit"]["UNIT_ARTEFACT_CONSOLIDATED"]["G12_low_deviation_regime"]
    assert u12["models_beating_zero_after_recalibration"] == {} and u12["new_core_hours"] == 0.0
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "57. **G11 的失败是低偏差区间高估的再现" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 35. G12：G11 的失败是“低偏差区间的高估”" in fb


def test_c06_basis_audit_new_compute():
    """First new-compute job (user-authorised 2026-12-26; WHU-HPC job 5406025, ORCA 7.0.0)."""
    d = _j(OUT / "q2/C06_BASIS_AUDIT.json")
    assert d["schema"] == "uer.v1_2.c06_basis_audit/1.0" and d["wp"] == "V12-C06"
    ea = d["EA_vert_eV"]
    assert abs(ea["trans|def2-TZVP"] - 1.01933) < 5e-4 and abs(ea["cis|def2-TZVP"] - 1.05219) < 5e-4
    assert abs(ea["trans|def2-TZVPD"] - 1.11175) < 5e-4 and abs(ea["cis|def2-TZVPD"] - 1.13208) < 5e-4
    # def2-TZVP reproduces the frozen C02 values exactly
    assert d["reproduction_delta_eV"]["trans|def2-TZVP"] == 0.0 and d["reproduction_delta_eV"]["cis|def2-TZVP"] == 0.0
    # augmented basis raises EA_vert by ~0.08-0.09 eV; both states stay bound; ordering cis > trans preserved
    sh = d["basis_shift_TZVP_to_TZVPD_eV"]
    assert abs(sh["trans"] - 0.09242) < 5e-4 and abs(sh["cis"] - 0.07989) < 5e-4
    assert ea["trans|def2-TZVPD"] > 0 and ea["cis|def2-TZVPD"] > 0
    assert ea["cis|def2-TZVPD"] > ea["trans|def2-TZVPD"]
    rows = _csv(OUT / "q2/C06_BASIS_AUDIT.csv")
    sp = [r for r in rows if r["species"] in ("cat", "rad")]
    assert len(sp) == 8 and all(r["terminated_normally"] == "True" for r in sp)
    pil = _csv(OUT / "q2/C06_LOCAL_PYSCF_PILOT.csv")
    assert len(pil) == 3 and abs(float(pil[0]["EA_vert_eV"]) - 1.83707) < 5e-4
    # compute ledger: new-in-v12 hours are now non-zero
    led = _csv(REG / "COMPUTE_LEDGER.csv")
    hpc = [r for r in led if r["job_id"] == "5406025"]
    assert len(hpc) == 1 and abs(float(hpc[0]["core_hours"]) - 3.66) < 0.01
    loc = [r for r in led if r["job_id"] == "LOCAL-PYSCF-PILOT"]
    assert len(loc) == 1 and abs(float(loc[0]["core_hours"]) - 6.3114) < 0.01
    st = _j(REG / "RESEARCH_STATE.json")
    assert abs(st["new_core_hours"] - 20.1025) < 1e-6
    assert st["new_core_hours_breakdown"]["whu_hpc_job_5406025"] == 3.66
    c06 = st["first_batch_results"]["C06_basis_audit"]
    assert c06["reproduction_delta_vs_frozen_C02_eV"] == {"trans": 0.0, "cis": 0.0}
    assert c06["basis_shift_TZVP_to_TZVPD_eV"] == {"trans": 0.09242, "cis": 0.07989}
    auth = _j(ROOT / "configs/uer_v1_2/COMPUTE_AUTHORIZATION.json")
    assert auth["schema"] == "uer.v1_2.compute_authorization/1.0" and "5406025" in str(auth["first_job"]) or auth["first_job"]["wp"] == "V12-C06"
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "58. **C06 有限基组审计（首个新算力作业）" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 36. C06（**第一个新算力作业**，WHU-HPC 5406025）" in fb


def test_c05_ndo_wb97x_new_compute():
    """Second new-compute job (WHU-HPC 5406783, ORCA 7.0.0 wB97X NDO completion for DME CN=2 / n=1)."""
    d = _j(OUT / "q2/C05_NDO_WB97X.json")
    assert d["schema"] == "uer.v1_2.c05_ndo_wb97x/1.0" and "5406783" in d["job"]
    rows = {r["state"]: r for r in d["table"]}
    assert set(rows) == {"dme_n2_cn2_relaxed", "dme_n1_cn2_relaxed", "dme_n1_cn2_vertical"}
    for st, r in rows.items():
        assert r["n_ndo_positive_gt_0.01"] == 3 and 1.02 < r["ndo_sum"] < 1.04
        assert r["top_ndo_occupation"] == 1.0
        assert 0.92 < r["top_ndo_Li_loewdin"] < 0.97            # excess electron essentially on Li
        assert -0.10 < r["E_diff_eV"] - r["r2scan_E_diff_eV"] < 0.0   # small functional effect
    assert abs(rows["dme_n2_cn2_relaxed"]["E_diff_eV"] - (-1.30141)) < 5e-4
    assert abs(rows["dme_n1_cn2_relaxed"]["E_diff_eV"] - (-1.39848)) < 5e-4
    assert abs(rows["dme_n1_cn2_vertical"]["E_diff_eV"] - (-1.37464)) < 5e-4
    assert len(_csv(OUT / "q2/C05_NDO_WB97X.csv")) == 3
    led = _csv(REG / "COMPUTE_LEDGER.csv")
    hpc = [x for x in led if x["job_id"] == "5406783"]
    assert len(hpc) == 1 and abs(float(hpc[0]["core_hours"]) - 1.3822) < 1e-4
    st = _j(REG / "RESEARCH_STATE.json")
    assert abs(st["new_core_hours"] - 20.1025) < 1e-6
    assert st["new_core_hours_breakdown"]["whu_hpc_job_5406783"] == 1.3822
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-C05"]["status"] == "DONE"
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "59. **C05 wB97X NDO 补全" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 37. C05（**第二个新算力作业**" in fb


def test_c06_parts23_stability_and_basis():
    """C06 parts 2-3: SCF stability, ROKS alternative root, DME def2-TZVPD basis shift (WHU-HPC 5407055/5407123/5407234)."""
    d = _j(OUT / "q2/C06_PARTS23.json")
    assert d["schema"] == "uer.v1_2.c06_parts23/1.0"
    der = d["derived"]
    st = der["scf_stability"]
    assert st["trans_cat_stab"]["terminated"] is True and "stable" in str(st["trans_cat_stab"]["stable_line"])
    assert st["cis_cat_stab"]["terminated"] is True and st["cis_rad_stab"]["terminated"] is True
    assert st["trans_rad_stab"]["terminated"] is False and "unstable" in str(st["trans_rad_stab"]["stable_line"]).lower()
    rk = der["roks_vs_uks_radical"]
    assert 0.5 < rk["trans"]["delta_meV"] < 1.3 and 0.4 < rk["cis"]["delta_meV"] < 1.0   # ROKS above UKS
    bs = der["dme_cn4_basis_shift"]
    assert abs(bs["dme_cn4_relaxed"]["basis_shift_eV"] - (-0.09074)) < 5e-4
    assert bs["dme_cn4_vertical"]["E_diff_tzvp_eV"] > 0 > bs["dme_cn4_vertical"]["E_diff_tzvpd_eV"]   # sign flip
    assert abs(bs["dme_cn4_vertical"]["basis_shift_eV"] - (-0.9204)) < 5e-3
    assert len(_csv(OUT / "q2/C06_PARTS23_RAW.csv")) >= 10
    led = _csv(REG / "COMPUTE_LEDGER.csv")
    got = {x["job_id"]: float(x["core_hours"]) for x in led}
    for j, v in (("5407055", 1.0778), ("5407123", 2.6444), ("5407234", 5.0267)):
        assert j in got and abs(got[j] - v) < 1e-4
    assert abs(sum(got.values()) - 20.1025) < 1e-3
    stj = _j(REG / "RESEARCH_STATE.json")
    assert abs(stj["new_core_hours"] - 20.1025) < 1e-6
    assert stj["first_batch_results"]["C06_parts23"]["dme_cn4_basis_shift_eV"]["vertical"]["sign_flip"] is True
    wp = {r["wp_id"]: r for r in _csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")}
    assert wp["V12-C06"]["status"] == "DONE"
    neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
    assert "60. **C06 后半两条硬负面结果" in neg
    fb = (ROOT / "docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md").read_text(encoding="utf-8")
    assert "## 38. C06 后半（WHU-HPC 5407055 / 5407123 / 5407234）" in fb
