"""CFM30 independent audit: invariants of the second-implementation recomputation.

These tests check the audit artifact itself (consistency, strict grid refusal, tolerances);
they do not re-run the expensive cube integration.
"""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _audit():
    return json.loads((EV / "CFM30_INDEPENDENT_AUDIT.json").read_text(encoding="utf-8"))


def test_cfm30_energies_and_frequencies_reproduced():
    a = _audit()
    s = a["summary"]
    assert s["n_EA_states_audited"] == 10
    assert s["max_abs_EA_deviation_eV"] <= 1e-4
    assert s["max_abs_relative_energy_deviation_eV"] <= 1e-4
    for r in a["energy_audit"]:
        assert r["E_cation_Eh"] is not None and r["E_radical_Eh"] is not None
        assert abs((r["E_cation_Eh"] - r["E_radical_Eh"]) * a["constants"]["hartree_eV"] - r["EA_reported_eV"]) < 1e-4
    assert all(s["freq_checks"].values())
    fr = a["frequency_audit"]["recomputed"]
    assert fr["n_imaginary_below_minus_0.5"] == 2
    assert fr["imaginary_modes_cm-1"] == [-43.9, -30.86]
    assert fr["n_vibrational_modes"] == 93
    assert s["stab_all_match"] is True
    for r in a["stability_audit"]:
        assert r["exists"] and r["stable"] is True and r["lowest_eigenvalue"] > 0


def test_cfm30_cube_metrics_match_within_rounding():
    a = _audit()
    rows = [r for r in a["cube_audit"] if r.get("exists")]
    assert len(rows) == 13
    for r in rows:
        d = r["recomputed_minus_reported"]
        assert abs(d["integral"]) <= 1e-5, r["state"]
        assert abs(d["voronoi_li_fraction"]) <= 1e-4, r["state"]
        assert abs(d["rms_radius_A"]) <= 1e-3, r["state"]
        # fraction keys are only compared where the reported table carried them (the 150^3 row reports only integral/VorLi/rms)
        if "fraction_within_2A" in d:
            assert abs(d["fraction_within_2A"]) <= 1e-4, r["state"]
        if "fraction_beyond_4A" in d:
            assert abs(d["fraction_beyond_4A"]) <= 1e-4, r["state"]
        if "participation_ratio" in d:
            # inverse participation ratio PR = 1 / integral(rho^2 dV), rho = psi^2
            assert abs(d["participation_ratio"]) <= 0.5, r["state"]
        assert set(d) <= {"integral", "voronoi_li_fraction", "rms_radius_A", "fraction_within_2A", "fraction_beyond_4A", "participation_ratio"}


def test_cfm30_core_scientific_fact_reproduced():
    a = _audit()
    by = {r["state"]: r["recomputed"] for r in a["cube_audit"] if r.get("exists")}
    cn4 = by["n2_CN4_vertical_100"]
    assert cn4["voronoi_li_fraction"] < 0.03 and cn4["rms_radius_A"] > 3.4
    assert cn4["fraction_beyond_4A"] > 0.25 and cn4["fraction_within_2A"] < 0.08
    # relaxed CN=4 net spin is much more compact
    rel = by["n2_CN4_relaxed_100"]
    assert rel["voronoi_li_fraction"] > 0.35 and rel["rms_radius_A"] < 2.9
    # but its SOMO stays diffuse
    somo_rel = by["n2_CN4_relaxed_SOMO_mo52"]
    assert somo_rel["voronoi_li_fraction"] < 0.05 and somo_rel["rms_radius_A"] > 3.2


def test_cfm30_delta_rho_strict_grid_rule():
    a = _audit()
    rows = {r["state"]: r for r in a["delta_rho_audit"]}
    refused = [k for k, r in rows.items() if r.get("status") == "NOT_ESTIMABLE_GRID_MISMATCH_REFUSED"]
    assert sorted(refused) == ["n1_CN2_vertical_100", "n1_CN2_vertical_150"]
    for k in refused:
        assert rows[k].get("drho_integral") is None
        assert rows[k]["grid_check"]["max_origin_diff_bohr"] > 1e-3
    estimable = [k for k, r in rows.items() if r.get("status") == "ESTIMABLE_SAME_GRID"]
    assert len(estimable) == 5
    for k in estimable:
        r = rows[k]
        assert r["grid_check"]["same_grid"] is True
        assert abs(r["drho_integral"] - 1.0) < 1e-3
        assert abs(r["recomputed_minus_reported"]) <= 1e-5
    tz = rows["n2_CN4_vertical_wB97X_TZVPD_120"]
    assert tz["exists"] is False and tz.get("drho_integral") is None


def test_cfm30_declares_scope_limit():
    a = _audit()
    text = " ".join(a["caveats"]).lower()
    assert "does not validate" in text
    assert "independent" in a["scope"].lower()
