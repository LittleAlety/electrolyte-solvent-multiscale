"""CFM08/CFM09 relaxed-radical real-space spin densities (jobs 5298168, 5298169):
wB97X-relaxed CN=4 radical and CFM09 A DME-ejected [Li(DME)2]*+DME radical are both Li-centred compact."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _d():
    return json.loads((EV / "CFM_RELAXED_RADICAL_DENSITIES.json").read_text(encoding="utf-8"))


def test_cfm08_wb97x_relaxed_cn4_real_space_is_li_centred_compact():
    d = _d()
    c = d["cases"]["CFM08_wB97X_relaxed_CN4"]
    assert c["exists"] and c["terminated_normally"]
    assert c["method"] == "wB97X-D4/def2-TZVP"
    s = c["spin_density"]
    assert abs(s["integral"] - 0.999620) < 1e-5
    assert abs(s["voronoi_li_fraction"] - 0.500826) < 1e-4
    assert abs(s["rms_radius_A"] - 2.660124) < 1e-3
    assert abs(s["fraction_within_2A"] - 0.326634) < 1e-4
    assert abs(s["fraction_beyond_4A"] - 0.063300) < 1e-4
    p = c["atomic_spin_populations"]
    assert abs(p["mulliken"]["spin_li"] - 1.096345) < 1e-5
    assert abs(p["loewdin"]["spin_li"] - 0.888602) < 1e-5
    assert c["verdict"] == "LI_CENTERED_COMPACT"
    # contrasts with the vertical wB97X reference (diffuse)
    assert c["references"]["vertical_wb97x_cation_geom"]["voronoi_li"] < 0.05
    assert c["references"]["vertical_wb97x_cation_geom"]["rms_A"] > 3.2
    latest = json.loads((EV / "CFM08_STAGE3_WB97X_RADICAL_OPT.json").read_text(encoding="utf-8"))
    assert abs(latest["real_space_density"]["voronoi_li_fraction"] - 0.500826) < 1e-6
    if "frequency" in latest:
        assert latest["frequency"]["frequency_verified"] is True
        assert "FREQUENCY-VERIFIED MINIMUM" in latest["results"]["status"]
    else:
        assert "NO frequency verification" in latest["results"]["status"]


def test_cfm09_A_relaxed_radical_real_space_matches_n2_cn4_relaxed():
    d = _d()
    c = d["cases"]["CFM09_A_relaxed_radical_r2SCAN"]
    assert c["exists"] and c["terminated_normally"]
    s = c["spin_density"]
    assert abs(s["integral"] - 1.000444) < 1e-5
    assert abs(s["voronoi_li_fraction"] - 0.373626) < 1e-4
    assert abs(s["rms_radius_A"] - 2.866879) < 1e-3
    assert abs(s["fraction_within_2A"] - 0.278975) < 1e-4
    assert abs(s["fraction_beyond_4A"] - 0.104915) < 1e-4
    p = c["atomic_spin_populations"]
    assert abs(p["mulliken"]["spin_li"] - 1.12045) < 1e-5
    assert abs(p["loewdin"]["spin_li"] - 0.829337) < 1e-5
    assert c["verdict"] == "LI_CENTERED_COMPACT"
    ref = c["references"]["r2scan_ref_relaxed_n2_CN4"]
    assert abs(s["voronoi_li_fraction"] - ref["voronoi_li"]) < 0.02
    assert abs(s["rms_radius_A"] - ref["rms_A"]) < 0.05
    assert abs(p["loewdin"]["spin_li"] - ref["loewdin_li"]) < 0.01
