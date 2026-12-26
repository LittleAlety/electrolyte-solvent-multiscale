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
    assert len(deps) == 153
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
    assert len(rows) >= 18
    for r in rows:
        p = ROOT / r["path"]
        assert p.exists(), r["path"]
        assert rg.sha256_file(p) == r["sha256"], r["asset_id"]
    st = _j(REG / "RESEARCH_STATE.json")
    assert st["wp_counts"]["total"] == 80 and st["wp_counts"]["DONE"] == 6 and st["wp_counts"]["IN_PROGRESS"] == 4 and st["wp_counts"]["PARTIAL"] == 1
    assert st["new_core_hours"] == 0.0 and st["overall_scientific_status"]["overall_scientific_closeout"] == "NOT_ACCEPTED"
    assert st["overall_scientific_status"]["MPIST"] == "NOT_IDENTIFIABLE"
    assert st["first_batch_results"]["C02_four_point_cycle_eV"]["DME_n2_CN4"]["EA_vert"] == -0.04079
