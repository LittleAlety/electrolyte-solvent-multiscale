"""CFM10 radical Opt+AnFreq: frequency-verified minima, adiabatic EA, and honest limits."""
from __future__ import annotations
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
H = 27.211386245988


def _d():
    return json.loads((EV / "CFM10_RADICAL_OPT_RESULTS.json").read_text(encoding="utf-8"))


def _E(job):
    t = (RES / job / "job.out").read_text(encoding="utf-8", errors="replace")
    return float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)[-1])


def test_cfm10_radical_opt_minima_are_frequency_verified():
    d = _d()
    assert d["status"]["trans"] == "RADICAL_MINIMUM_VERIFIED"
    assert d["status"]["cis"] == "RADICAL_MINIMUM_VERIFIED"
    for tag in ("trans", "cis"):
        r = d["cases"][tag]["radical_opt"]
        assert r["terminated_normally"] and r["opt_converged"]
        assert r["n_vibrational_modes"] == 57
        assert r["n_imaginary_below_minus_0.5"] == 0
        assert r["imaginary_modes_cm-1"] == []
        assert r["frequency_verified"] is True
        assert r["lowest_five_real_cm-1"][0] > 0
        assert abs(_E(d["cases"][tag]["jobs"]["radical_opt"]) - r["E_Eh"]) < 1e-9


def test_cfm10_adiabatic_ea_and_relaxation_reverses_order():
    d = _d()
    t = d["cases"]["trans"]; c = d["cases"]["cis"]
    assert abs(t["EA_vertical_eV"] - 0.9394) < 5e-4
    assert abs(c["EA_vertical_eV"] - 1.0651) < 5e-4
    assert abs(t["EA_adiabatic_electronic_eV"] - 1.6845) < 5e-4
    assert abs(c["EA_adiabatic_electronic_eV"] - 1.2866) < 5e-4
    assert abs(t["relaxation_gain_eV"] - 0.7451) < 5e-4
    assert abs(c["relaxation_gain_eV"] - 0.2215) < 5e-4
    # cation: cis lower by 0.0270 eV; relaxed radical: trans lower by 0.3710 eV -> order reversed
    Ecis = _E("cfm10_ec2_cis_cation_opt"); Etrans = _E("cfm10_ec2_trans_cation_opt")
    assert (Ecis - Etrans) * H < 0
    assert d["radical_relaxed_cis_minus_trans_eV"] > 0.37
    assert (Ecis - Etrans) * H < 0 < d["radical_relaxed_cis_minus_trans_eV"]


def test_cfm10_final_coordination_is_cn2_for_both():
    d = _d()
    for tag in ("trans", "cis"):
        g = d["cases"][tag]["radical_final_geometry"]
        assert g["CN_Li_O_le_2.3A"] == 2
        assert len(g["Li_O_contacts_A"]) == 2
        assert all(1.5 < x < 2.3 for x in g["Li_O_contacts_A"])


def test_cfm10_declares_zpe_ea_not_estimable():
    d = _d()
    assert "NOT_ESTIMABLE" in d["note"]
    camp = json.loads((EV / "CFM10_EC2_CAMPAIGN.json").read_text(encoding="utf-8"))
    assert "NOT_ESTIMABLE" in camp["analysis_status"]
    # once the relaxed real-space density exists the EC2 status is resolved (no longer provisional)
    if "relaxed_density_results" not in camp:
        assert "provisional" in camp["analysis_status"].lower()
