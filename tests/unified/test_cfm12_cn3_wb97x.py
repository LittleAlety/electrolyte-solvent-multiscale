"""CFM12: wB97X-D4/def2-TZVP/SMD characterisation of the n=2 CN=3 (bidentate+monodentate DME) reduced state,
and the CN=4 ZPE-corrected adiabatic EA at the same level (cation AnFreq 5301372)."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _d():
    return json.loads((EV / "CFM12_CN3_WB97X_RESULTS.json").read_text(encoding="utf-8"))


def test_cfm12_cn3_radical_opt_and_density():
    d = _d()
    c = d["cases"]["CN3_from_r2SCAN_geometry"]
    o = c["radical_opt"]
    assert o["opt_converged"] and o["terminated_normally"] and o["n_opt_cycles"] == 10
    assert abs(o["E_Eh"] + 625.740141193703) < 1e-9
    assert o["final_geometry"]["CN_Li_O_le_2.3A"] == 3
    assert o["final_geometry"]["Li_O_sorted_A"] == [2.009, 2.016, 2.019, 4.651]
    assert abs(o["relative_to_wb97x_CN4_relaxed_radical_eV"] - 0.1423) < 5e-4
    rd = c["radical_density"]
    assert rd["terminated_normally"] and rd["verdict"] == "LI_CENTERED_COMPACT"
    s = rd["spin_density"]
    assert abs(s["voronoi_li_fraction"] - 0.542940) < 1e-4 and abs(s["rms_radius_A"] - 2.515931) < 1e-3
    assert abs(s["fraction_within_2A"] - 0.385665) < 1e-4 and abs(s["fraction_beyond_4A"] - 0.045694) < 1e-4
    p = rd["atomic_spin_populations"]
    assert abs(p["mulliken"]["spin_li"] - 1.064268) < 1e-5 and abs(p["loewdin"]["spin_li"] - 0.890020) < 1e-5


def test_cfm12_cn3_frequency_verified_minimum():
    r = _d()["cases"]["CN3_from_r2SCAN_geometry"]["radical_freq"]
    assert r["terminated_normally"] and r["frequency_verified"] is True
    assert r["n_vibrational_modes"] == 93 and r["n_imaginary_below_minus_0.5"] == 0
    assert r["lowest_five_real_cm-1"][0] == 13.46
    assert abs(r["ZPE_Eh"] - 0.28930366) < 1e-8
    assert abs(r["H_Eh"] + 625.43138535) < 1e-8 and abs(r["G_Eh"] + 625.49614152) < 1e-8


def test_cfm12_cation_opt_and_adiabatic_ea():
    d = _d()
    cat = d["cation"]["CN3_cation_opt"]
    assert cat["opt_converged"] and cat["terminated_normally"] and cat["n_opt_cycles"] == 37
    assert abs(cat["E_Eh"] + 625.705252822806) < 1e-9
    assert cat["final_geometry"]["CN_Li_O_le_2.3A"] == 3
    der = d["derived"]
    ea = (cat["E_Eh"] - d["cases"]["CN3_from_r2SCAN_geometry"]["radical_opt"]["E_Eh"]) * 27.211386245988
    assert abs(ea - 0.9494) < 5e-4 and abs(der["CN3_EA_adiabatic_electronic_eV"] - ea) < 5e-4
    assert abs(der["CN3_relaxation_gain_eV"] - 0.2059) < 5e-4
    assert "NOT_ESTIMABLE" in der["CN3_ZPE_corrected_EA"]


def test_cn4_cation_freq_gives_zpe_corrected_ea_at_wb97x():
    d = _d()
    cf = d["cation"]["CN4_cation_freq"]
    assert cf["terminated_normally"] and cf["n_vibrational_modes"] == 93 and cf["n_imaginary_below_minus_0.5"] == 0
    assert abs(cf["ZPE_Eh"] - 0.29071485) < 1e-8
    assert abs(cf["H_Eh"] + 625.41364637) < 1e-8 and abs(cf["G_Eh"] + 625.47616386) < 1e-8
    der = d["derived"]
    assert abs(der["CN4_EA_adiabatic_electronic_wB97X_eV"] - 0.6015) < 5e-4
    # RCI01: EA_ZPE = EA_elec + (ZPE_cat - ZPE_rad) = 0.6015 + 0.0146 = +0.6161 eV (was wrongly 0.5869)
    assert abs(der["CN4_EA_adiabatic_ZPE_corrected_eV"] - 0.6161) < 5e-4
    assert abs(der["CN4_delta_ZPE_cation_minus_radical_eV"] - 0.0146) < 5e-4
    assert der["CN4_EA_adiabatic_ZPE_corrected_eV"] > der["CN4_EA_adiabatic_electronic_wB97X_eV"]
    assert abs(der["CN4_H_EA_eV"] - 0.6125) < 5e-4 and abs(der["CN4_G_EA_eV"] - 0.6394) < 5e-4
    s3 = json.loads((EV / "CFM08_STAGE3_WB97X_RADICAL_OPT.json").read_text(encoding="utf-8"))
    assert s3["zpe_corrected_ea"]["status"].startswith("ESTIMABLE")
    assert abs(s3["zpe_corrected_ea"]["value_eV"] - 0.6161) < 5e-4
    assert abs(s3["zpe_corrected_ea"]["delta_ZPE_eV"] - 0.0146) < 5e-4
