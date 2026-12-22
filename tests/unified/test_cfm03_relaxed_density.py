"""CFM03 real-space density of the frequency-verified n=2 CN=2 minimum (cube job 5292367),
including the geometry-provenance guard against the input-geometry cube (5292168)."""
from __future__ import annotations
import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"


def _d():
    return json.loads((EV / "CFM03_CN2_RELAXED_DENSITY.json").read_text(encoding="utf-8"))


def test_cfm03_final_geometry_density_metrics():
    d = _d()
    assert d["job"]["name"] == "cfm03_cn2_final_dens"
    sp = d["spin_density_100"]
    assert abs(sp["integral"] - 0.999529) < 1e-5
    assert abs(sp["voronoi_li_fraction"] - 0.656258) < 1e-4
    assert abs(sp["rms_radius_A"] - 2.464542) < 1e-3
    assert abs(sp["fraction_within_2A"] - 0.434243) < 1e-4
    assert abs(sp["fraction_beyond_4A"] - 0.050176) < 1e-4
    pops = d["atomic_spin_populations"]
    assert abs(pops["mulliken"]["spin_li"] - 1.027785) < 1e-5
    assert abs(pops["loewdin"]["spin_li"] - 0.912413) < 1e-5
    assert abs(pops["mulliken"]["spin_total"] - 1.0) < 1e-5
    assert abs(pops["loewdin"]["spin_total"] - 1.0) < 1e-5


def test_cfm03_population_block_geometry_guard():
    d = _d()
    cc = d["population_cross_check"]
    # the cube must match the CONVERGED-geometry block, not the input-geometry block
    assert abs(cc["agreement_MOREAD_vs_opt_final_block"]["mulliken_spin_li"]) < 1e-5
    assert abs(cc["agreement_MOREAD_vs_opt_final_block"]["loewdin_spin_li"]) < 1e-5
    assert abs(cc["agreement_MOREAD_vs_opt_first_block"]["mulliken_spin_li"]) > 0.05
    assert abs(cc["radical_opt_final_block"]["loewdin"]["spin_li"] - 0.91241) < 1e-5
    assert abs(cc["radical_opt_first_block_at_input_geometry"]["loewdin"]["spin_li"] - 0.756349) < 1e-5
    assert "geometry_provenance_warning" in d


def test_cfm03_delta_rho_refused_without_cation_cube():
    d = _d()
    assert d["delta_rho"]["status"] == "CATION_CUBE_MISSING"
    with (DOCS / "ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv").open(encoding="utf-8", newline="") as f:
        rows = {r["state_key"]: r for r in csv.DictReader(f)}
    r = rows["n2_CN2_relaxed"]
    assert r["cation_radical_grid_identical"] == "False"
    assert r["drho_integral_electrons"] == ""


def test_cfm03_tables_include_verified_minimum_state():
    with (DOCS / "SPIN_DENSITY_INTEGRATION.csv").open(encoding="utf-8", newline="") as f:
        spin = {r["state_key"]: r for r in csv.DictReader(f)}
    assert "n2_CN2_relaxed" in spin
    assert abs(float(spin["n2_CN2_relaxed"]["spin_voronoi_li_fraction"]) - 0.6563) < 1e-4
    assert abs(float(spin["n2_CN2_relaxed"]["spin_rms_radius_A"]) - 2.465) < 1e-3
    with (DOCS / "ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv").open(encoding="utf-8", newline="") as f:
        cv = {r["state_key"]: r for r in csv.DictReader(f)}
    assert cv["n2_CN2_relaxed"]["verdict"] == "LI_CENTERED_COMPACT"
    assert abs(float(cv["n2_CN2_relaxed"]["B_loewdin_spin_li"]) - 0.9124) < 1e-4
    # the previously published n=1 relaxed row must keep its corrected label
    assert "relaxed" in spin["n1_CN2_vertical"]["geometry"].lower()
