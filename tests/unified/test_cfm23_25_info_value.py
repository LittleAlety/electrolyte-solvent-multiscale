"""CFM23-25: L2/L3/L4 incremental information value status - coverage counts and NOT_ESTIMABLE flags."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _d():
    return json.loads((EV / "CFM23_25_INFO_VALUE_STATUS.json").read_text(encoding="utf-8"))


def test_cfm23_25_coverage_counts():
    d = _d()
    assert d["target_panel"]["n_systems"] == 100
    lv = {r["level"]: r for r in d["levels"]}
    assert lv["L0"]["status"] == "AVAILABLE" and lv["L0"]["n_panel_systems_with_features"] == 100
    assert lv["L2"]["n_trimer_parent_clusters"] == 24
    assert lv["L2"]["n_trimer_parents_converged"] == 16
    assert lv["L2"]["n_trimer_dirs_with_energy"] == 144
    assert len(lv["L2"]["trimer_pairs"]) == 4
    assert lv["L3"]["n_panel_systems_with_features"] == 6
    assert abs(lv["L3"]["coverage_fraction"] - 0.06) < 1e-9
    md = d["md_coverage_by_solvent"]
    assert md["acetonitrile"]["in_panel"] is False and md["dmso"]["in_panel"] is True
    assert md["water"]["has_pure_MD_dielectric_summary"] is False


def test_cfm23_25_no_model_gain_claimed():
    d = _d()
    lv = {r["level"]: r for r in d["levels"]}
    for k in ("L1", "L2", "L3"):
        assert "NOT_ESTIMABLE" in lv[k]["status"]
        assert lv[k]["n_panel_systems_with_features"] == 0 or k == "L3"
    assert lv["L4"]["status"] == "NOT_APPLICABLE_ON_FROZEN_PANEL"
    text = d["conclusion"].lower()
    assert "no model was fitted" in text and "not_estimable" in text
    assert "not evidence that collective" in text
