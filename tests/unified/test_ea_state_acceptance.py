"""EA13 counterfactual tests for the dynamic reduced-Li-complex acceptance logic.

Ten scenarios that must never produce a unified Li-centred scientific acceptance claim.
"""
from __future__ import annotations

import copy
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts" / "uer_v1.1"
sys.path.insert(0, str(SCRIPTS))

import ea_state_acceptance as acc  # noqa: E402


def base_rec(solvent="acetonitrile"):
    """A fully eligible Li-centred record (all gates explicitly pass)."""
    return {
        "solvent": solvent,
        "cation": {"job_terminated": True, "scf_converged": True, "geometry_converged": True, "E_Eh": -100.0},
        "radical": {"job_terminated": True, "scf_converged": True, "geometry_converged": None,
                    "frequency_verified": True, "stable": True, "E_Eh": -100.05, "S2_last": 0.7501,
                    "mulliken_spin_li": 0.995, "mulliken_spin_solvent": 0.005, "mulliken_sum_spin": 1.0,
                    "mulliken_charge_li": -0.05, "loewdin_spin_li": 0.98, "loewdin_spin_solvent": 0.02,
                    "loewdin_sum_spin": 1.0},
        "geometry_match": {"match": True, "max_displacement_A": 0.0, "hash_a": "h", "hash_b": "h"},
        "EA_eV": 1.36, "reference_ok": True,
    }


def solvent_rec(solvent):
    r = base_rec(solvent)
    r["radical"].update({"mulliken_spin_li": 0.01, "mulliken_spin_solvent": 0.99, "loewdin_spin_li": 0.02, "loewdin_spin_solvent": 0.98})
    return r


def four(recs):
    return [acc.assess_record(r, ) for r in recs]


def test_base_record_is_accepted():
    a = acc.assess_record(base_rec())
    assert a["electron_localization"] == "LI_CENTERED"
    assert a["target_state_eligible"] is True
    assert a["scientific_verdict"] == "LI_CENTERED_ACCEPTED"


def test_counterfactual_1_electron_on_solvent_for_all_four():
    assessed = four([solvent_rec(s) for s in ("acetonitrile", "dme", "ec", "dmc")])
    assert all(a["electron_localization"] == "SOLVENT_CENTERED" for a in assessed)
    agg = acc.aggregate_verdict(assessed)
    assert agg["scientific_conclusion"] == "UNIFIED_SOLVENT_CENTERED_ACCEPTED"
    assert "LI_CENTERED" not in agg["scientific_conclusion"]


def test_counterfactual_2_two_li_two_solvent():
    recs = [base_rec("acetonitrile"), base_rec("dme"), solvent_rec("ec"), solvent_rec("dmc")]
    agg = acc.aggregate_verdict(four(recs))
    assert agg["scientific_conclusion"].startswith("HETEROGENEOUS")
    assert "PROVISIONAL_UNIFIED_LI" not in agg["scientific_conclusion"]
    assert "ACCEPTED" not in agg["scientific_conclusion"]


def test_counterfactual_3_spin_populations_missing():
    r = base_rec()
    r["radical"].update({"mulliken_spin_li": None, "mulliken_spin_solvent": None, "mulliken_sum_spin": None, "loewdin_spin_li": None, "loewdin_spin_solvent": None, "loewdin_sum_spin": None})
    a = acc.assess_record(r)
    assert a["population_available"] is False
    assert a["electron_localization"] == "UNRESOLVED"
    assert a["target_state_eligible"] is False
    agg = acc.aggregate_verdict([a] * 4)
    assert agg["scientific_conclusion"].startswith("UNRESOLVED")
    assert "LI_CENTERED" not in agg["scientific_conclusion"]


def test_counterfactual_4_mulliken_loewdin_conflict():
    r = base_rec()
    r["radical"].update({"loewdin_spin_li": 0.05, "loewdin_spin_solvent": 0.95})
    a = acc.assess_record(r)
    assert a["population_diagnostics"]["method_conflict"] is True
    assert a["electron_localization"] == "UNRESOLVED"
    assert a["scientific_verdict"] == "UNRESOLVED_METHOD_CONFLICT"
    agg = acc.aggregate_verdict([a] * 4)
    assert "CONFLICT" in agg["scientific_conclusion"]
    assert "LI_CENTERED" not in agg["scientific_conclusion"]


