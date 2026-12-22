"""CFM08 stage 3: wB97X-D4/def2-TZVP radical geometry optimization for the CN=4 two-bidentate DME state."""
from __future__ import annotations
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"


def _d():
    return json.loads((EV / "CFM08_STAGE3_WB97X_RADICAL_OPT.json").read_text(encoding="utf-8"))


def test_cfm08_wb97x_radical_opt_converged_cn4():
    d = _d()
    assert "COMPLETED" in d["status"]
    r = d["results"]
    assert r["opt_converged"] is True and r["terminated_normally"] is True
    assert r["n_opt_cycles"] == 27
    assert abs(r["E_radical_opt_Eh"] + 625.745371643794) < 1e-9
    assert abs(r["S2_last"] - 0.750131) < 1e-5
    assert r["final_geometry_CN_Li_O_le_2.3A"] == 4
    assert min(r["final_Li_O_distances_A"]) > 2.0 and max(r["final_Li_O_distances_A"]) < 2.3
    assert all(x > 2.0 for x in r["cation_Li_O_distances_A"]) is False  # cation Li-O ~1.94 A


def test_cfm08_wb97x_adiabatic_ea_positive_and_close_to_r2scan():
    d = _d()
    r = d["results"]
    assert abs(r["EA_adiabatic_electronic_eV"] - 0.6015) < 5e-4
    assert abs(r["EA_vertical_eV"] + 0.0408) < 5e-4
    assert abs(r["relaxation_gain_eV"] - 0.6423) < 5e-4
    c = d["comparison_to_r2SCAN"]
    assert abs(c["wb97x_tzvp_adiabatic_EA_eV"] - c["r2scan_adiabatic_EA_eV"]) < 0.05
    assert c["wb97x_tzvp_vertical_EA_eV"] < 0 < c["r2scan_vertical_EA_eV"]
    assert c["r2scan_relaxed_Li_O_A"] == [2.051, 2.060, 2.097, 2.102]


def test_cfm08_wb97x_atomic_populations_and_unfinished_items_declared():
    d = _d()
    pop = d["results"]["atomic_spin_populations_relaxed_geometry"]
    assert abs(pop["mulliken_li_spin"] - 1.096351) < 1e-5
    assert abs(pop["loewdin_li_spin"] - 0.888606) < 1e-5
    # the real-space density was added later (job 5298169); when present it must be Li-centred compact
    if "real_space_density" in d:
        rs = d["real_space_density"]
        assert rs["verdict"] == "LI_CENTERED_COMPACT"
        assert rs["voronoi_li_fraction"] > 0.4 and rs["rms_radius_A"] < 3.0
    # the frequency verification was added later (job 5298796)
    if "frequency" in d:
        f = d["frequency"]
        assert f["terminated_normally"] is True and f["frequency_verified"] is True
        assert f["n_vibrational_modes"] == 93 and f["n_imaginary_below_minus_0.5"] == 0
        assert f["lowest_five_real_cm-1"][0] > 36.0
        assert abs(f["ZPE_Eh"] - 0.29017932) < 1e-8
        assert abs(f["H_Eh"] + 625.43615608) < 1e-8
        assert abs(f["G_Eh"] + 625.49966056) < 1e-8
        assert "FREQUENCY-VERIFIED MINIMUM" in d["results"]["status"]
    else:
        assert "NO frequency verification" in d["results"]["status"]
    # raw output consistency
    t = (RES / "cfm08_cn4v_wb97x_radical_opt/job.out").read_text(encoding="utf-8", errors="replace")
    assert "TERMINATED NORMALLY" in t and "THE OPTIMIZATION HAS CONVERGED" in t
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    assert abs(float(e[-1]) - d["results"]["E_radical_opt_Eh"]) < 1e-9
