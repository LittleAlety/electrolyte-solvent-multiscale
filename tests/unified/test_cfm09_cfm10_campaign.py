"""CFM09 ([Li(DME)3]+) and CFM10 ([Li(EC)2]+) campaign evidence: consistency of recorded
cation / radical vertical-SP results with the raw ORCA outputs on disk."""
from __future__ import annotations
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
H = 27.211386245988


def _j(n):
    return json.loads((EV / n).read_text(encoding="utf-8"))


def _E(job):
    t = (RES / job / "job.out").read_text(encoding="utf-8", errors="replace")
    return float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)[-1])


def test_cfm09_cation_minima_and_radical_sp():
    d = _j("CFM09_DME3_CAMPAIGN.json")
    r = d["cation_results"]
    assert r["A_2bi1mono_5285814"]["CN_from_final_geometry_Li_O_le_2.3A"] == 5
    assert r["B_3bi_5285815"]["CN_from_final_geometry_Li_O_le_2.3A"] == 6
    assert r["A_2bi1mono_5285814"]["ligand_motifs"] == ["bidentate", "bidentate", "monodentate"]
    assert r["B_3bi_5285815"]["ligand_motifs"] == ["bidentate", "bidentate", "bidentate"]
    assert abs(r["relative_electronic_energy_eV"]["B_minus_A"] + 0.2086) < 1e-3
    EA = _E("cfm09_dme3_2bi1mono_cation_opt"); EB = _E("cfm09_dme3_3bi_cation_opt")
    assert abs(EA - r["A_2bi1mono_5285814"]["E_cation_Eh"]) < 1e-9
    assert abs(EB - r["B_3bi_5285815"]["E_cation_Eh"]) < 1e-9
    s = d["radical_vertical_SP_results"]
    for key, cat, job in (("A_CN5_5287844", EA, "cfm09_dme3_2bi1mono_radical_sp"), ("B_CN6_5287845", EB, "cfm09_dme3_3bi_radical_sp")):
        row = s[key]
        er = _E(job)
        assert abs(er - row["E_radical_Eh"]) < 1e-9
        ea = (cat - er) * H
        assert abs(ea - row["EA_vertical_eV"]) < 5e-4
        assert row["EA_vertical_eV"] < 0.0  # vertical attachment unfavorable for both n=3 minima
        assert row["loewdin_li_spin"] < 0.55 and row["loewdin_solvent_spin"] > 0.45
        assert row["mulliken_li_spin"] > 1.5  # pathological Mulliken value, disagrees with Loewdin
        assert abs(row["mulliken_spin_total"] - 1.0) < 1e-4 and abs(row["loewdin_spin_total"] - 1.0) < 1e-4
    assert d["radical_vertical_SP_results"]["A_CN5_5287844"]["EA_vertical_eV"] > s["B_CN6_5287845"]["EA_vertical_eV"]


def test_cfm10_ec2_cations_and_both_radical_sps():
    d = _j("CFM10_EC2_CAMPAIGN.json")
    r = d["results_so_far"]
    for key, job in (("cation_trans_5285919", "cfm10_ec2_trans_cation_opt"), ("cation_cis_5286227", "cfm10_ec2_cis_cation_opt")):
        row = r[key]
        assert row["CN"] == 2 and row["ligand_motifs"] == ["monodentate", "monodentate"]
        assert abs(_E(job) - row["E_cation_Eh"]) < 1e-9
    assert abs(r["cation_cis_minus_trans_eV"] + 0.0270) < 1e-3
    assert r["cation_trans_5285919"]["O_Li_O_angle_deg"] > 170
    assert r["cation_cis_5286227"]["O_Li_O_angle_deg"] < 150
    for key, job, catkey in (("radical_vertical_SP_trans_5286237", "cfm10_ec2_trans_radical_sp", "cation_trans_5285919"),
                             ("radical_vertical_SP_cis_5287849", "cfm10_ec2_cis_radical_sp", "cation_cis_5286227")):
        row = r[key]; cat = r[catkey]["E_cation_Eh"]
        er = _E(job)
        assert abs(er - row["E_radical_Eh"]) < 1e-9
        assert abs((cat - er) * H - row["EA_vertical_eV"]) < 5e-4
        assert row["EA_vertical_eV"] > 0.9
        assert row["loewdin_li_spin"] > 0.8 and row["mulliken_li_spin"] > 1.0
    assert r["radical_vertical_SP_cis_5287849"]["EA_vertical_eV"] > r["radical_vertical_SP_trans_5286237"]["EA_vertical_eV"]
    # provisional status must be explicit
    assert "PROVISIONAL" in d["analysis_status"].upper() or "PROVISIONAL" in d["results_so_far"]["comparison_trans_vs_cis_vertical"]["note"].upper()


def test_cfm09_cfm10_stab_results_recorded_honestly():
    d9 = _j("CFM09_DME3_CAMPAIGN.json")
    assert d9["stab_results"]["B_CN6_5288053"]["terminated_normally"] is True
    assert d9["stab_results"]["B_CN6_5288053"]["wavefunction_stable"] is True
    assert d9["stab_results"]["B_CN6_5288053"]["lowest_stability_eigenvalue"] == 0.03379
    # A crashed numerically despite sacct COMPLETED -> must not be recorded as stable/unstable
    a = d9["stab_results"]["A_CN5_5288052"]
    assert a["terminated_normally"] is False and a["wavefunction_stable"] is None
    assert "error code -5" in a["failure"]
    assert d9["jobs"]["5288052"]["counted_as_waste"] is True
    assert d9["jobs"]["5288052"]["sacct_state"] == "COMPLETED"
    d10 = _j("CFM10_EC2_CAMPAIGN.json")
    for k in ("trans_5288155", "cis_5288054"):
        assert d10["stab_results"][k]["terminated_normally"] is True
        assert d10["stab_results"][k]["wavefunction_stable"] is True
        assert d10["stab_results"][k]["lowest_stability_eigenvalue"] > 0
    # the EC2 radical Opt jobs finished later; status may be RUNNING (at write time) or COMPLETED
    assert d10["jobs"]["5288241"]["status"] in ("RUNNING", "COMPLETED")
    assert d10["jobs"]["5288244"]["status"] in ("RUNNING", "COMPLETED")