def test_counterfactual_5_total_spin_not_conserved():
    r = base_rec()
    r["radical"]["mulliken_sum_spin"] = 1.25
    a = acc.assess_record(r)
    assert a["population_diagnostics"]["spin_conserved"] is False
    assert a["spin_purity"] is False
    assert a["electron_localization"] == "UNRESOLVED"
    agg = acc.aggregate_verdict([a] * 4)
    assert "TOTAL_SPIN_NOT_CONSERVED" in agg["scientific_conclusion"]
    assert "UNIFIED_LI_CENTERED_ACCEPTED" != agg["scientific_conclusion"]


def test_counterfactual_6_scf_converged_but_stab_failed():
    r = base_rec()
    r["radical"]["stable"] = False
    a = acc.assess_record(r)
    assert a["scf_converged"] is True
    assert a["wavefunction_stable"] is False
    assert a["target_state_eligible"] is False
    assert "STAB_UNSTABLE" in a["scientific_verdict"]
    agg = acc.aggregate_verdict([a] * 4)
    assert agg["scientific_conclusion"].startswith("PROVISIONAL_")
    assert "wavefunction_stable" in agg["scientific_conclusion"]
    assert "ACCEPTED" not in agg["scientific_conclusion"]


def test_counterfactual_7_geometry_mismatch():
    r = base_rec()
    r["geometry_match"] = {"match": False, "max_displacement_A": 0.05, "hash_a": "a", "hash_b": "b"}
    a = acc.assess_record(r)
    assert a["scientific_verdict"] == "UNRESOLVED_GEOMETRY_MISMATCH"
    assert a["target_state_eligible"] is False
    agg = acc.aggregate_verdict([a] * 4)
    assert agg["scientific_conclusion"] == "UNRESOLVED_GEOMETRY_MISMATCH"


def test_counterfactual_8_ea_sign_inversion():
    r = base_rec()
    r["EA_eV"] = -1.36
    a = acc.assess_record(r)
    assert a["ea_sign_ok"] is False
    assert a["target_state_eligible"] is False
    assert "EA_SIGN_INVERSION" in a["scientific_verdict"]
    agg = acc.aggregate_verdict([a] * 4)
    assert agg["scientific_conclusion"].startswith("PROVISIONAL_")
    assert "ea_sign_ok" in agg["scientific_conclusion"]
    assert "ACCEPTED" not in agg["scientific_conclusion"]


def test_counterfactual_9_bare_reference_version_change(tmp_path):
    p = tmp_path / "bare.json"
    p.write_text('{"version": 1}', encoding="utf-8")
    wrong = "0" * 64
    st = acc.reference_status(p, wrong)
    assert st["ok"] is False
    assert st["reason"] == "REFERENCE_VERSION_CHANGED"
    good = hashlib.sha256(p.read_bytes()).hexdigest()
    assert acc.reference_status(p, good)["ok"] is True
    agg = acc.aggregate_verdict(four([base_rec()] * 4), reference_ok=False)
    assert agg["scientific_conclusion"] == "REFERENCE_VERSION_MISMATCH_BLOCKED"


def test_counterfactual_10_only_three_jobs_succeed():
    recs = [base_rec("acetonitrile"), base_rec("dme"), base_rec("ec")]
    agg = acc.aggregate_verdict(four(recs))
    assert agg["scientific_conclusion"] == "INCOMPLETE_3_OF_4"
    # also four input records with one calculation incomplete
    bad = base_rec("dmc")
    bad["cation"]["job_terminated"] = False
    agg2 = acc.aggregate_verdict(four([base_rec("acetonitrile"), base_rec("dme"), base_rec("ec"), bad]))
    assert agg2["scientific_conclusion"] == "INCOMPLETE_3_OF_4"


def test_geometry_hash_and_displacement():
    a = [("Li", 0.0, 0.0, 0.0), ("O", 1.0, 0.0, 0.0)]
    b = [("Li", 0.0, 0.0, 0.0), ("O", 1.0 + 5e-4, 0.0, 0.0)]
    cmp = acc.compare_geometries(a, b)
    assert cmp["same_atoms"] is True
    assert cmp["match"] is True
    assert abs(cmp["max_displacement_A"] - 5e-4) < 1e-9
    c = [("Li", 0.0, 0.0, 0.0), ("O", 1.01, 0.0, 0.0)]
    assert acc.compare_geometries(a, c)["match"] is False
    assert acc.coords_sha256(a) == acc.coords_sha256(a)


def test_threshold_sensitivity_in_two_methods():
    loc = acc.classify_localization(0.78, 0.72, 1.0, 1.0)
    assert loc["electron_localization"] == "UNRESOLVED"
    assert loc["method_conflict"] is True
    assert loc["threshold_sensitive"] is True
