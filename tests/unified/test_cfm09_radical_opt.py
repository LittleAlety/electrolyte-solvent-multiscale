"""CFM09 n=3 [Li(DME)3] radical Opt+AnFreq results: B (CN=6) frequency-verified minimum,
A (CN=5-derived, DME ejected -> [Li(DME)2]* CN=4 + free DME) Opt valid but AnFreq crashed."""
from __future__ import annotations
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"


def _d():
    return json.loads((EV / "CFM09_RADICAL_OPT_RESULTS.json").read_text(encoding="utf-8"))


def test_cfm09_B_is_frequency_verified_minimum_cn6():
    d = _d()
    assert d["status"]["B_from_CN6"] == "RADICAL_MINIMUM_VERIFIED"
    r = d["cases"]["B_from_CN6"]["radical_opt"]
    assert r["terminated_normally"] is True and r["opt_converged"] is True
    assert r["n_vibrational_modes"] == 141
    assert r["n_imaginary_below_minus_0.5"] == 0
    assert r["imaginary_modes_cm-1"] == []
    assert r["lowest_five_real_cm-1"][0] > 19.0
    assert abs(r["ZPE_Eh"] - 0.42248521) < 1e-8
    assert abs(r["H_Eh"] + 933.43668991) < 1e-8
    assert abs(r["G_Eh"] + 933.51959201) < 1e-8
    assert r["frequency_verified"] is True
    g = d["cases"]["B_from_CN6"]["radical_final_geometry"]
    assert g["CN_Li_O_le_2.3A"] == 6 and g["n_ligands_bound"] == 3
    assert all(f["bound_to_Li"] for f in g["ligands"])
    assert abs(d["cases"]["B_from_CN6"]["EA_adiabatic_electronic_eV"] + 0.1717) < 5e-4
    assert abs(d["cases"]["B_from_CN6"]["EA_vertical_eV"] + 0.1959) < 5e-4


def test_cfm09_A_dme_ejected_opt_valid_but_freq_not_verified():
    d = _d()
    assert d["status"]["A_from_CN5"].startswith("INCOMPLETE_OR_NOT_VERIFIED")
    r = d["cases"]["A_from_CN5"]["radical_opt"]
    assert r["opt_converged"] is True and r["terminated_normally"] is False
    assert r["frequency_verified"] is None
    assert r["frequency_status"] == "NO_VIBRATIONAL_FREQUENCIES_BLOCK_FOUND"
    g = d["cases"]["A_from_CN5"]["radical_final_geometry"]
    assert g["CN_Li_O_le_2.3A"] == 4 and g["n_ligands_bound"] == 2
    assert g["ligands"][2]["bound_to_Li"] is False
    assert min(g["ligands"][2]["O_Li_A"]) > 5.0
    assert abs(d["cases"]["A_from_CN5"]["EA_adiabatic_electronic_eV"] - 0.4748) < 5e-4
    txt = (RES / "cfm09_dme3_2bi1mono_radical_opt/job.out").read_text(encoding="utf-8", errors="replace")
    assert "TERMINATED NORMALLY" not in txt
    assert "SCF RESPONSE" in txt or "error termination" in txt.lower()


def test_cfm09_A_structure_is_lower_than_B_and_channel_is_dissociative():
    d = _d()
    assert d["radical_relaxed_A_minus_B_eV"] < -0.43
    assert "DISSOCIATIVE" in d["reading"].upper()
    txt = (RES / "cfm09_dme3_3bi_radical_opt/job.out").read_text(encoding="utf-8", errors="replace")
    assert "TERMINATED NORMALLY" in txt
    assert "VIBRATIONAL FREQUENCIES" in txt
