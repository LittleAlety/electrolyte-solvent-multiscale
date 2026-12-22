"""CFM16 (force-field error one-factor decomposition) and CFM18 (mixture composition dependence):
zero-new-MD analyses of existing 600 ps / 80 ps MD summaries."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _cfm16():
    return json.loads((EV / "CFM16_FORCEFIELD_ERROR_DECOMPOSITION.json").read_text(encoding="utf-8"))


def _cfm18():
    return json.loads((EV / "CFM18_MIXTURE_COMPOSITION_DEPENDENCE.json").read_text(encoding="utf-8"))


def test_cfm16_one_factor_decomposition_and_dmso_cancellation():
    d = _cfm16()
    rows = {r["solvent"]: r for r in d["rows"]}
    assert set(rows) == {"dmso", "dmf", "acetonitrile", "methanol", "ethanol", "ethylene_glycol", "formamide"}
    dmso = rows["dmso"]
    assert abs(dmso["eps_md_same_run"] - 49.456) < 1e-9 and abs(dmso["eps_exp"] - 46.7) < 1e-9
    assert abs(dmso["deviation_pct"] - 5.9) < 0.05
    assert abs(dmso["g_needed_if_mu_fixed"] - 2.638) < 0.005  # matches U11-BR19
    assert abs(dmso["g_needed_over_g_md"] - 0.9439) < 0.001
    # dipole sensitivity: with the gas-phase dipole 3.96 D the apparent agreement disappears
    sens = dmso["dipole_sensitivity"]["mu_gas_exp_D"]
    assert abs(sens["eps_if_g_fixed_at_mu"] - 38.104) < 0.01 and sens["residual_gap_vs_exp_pct"] < -18
    # every row satisfies g_ratio == (mu_ratio)^2 (one-factor identity)
    for r in rows.values():
        assert abs(r["g_needed_over_g_md"] - r["mu_needed_over_mu_md"] ** 2) < 2e-3
    assert rows["acetonitrile"]["deviation_pct"] < -35 and rows["ethanol"]["deviation_pct"] < -60
    assert d["verdict"].startswith("NOT_IDENTIFIABLE")
    assert "NOT_IDENTIFIABLE" in d["verdict"]


def test_cfm16_sampling_dispersion_comparable_to_bias():
    d = _cfm16()
    assert abs(d["seed_sampling"]["dmso_seed_epsilon_sd_pct_of_mean"] - 24.32) < 0.05
    # 300 -> 600 ps changes epsilon by >100% for ethanol and ethylene glycol (sampling not converged)
    assert d["run_length_sensitivity"]["ethanol"]["eps_change_short_to_600ps_pct"] > 100
    assert d["run_length_sensitivity"]["ethylene_glycol"]["eps_change_short_to_600ps_pct"] > 100
    assert d["run_length_sensitivity"]["dmso"]["eps_change_short_to_600ps_pct"] < -15
    # eps_inf convention is not the main issue (acetonitrile ratio changes by <1%)
    ei = next(r for r in d["rows"] if r["solvent"] == "acetonitrile")["eps_inf_sensitivity"]
    assert abs(ei["ratio_unchanged_approx"] - ei["R_exp_einf1"] / ei["R_md_einf1"]) < 0.02


def test_cfm18_composition_dependence_is_non_monotonic_and_descriptive():
    d = _cfm18()
    t = d["trends"]
    assert t["epsilon_vs_x"] == [22.987, 14.052, 19.829]
    assert t["epsilon_non_monotonic"] is True and t["epsilon_min_at_x"] == 0.5
    assert t["frac_AB_vs_x"] == [0.371, 0.273, 0.038] and t["frac_AB_strictly_decreasing_with_x_A"] is True
    assert t["corr_MAMB_vs_x"] == [0.655, 0.388, 0.053] and t["corr_strictly_decreasing_with_x_A"] is True
    assert d["closure_check"]["all_pass"] is True and d["closure_check"]["max_relative_error"] < 1e-12
    assert d["ideal_mixing_reference"]["status"] == "NOT_ESTIMABLE"
    assert d["verdict"].startswith("DESCRIPTIVE_ONLY / NOT_CONVERGED")
    hb = d["hbond_cluster"]
    assert abs(hb["0.05"]["ww_per_water"] - 0.294) < 1e-9 and abs(hb["0.5"]["ww_per_water"] - 0.531) < 1e-9
    assert hb["0.5"]["wA_per_water"] > 10 * hb["0.05"]["wA_per_water"]
    assert d["cross_system_epsilon_range"] == [14.052, 15.379]
