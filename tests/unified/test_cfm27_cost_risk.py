"""CFM27 cost/risk Pareto: internal consistency checks against the real session ledger.

These tests only check arithmetic and the declared decision logic; they do not certify
the analyst-assigned risk coverage as a measurement.
"""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _load():
    return json.loads((EV / "CFM27_COST_RISK_PARETO.json").read_text(encoding="utf-8"))


def test_cfm27_costs_reconcile_with_ledger():
    out = _load()
    ledger = json.loads((EV / "U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    snap = out["ledger_snapshot"]
    assert abs(sum(j["core_hours"] for j in ledger["jobs"]) - ledger["total_core_hours_this_session"]) < 0.02
    assert abs(snap["total_core_h"] - ledger["total_core_hours_this_session"]) < 1e-9
    assert snap["n_jobs"] == len(ledger["jobs"])
    cfm_rows = [r for r in out["cost_by_work_package"] if r["n_jobs"] > 0]
    assert abs(sum(r["core_h"] for r in cfm_rows) - snap["cfm_phase_core_h"]) < 0.011
    assert abs(snap["pre_cfm_core_h"] + snap["cfm_phase_core_h"] - snap["total_core_h"]) < 0.011
    assert snap["cfm_phase_core_h"] < snap["pre_cfm_core_h"]


def test_cfm27_zero_compute_wps_have_no_jobs_and_no_cost():
    out = _load()
    for r in out["cost_by_work_package"]:
        if r["n_jobs"] == 0:
            assert r["core_h"] == 0.0 and r["n_completed"] == 0 and r["n_failed_or_cancelled"] == 0


def test_cfm27_waste_is_only_failed_or_cancelled_jobs():
    out = _load()
    waste = out["ledger_snapshot"]["cfm_waste_jobs"]
    assert waste, "expected recorded failed/cancelled CFM jobs"
    for j in waste:
        assert j["state"].startswith(("CANCELLED", "FAILED"))
        assert not j["state"].startswith("CANCELLED_TIMEOUT_AT_FREQ")
        assert j["name"].startswith("cfm")
    assert abs(sum(j["core_hours"] for j in waste) - out["ledger_snapshot"]["cfm_waste_core_h"]) < 1e-3


def test_cfm27_options_costs_ordered_and_risks_exist():
    out = _load()
    ids = {r["id"] for r in out["open_residual_risks"]}
    for o in out["options"]:
        assert 0.0 <= o["cost_low"] <= o["cost_high"]
        assert set(o["addresses"]) <= ids
    covered = set()
    for o in out["options"]:
        covered |= set(o["addresses"])
    assert covered == ids, "every open risk must map to at least one option"


def test_cfm27_portfolios_form_a_strictly_increasing_staircase():
    out = _load()
    ports = out["pareto_portfolios_orca_core_h_axis"]
    assert all(p["pareto_non_dominated"] for p in ports)
    for a, b in zip(ports, ports[1:]):
        assert b["cost_low"] >= a["cost_high"]
        assert b["n_risks_addressed"] == a["n_risks_addressed"] + 1
        assert set(a["risks"]) < set(b["risks"])
    # zero-cost option O3 must be part of every portfolio
    assert all("O3" in p["members"] for p in ports)
    # every portfolio must state what it does NOT cover
    all_ids = {r["id"] for r in out["open_residual_risks"]}
    for p in ports:
        assert set(p["risks"]) | set(p["risks_not_addressed"]) == all_ids


def test_cfm27_declares_ordinal_caveat():
    out = _load()
    text = " ".join(out["caveats"]).lower()
    assert "not a probability" in text
    assert "analyst-assigned" in text or "ordinal" in text
