"""CFM30 parts 2-3: independent Mulliken/Loewdin population audit and geometry-provenance audit
(including the n=1 vertical/relaxed mislabeling corrigendum)."""
from __future__ import annotations
import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"


def _pop():
    return json.loads((EV / "CFM30_POPULATION_AUDIT.json").read_text(encoding="utf-8"))


def _geo():
    return json.loads((EV / "CFM30_GEOMETRY_PROVENANCE.json").read_text(encoding="utf-8"))


def test_cfm30_population_values_reproduced():
    d = _pop()
    s = d["summary"]
    assert s["n_states"] == 9 and s["n_with_reported"] == 8
    assert s["max_abs_diff_mulliken"] <= 1e-4 and s["max_abs_diff_loewdin"] <= 1e-4
    assert s["all_spin_total_within_0.02_of_1"] is True
    for r in d["rows"]:
        assert abs(r["mulliken"]["spin_total"] - 1.0) < 0.02
        assert abs(r["loewdin"]["spin_total"] - 1.0) < 0.02
        assert abs(r["mulliken"]["spin_li"] + r["mulliken"]["spin_solvent"] - r["mulliken"]["spin_total"]) < 1e-4


def test_cfm30_population_identifies_n1_states_and_saddle():
    d = _pop()
    by = {r["job"]: r for r in d["rows"]}
    # vertical n=1 radical SP vs relaxed radical Opt are different wavefunctions
    assert abs(by["ea19_dme_bidentate_radical_sp"]["mulliken"]["spin_li"] - 0.991278) < 1e-5
    assert abs(by["ea19_dme_bidentate_radical_sp"]["loewdin"]["spin_li"] - 0.935413) < 1e-5
    assert abs(by["ea19_dme_bidentate_radical_opt"]["mulliken"]["spin_li"] - 0.993042) < 1e-5
    # the cfm04 n=1 density job reproduces the RELAXED radical populations, not the vertical ones
    cfm = by["cfm04_n1cn2_radical_dens"]
    assert abs(cfm["mulliken"]["spin_li"] - by["ea19_dme_bidentate_radical_opt"]["mulliken"]["spin_li"]) < 1e-5
    assert abs(cfm["mulliken"]["spin_li"] - by["ea19_dme_bidentate_radical_sp"]["mulliken"]["spin_li"]) > 1e-3
    # saddle state populations newly tabulated
    sad = by["cfm03_cn2_radical_opt"]
    assert abs(sad["mulliken"]["spin_li"] - 1.0278) < 1e-3 and abs(sad["loewdin"]["spin_li"] - 0.9124) < 1e-3
    assert sad["reported"]["mulliken_spin_li"] is None


def test_cfm30_geometry_provenance_n1_mislabel_and_n2_correct():
    g = _geo()
    rows = {r["job"]: r for r in g["density_jobs"]}
    # n=1 radical cubes are RELAXED geometry
    for j in ("cfm04_n1cn2_radical_dens", "cfm05_conv_n1cn2_radical_d150"):
        r = rows[j]
        assert "relaxed" in r["best_match"]
        assert r["best_rmsd_A"] < 1e-6
        assert "radical_opt" in r["moinp"]
    assert "cation_opt" in rows["cfm04_n1cn2_cation_dens"]["best_match"]
    # n=2 vertical radical cubes are CATION geometry
    for j in ("cfm04_cn4_radical_dens", "cfm04_cn3_radical_dens", "cfm05_conv_cn4_radical_d150"):
        r = rows[j]
        assert "cation_opt" in r["best_match"] and r["best_rmsd_A"] < 1e-6
        assert "radical_sp" in r["moinp"]
    # relaxed CN4 cube is RELAXED geometry
    assert "relaxed" in rows["cfm05_cn4_radical_at_redgeom"]["best_match"]
    # SOMO sources
    s = {r["job"]: r for r in g["somo_jobs"]}
    assert "radical_opt" in s["cfm06_somo_n1cn2"]["gbw_source"]
    assert "radical_sp" in s["cfm06_somo_cn4v"]["gbw_source"]
    assert "radical_sp" in s["cfm06_somo_cn3v"]["gbw_source"]
    assert "radical_opt" in s["cfm06_somo_cn4r"]["gbw_source"]
    # n=1 vertical vs adiabatic EA
    ea = g["n1_EA_vertical_vs_adiabatic"]
    assert abs(ea["EA_vertical_eV"] - 1.3253) < 1e-4 and abs(ea["EA_adiabatic_eV"] - 1.3341) < 1e-4
    assert ea["EA_adiabatic_eV"] > ea["EA_vertical_eV"]
    assert "RELAXED" in g["findings"]["n1_radical_density_geometry"]


def test_cfm30_corrected_tables_reflect_relaxed_n1():
    with (DOCS / "SPIN_DENSITY_INTEGRATION.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n1 = [r for r in rows if r["state_key"] == "n1_CN2_vertical"]
    assert len(n1) == 1
    assert "relaxed" in n1[0]["geometry"].lower() and "wrong" in n1[0]["geometry"].lower()
    with (DOCS / "ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv").open(encoding="utf-8", newline="") as f:
        x = {r["state_key"]: r for r in csv.DictReader(f)}
    assert abs(float(x["n1_CN2_vertical"]["A_mulliken_spin_li"]) - 0.9930) < 1e-6
    assert abs(float(x["n1_CN2_vertical"]["B_loewdin_spin_li"]) - 0.9391) < 1e-6
    # n=2 rows unchanged
    assert abs(float(x["n2_CN4_vertical"]["A_mulliken_spin_li"]) - 1.1987) < 1e-6
    assert abs(float(x["n2_CN4_vertical"]["D_realspace_voronoi_li"]) - 0.0207) < 1e-6
