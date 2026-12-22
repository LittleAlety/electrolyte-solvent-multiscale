"""Redo of the TRUE vertical n=1 CN=2 bidentate reduced state (jobs 5286294 / 5286295):
spin density, SOMO and same-grid Delta-rho metrics from the new cubes."""
from __future__ import annotations
import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"


def _d():
    return json.loads((EV / "CFM_N1_VERTICAL_REDO.json").read_text(encoding="utf-8"))


def test_n1_vertical_redo_spin_and_somo():
    d = _d()
    sp = d["spin_density_vertical_100"]
    assert abs(sp["integral"] - 0.998291) < 1e-5
    assert abs(sp["voronoi_li_fraction"] - 0.757635) < 1e-4
    assert abs(sp["rms_radius_A"] - 2.41125) < 1e-3
    assert abs(sp["fraction_within_2A"] - 0.453207) < 1e-4
    assert abs(sp["fraction_beyond_4A"] - 0.04414) < 1e-4
    mo = d["somo_vertical_150"]
    assert abs(mo["integral"] - 0.999993) < 1e-5
    assert abs(mo["voronoi_li_fraction"] - 0.683485) < 1e-4
    assert abs(mo["rms_radius_A"] - 2.13990) < 1e-3
    assert abs(mo["fraction_within_2A"] - 0.525662) < 1e-4
    assert abs(mo["fraction_beyond_4A"] - 0.010004) < 1e-4
    assert abs(mo["participation_ratio"] - 307.39) < 0.1


def test_n1_vertical_is_cation_geometry_and_stays_compact():
    d = _d()
    g = d["geometry_check"]
    assert g["cube_atom_coords_vs_cation_opt_max_abs_A"] < 1e-5
    assert g["cube_atom_coords_vs_relaxed_radical_opt_max_abs_A"] > 0.04
    dv = d["vertical_minus_relaxed"]
    # vertical vs relaxed differences are small: same compact class, ordering unchanged
    assert abs(dv["spin"]["voronoi_li_fraction"]) < 0.02
    assert abs(dv["spin"]["rms_radius_A"]) < 0.02
    assert abs(dv["somo"]["voronoi_li_fraction"]) < 0.02
    assert abs(dv["somo"]["rms_radius_A"]) < 0.01
    assert d["spin_density_vertical_100"]["voronoi_li_fraction"] > 0.7


def test_n1_vertical_delta_rho_now_estimable_same_grid():
    d = _d()
    dr = d["delta_rho_attempt"]
    assert dr["same_grid"] is True and dr["status"] == "ESTIMABLE_SAME_GRID"
    assert dr["max_origin_diff_bohr"] == 0.0 and dr["max_voxel_vector_diff_bohr"] == 0.0
    assert abs(dr["drho_integral"] - 0.9983937) < 1e-5
    assert abs(dr["drho_error"] + 0.0016063) < 1e-5
    assert abs(dr["positive_electrons"] - 1.03859) < 1e-4
    assert abs(dr["negative_electrons"] + 0.040198) < 1e-4
    assert abs(dr["voronoi_li_fraction_signed"] - 0.75050) < 1e-3
    assert abs(dr["fraction_within_2A"] - 0.42694) < 1e-3
    assert abs(dr["fraction_beyond_4A"] - 0.06287) < 1e-3


def test_tables_contain_true_vertical_row_and_keep_refused_relaxed_row():
    with (DOCS / "SPIN_DENSITY_INTEGRATION.csv").open(encoding="utf-8", newline="") as f:
        spin = {r["state_key"]: r for r in csv.DictReader(f)}
    assert "n1_CN2_vertical_true" in spin and "n1_CN2_vertical" in spin
    t = spin["n1_CN2_vertical_true"]
    assert abs(float(t["spin_voronoi_li_fraction"]) - 0.7576) < 1e-4
    assert abs(float(t["spin_rms_radius_A"]) - 2.411) < 1e-3
    with (DOCS / "ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv").open(encoding="utf-8", newline="") as f:
        dr = {r["state_key"]: r for r in csv.DictReader(f)}
    assert dr["n1_CN2_vertical"]["cation_radical_grid_identical"] == "False"
    assert dr["n1_CN2_vertical"]["drho_integral_electrons"] == ""
    assert dr["n1_CN2_vertical_true"]["cation_radical_grid_identical"] == "True"
    assert abs(float(dr["n1_CN2_vertical_true"]["drho_integral_electrons"]) - 0.99839) < 1e-5
    with (DOCS / "SOMO_SPATIAL_METRICS.csv").open(encoding="utf-8", newline="") as f:
        so = {r["state_key"]: r for r in csv.DictReader(f)}
    assert abs(float(so["n1_CN2_vertical_true"]["voronoi_li_fraction"]) - 0.6835) < 1e-4
    assert abs(float(so["n1_CN2_vertical"]["voronoi_li_fraction"]) - 0.6983) < 1e-4
    with (DOCS / "ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv").open(encoding="utf-8", newline="") as f:
        cv = {r["state_key"]: r for r in csv.DictReader(f)}
    assert cv["n1_CN2_vertical_true"]["verdict"] == "LI_CENTERED_COMPACT"
    assert cv["n2_CN4_vertical"]["verdict"] == "DIFFUSE_PARTITION_DEPENDENT"
