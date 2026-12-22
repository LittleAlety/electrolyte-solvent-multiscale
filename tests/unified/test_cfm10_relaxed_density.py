"""CFM10 relaxed EC2 radical real-space density (jobs 5293167/5293168):
the lower-energy relaxed minimum is ligand-centred; the Li-centred minimum is metastable."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _d():
    return json.loads((EV / "CFM10_RELAXED_DENSITY.json").read_text(encoding="utf-8"))


def test_cfm10_relaxed_trans_is_ligand_centred():
    d = _d()
    t = d["cases"]["trans"]
    assert t["exists"] and t["terminated_normally"]
    m = t["spin_density_100"]
    assert abs(m["integral"] - 1.000108) < 1e-5
    assert abs(m["voronoi_li_fraction"] - 0.014236) < 1e-4
    assert abs(m["rms_radius_A"] - 3.289679) < 1e-3
    assert abs(m["fraction_within_2A"] - 0.135063) < 1e-4
    assert abs(m["fraction_beyond_4A"] - 0.128696) < 1e-4
    p = t["atomic_spin_populations"]
    assert abs(p["mulliken"]["spin_li"] - 0.031498) < 1e-5
    assert abs(p["loewdin"]["spin_li"] - 0.032937) < 1e-5
    assert p["loewdin"]["spin_solvent"] > 0.96
    assert d["verdicts"]["trans"]["decision"] == "NOT_LI_CENTERED"


def test_cfm10_relaxed_cis_is_li_centred_compact_but_higher():
    d = _d()
    c = d["cases"]["cis"]
    m = c["spin_density_100"]
    assert abs(m["integral"] - 0.993744) < 1e-5
    assert abs(m["voronoi_li_fraction"] - 0.801807) < 1e-4
    assert abs(m["rms_radius_A"] - 2.485404) < 1e-3
    assert abs(m["fraction_within_2A"] - 0.427058) < 1e-4
    assert abs(m["fraction_beyond_4A"] - 0.055052) < 1e-4
    p = c["atomic_spin_populations"]
    assert abs(p["mulliken"]["spin_li"] - 1.012005) < 1e-5
    assert abs(p["loewdin"]["spin_li"] - 0.946297) < 1e-5
    assert d["verdicts"]["cis"]["decision"] == "LI_CENTERED_COMPACT"
    # trans-derived relaxed radical is lower in energy by 0.371 eV (from CFM10_RADICAL_OPT_RESULTS.json)
    opt = json.loads((EV / "CFM10_RADICAL_OPT_RESULTS.json").read_text(encoding="utf-8"))
    assert opt["radical_relaxed_cis_minus_trans_eV"] > 0.37
    assert "NOT Li-centred" in d["summary"]["key_consequence"] or "not Li-centred" in d["summary"]["key_consequence"]


def test_cfm10_vertical_populations_were_misleading():
    d = _d()
    # vertical Loewdin Li is >0.8 while the relaxed trans minimum has ~0.03 on Li
    assert d["vertical_reference"]["trans"]["loewdin_li"] > 0.8
    assert d["cases"]["trans"]["atomic_spin_populations"]["loewdin"]["spin_li"] < 0.1
    assert "misleading" in d["summary"]["key_consequence"].lower()
