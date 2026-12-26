# -*- coding: utf-8 -*-
"""Generate the v1.2 master docs/configs/registries from the computed outputs (no new computation)."""
from __future__ import annotations
import csv, io, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
DOC = ROOT / "docs/uer_v1_2"; CFG = ROOT / "configs/uer_v1_2"; REG = ROOT / "registry/uer_v1_2"
for d in (DOC, CFG, REG): d.mkdir(parents=True, exist_ok=True)
freeze = json.loads((ROOT / "outputs/uer_v1_2/baseline/BASELINE_FREEZE.json").read_text(encoding="utf-8"))
c02 = json.loads((ROOT / "outputs/uer_v1_2/q2/C02_FOUR_POINT_CYCLE.json").read_text(encoding="utf-8"))
a06 = json.loads((ROOT / "outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.json").read_text(encoding="utf-8"))
a05 = json.loads((ROOT / "outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT.json").read_text(encoding="utf-8"))
_P = {(int(r["n"]), float(r["population_delta_R2"])): r for r in csv.DictReader(open(ROOT / "outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.csv", encoding="utf-8"))}
def P(n, dr, key):
    return float(_P[(n, dr)][key])
wp = list(csv.DictReader(open(REG / "WP_REGISTER.csv", encoding="utf-8")))
hyp = list(csv.DictReader(open(REG / "HYPOTHESIS_STATUS.csv", encoding="utf-8")))
gates = list(csv.DictReader(open(REG / "GATE_STATUS.csv", encoding="utf-8")))
NOW = rg.now_iso()
S = {r["state"]: r for r in c02["states"]}

# ---------------- configs ----------------
(CFG / "endpoints.yaml").write_text("\n".join([
 "# UER v1.2 endpoints (frozen 2026-12-26, before any confirmatory analysis)",
 "version: 1", "primary_nonideality_endpoints:",
 "  molar_linear_deviation: {formula: 'eps_meas - (phi_molar*eps_a + (1-phi_molar)*eps_b)', role: primary_historical}",
 "  volume_fraction_linear_deviation: {formula: 'eps_meas - (phi_vol*eps_a + (1-phi_vol)*eps_b)', role: secondary}",
 "  lichtenecker_deviation: {role: secondary}", "  looyenga_deviation: {role: secondary}",
 "  relative_deviation: {role: secondary}", "  signed_mean_bias: {role: reported_only_never_sole_primary}",
 "  mean_absolute_deviation: {role: primary_positive_control}", "  max_absolute_deviation: {role: secondary}",
 "  integral_bias: {role: secondary}", "  rk_coefficients: {role: secondary}", "  curve_asymmetry: {role: secondary}",
 "pair_level_target: 'mean(|dev|) over the pair points (dev_mean)'", "note: 'signed mean must never hide sign cancellation'"]), encoding="utf-8")
(CFG / "splits.yaml").write_text("\n".join([
 "# UER v1.2 split protocol (frozen)", "version: 1",
 "historical_reproduction: {design06_main_folds: 5, grouping: 'pair-DOI graph components (RCI04)'}",
 "diagnostic_only: [random_kfold, loo]", "confirmatory_grouped: [leave_one_solvent_out, leave_one_family_out, leave_one_document_out, leave_one_component_out, leave_pair_out]",
 "extrapolation: [new_binary_component, temperature_interpolation, temperature_extrapolation, source_extrapolation]",
 "rules: ['all preprocessing/scaling/imputation/model selection inside the training fold', 'same DOI never in train and test', 'shared-solvent leakage must be reported for every fold scheme', 'n=9 L1 pairs remain EXPLORATORY']"]), encoding="utf-8")
(CFG / "qc.yaml").write_text("\n".join([
 "# UER v1.2 QC rules", "version: 1",
 "scf: {require_terminated_normally: true, report_imaginary_modes: true, scf_convergence_is_not_state_legality: true}",
 "four_point_cycle: {closure_tolerance_eV: 1.0e-6}", "ndo: {trace_dD: 1.0, sum_occupation_tolerance: 0.02}",
 "spin: {integral_target: 1.0, tolerance: 0.01}", "drho: {same_geometry_required: true, integral_target: 1.0, tolerance: 0.01}",
 "md: {single_seed_block_se_is_not_population_uncertainty: true, report_between_seed_variance: true}",
 "frozen_evidence: {overwrite_forbidden: true, v12_outputs_only: ['08_evidence/uer_v1_2', '07_runs/uer_v1_2', 'outputs/uer_v1_2', 'registry/uer_v1_2']}"]), encoding="utf-8")
(CFG / "compute_budget.yaml").write_text("\n".join([
 "# UER v1.2 compute budget: planning ceilings only, NOT a granted authorization", "version: 1", "new_core_hours_used_so_far: 0.0",
 "batch1: {max_new_core_hours: 50, status: open_for_zero_compute_first}", "batch2: {cumulative_max_new_core_hours: 200, requires: 'batch1 proved information value'}",
 "batch3: {cumulative_max_new_core_hours: 500, requires: 'explicit resource authorization; planning ceiling only'}",
 "stop_rule: 'two consecutive batches of the same compute class without changing a key verdict or uncertainty => stop and reassess'",
 "priority: {P0: 'reuse existing evidence / recovery', P1: 'L1 common sample expansion; DME/EC mechanism counterexamples; independent data and ML', P2: 'L2 many-body; MD convergence', P3: 'large high-level campaigns'}"]), encoding="utf-8")
(CFG / "acquisition.yaml").write_text("\n".join([
 "# UER v1.2 acquisition / decision config (skeleton; thresholds frozen with F04-F12)", "version: 1",
 "actions: [RECOMMEND, REQUEST_CALCULATION, REQUEST_EXPERIMENT, ABSTAIN, UNRESOLVED]",
 "gate6_default_candidates: {release_rate_min: 0.50, post_release_hit_rate_min: 0.90, false_release_upper_bound_95_one_sided_max: 0.10}",
 "gate4_main_effect: {relative_MAE_or_RMSE_improvement_min: 0.10, ci95_excludes_zero: true, independent_source_or_component_extrapolation: true, single_component_removal_reversal_forbidden: true}",
 "note: 'these are candidate thresholds for preregistration; none has been tested yet'"]), encoding="utf-8")
(CFG / "model_registry.yaml").write_text("\n".join([
 "# UER v1.2 model registry (planned classes; E01-E07)", "version: 1",
 "classical_baselines: [molar_linear, volume_linear, lichtenecker, looyenga, clausius_mossotti, kirkwood_frohlich, craft_eps, rk1, rk2, rk3]",
 "linear_sparse: [ols, ridge, elasticnet, pls, huber, bayesian_ridge, ard]", "kernel: [kernel_ridge, svr, gp, heteroscedastic_gp]",
 "trees: [random_forest, extra_trees, gradient_boosting, hist_gradient_boosting, xgboost_if_available, lightgbm_if_available, catboost_if_available]",
 "small_sample_physics: [gam, spline, low_order_interactions, hierarchical_bayes, mixed_effects, residual_learning, multi_task]",
 "representations: [morgan, rdkit_descriptors, traceable_pretrained_embedding, pair_representation, small_mlp, gnn_if_data_allow]",
 "status: 'planned; no model has been fitted in v1.2 yet'"]), encoding="utf-8")

# ---------------- registries ----------------
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["asset_id", "title", "path", "kind", "generated_by", "sha256", "new_core_hours", "status"])
def reg(aid, title, rel, kind, gen, hours=0.0, status="produced"):
    p = ROOT / rel
    w.writerow([aid, title, rel, kind, gen, rg.sha256_file(p) if p.exists() else "", hours, status])
reg("V12-G03-JCED9B01100-MIXTURE-ROWS", "G03 mixture rows (permittivity + density + refractive index)", "outputs/uer_v1_2/external/G03_JCED9B01100_MIXTURE_ROWS.csv", "csv", "g03_jced9b01100.py")
reg("V12-G03-JCED9B01100-PURE-DENSITY", "G03 pure-component densities and molar volumes", "outputs/uer_v1_2/external/G03_JCED9B01100_PURE_DENSITY.csv", "csv", "g03_jced9b01100.py")
reg("V12-G03-JCED9B01100-RAW-TIDY", "G03 full parsed property table", "outputs/uer_v1_2/external/G03_JCED9B01100_RAW_TIDY.csv", "csv", "g03_jced9b01100.py")
reg("V12-G03-JCED9B01100-SUMMARY", "G03 new external source (density-bearing ThermoML) summary JSON", "outputs/uer_v1_2/external/G03_JCED9B01100_SUMMARY.json", "json", "g03_jced9b01100.py")
reg("V12-D02-VOLUME-CHECK-INDEPENDENT", "D02 independent molar-volume check (new external source vs design06)", "outputs/uer_v1_2/q3/D02_VOLUME_CHECK_INDEPENDENT.csv", "csv", "d02_volume_check_independent.py")
reg("V12-D02-VOLUME-UNITS-VERIFIED", "D02 unit decision verified against upstream molecular weights", "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_VERIFIED.csv", "csv", "d02_volume_units_verified.py")
reg("V12-E01-SAVED-ELASTICNET-A0.03", "E01 saved model state (elasticnet_a0.03)", "outputs/uer_v1_2/q4/E01_SAVED_elasticnet_a0.03.json", "json", "e01_model_interface.py")
reg("V12-E01-SAVED-HUBER", "E01 saved model state (huber)", "outputs/uer_v1_2/q4/E01_SAVED_huber.json", "json", "e01_model_interface.py")
reg("V12-E01-SAVED-MEAN-BASELINE", "E01 saved model state (mean_baseline)", "outputs/uer_v1_2/q4/E01_SAVED_mean_baseline.json", "json", "e01_model_interface.py")
reg("V12-E01-SAVED-RIDGE-A1", "E01 saved model state (ridge_a1)", "outputs/uer_v1_2/q4/E01_SAVED_ridge_a1.json", "json", "e01_model_interface.py")
reg("V12-E01-SAVED-RIDGE-A10", "E01 saved model state (ridge_a10)", "outputs/uer_v1_2/q4/E01_SAVED_ridge_a10.json", "json", "e01_model_interface.py")
reg("V12-E01-SAVED-SVR-C10", "E01 saved model state (svr_C10)", "outputs/uer_v1_2/q4/E01_SAVED_svr_C10.json", "json", "e01_model_interface.py")
reg("V12-C01-STATE-TRANSITION-TABLE", "C01 state transition table summary JSON", "outputs/uer_v1_2/q2/C01_STATE_TRANSITION_TABLE.json", "json", "c01_state_table.py")
reg("V12-D02-VOLUME-UNITS-VERIFIED", "D02 unit verification summary JSON", "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_VERIFIED.json", "json", "d02_volume_units_verified.py")
reg("V12-D02-VOLUME-CHECK-INDEPENDENT", "D02 independent volume check summary JSON", "outputs/uer_v1_2/q3/D02_VOLUME_CHECK_INDEPENDENT.json", "json", "d02_volume_check_independent.py")
reg("V12-G03-JCED9B01100-PAIRS", "G03 per-pair summary (8 binary systems, eps + density grids)", "outputs/uer_v1_2/external/G03_JCED9B01100_PAIRS.csv", "csv", "g03_jced9b01100.py")
reg("V12-G03-JCED9B01100-PURE", "G03 pure-component eps/density/molar volume (7 components)", "outputs/uer_v1_2/external/G03_JCED9B01100_PURE.csv", "csv", "g03_jced9b01100.py")
reg("V12-G03-JCED9B01100-MIXTURE", "G03 mixture property rows (correct per-element parse)", "outputs/uer_v1_2/external/G03_JCED9B01100_MIXTURE.csv", "csv", "g03_jced9b01100.py")
reg("V12-G04-EXTERNAL-WITH-V-EVAL", "G04 first V-including external evaluation (8 pairs, shipped vs resolved)", "outputs/uer_v1_2/external/G04_EXTERNAL_WITH_V_EVAL.csv", "csv", "g04_external_with_v_eval.py")
reg("V12-G04-EXTERNAL-WITH-V-SUMMARY", "G04 external-with-V summary JSON (models vs baselines)", "outputs/uer_v1_2/external/G04_EXTERNAL_WITH_V_SUMMARY.json", "json", "g04_external_with_v_eval.py")
reg("V12-G04-EXTERNAL-POINTWISE", "G04 point-wise external residuals (per x, with the mixture excess-volume diagnostic)", "outputs/uer_v1_2/external/G04_EXTERNAL_POINTWISE.csv", "csv", "g04_external_with_v_eval.py")
reg("V12-G05-CALIBRATION-DIAGNOSTIC", "G05 calibration diagnostic (low-deviation training pairs: in-sample over-prediction)", "outputs/uer_v1_2/external/G05_CALIBRATION_DIAGNOSTIC.csv", "csv", "g05_calibration_diagnostic.py")
reg("V12-G05-CALIBRATION-DIAGNOSTIC", "G05 calibration diagnostic summary JSON", "outputs/uer_v1_2/external/G05_CALIBRATION_DIAGNOSTIC.json", "json", "g05_calibration_diagnostic.py")
reg("V12-G06-SYMMETRIC-REGIME-CHECK", "G06 per-training-pair predictions used for the symmetric regime check", "outputs/uer_v1_2/external/G06_SYMMETRIC_REGIME_CHECK.csv", "csv", "g06_symmetric_regime_check.py")
reg("V12-G06-SYMMETRIC-REGIME-CHECK", "G06 symmetric regime check summary (bin biases and pred-on-true slopes)", "outputs/uer_v1_2/external/G06_SYMMETRIC_REGIME_CHECK.json", "json", "g06_symmetric_regime_check.py")
reg("V12-G07-RECALIBRATION-CV", "G07 out-of-fold recalibration CV (identity / linear / isotonic per pair and fold)", "outputs/uer_v1_2/q4/G07_RECALIBRATION_CV.csv", "csv", "g07_recalibration_cv.py")
reg("V12-G07-RECALIBRATION-CV", "G07 recalibration CV summary (MAE, slopes, out-of-fold bins)", "outputs/uer_v1_2/q4/G07_RECALIBRATION_CV.json", "json", "g07_recalibration_cv.py")
reg("V12-G08-EXTERNAL-RECALIBRATED", "G08 external predictions with and without recalibration", "outputs/uer_v1_2/external/G08_EXTERNAL_RECALIBRATED.csv", "csv", "g08_external_recalibrated.py")
reg("V12-G08-EXTERNAL-RECALIBRATED", "G08 external recalibration summary JSON", "outputs/uer_v1_2/external/G08_EXTERNAL_RECALIBRATED.json", "json", "g08_external_recalibrated.py")
reg("V12-BASELINE-FREEZE", "A01 baseline freeze", "outputs/uer_v1_2/baseline/BASELINE_FREEZE.json", "json", "a01_baseline_freeze.py")
reg("V12-EVIDENCE-MANIFEST", "A01 frozen evidence manifest (242 files)", "outputs/uer_v1_2/baseline/EVIDENCE_MANIFEST.json", "json", "a01_baseline_freeze.py")
reg("V12-BASELINE-AUDIT", "A01 baseline audit md", "docs/uer_v1_2/01_BASELINE_AUDIT.md", "md", "a01_baseline_freeze.py")
reg("V12-BASELINE-DELTA-AUDIT", "A01 baseline delta audit md", "docs/uer_v1_2/audits/BASELINE_DELTA_AUDIT.md", "md", "a01_baseline_freeze.py")
reg("V12-RECOVERY-ACCEPTANCE", "A02 RECOVERY acceptance RCI01-18", "registry/uer_v1_2/RECOVERY_ACCEPTANCE.csv", "csv", "a02_a03_acceptance_traceability.py")
reg("V12-QUESTION-TRACEABILITY", "A03 20-question traceability", "docs/uer_v1_2/02_QUESTION_TRACEABILITY.csv", "csv", "a02_a03_acceptance_traceability.py")
reg("V12-WP-REGISTER", "A07 80-WP register", "registry/uer_v1_2/WP_REGISTER.csv", "csv", "build_wp_register.py")
reg("V12-WP-DEPENDENCIES", "A07 153-edge dependency DAG", "registry/uer_v1_2/WP_DEPENDENCIES.csv", "csv", "build_wp_register.py")
reg("V12-HYPOTHESIS-STATUS", "A07 12 hypotheses", "registry/uer_v1_2/HYPOTHESIS_STATUS.csv", "csv", "build_wp_register.py")
reg("V12-GATE-STATUS", "A07 gate status", "registry/uer_v1_2/GATE_STATUS.csv", "csv", "build_wp_register.py")
reg("V12-LINEAGE-GRAPH", "A04 lineage graph", "outputs/uer_v1_2/audit/A04_LINEAGE_GRAPH.json", "json", "a04_a05_lineage_leakage.py")
reg("V12-LEAKAGE-AUDIT", "A05 leakage audit", "outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT.json", "json", "a04_a05_lineage_leakage.py")
reg("V12-LEAKAGE-AUDIT-CSV", "A05 leakage audit csv", "outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT.csv", "csv", "a04_a05_lineage_leakage.py")
reg("V12-A06-POWER", "A06 power simulation", "outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.json", "json", "a06_power_simulation.py")
reg("V12-A06-POWER-CSV", "A06 power simulation csv", "outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.csv", "csv", "a06_power_simulation.py")
reg("V12-C02-FOUR-POINT-CYCLE", "C02 four-point cycle", "outputs/uer_v1_2/q2/C02_FOUR_POINT_CYCLE.json", "json", "c02_four_point_cycle.py")
reg("V12-C02-FOUR-POINT-CYCLE-CSV", "C02 four-point cycle csv", "outputs/uer_v1_2/q2/C02_FOUR_POINT_CYCLE.csv", "csv", "c02_four_point_cycle.py")
reg("V12-RUN-GUARD", "A08 run guard", "scripts/uer_v1_2/common/run_guard.py", "code", "hand-written")
reg("V12-C01-STATE-TRANSITION-TABLE", "C01 state transition table (first version, 19 state pairs)", "outputs/uer_v1_2/q2/STATE_TRANSITION_TABLE.csv", "csv", "c01_state_table.py")
reg("V12-B01-METHOD-ALIGNMENT", "B01 method alignment (4 complexes x 3 levels)", "outputs/uer_v1_2/q1/B01_METHOD_ALIGNMENT.csv", "csv", "b01_b04_method_boundary.py")
reg("V12-B02-SURROGATE-ACCURACY", "B02 surrogate accuracy (EA vertical, Li spin)", "outputs/uer_v1_2/q1/B02_SURROGATE_ACCURACY.csv", "csv", "b01_b04_method_boundary.py")
reg("V12-B03-RANK-STABILITY", "B03 rank stability across 5 protocol datasets", "outputs/uer_v1_2/q1/B03_RANK_STABILITY.csv", "csv", "b01_b04_method_boundary.py")
reg("V12-B04-ABSOLUTE-VS-DIFFERENCE", "B04 absolute vs difference separation", "outputs/uer_v1_2/q1/B04_ABSOLUTE_VS_DIFFERENCE.csv", "csv", "b01_b04_method_boundary.py")
reg("V12-B01-B04-SUMMARY", "B01-B04 summary JSON", "outputs/uer_v1_2/q1/B01_B04_SUMMARY.json", "json", "b01_b04_method_boundary.py")
reg("V12-D01-PAIR-MASTER", "D01 124-pair master table", "outputs/uer_v1_2/q3/D01_PAIR_MASTER.csv", "csv", "d01_d02_pair_master_endpoints.py")
reg("V12-D02-NONIDEALITY-ENDPOINTS", "D02 non-ideality endpoints", "outputs/uer_v1_2/q3/D02_NONIDEALITY_ENDPOINTS.csv", "csv", "d01_d02_pair_master_endpoints.py")
reg("V12-D01-D02-SUMMARY", "D01-D02 summary JSON", "outputs/uer_v1_2/q3/D01_D02_SUMMARY.json", "json", "d01_d02_pair_master_endpoints.py")
reg("V12-E01-MODEL-CARDS", "E01 model cards (interface first version)", "outputs/uer_v1_2/q4/E01_MODEL_CARDS.json", "json", "e01_e03_baselines.py")
reg("V12-E02-E03-BASELINES", "E02/E03 classical + linear/sparse baselines", "outputs/uer_v1_2/q4/E02_E03_BASELINES.csv", "csv", "e01_e03_baselines.py")
reg("V12-E02-E03-SUMMARY", "E02/E03 summary JSON", "outputs/uer_v1_2/q4/E02_E03_SUMMARY.json", "json", "e01_e03_baselines.py")
reg("V12-C03-LOCALIZATION-ATLAS", "C03 electron localization atlas (19 states, 6 with real-space spin)", "outputs/uer_v1_2/q2/ELECTRON_LOCALIZATION_ATLAS.csv", "csv", "c03_c04_atlas.py")
reg("V12-C04-EC2-GEOMETRY-REVIEW", "C04 EC2 trans/cis geometry review (Li-O and C-O from frozen xyz)", "outputs/uer_v1_2/q2/EC2_TRANS_CIS_REVIEW.csv", "csv", "c03_c04_atlas.py")
reg("V12-C04-EC2-ENERGETICS", "C04 EC2 trans/cis energetics/frequency table", "outputs/uer_v1_2/q2/EC2_TRANS_CIS_ENERGETICS.csv", "csv", "c03_c04_atlas.py")
reg("V12-C03-C04-SUMMARY", "C03/C04 summary JSON", "outputs/uer_v1_2/q2/C03_C04_SUMMARY.json", "json", "c03_c04_atlas.py")
reg("V12-D03-CANDIDATE-POOL", "D03 stratified candidate pool (124 pairs)", "outputs/uer_v1_2/q3/D03_CANDIDATE_POOL.csv", "csv", "d03_candidate_pool.py")
reg("V12-D03-SAMPLING-DESIGN", "D03 sampling design, gaps, budget scenarios", "outputs/uer_v1_2/q3/D03_SAMPLING_DESIGN.json", "json", "d03_candidate_pool.py")
reg("V12-F01-DESIGN08-INVENTORY", "F01 DESIGN08 asset inventory (40 files, sha256)", "outputs/uer_v1_2/q5/F01_DESIGN08_ASSET_INVENTORY.csv", "csv", "f01_f03_design08_review.py")
reg("V12-F03-SAME-OBS-WITNESS", "F03 same-observation witness record", "outputs/uer_v1_2/q5/F03_SAME_OBSERVATION_WITNESS.csv", "csv", "f01_f03_design08_review.py")
reg("V12-F01-F03-SUMMARY", "F01-F03 summary JSON", "outputs/uer_v1_2/q5/F01_F03_SUMMARY.json", "json", "f01_f03_design08_review.py")
reg("V12-G01-SOURCE-CANDIDATES", "G01 external source candidates (candidate_unverified)", "outputs/uer_v1_2/external/G01_SOURCE_CANDIDATES.csv", "csv", "g01_source_candidates.py")
reg("V12-G01-SOURCE-CANDIDATES-JSON", "G01 source candidates summary JSON", "outputs/uer_v1_2/external/G01_SOURCE_CANDIDATES.json", "json", "g01_source_candidates.py")
reg("V12-G01-THERMOML-RETRIEVAL", "G01 ThermoML retrieval + sha256 + overlap audit", "outputs/uer_v1_2/external/G01_THERMOML_RETRIEVAL.json", "json", "g01_fetch_thermoml.py")
reg("V12-G01-THERMOML-TIDY", "G01 ThermoML tidy table (491 rows, 2 files)", "outputs/uer_v1_2/external/G01_THERMOML_TIDY.csv", "csv", "g01_fetch_thermoml.py")
reg("V12-G01-THERMOML-DEVIATIONS", "G01 ThermoML mole-fraction linear deviations", "outputs/uer_v1_2/external/G01_THERMOML_DEVIATIONS.csv", "csv", "g01_thermoml_analysis.py")
reg("V12-G01-THERMOML-ANALYSIS", "G01 ThermoML analysis summary JSON", "outputs/uer_v1_2/external/G01_THERMOML_ANALYSIS.json", "json", "g01_thermoml_analysis.py")
reg("V12-E04-E07-MODEL-FAMILIES", "E04-E06 kernel/tree/small-sample model families", "outputs/uer_v1_2/q4/E04_E07_MODEL_FAMILIES.csv", "csv", "e04_e07_e13_model_families.py")
reg("V12-E13-CLUSTER-BOOTSTRAP-CI", "E13 cluster bootstrap CIs (36 components, B=2000)", "outputs/uer_v1_2/q4/E13_CLUSTER_BOOTSTRAP_CI.csv", "csv", "e04_e07_e13_model_families.py")
reg("V12-E04-E07-E13-SUMMARY", "E04-E07/E13 summary JSON", "outputs/uer_v1_2/q4/E04_E07_E13_SUMMARY.json", "json", "e04_e07_e13_model_families.py")
reg("V12-E13-NESTED-CV", "E13 nested grouped CV (inner MAE selection)", "outputs/uer_v1_2/q4/E13_NESTED_CV.csv", "csv", "e13_nested_cv_fold_variance.py")
reg("V12-E13-FOLD-REDRAW-VARIANCE", "E13 fold-redraw variance (20 grouped 5-fold redraws)", "outputs/uer_v1_2/q4/E13_FOLD_REDRAW_VARIANCE.csv", "csv", "e13_nested_cv_fold_variance.py")
reg("V12-E13-FOLD-REDRAW-SUMMARY", "E13 fold-redraw summary", "outputs/uer_v1_2/q4/E13_FOLD_REDRAW_SUMMARY.csv", "csv", "e13_nested_cv_fold_variance.py")
reg("V12-E13-NESTED-REDRAW-SUMMARY", "E13 nested CV + redraw summary JSON", "outputs/uer_v1_2/q4/E13_NESTED_REDRAW_SUMMARY.json", "json", "e13_nested_cv_fold_variance.py")
reg("V12-E07-RDKIT-REPRESENTATIONS", "E07 RDKit/MACCS/Morgan pair representations on 86-pair subset", "outputs/uer_v1_2/q4/E07_RDKit_REPRESENTATIONS.csv", "csv", "e07_rdkit_representations.py")
reg("V12-E07-SUMMARY", "E07 summary JSON", "outputs/uer_v1_2/q4/E07_SUMMARY.json", "json", "e07_rdkit_representations.py")
reg("V12-E07-FULL119-REPRESENTATIONS", "E07 full-119 RDKit/MACCS/Morgan representations (17 SMILES from PubChem)", "outputs/uer_v1_2/q4/E07_FULL119_REPRESENTATIONS.csv", "csv", "e07_full119_rdkit.py")
reg("V12-E07-FULL119-SUMMARY", "E07 full-119 summary JSON (coverage-bias test)", "outputs/uer_v1_2/q4/E07_FULL119_SUMMARY.json", "json", "e07_full119_rdkit.py")
reg("V12-E07-PUBCHEM-SMILES", "E07 PubChem InChIKey->SMILES lookup (17 solvents)", "outputs/uer_v1_2/q4/E07_PUBCHEM_SMILES.csv", "csv", "e07_full119_rdkit.py")
reg("V12-MIDTERM-AUDIT-R10", "Round-10 mid-term comprehensive audit JSON", "outputs/uer_v1_2/audit/MIDTERM_AUDIT_R10.json", "json", "midterm_audit_r10.py")
reg("V12-MIDTERM-AUDIT-R10-MD", "Round-10 mid-term audit report", "docs/uer_v1_2/audits/MIDTERM_AUDIT_R10.md", "md", "midterm_audit_r10.py")
reg("V12-E13-WORST-FAMILY", "E13 worst-family/stratum MAE/R2 table", "outputs/uer_v1_2/q4/E13_WORST_FAMILY.csv", "csv", "e13_worst_family.py")
reg("V12-E13-WORST-FAMILY-JSON", "E13 worst-family summary JSON", "outputs/uer_v1_2/q4/E13_WORST_FAMILY.json", "json", "e13_worst_family.py")
reg("V12-PREREGISTRATION-FREEZE", "A07 preregistration freeze record (sha256 of frozen configs)", "configs/uer_v1_2/PREREGISTRATION_FREEZE.json", "json", "a07_preregistration_freeze.py")
reg("V12-E10-GROUPED-GENERALISATION", "E10 grouped generalisation (LOCO/LOFO/stratum-out/sensitivity)", "outputs/uer_v1_2/q4/E10_GROUPED_GENERALISATION.csv", "csv", "e10_grouped_generalisation.py")
reg("V12-E10-GROUPED-GENERALISATION-JSON", "E10 grouped generalisation JSON", "outputs/uer_v1_2/q4/E10_GROUPED_GENERALISATION.json", "json", "e10_grouped_generalisation.py")
reg("V12-F02-F03-FOLLOWUP", "F02/F03 follow-up: R(m) minimax, LP ranking extremes, F03 flag resolution", "outputs/uer_v1_2/q5/F02_F03_FOLLOWUP.json", "json", "f02_f03_followup.py")
reg("V12-G02-NMA-DMA-PERMITTIVITY", "G02 external dataset frozen tidy table (NMA+DMA ThermoML, 130 rows)", "outputs/uer_v1_2/external/G02_NMA_DMA_PERMITTIVITY.csv", "csv", "g02_nma_dma_freeze.py")
reg("V12-G02-NMA-DMA-RK-FITS", "G02 Redlich-Kister K=2 fits per temperature", "outputs/uer_v1_2/external/G02_NMA_DMA_RK_FITS.csv", "csv", "g02_nma_dma_freeze.py")
reg("V12-G02-NMA-DMA-DATASET", "G02 external dataset dictionary + duplicate audit + licence status", "outputs/uer_v1_2/external/G02_NMA_DMA_DATASET.json", "json", "g02_nma_dma_freeze.py")
reg("V12-G02-RETROSPECTIVE-EVAL", "G02 retrospective eps-only external evaluation (NMA+DMA, 10 temperatures)", "outputs/uer_v1_2/external/G02_RETROSPECTIVE_EVAL.csv", "csv", "g02_retrospective_eps_only_eval.py")
reg("V12-G02-RETROSPECTIVE-EVAL-JSON", "G02 retrospective evaluation summary JSON", "outputs/uer_v1_2/external/G02_RETROSPECTIVE_EVAL.json", "json", "g02_retrospective_eps_only_eval.py")
reg("V12-E13-FAILURE-COVERAGE-GATE4", "E13 failure rate/coverage/cost + exploratory frozen GATE-4 evaluation (14 model x feature-set rows)", "outputs/uer_v1_2/q4/E13_FAILURE_COVERAGE_GATE4.csv", "csv", "e13_failure_coverage_gate4.py")
reg("V12-E13-FAILURE-COVERAGE-GATE4-JSON", "E13 GATE-4 evaluation summary JSON", "outputs/uer_v1_2/q4/E13_FAILURE_COVERAGE_GATE4.json", "json", "e13_failure_coverage_gate4.py")
reg("V12-E13-PAIRED-MODEL-DIFFERENCES", "E13 paired model-vs-model differences (cluster bootstrap, 30 comparisons)", "outputs/uer_v1_2/q4/E13_PAIRED_MODEL_DIFFERENCES.csv", "csv", "e13_paired_model_differences.py")
reg("V12-E13-PAIRED-MODEL-DIFFERENCES-JSON", "E13 paired differences summary JSON", "outputs/uer_v1_2/q4/E13_PAIRED_MODEL_DIFFERENCES.json", "json", "e13_paired_model_differences.py")
reg("V12-FINAL-REPORT-DRAFT", "Final report draft (Round 24, not a closeout)", "docs/uer_v1_2/14_FINAL_REPORT.md", "md", "hand-written")
reg("V12-A04-LINEAGE-GRAPH-V2", "A04 lineage graph v2 (v1.1 layer + v1.2 assets/scripts/WPs)", "outputs/uer_v1_2/audit/A04_LINEAGE_GRAPH_V2.json", "json", "a04_a05_v2.py")
reg("V12-A05-LEAKAGE-AUDIT-V2", "A05 leakage audit v2 (16 items, OPEN items resolved)", "outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT_V2.csv", "csv", "a04_a05_v2.py")
reg("V12-A05-LEAKAGE-AUDIT-V2-JSON", "A05 leakage audit v2 summary JSON", "outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT_V2.json", "json", "a04_a05_v2.py")
reg("V12-E01-MODEL-INTERFACE", "E01 unified model interface spec + per-model cards (fit/predict/interval/cost/provenance/applicability/abstain/save/load)", "outputs/uer_v1_2/q4/E01_MODEL_INTERFACE.json", "json", "e01_model_interface.py")
reg("V12-E01-PREDICT-INTERVALS", "E01 per-pair predictions with 90% intervals, applicability and abstain states (1428 rows)", "outputs/uer_v1_2/q4/E01_PREDICT_INTERVALS.csv", "csv", "e01_model_interface.py")
reg("V12-E02-CURVE-LEVEL-RULES", "E02 curve-level classical rules (11 rules x 368 curves)", "outputs/uer_v1_2/q4/E02_CURVE_LEVEL_RULES.csv", "csv", "e02_curve_level_rules.py")
reg("V12-E02-CURVE-LEVEL-SUMMARY", "E02 curve-level rules summary JSON (rule aggregate, KF coverage, implied Kirkwood g, Box-Cox)", "outputs/uer_v1_2/q4/E02_CURVE_LEVEL_RULES.json", "json", "e02_curve_level_rules.py")
reg("V12-D02-VOLUME-UNIT-AUDIT", "D02 molar-volume unit audit (per paper: L/mol vs cm3/mol) with pair-level effect", "outputs/uer_v1_2/q3/D02_VOLUME_UNIT_AUDIT.csv", "csv", "d02_volume_unit_audit.py")
reg("V12-D02-VOLUME-UNIT-SENSITIVITY", "D02 unit audit summary + model sensitivity to normalised molar volumes", "outputs/uer_v1_2/q3/D02_VOLUME_UNIT_SENSITIVITY.json", "json", "d02_volume_unit_audit.py")
reg("V12-D02-VOLUME-UNIT-AUDIT-FINAL", "D02 final molar-volume unit audit (per paper x component classification, pair-level damage, L0b-L0a gap)", "outputs/uer_v1_2/q3/D02_VOLUME_UNIT_AUDIT_FINAL.csv", "csv", "d02_volume_unit_audit_final.py")
reg("V12-D02-VOLUME-UNIT-FINAL", "D02 final unit audit summary JSON (upstream facts, classification, gaps, sensitivity)", "outputs/uer_v1_2/q3/D02_VOLUME_UNIT_FINAL.json", "json", "d02_volume_unit_audit_final.py")
reg("V12-D02-VOLUME-UNITS-RESOLVED", "D02 volume units resolved against structure-derived reference molar masses (171 records)", "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_RESOLVED.csv", "csv", "d02_volume_units_resolved.py")
reg("V12-D02-VOLUME-UNITS-RESOLVED-JSON", "D02 volume units resolved summary JSON (classification certainty, model sensitivity, L0b-L0a gaps)", "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_RESOLVED.json", "json", "d02_volume_units_resolved.py")
reg("V12-REFERENCE-MOLAR-MASS", "Reference molar masses from RDKit MolWt per InChIKey (377 solvents)", "outputs/uer_v1_2/q3/REFERENCE_MOLAR_MASS.json", "json", "d02_volume_units_resolved.py")
reg("V12-D03-VUNIT-RECOMPUTE", "D03 downstream recomputation with resolved molar volumes (baselines + block ablation)", "outputs/uer_v1_2/q3/D03_VUNIT_RECOMPUTE.csv", "csv", "d03_vunit_recompute.py")
reg("V12-D03-VUNIT-RECOMPUTE-JSON", "D03 unit-corrected recomputation summary JSON", "outputs/uer_v1_2/q3/D03_VUNIT_RECOMPUTE.json", "json", "d03_vunit_recompute.py")
reg("V12-D03-VUNIT-GATE4", "D03 unit-corrected GATE-4 criteria for L0b (shipped vs resolved)", "outputs/uer_v1_2/q3/D03_VUNIT_GATE4.csv", "csv", "d03_vunit_recompute.py")
reg("V12-E13-UNIT-CORRECTED", "E13 re-run on the unit-corrected panel (nested CV, redraws, cluster bootstrap, worst family)", "outputs/uer_v1_2/q4/E13_UNIT_CORRECTED.csv", "csv", "e13_unit_corrected.py")
reg("V12-E13-UNIT-CORRECTED-JSON", "E13 unit-corrected re-run summary JSON", "outputs/uer_v1_2/q4/E13_UNIT_CORRECTED.json", "json", "e13_unit_corrected.py")
reg("V12-E10-UNIT-CORRECTED", "E10 grouped generalisation re-run on the unit-corrected panel (48 model x protocol x variant rows)", "outputs/uer_v1_2/q4/E10_UNIT_CORRECTED.csv", "csv", "e10_unit_corrected.py")
reg("V12-E10-UNIT-CORRECTED-JSON", "E10 unit-corrected summary JSON (sign flips, comparison table)", "outputs/uer_v1_2/q4/E10_UNIT_CORRECTED.json", "json", "e10_unit_corrected.py")
reg("V12-E10-UNIT-CORRECTED-COMPARISON", "E10 unit-corrected shipped-vs-resolved comparison table (48 rows)", "outputs/uer_v1_2/q4/E10_UNIT_CORRECTED_COMPARISON.csv", "csv", "e10_unit_corrected.py")
reg("V12-E08-UNIT-CORRECTED", "E08 block ablation re-run on the unit-corrected panel (with noise/permutation controls)", "outputs/uer_v1_2/q4/E08_UNIT_CORRECTED.csv", "csv", "e08_unit_corrected.py")
reg("V12-E08-UNIT-CORRECTED-JSON", "E08 unit-corrected summary JSON", "outputs/uer_v1_2/q4/E08_UNIT_CORRECTED.json", "json", "e08_unit_corrected.py")
reg("V12-E08-UNIT-CORRECTED-CONTROLS", "E08 unit-corrected noise/permutation controls per block and variant", "outputs/uer_v1_2/q4/E08_UNIT_CORRECTED_CONTROLS.csv", "csv", "e08_unit_corrected.py")
reg("V12-UNIT-ARTEFACT-CONSOLIDATED", "Consolidated shipped-vs-unit-corrected table for every unit-sensitive v1.2 number (127 rows)", "outputs/uer_v1_2/q4/UNIT_ARTEFACT_CONSOLIDATED.csv", "csv", "unit_artefact_consolidated.py")
reg("V12-UNIT-ARTEFACT-CONSOLIDATED-JSON", "Unit-artefact consolidation summary (what changes / what does not, open blocker)", "outputs/uer_v1_2/q4/UNIT_ARTEFACT_CONSOLIDATED.json", "json", "unit_artefact_consolidated.py")
reg("V12-NOVELTY-ASSESSMENT-DRAFT", "Novelty assessment draft (Round 24, provisional)", "docs/uer_v1_2/12_NOVELTY_ASSESSMENT.md", "md", "hand-written")
reg("V12-E08-BLOCK-ABLATION", "E08 physics-information block ablation (add-one / leave-one-out)", "outputs/uer_v1_2/q4/E08_BLOCK_ABLATION.csv", "csv", "e08_block_ablation.py")
reg("V12-E08-BLOCK-ABLATION-JSON", "E08 block ablation summary JSON", "outputs/uer_v1_2/q4/E08_BLOCK_ABLATION.json", "json", "e08_block_ablation.py")
reg("V12-E08-CONTROLS", "E08 dimension-matched noise and permutation controls", "outputs/uer_v1_2/q4/E08_CONTROLS.csv", "csv", "e08_block_ablation_controls.py")
reg("V12-E08-COMPLETE-CASE", "E08 complete-case electronic sub-block ablations", "outputs/uer_v1_2/q4/E08_COMPLETE_CASE.csv", "csv", "e08_block_ablation_controls.py")
reg("V12-E08-FOLLOWUP-SUMMARY", "E08 follow-up summary JSON (controls, missing indicators, complete cases)", "outputs/uer_v1_2/q4/E08_FOLLOWUP_SUMMARY.json", "json", "e08_block_ablation_controls.py")
reg("V12-E14-MODEL-REGISTRY", "E14 Q4 model registry (137 rows)", "outputs/uer_v1_2/q4/E14_MODEL_REGISTRY.csv", "csv", "e14_q4_products.py")
reg("V12-E14-OOF-PREDICTIONS", "E14 out-of-fold predictions of 7 main models x 2 feature sets (graph5)", "outputs/uer_v1_2/q4/E14_OOF_PREDICTIONS.csv", "csv", "e14_q4_products.py")
reg("V12-E14-BLOCK-ABLATION", "E14 consolidated block ablation + controls (57 rows)", "outputs/uer_v1_2/q4/E14_BLOCK_ABLATION.csv", "csv", "e14_q4_products.py")
reg("V12-E14-MODEL-INFORMATION-INTERACTION", "E14 model class x information level x split with ranks", "outputs/uer_v1_2/q4/E14_MODEL_INFORMATION_INTERACTION.csv", "csv", "e14_q4_products.py")
reg("V12-E14-GROUPED-GENERALIZATION", "E14 grouped generalization consolidated (E10, 60 rows)", "outputs/uer_v1_2/q4/E14_GROUPED_GENERALIZATION.csv", "csv", "e14_q4_products.py")
reg("V12-E14-COST-ACCURACY-FRONTIER", "E14 cost-accuracy frontier (all actual points 0 new core-h; D03 planning ceilings marked)", "outputs/uer_v1_2/q4/E14_COST_ACCURACY_FRONTIER.csv", "csv", "e14_q4_products.py")
reg("V12-E14-SUMMARY", "E14 Q4 product bundle summary JSON", "outputs/uer_v1_2/q4/E14_SUMMARY.json", "json", "e14_q4_products.py")
reg("V12-E14-LEARNING-CURVES", "E14 learning curves (train-fraction subsampling, 20 seeds)", "outputs/uer_v1_2/q4/E14_LEARNING_CURVES.csv", "csv", "e14_learning_curves.py")
reg("V12-E14-LEARNING-CURVES-JSON", "E14 learning curves summary JSON", "outputs/uer_v1_2/q4/E14_LEARNING_CURVES.json", "json", "e14_learning_curves.py")
reg("V12-MIDTERM-AUDIT-R20", "Round-20 mid-term comprehensive audit JSON", "outputs/uer_v1_2/audit/MIDTERM_AUDIT_R20.json", "json", "midterm_audit_r20.py")
reg("V12-MIDTERM-AUDIT-R20-MD", "Round-20 mid-term audit report", "docs/uer_v1_2/audits/MIDTERM_AUDIT_R20.md", "md", "midterm_audit_r20.py")
reg("V12-SCIENTIFIC-CONCLUSIONS-INTERIM", "Interim scientific conclusions (Q1-Q5, 12 hypotheses) Round 10", "docs/uer_v1_2/11_SCIENTIFIC_CONCLUSIONS.md", "md", "hand-written")
(REG / "ASSET_REGISTER.csv").write_text(buf.getvalue(), encoding="utf-8")
(REG / "EVIDENCE_LINKS.csv").write_text("evidence_id,work_package,path,claim\n" + "\n".join([
 "V12-BASELINE-FREEZE,A01,outputs/uer_v1_2/baseline/BASELINE_FREEZE.json,version freeze and cost baseline",
 "V12-RECOVERY-ACCEPTANCE,A02,registry/uer_v1_2/RECOVERY_ACCEPTANCE.csv,RCI01-18 independent acceptance",
 "V12-QUESTION-TRACEABILITY,A03,docs/uer_v1_2/02_QUESTION_TRACEABILITY.csv,verbatim 20 questions mapping",
 "V12-LINEAGE-GRAPH,A04,outputs/uer_v1_2/audit/A04_LINEAGE_GRAPH.json,asset and WP provenance graph",
 "V12-LEAKAGE-AUDIT,A05,outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT.json,label leakage audit",
 "V12-A06-POWER,A06,outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.json,power and design effect",
 "V12-C02-FOUR-POINT-CYCLE,C02,outputs/uer_v1_2/q2/C02_FOUR_POINT_CYCLE.json,same-geometry four-point cycle", "V12-C01-STATE-TRANSITION-TABLE,C01,outputs/uer_v1_2/q2/STATE_TRANSITION_TABLE.csv,19 NDO-characterised state pairs (first version)"]) + "\n", encoding="utf-8")
(REG / "COMPUTE_LEDGER.csv").write_text("date,job_id,kind,core_hours,new_in_v12,note\n2026-12-26,,zero_new_compute,0.0,true,all v1.2 outputs of this commit used existing evidence only\n", encoding="utf-8")
(REG / "CORRIGENDA.csv").write_text("id,date,target,correction,reason\n", encoding="utf-8")
(REG / "BLOCKERS.csv").write_text("id,date,blocker,affected_wps,status,workaround\nB001,2026-12-26,No new external dataset retrieved yet (G01 source search started),G01;G02;G03,OPEN,proceed with zero-compute WPs\nB002,2026-12-26,wB97X NDO missing for DME CN=2 and n=1,C05;C14,OPEN,requires new HPC compute (not authorized yet)\nB003,2026-12-26,No wet-lab experiment,G03,OPEN,mark NOT_TESTED\nB004,2026-12-26,NMA+DMA ThermoML file has no density -> pure-component molar volumes V_a/V_b missing for the frozen L0a/L0b pair models -> G02 retrospective evaluation of those models blocked,G02;G01,OPEN,source V from a separate density dataset or restrict to eps-only baseline (zero-deviation MAE 14.8971)\nB005,2026-12-26,Pure-component molar volumes V_a/V_b in design06 mix two scales (L/mol and cm3/mol) across papers (19 of 74 solvents carry both) -> the V columns act as an implicit paper indicator and account for 53-78% of the L0b-minus-L0a R2 gap,D02;E03;E13;E14,OPEN,recover the per-paper molar-volume units from the original sources and recompute before any confirmatory use of V; until then treat V-based conclusions as blocked\n", encoding="utf-8")

# ---------------- docs ----------------
(DOC / "00_MASTER_PLAN.md").write_text("\n".join([
 "# UER v1.2 — BOUNDARY：00 MASTER PLAN", "",
 f"生成时间：{NOW}；分支 `research/uer-v1.2-boundary`；worktree `05_code/uer-v1.2-boundary`；基于 `research/uer-v1.0` @ `{freeze['v11']['head_short']}`。", "",
 "## 1. 最高级科学问题（Q1–Q5）", "",
 "- **Q1**：孤立分子的电子结构信息在什么条件下足以支持分子性质估计、排序与筛选？",
 "- **Q2**：改变溶剂环境、配位状态、构象和电子态时，哪些孤立分子规律仍然成立？哪些失效？失效的物理起源是什么？",
 "- **Q3**：单分子信息在什么条件下足以描述宏观液相性质？何时必须增加二体、多体和集体关联信息？",
 "- **Q4**：物理信息进入机器学习模型之后，是否提供独立、稳定、可迁移、具有成本价值的信息增益？这种增益的条件能否预先判断？",
 "- **Q5**：为了获得满足指定可靠性的材料设计决定，至少需要多少计算和实验信息？何时应当推荐、补算、补测或拒绝推荐？", "",
 "原始 20 个问题逐字保留在 `docs/CFM_ORIGINAL_20_QUESTIONS.md`（RCI08 恢复），映射见 `docs/uer_v1_2/02_QUESTION_TRACEABILITY.csv`。", "",
 "## 2. 两个独立维度", "",
 "- 物理信息层级：L0 单分子 / L1 二体 / L2 三体及以上局域多体 / L3 液相集体结构与动力学 / L4 实验约束（沿用历史定义，不静默修改 L0a/L0b/L0c）。",
 "- 证据等级：E0 恒等式或构造 / E1 单体系计算 / E2 多体系内部复现 / E3 严格分组外推 / E4 冻结后独立外部验证 / E5 前瞻实验验证。**计算层级更高不等于证据更强。**",
 "- 七种论断严格区分：A 相关性 / B 可预测性 / C 条件性增益 / D 可迁移性 / E 任务充分性 / F 决策可靠性 / G 机制辨识性 / H 因果解释；不得由前一项自动推出后一项。", "",
 "## 3. 任务与风险定义", "",
 "- 任务 T = {chemical_domain, observable, state_definition, temperature, composition, reference, tolerance, decision_rule, risk_limit, cost_budget}；信息集合 I。",
 "- 预测风险 R_T(I) = E[L(Y, f_I(X_I))]；新增信息价值 ΔR_T(I→J) = R_T(I) − R_T(J)。",
 "- 信息充分性：在明确适用域与统计假设下，任务风险的有效上界不超过预注册容差，且覆盖率达到最低要求。",
 "- 成本约束下的最小充分集合 I*_T = argmin C(I) s.t. UCB[R_T(I)] ≤ τ_T，Coverage(I) ≥ κ_T；**不假设唯一，也不假设最优层级随层数单调增加**。",
 "- 有限模型的预测误差不等于物理信息的不可约误差；Ridge R²=0.532 只是特定模型与拆分的结果，不能宣称 L0 的理论上限是 53%。", "",
 "## 4. 80 个工作包（依赖图无环，153 条硬依赖边）", "",
 "| 组 | 范围 | WP 数 | 科学问题 |", "|---|---|---|---|",
 "| A | A01–A08 | 8 | 基础审计与统计设计（INFRA） |", "| B | B01–B08 | 8 | Q1 单分子信息边界 |",
 "| C | C01–C14 | 14 | Q2 环境、还原与电子态机制 |", "| D | D01–D16 | 16 | Q3 二体、多体与液相物性 |",
 "| E | E01–E14 | 14 | Q4 机器学习与信息增益 |", "| F | F01–F12 | 12 | Q5 决策与最小信息 |", "| G | G01–G08 | 8 | 整合、外部验证与论文 |", "",
 "寄存器：`registry/uer_v1_2/WP_REGISTER.csv`、`WP_DEPENDENCIES.csv`（Kahn 拓扑排序验证 80/80 无环）。", "",
 "## 5. 冻结的 12 个核心假说", "",
 "H1201–H1212 见 `docs/uer_v1_2/03_HYPOTHESIS_REGISTER.md` 与 `registry/uer_v1_2/HYPOTHESIS_STATUS.csv`；当前全部为 **PROPOSED**（预注册阈值在 A07 冻结，冻结后不得按结果修改主判据）。", "",
 "## 6. 阶段验收门 GATE-0..GATE-9", "",
 "见 `registry/uer_v1_2/GATE_STATUS.csv`；当前 GATE-0 = PARTIAL，其余 NOT_TESTED。严禁把不可估兑换为 PASS。", "",
 "## 7. 资源原则", "",
 "- v1.2 迄今新增 core-h = **0**；50 / 200 / 500 core-h 是规划上限，不是授权。", "- 连续两批同类计算未改变关键判定或不确定性 → 停止扩展并重新评估价值。", "- 不把整个阶段变成无限 EA 扩展；C 组设停止规则。", ""]), encoding="utf-8")

(DOC / "03_HYPOTHESIS_REGISTER.md").write_text("\n".join([
 "# UER v1.2 — 03 HYPOTHESIS REGISTER（12 条候选假说）", "", f"生成时间：{NOW}；来源 `registry/uer_v1_2/HYPOTHESIS_STATUS.csv`。", "",
 "| ID | 假说 | 状态 | 相关 WP | 主检验 |", "|---|---|---|---|---|"] + [f"| {h['hypothesis_id']} | {h['short_name']} | {h['status']} | {h['work_packages']} | {h['primary_test']} |" for h in hyp] + ["",
 "说明：状态 `PROPOSED` = 候选假说，尚未检验；`SUPPORTED` / `CONDITIONALLY_SUPPORTED` / `NOT_SUPPORTED` / `NOT_IDENTIFIABLE` 只在预注册主检验完成后填写。允许 H1212 被否定。", ""]), encoding="utf-8")

# preregistration (A07) — draft frozen 2026-12-26 with power-informed MDE
(DOC / "04_PREREGISTRATION.md").write_text("\n".join([
 "# UER v1.2 — 04 PREREGISTRATION（A07：FROZEN 2026-12-26，goal round 12；冻结记录 configs/uer_v1_2/PREREGISTRATION_FREEZE.json）", "", f"生成时间：{NOW}；冻结对象：主检验、主终点、主模型、拆分、效应方向、最小有意义效应、停止条件、多重检验。", "",
 "## 1. 全局规则", "",
 "1. 本文件与 `configs/uer_v1_2/*.yaml`、`registry/uer_v1_2/HYPOTHESIS_STATUS.csv` 一起冻结；冻结后的任何修改必须走 `registry/uer_v1_2/CORRIGENDA.csv` 并注明是否在揭盲前。",
 "2. 历史 n=9 L1 结果（ΔR² +0.4852）为 **EXPLORATORY**，不得作为确认性证据；v1.2 的确认性检验只能在新增/独立数据或严格分组协议上做。",
 "3. 多重检验：12 条假说主检验用 Holm–Bonferroni（FWER 0.05）；探索性候选用 Benjamini–Hochberg FDR 0.10 并明确标注未校正。",
 "4. 统计推断与数据结构相容：DOI/溶剂/家族簇存在时用簇 bootstrap 或置换；小簇数（<10）不得用普通行 bootstrap 伪造窄区间。",
 "5. 任何不可估（NOT_ESTIMABLE / NOT_IDENTIFIABLE / BLOCKED_INPUT）都不得兑换为 PASS。", "",
 "## 2. 主检验（逐假说）", "",
 "| 假说 | 主终点 | 主模型/规则 | 主拆分 | 效应方向 | 最小有意义效应 | 失败判据 |", "|---|---|---|---|---|---|---|",
 "| H1201 | 性质/家族分层的 Spearman、top-k、MAE | 预注册的单一可解释代理（GFN2/B3LYP 对 r2SCAN-3c 参照） | 留一家族（LOFO）与随机拆分分别报告 | 廉价方法排序充分但绝对误差不足 | 排序充分：Spearman ≥0.8 且 top-k overlap ≥0.8；绝对充分：MAE ≤ 任务容差 | 若 LOFO 下排序也失效，则 H1201 的“排序充分”被否定 |",
 "| H1202 | 响应误差 vs 静态相关；响应残差的可预测性 | 响应 = EA_vert/EA_ad/溶剂化位移；预测器 = 响应信噪比、残差方差、协方差 | 留一家族/来源 | 静态相关高但响应可迁移性差 | 响应预测 R² 比静态低 ≥0.2，且设计时量可预测失败（AUC ≥0.7） | 若响应与静态同样可迁移，则否定 |",
 "| H1203 | 主导附着 NDO 的 Li Löwdin 权重 + 实空间 VorLi | 预先指定的“中心”判据：Li Löwdin ≥0.75 且为最大单一原子 = Li 中心；<0.25 = 配体中心；其间 = MIXED | 每态一个构象，跨方法（r2SCAN / wB97X）与跨构象 | 同组成不同构象可有不同电子中心 | Li 权重差 ≥0.5（如 EC2 trans 0.9465 vs relaxed 0.0459） | 若同组成各构象中心一致，则否定 |",
 "| H1204 | 四点循环 EA_vert, EA_ad, λ0, λ+；沿路径 Li 权重与自旋 | 四点恒等式 + 弛豫方向比较（DME vs EC2） | 态内（同组成）比较，不做跨态统计推断 | DME 弛豫使 Li 定域增强；EC2-trans 弛豫使 Li 定域崩塌 | 方向相反且幅度 ≥0.1（Li Löwdin 权重） | 若仅见连续变化或可由单一 SCF 根/basis 伪影解释，则降级 |",
 "| H1205 | 分组外推误差 vs 设计时可见描述符 | 分位数回归 / 风险控制选择性预测 | LOSO、LOFO、LODO | 弱非理想体系 L0 条件充分；强关联失败可预警 | 预警 AUC ≥0.7 且放行后风险下降 | 若设计时信息无预警力，则否定 |",
 "| H1206 | 配对 OOF 误差差 ΔMAE/ΔRMSE（L0 vs L0+L1） | 预注册主模型（Ridge 或内层选择规则） | 共同样本、LOSO/LOFO/LODO、remove-formamide/water/dominant-solvent | L1 交换能提供独立增益 | 相对 MAE 或 RMSE 改善 ≥10%，95% 区间排除 0，独立来源或组分外推成立，且去掉任一关键单一组分不出现决定性反转（GATE-4） | 若改善 <10% 或去掉 formamide 反转或区间含 0 → 不支持/不可辨识 |",
 "| H1207 | 多体截断误差 vs 容差；L2 增量 | 严格多体展开，冻结片段几何 | 小规模体系集合 | 仅当二体误差 > 容差且 L2 跨体系独立增益时 L2 有价值 | 二体误差 > 任务容差且 L2 改善 ≥10% | 若 L2 增益不独立于 L0+L1，则否定必要性 |",
 "| H1208 | Var(M) self/cross 分解闭合；g_K；种子间方差 | 多独立种子、块长度敏感性 | 每体系多种子 | 取向关联解释部分 L0/L1 失败；区分采样/力场/机制 | 分解闭合误差 <1e-6；种子间方差可量化 | 若单种子块 SE 主导或分解不闭合，则不可辨识 |",
 "| H1209 | 分块消融在模型族间的增益一致性 | Ridge/ElasticNet/RF/ExtraTrees/GP 等 | 同分母面板、嵌套 CV | 同一信息块增益跨模型不稳定 | 跨模型增益符号一致率与幅度范围 | 若增益仅在一个模型出现，则 H1209 支持而“稳定增益”被否定 |",
 "| H1210 | 每 core-h 风险下降 vs 每实验点风险下降 | 风险差 / 成本；实验价格用情景分析 | 同任务同风险同覆盖 | 一个高质量混合物测量点可优于提高单分子层级 | 情景临界价格比 | 若无真实价格，仅报告临界比，不声称成本节省 |",
 "| H1211 | 风险–覆盖率曲线：放行率、放行后命中率、错误放行率 | 预注册风险模型（conformal / 分位数） | 全部任务，含弃权 | 设计时信息可识别部分应补算/补测/弃权任务 | GATE-6 候选：放行率 ≥50%、放行后命中率 ≥90%、错误放行单侧 95% 上界 ≤10% | 零放行不得记为零风险成功 |",
 "| H1212 | 跨任务无量纲边界量（误差/容差、增益/成本、损失/预算）的迁移 | 统一框架 + 冻结独立检验 | 留一任务/留一体系 | 可迁移的定量判据存在 | 预注册的独立检验通过 | 允许被否定；若失败给出边界与反例 |", "",
 "## 3. 统计功效约束（来自 A06 模拟，冻结最小有意义效应）", "",
 "| n | 零假设 95% 临界 ΔR²_LOO | 功效@ΔR²=0.10 | 功效@0.30 | 功效@0.50 |", "|---|---|---|---|---|",
 f"| 9（历史 L1 面板） | +{P(9,0.0,'null_95pct_critical'):.4f} | {P(9,0.10,'power_alpha_0.05_one_sided'):.3f} | {P(9,0.30,'power_alpha_0.05_one_sided'):.3f} | {P(9,0.50,'power_alpha_0.05_one_sided'):.3f} |",
 f"| 20 | +{P(20,0.0,'null_95pct_critical'):.4f} | {P(20,0.10,'power_alpha_0.05_one_sided'):.3f} | {P(20,0.30,'power_alpha_0.05_one_sided'):.3f} | {P(20,0.50,'power_alpha_0.05_one_sided'):.3f} |",
 f"| 30（D03 下限） | +{P(30,0.0,'null_95pct_critical'):.4f} | {P(30,0.10,'power_alpha_0.05_one_sided'):.3f} | {P(30,0.30,'power_alpha_0.05_one_sided'):.3f} | {P(30,0.50,'power_alpha_0.05_one_sided'):.3f} |",
 f"| 50（D03 上限） | +{P(50,0.0,'null_95pct_critical'):.4f} | {P(50,0.10,'power_alpha_0.05_one_sided'):.3f} | {P(50,0.30,'power_alpha_0.05_one_sided'):.3f} | {P(50,0.50,'power_alpha_0.05_one_sided'):.3f} |", "",
 "- 结论：n=9 的面板对 GATE-4 级别（ΔR²≈0.10–0.30）的功效只有 0.12–0.26，**不能**用于确认性检验；D03 的 30–50 对目标是继续 L1 确认的最低合理规模。",
 "- design06 面板 119 对分属 36 个 DOI 图连通分量（平均簇 3.3）；ICC 0.05/0.1/0.2/0.3 时有效样本 n_eff ≈ 106.7/96.7/81.4/70.3。", "",
 "## 4. 停止条件", "",
 "- 某计算类连续两批未改变关键判定或不确定性 → 停止扩展。", "- C 组：单条优化路线连续失败 ≥2 次不得无限重复；无频率验证极小只能作为几何约束对照。", "- 零新增算力即可回答的 WP 不得申请 HPC。", ""]), encoding="utf-8")

(DOC / "05_STATISTICAL_ANALYSIS_PLAN.md").write_text("\n".join([
 "# UER v1.2 — 05 STATISTICAL ANALYSIS PLAN", "", f"生成时间：{NOW}。", "",
 "## 1. 模型比较原则", "", "- 主分析固定一个可解释模型（Ridge 或预注册的内层选择规则）；所有预处理、插补、模型选择、特征选择与校准都在训练折内完成。",
 "- 报告：MAE、RMSE、R²、Spearman、Kendall、配对差、簇置信区间、最差家族表现、失败率、覆盖率、成本。",
 "- 同一信息块在不同模型族（线性/稀疏/核/树/小样本物理模型）中的增益必须分别报告；禁止只跑一个 Ridge 就宣布某层物理信息无效。", "",
 "## 2. 拆分与泄漏", "", "- 随机拆分只作诊断；LOO 只作历史复现；确认性结论用 LOSO/LOFO/LODO/leave-pair-out/leave-component-out 或独立来源。",
 "- A05 已确认：design06 的 5 个 DOI 图分量折之间有 37 个溶剂跨折出现（共享溶剂泄漏未被折定义排除）；119 对只有约 81–97 个有效独立样本。因此 RCI10/RCI11 只能 EXPLORATORY。", "",
 "## 3. 功效（A06）", "",
 f"见 `outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.csv`；n=9 的功效 {P(9,0.10,'power_alpha_0.05_one_sided'):.3f}–{P(9,0.50,'power_alpha_0.05_one_sided'):.3f}（ΔR² 0.10–0.50），n=30 为 {P(30,0.10,'power_alpha_0.05_one_sided'):.3f}–{P(30,0.50,'power_alpha_0.05_one_sided'):.3f}，n=50 为 {P(50,0.10,'power_alpha_0.05_one_sided'):.3f}–{P(50,0.50,'power_alpha_0.05_one_sided'):.3f}。", "",
 "## 4. 多重检验", "", "- 12 条主假说：Holm–Bonferroni FWER 0.05；探索性：BH FDR 0.10 并标注未校正。", ""]), encoding="utf-8")

(DOC / "06_RESOURCE_BUDGET.md").write_text("\n".join([
 "# UER v1.2 — 06 RESOURCE BUDGET", "", f"生成时间：{NOW}。", "",
 "## 1. 现状", "", f"- v1.1 累计台账：{freeze['cost_baseline']['total_core_hours']:.2f} core-h / {freeze['cost_baseline']['jobs']} 条作业；HPC 队列 `{freeze['cost_baseline']['hpc_queue']}`。",
 "- **v1.2 迄今新增 core-h = 0.0**（全部为首批零新增量化分析）。", "",
 "## 2. 规划上限（不是已获批授权）", "", "| 批次 | 累计新增上限 | 说明 |", "|---|---|---|",
 "| 第一批 | ≤50 core-h | 基准、二体采样成本、少量关键电子态对照、算法验证 |", "| 第二批 | ≤200 core-h | 仅对第一批证明具有信息价值的路线扩展 |",
 "| 第三批 | ≤500 core-h | 规划上限；仅在明确资源授权支持时使用 |", "",
 "## 3. 优先级与停止规则", "", "- P0 已有证据重算与恢复 → P1 L1 共同样本扩展、DME/EC 机制关键反例、独立数据与 ML → P2 L2 多体、MD 收敛 → P3 大规模高层级。",
 "- 每批前给出：预计 core-h、墙钟、可区分的竞争假说、已有数据能否替代、失败风险、停止标准、结果对决策的影响。",
 "- 连续两批同类计算未改变关键判定或不确定性 → 停止扩展并重新评估价值。", ""]), encoding="utf-8")

(DOC / "09_NEGATIVE_RESULTS.md").write_text("\n".join([
 "# UER v1.2 — 09 NEGATIVE RESULTS / LIMITATIONS（滚动记录）", "", f"生成时间：{NOW}。", "",
 "1. **DME n=2 CN=4 垂直附着在 wB97X 层级略为不束缚**：wB97X 阳离子几何上中性自由基单点比阳离子高 +0.0408 eV（EA_vert = −0.0408 eV）。正的表观绝热 EA（+0.6015 eV 电子能）几乎全部来自中性重组能 λ0 = +0.6423 eV。有限基组正 EA 不能单独认证物理束缚（→ C06）。",
 "2. **cis 阳离子没有频率验证极小**：三个驻点虚频 −8.95/−31.81/−10.51 cm⁻¹ 均 H 主导，能量差 ≤2.2e−6 Eh；TightOpt+DefGrid3 尝试 61 步未收敛（取消）。cis 的 EA/λ 数值只能标注为“平坦鞍区驻点值”。",
 "3. **弛豫方向不可推广**：DME CN=4（r2SCAN +0.1655；wB97X +0.3402）与 CN=3（r2SCAN +0.0645；wB97X +0.0393）弛豫使 Li 定域增强；EC2-trans 弛豫使 Li 定域崩塌（r2SCAN 0.8342→0.0366；wB97X 0.9465→0.0459）；EC2-cis 保持 Li 中心（0.9044→0.9444；0.9517→0.9711）。不存在单一“弛豫使电子更集中 Li”的普适规律。",
 f"4. **n=9 L1 面板的功效不足且对单组分敏感**：A06 模拟 n=9 对 ΔR²=0.10 的功效仅 {P(9,0.10,'power_alpha_0.05_one_sided'):.3f}；去掉 formamide 后 LOO ΔR² 反转至约 −0.192。n=9 结果保持 EXPLORATORY，不能作为确认性证据。",
 "5. **design06 的折未排除共享溶剂泄漏**：37 个溶剂跨多个图分量折出现；119 对的有效独立样本在 ICC 0.1–0.2 时仅约 81–97。",
 "6. **RCI17 五种子 100 ps DMSO 介电常数 NOT_CONVERGED**（ε = 32.284 ± 8.9011）；单种子块 SE 不能当作总体不确定度。",
 "7. **RCI16 85% 电荷纯 DMC 三 seed 输运离散大**：D(Li) 2.50e−10 ± 1.32e−10（53%），σ_NE 16.44 ± 3.69 mS/cm（22.5%），t+ 0.512 ± 0.194；两 seed 时的“稳定”是巧合。Nernst–Einstein 估算 ≠ 真实含离子相关电导。",
 "8. **绝对相关 ≠ 排序充分（B02/B04，n=4，仅描述性）**：r2SCAN-3c 与 wB97X-D4/def2-TZVP 的垂直 EA 在 4 个 Li⁺–溶剂络合物上 Pearson r=0.9089，但 Spearman 仅 0.40、Kendall τ 0.333（r2SCAN 排序 dme>dmc>ec>acetonitrile；wB97X 排序 ec>dme>dmc>acetonitrile）。常数偏移把 MAE 从 0.1158 降到 0.0121 eV，却完全不能改变排序。",
 "9. **弥散增广主要动布居而不是能量（B02）**：wB97X-D4 从 def2-TZVP 换到 def2-TZVPD，EA 仅 +0.0157 eV（MAE），但 Li Löwdin 自旋 MAE 0.1055（4 个体系中 3 个下降约 0.13；标签仍为 LI_CENTERED）。→ 以 Li 权重/自旋作为“中心”判据时必须声明基组；EA 的基组收敛不代表布居收敛。",
 "10. **排序由状态定义主导（B03，n=4）**：5 个协议数据集中 10 对协议有 9 对出现排序反转；裸溶剂绝热 r2SCAN 与 Li 络合物垂直/绝热 r2SCAN 的排序完全相反（Spearman −1.0）。不能把“EA 的排序”当作与状态无关的分子性质。",
 "11. **终点选择改变非理想性量级（D02）**：119 对上有目标的对，MAD 中位数：Looyenga 0.6122 < Lichtenecker 0.7640 < 摩尔线性 0.8083；带符号均值接近零是线性终点的构造性质，会掩盖正负抵消。主终点必须在预注册中冻结。",
 "12. **“L0 混合物基线弱可预测”依赖特征集（E03）**：RCI10 的 L0a 端点特征最佳 R²≈0.31（逐位复现），但同一 119 对、同一 graph5 折下，线性模型用 L0b 扩展纯组分描述符可达 R²=0.489（ElasticNet）/0.4815（BayesianRidge）。→ 0.31 是端点特征集的上限表现，不是 L0 的信息上限。LOSO 下进一步升到 0.638（ElasticNet/L0b），但 LOSO 训练集含同一对的另一溶剂，仍不是独立来源验证。",
 "13. **trans EC2 自由基的 Li 配位数是方法依赖的（C04）**：从冻结 job.xyz 直接重算 Li–O 距离，wB97X 层级 trans 自由基极小有三个短接触 1.890/1.898/2.053 Å（2.2 与 2.6 Å 阈值下都是 CN=3），而 wB97X trans 阳离子 CN=2（1.846/1.849）；r2SCAN trans 自由基第三个接触在 3.343 Å（CN=2）。→ 不能把“CN=4 络合物”当作还原前后配位数不变的固定标签。cis 自由基/阳离子均 CN=2。",
 "14. **配体中心 trans 态伴随一个 EC 的明显形变（C04）**：wB97X trans 自由基中一个 EC 的 C=O 拉长到 1.278 Å（另一个 1.214 Å），环 C–O 变为 1.408/1.478 Å；cis 自由基两个 EC 对称（C=O 1.210/1.211）。仅凭几何不能区分电子态交换与连续极化（C09）。",
 "15. **DESIGN08 的“同观测不同决策”见证行无法单行复核（F03）**：SAME_OBS_DIFFERENT_DECISIONS.csv 记录 x=0.2 处 state=AMBIGUOUS，F_low=6.269299、F_high=10.653299、target=8.461299、tol=1.096（命中带 [7.365299, 9.557299]），两个极值见证都在带外；该行本身不足以重推 AMBIGUOUS，需要读 design08 的命中定义后才能使用；已记为审计 flag，不断言其为错。它是合成数学见证，不能当作真实溶剂对。",
 "16. **D03 采样目标在预算内难以达成（规划情景）**：L1 从 9 对增至 30 对需 +21 对；按 1.5/3/6 core-h 每对的情景为 31.5/63/126 core-h，只有 ≤~2 core-h/对 才可能装进第一批 50 core-h 上限；达到 50 对需 +41 对（61.5–246 core-h）。且 ICC 0.1–0.2 时 50 对的有效样本仅 40.6/34.2。这些是规划数字，不是报价，也未提交任何计算。",
 "17. **G01 外部数据（首轮仅候选，随后已抓取 2 个文件——见第 18 条）**：最初记录 10 个检索候选，全部 candidate_unverified；随后实际抓取并解析 2 个 NIST ThermoML 文件（见第 18 条），其余 8 个候选仍未验证。",
 "18. **G01 更新：已抓取并解析 2 个 NIST ThermoML 文件；新体系是强氢键酰胺，不是典型电解液溶剂**：10.1021/je9002515（NMA + DMA，2009）是相对 design06 的新 DOI，含静态相对介电常数 130 行（10 个纯端点/纯组分温度点 + 110 混合物点）+ 电导率 130 行，T=303.15–393.15 K；按同一 T 的纯端点算摩尔分数线性偏差：90 个内点全部为负，均值 −14.8971、范围 −33.2302 至 −3.447。→ 可作为强非理想性外部压力测试，但 NMA/DMA 是酰胺强氢键体系，不能直接外推到碳酸酯/醚电解液溶剂。10.1016/j.jct.2011.07.021 的 DOI 已在 design06 中（非独立），但我们的解析与 design06 的 eps_meas 逐点比对 48/48 与 54/54 完全一致（最大差 0.0）→ 解析口径通过交叉校验。尚未做许可/复用条款核查，未冻结为正式分析数据集；其余 8 个候选仍未验证；密度/黏度/过量焓/折射率未检索。",
 "19. **模型族排序随拆分反转（E04–E06，零新增算力）**：graph5 折下线性/稀疏模型（L0b R² 0.46–0.49）明显优于核方法、树模型、样条模型（R² ≤ 0.16；SVR 0.097、GP −0.104、ExtraTrees −0.016、XGBoost 0.091、样条 0.053、poly2 0.413）；但 LOSO 下核方法/GP 最好（SVR/L0a R² 0.6981、GP/L0a 0.6751、XGBoost 0.5594），线性 L0a 只有 0.5129。→ 不能凭 graph5 的 R² 宣布某类模型或某层信息无效（H1209 的直接证据）。",
 "20. **34 个簇的样本量不足以确认任何相对均值基线的 MAE 改善（E13）**：聚类 bootstrap（119 个有目标的对 → 34 个图分量，B=2000）下，ridge/elasticnet/huber 在 L0a/L0b 的 ΔMAE vs 均值基线的 95% CI 全部包含 0（如 huber/L0a −0.3092 [−1.0397, 0.4101]）；R² 的 CI 除 huber/L0a（0.3211 [0.0868, 0.4168]）外也都跨 0（如 elasticnet/L0b 0.4890 [−0.4032, 0.6690]）。点估计的改善真实存在，但统计上不能与抽样波动区分。",
 "21. **内层按 MAE 选超参会抹掉 L0b 线性模型的 R²≈0.48 优势（E13 嵌套分组 CV）**：外层 graph5、内层按图分量分组 4 折以 MAE 选超参：L0b ridge 选中 α=10–100 → R² 0.2951、MAE 1.0975；elasticnet 选中 α=0.1–0.3 → R² 0.3184、MAE 1.1889；先验固定 α=1 / 0.03 时的 0.4793 / 0.4890 不再出现。只有 huber 保持 L0b R² 0.4775 / MAE 1.0651（L0a 0.3212 / 1.0548）。→ “L0b 线性可达 R²≈0.49”必须限定为先验固定超参；嵌套调参后最佳是 huber，且 ridge/elasticnet 的 L0b 优势消失。",
 "22. **拆分类型比随机分折更重要（E13 折重抽）**：20 次按 34 个图分量分组的随机 5 折重抽中，elasticnet > mean_baseline 20/20 次，SVR > ridge 0/20 次（L0a 与 L0b 均是）；线性 R² 的 SD 约 0.07–0.10（L0a ridge 0.3009±0.1023，L0b elasticnet 0.4724±0.0695）。→ graph5 下线性>核的排序稳定，不是运气；上一轮 LOSO 下 SVR/GP 反超是“留一溶剂 vs 图分量分组”的拆分类型效应。",
 "23. **结构表示模型在 86 对子集上没有超过 L0b 参照（E07）**：graph5 折下最佳为 MACCS+RandomForest R² 0.1125 / MAE 0.9389、Morgan+SVR R² 0.0656 / MAE 0.9069；RDKit 描述符 SVR −0.0307、Morgan Tanimoto −0.0087；同一 86 对上的 L0b 参照 ridge α=10 R² 0.0514、SVR 0.0426。LOSO 下 L0b ExtraTrees 0.4259 仍最佳（MACCS ExtraTrees 0.3095、Morgan ridge 0.1861）。→ 纯结构表示（无物理信息）在该子集上不提供明显增益。",
 "24. **有 SMILES 的 86 对子集比全 119 对难得多（E07 覆盖偏差）**：L0b ridge α=1 全 119 对 R² 0.4793，但在 86 对子集上仅 0.0023（α=10 时 0.0514）；缺 SMILES 的 33 对（17 个溶剂）承载了 L0b 可预测性的绝大部分。→ 只在有结构标识的子集上评估表示学习会引入覆盖偏差，必须用共同分母（同一 86 对上的 L0b 参照）比较。",
 "25. **E07 跟进：覆盖偏差得到确认；全 119 对上结构表示仍低于 L0b**：17 个缺失溶剂经 PubChem PUG REST 全部补全 SMILES（17/17，仅结构标识符）→ 73/73 溶剂、119/119 对。全 119 对上 L0b ridge α=1 R² 回到 0.4793（与 E03 一致），证实 86 对子集的 0.0023 是覆盖/样本构成效应。全 119 对 graph5：结构表示最佳 RDKit-desc ExtraTrees R² 0.1677 / MAE 1.2411，Morgan RF 0.0603，MACCS SVR 0.0195，Morgan SVR −0.0245，Tanimoto −0.0034；远低于 L0b 线性 0.46–0.49。LOSO：Morgan Ridge α=10 R² 0.5359、RDKit-desc ExtraTrees 0.5021 / MAE 1.0507，仍低于 L0b ElasticNet 0.6380 / MAE 0.9785。→ 结构-only 表示在该面板上未超过 L0b 物理描述符；其表现同样依赖拆分类型。",
 "26. **最差家族/最差层与“模型比均值基线更差”的家族（E13）**：graph5 OOF 下最差家族按 MAE 为 sulfone（n=2；L0b ElasticNet 3.8668、Huber 4.1373、SVR 8.1722、均值基线 8.7653），最差层为 water（n=3；MAE 3.76–5.41、R² −1.36 至 −3.71）；amide 主家族 5 对（dev_mean 1.04–1.64）上均值基线 OOF MAE 0.2032 优于所有拟合模型（L0b ElasticNet 1.6777、Ridge 1.5455、Huber 1.3026、SVR 0.3432）。→ 不存在全家族最优模型；模型的“平均改善”会掩盖某些家族上的失败。",
 "27. **LOCO 稳健但 LOFO/去 formamide/去最大残差分量暴露 L0b 线性模型的脆弱性（E10）**：留一图分量（34 折）L0b ridge R² 0.5030、EN 0.5080、huber 0.4917（优于 graph5 的 0.48–0.49）；但留一主家族（7 折）时 L0b ridge R² −6.4422、EN −5.5840、huber −1.5761（塌缩），留一层时 −8.63/−3.00/−4.62；去掉含 formamide 的 4 对后 L0b ridge 0.4793→0.1768、EN 0.4890→0.1795；去掉最大残差分量（8 对）后 L0b ridge 0.1631、EN 0.0718。L0a 模型与 SVR 退化较小（LOFO L0a SVR 0.5864）。→ L0b 线性模型的高 R² 依赖少数高偏差对与最大残差分量，不满足 GATE-4 的“去掉关键单一组分不得决定性反转”。",
 "28. **F03 的 AMBIGUOUS flag 已解决——记录一致（更正上一条 flag 的解读）**：读 design08 decision_at 的命中规则后：包络 [6.269299, 10.653299] 跨过命中带 [7.365299, 9.557299]，F_low/F_high 是两个极端（未命中）见证，而中间可行 Lipschitz 函数（h(0.5)=z=7.428571，h(0.2)=7.428571，|h(0.2)−z|≤35×0.3）给出 F(0.2)=target=8.461299 的合法命中见证 → AMBIGUOUS 正确。同时 F02 独立复算：R(0.5)=1.202813060811328=L/(12√3)（差 3.9e−13，argmin m=0.5）；排序 demo 的记录 LP D_min 0.659484/D_max 7.906591 的见证满足全部约束、D 值精确重现，我们的可行网格采样落在 LP 区间内（1.499484/7.516734）。",
 "29. **NMA+DMA 外部集：组分级重叠、许可未核查、缺摩尔体积、非盲测（G01→G02 准备）**：DOI 10.1021/je9002515 是新的（不在 design06 37 DOI 与 BR02 中），但 DMA（FXHOOIRPVKKKFG）已是 design06 的组分 → 不是全新溶剂；许可未正式核查（ACS JCED 复用条款未审）；ThermoML 无密度 → NMA/DMA 的摩尔体积 V 缺失，冻结的 L0a/L0b 模型不能应用于该外部对（BLOCKER B004）；数值已在第 6 轮查看 → 任何评估只能称回顾性而非盲测。RK(K=2) 拟合：A0 −128.19→−42.92、RMSE 均值 0.3521 vs 零偏差基线 MAE 14.8971；dev 均值 −24.52（303.15 K）→ −7.90（393.15 K）。",
 "30. **单点电子描述符在 graph5 下没有带来增益，全块拼接反而崩塌（E08）**：Ridge eps 基准 R² 0.3392；+经典描述符 0.4726、+stratum 0.4398、+氢键对 0.4127、+ORCA 单点 0.3276、+GFN2 0.2707（变差）、+摩尔体积 0.3064（变差）；全部 7 块（51 维）R² 0.0517、Huber −0.6745。GFN2 特征值缺失 41.1%（110/119 对有缺失）、ORCA 49.6%（92/119），中位数插补 + 高维小样本导致过拟合。L0b 去掉 stratum 后 0.4793→0.3473。→ 在本设计下电子单点块无增益；不能推广为“电子结构无用”（无构象/L1/L2/L3/L4 块，无维度匹配对照）。",
 "31. **E08 跟进：电子块与同维噪声/置换不可区分；缺失模式本身与 stratum 一样有信息；完整案例仅 9（GFN2）/27（ORCA）对（E08）**：20 次同维噪声/行置换对照下，经典描述符（0.4726 vs 置换 p95 0.3300）、氢键对（0.4127 vs 0.3611）、stratum（0.4398 vs 0.3835）真实高于置换 p95；GFN2（0.2707 vs p95 0.3121）、ORCA（0.3276 vs 0.3412）未超过置换 p95；eps+16 个 GFN2 缺失标志 R² 0.4412 与 eps+stratum 相当 → 缺失模式极有信息，插补结果受覆盖混杂。完整案例：gfn2 全 16 列仅 9/119 对（+gfn2 使 R² 0.2801→−1.4022）、ORCA 全 6 列 27/119（0.0669→−0.0724）；子块 gfn2 偶极/ORCA 偶极/ORCA gap 在 27 对上为正（0.2153/0.2207/0.2313），极化率/前线轨道/D_orb_IP/env_amp 为负。→ 电子描述符的真实价值在当前覆盖下无法干净检验；需要补齐覆盖或完整覆盖的外部数据。",
 "32. **成本—精度前沿目前只有零成本点；D03 情景成本不是报价且精度未知（E14）**：所有实际精度点的新增 core-h 均为 0.0；+21 个 L1 对情景 31.5/63/126 core-h 仅为规划上限（未授权、非报价），且其可达精度未知；L2/L3 与补齐 GFN2/ORCA 覆盖未估价。→ 不能声称“多花算力可换多少精度”，也不能把情景成本当作预算请求的报价。另：OOF 重算与 E02/E04 逐位一致；模型排名随拆分类型反转（SVR_rbf_C10 graph5 0.0968 → LOSO 0.6981；gp_rbf_white 0.0122 → 0.6751）。",
 "33. **L0b 扩展特征的优势依赖训练样本量；约 19 个训练对时 L0b huber 崩塌（E14/E12 学习曲线）**：graph5 折内子采样（~19/38/57/76/95 训练对）：L0a ridge R² 0.2993→0.3064（早饱和），L0b ridge 0.1350→0.2854→0.3689→0.4557→0.4793，L0b EN 0.0919→0.4890；L0b huber 在 ~19 对时 R² −1.4272±1.2452、MAE 2.3864±0.5390，到 ~38 对才回到 0.1683；20% 训练量下 L0a ridge/huber/EN 均优于对应 L0b 模型。SVR 在 graph5 下各规模均弱（R² ≤0.097）。→ 小样本下简单 L0a 更稳；L0b 优势需 ~57+ 训练对。",
 "34. **G02 回顾性（非盲）外部评估：eps-only 简化模型在 NMA+DMA 上优于零/训练均值基线，但劣于神谕常数、跨 T R² 为负（G02）**：Ridge(α=1) [eps_a, eps_b] 训练于 119 个 design06 对（graph5 OOF R² 0.3392），应用于 NMA+DMA 10 个温度：预测 13.3371→6.3153，观测 mean|dev| 24.5170→7.8951；模型 MAE 5.5126、RMSE 6.2903、偏差 −5.5126、跨 T R² −0.432；零偏差基线 MAE 14.8971、训练均值基线 13.354、神谕常数（观测 T 均值）MAE 4.4666/RMSE 5.2565/R² 0。→ 简化模型只捕捉到趋势方向，T 斜率太平、全程低估；强非理想酰胺体系是压力测试，不是对完整 L0a/L0b 模型的检验；明确非盲、非确认性；L0a/L0b 因缺 V 仍无法评估（B004）。",
 "35. **按冻结 GATE-4 阈值的探索性判定：0/14 模型通过（E13）**：C1 效应量 12/14 通过（仅 L0b RF 不过）；C2 保守合取（E13 绝对 ΔMAE 聚类 bootstrap CI 上界<0 且本轮相对改善 bootstrap CI 下界>0）全部不通过——既有 E13 CI 对所有模型含 0（L0a huber −0.3092 [−1.0397,0.4101]），而本轮相对改善 CI 对 L0a huber 相对 MAE [0.0903,0.3932] 等不含 0（两套 bootstrap 分歧，已记录）；C3 仅 L0a SVR 通过（LOCO 0.1769、LOSO 0.4000、LOFO 0.1818；L0b ridge LOFO −1.7113）；C4 仅 L0a huber、L0b huber、L0b SVR 通过。逐对失败率（模型比均值基线差的对比例）29.41–44.54%（最佳 L0b SVR 29.41%、胜率 70.59%）；覆盖率 |err|≤1.0 最高 78.99%（L0b ET），均值基线 55.46%。→ 无模型满足 GATE-4 全部条件；这是探索性应用，非确认性检验。",
 "36. **模型间配对差异大多不显著；唯一稳健的 MAE 排序是 L0a huber 优于 L0a ridge/EN（E13）**：30 个配对比较（cluster bootstrap，34 分量，B=2000）中仅 2 个 ΔMAE 的 95% CI 不含 0：L0a ridge vs huber +0.215 [0.116, 0.317]、elasticnet vs huber +0.206 [0.112, 0.306]；0/30 个 ΔRMSE CI 不含 0；L0b 无任何显著配对差异；huber 在 L0a 的逐对胜率仅 30.2%/26.0%（靠尾部大误差对取胜）。→ 不能声称 L0b 线性模型优于 EN/huber/SVR，也不能声称 huber 在多数对上更好；30 个比较未做多重性校正。",
 "37. **泄漏审计 v2：三个 OPEN 项解决，但四个 RISK 保留（A05）**：L0b 列来源机检 PASS（13 数值列 + stratum，无目标/测量列）；折内插补/标准化扰动检验 PASS（测试折特征 +1000/−500 后重拟合参数与未改动行预测不变；全数据 scaler 会差 3.1118）；温度项 PASS（87/124 对有 >1 个 T、最多 11 个，但同对同折，无跨折温度泄漏）。保留 RISK：37 个溶剂跨图分量折（共享溶剂重叠）、有效样本量 < 行数（119 对在 36 分量）；新增 v1.2 特有 RISK：缺失模式有信息（缺失标志 R² 0.4412）、外部集组分重叠/许可未清/非盲回顾性。→ RCI10/RCI11 保持 EXPLORATORY，无确认性依据。",
 "38. **E01 区间未校准、弃权规则未对照 GATE-6 验证（E01）**：名义 90% 区间（训练折内留一折残差的经验分位数）实测覆盖仅 0.8403–0.9160（L0b EN 0.8403、huber 0.8992）；适用域为逐特征 min/max 盒，L0a 0.8908 / L0b 0.7647（13 vs 28 对出域）；L0b 弃权后 RECOMMEND 仅 84–91/119；save/load 往返预测一致（6/6）；弃权规则用零偏差参照与训练折残差容差，未对照冻结 GATE-6 阈值（0.50 / 0.90 / 0.10）→ GATE-6 保持 NOT_TESTED，不能声称区间可作置信区间或弃权已校准。",
 "39. **design06 的摩尔体积在论文之间混用两种尺度，且它是 L0b 优势的一部分来源（D02/E02）**：150 个（论文×组分）记录中 45 个在 cm³/mol、105 个在 L/mol（37 个 DOI 中 13 个用 cm³/mol）；同一溶剂在不同论文中尺度不同；两类样本目标分布差异大（mean|dev| 1.839 vs 0.860）；把 V 归一化到 L/mol 后 Ridge α=1 L0a R² 0.3064→0.3865、L0b 0.4811→0.4281，Huber L0a 0.3211→0.3914、L0b 0.4585→0.3917 → L0b 优势仍在但其大小依赖单位尺度，且 Ridge/Huber 的 L0a/L0b 排序翻转。同一原因使 Kirkwood–Frohlich 偶极分支（84 条曲线 18.4505）比无偶极分支（271 条 0.9973）更差，隐解 Kirkwood g 中位数 2.7×10⁸ 非物理。→ 任何把 V 用于确认性结论前必须先恢复每篇论文的体积单位；本次审计不修改 v1.1 冻结产物与 design06 输出。",
 "40. **Box–Cox 目标变换的对对级拟合提升是探索性的（E02）**：λ=0.25 使 L0a 的 OOF R² 0.6079 / MAE 0.9025，λ=0.5 使 L0b 0.5636 / 0.8953（对照未变换 L0b ElasticNet 0.4890）——但 λ 为本轮探索性选取、无预注册、无 CI 检验，不能声称改进成立。Redlich–Kister 逐曲线内拟合的 eps RMSE 很低（K=3 为 0.0687）但相对线性参照的偏差反而大（1.6794），说明它吸收过剩量却不遵循线性参照约定，低 RMSE 不可读作更好的混合规则。",
 "41. **更正：L0b 相对 L0a 的优势大部分是摩尔体积单位尺度的假象（D02 最终单位审计）**：按（论文×组分）正确分类后，L0b−L0a 的 R² 差距在单位归一化后由 0.1729→0.0381（Ridge，78% 被消除）、0.1811→0.0851（ElasticNet，53%）、0.1366→−0.0076（Huber，符号翻转）；V 列混着相差 1000 倍的两个总体，单一仿射标准化无法消除，尺度标志又与目标强相关（mean|dev| 1.839 vs 0.860）因而充当隐式论文指示变量；φ_ideal 几乎不受影响（只依赖比值，124 对中仅 1 对混合尺度）；上游溯源显示 design06 忠实复制了 design04/design05 的体积列 → 混用来自上游数据摄入。→ 上一轮“L0b 优势在归一化后仍存在”的表述被推翻；“扩展描述符带来增益”的解释力显著削弱；在从原始论文恢复每篇论文体积单位之前，任何基于 V 的确认性结论受阻（B005）。",
 "42. **单位判定已用独立参照（结构推导摩尔质量）确定并复现同一结论（D02）**：171 条（论文×组分）记录中 121 条 L/mol、50 条 cm3/mol，模糊 0 条、所选分支相对误差中位数 7×10⁻⁵；独立复现 L0b−L0a 差距解析后 Ridge 0.1729→0.0381、ElasticNet 0.1811→0.0851、Huber 0.1366→−0.0076（符号翻转）→ “L0b 的优势大部分是单位尺度假象”这一结论不再是启发式推断，而是被结构参照独立确认；解析后的 V 列只写入独立表，不修改 v1.1 冻结产物或 design06 输出；B005 仍 OPEN（需与原始来源逐篇核对）。",
 "43. **单位修正后 L0a 不劣于 L0b，已发布的 L0b 数字应读作受单位污染（D03 下游重算）**：重算脚本逐位复现已发布数字（L0b ridge 0.4793 / EN 0.4890 / huber 0.4577；L0a 0.3064/0.3079/0.3211；eps-only 0.3392）后，用解析后的 V 重算：L0b ridge 0.4246、EN 0.4553、huber 0.3838、SVR 0.1357，而 L0a ridge 0.3865、EN 0.3702、huber 0.3914、SVR 0.1363 → 更简单的 L0a 与 L0b 相当甚至更好；GATE-4（L0b ridge）原值 C1✓/C2✗/C3✗/C4✓ → 解析后 C4 亦✗（去 formamide 0.1646→0.0983、去最大残差 0.1343→0.1249），两种变体均 0 通过；逐对失败率 0.4118→0.3866。→ “L0b 扩展描述符带来增益”的解释不成立（至少在单位修正后），E03/E13/E14 中依赖 L0b 的结论需重述。",
 "44. **E13 的统计摘要在单位修正后同样改变（E13 单位修正重跑）**：嵌套分组 CV 下 L0b Huber 0.4798→0.4010（优势基本消失）、L0a Huber 0.3212→0.3920（成为最佳嵌套模型）；20 次分组重抽 R² L0a 全面上升（ridge 0.3515→0.4074）、L0b 全面下降（ridge 0.4500→0.4046、huber 0.4895→0.3814 且 SD 0.0621→0.1031）；绝对 ΔMAE 的 CI 不含 0 的模型集合也改变（L0b Huber 失去该性质，L0a SVR 新增该性质）→ 此前关于“哪个模型更稳健”的结论带有单位污染成分；两种变体下模型的相对 MAE 改善 CI 仍普遍跨 0。",
 "45. **E10 的分组泛化结论在单位修正后朝相反方向改变（E10 单位修正重跑）**：48 个（模型×协议×变体）组合中 5 处符号翻转、2 处由正变非正；**L0a 的 LOFO 失败部分源于单位假象**（ridge −0.0128→+0.1065、EN −0.0026→+0.1100、huber −0.0166→+0.0071 转为正），而 **L0b 的 LOFO 崩溃是真实的且更严重**（ridge −1.7113→−2.0586、huber −1.1978→−2.0965），且 **L0b 的“去 formamide”优势跌破 10% 门槛**（ridge 0.0996→0.0282、EN 0.1062→0.0549、huber 0.1710→0.0304）→ C4（单一组分移除不得反转）对 L0b 在单位修正后依然失败；两组鲁棒性叙述都必须重写。",
 "46. **E08 的不含 V 的块结论存活，但摩尔体积块由“无增益”翻为“有增益”（E08 单位修正重跑）**：eps 基准两变体同为 0.3392；add-one：经典描述符 0.4726→0.4726、氢键/组成对 0.4127→0.4127、stratum 0.4398→0.4398，三者在两个变体下都高于各自 20 次置换的 95% 分位（0.3300/0.3819、0.3611/0.3646、0.3631/0.3643）；删除经典描述符的伤害最大（0.2613→0.4650）；而**摩尔体积块 0.3064→0.3865，由低于置换 p95（0.3633）变为高于 p95（0.3411）与置换最大值** → 单位正确后 V 本身携带真实信息；同时“L0b 相对 L0a 的优势主要来自单位假象”仍成立（V 在扩展块里只有两列）。",
 "47. **单位假象的合并台账：95 行数值配对中 75 行变化、5 行符号翻转；核心负面结论单位无关，但特征集/模型/鲁棒性/C4 结论必须重述（UNIT_ARTEFACT_CONSOLIDATED）**：L0b−L0a 差距 Ridge 0.1729→0.0381、EN 0.1811→0.0851、Huber 0.1366→−0.0076（翻转）；L0b Huber 嵌套 0.4798→0.4010、L0a Huber 0.3212→0.3920（成为最佳嵌套模型）；L0b LOFO ridge −1.7113→−2.0586；L0b 去 formamide 0.0996→0.0282（跌破 10%）；GATE-4 的 C4 由通过变不通过。单位无关者：经典描述符 0.4726、氢键/组成对 0.4127、stratum 0.4398、eps-only 0.3392，且任何变体下都没有模型的相对 MAE 改善通过 bootstrap CI → 核心负面结论成立。B005 仍 OPEN，修正数字应视为候选而非定稿。",
 "48. **仓库内不存在可用的逐组分独立参照：B005 只能靠原始文献收口（D02 验证）**：design04 源表的 mw1/mw2 在 2788 行中有 1264 行（45%）与 ik_a/ik_b **互换**（直接误差中位 0.0，互换 0.0453），故上游 mw 不能充当逐组分参照；用其做单位检验在 114 条可比记录中有 4 条与结构参照不一致（残差中位 0.0742 vs 0.000289，p95 0.885）；InChIKey 键控的结构推导摩尔质量是唯一无顺序歧义的参照（2.9e−4），各修正重算据此；真正核对原始论文写明的摩尔体积属外部工作 → B005 仍 OPEN，修正数字仍为候选。",
 "49. **B005 部分推进：新外部源 10.1021/acs.jced.9b01100 既是首个含密度的外部源（解锁 B004），也给出首个逐组分独立摩尔体积参照（5/5 吻合 ≤0.19%、5/5 与 D02 判定一致）**：原始 XML 284795 B / sha256 dcfaed7698d49413，解析 318 行（介电常数 110 + 密度 98 + 折射率 110）、298 条混合物行、6 条纯组分密度行；V = M_式/ρ 给出参照摩尔体积，与 design06 记录值在两种尺度解释下比较后全部判为 L/mol 且残差 ≤0.19%；但该源只覆盖 6 个组分，其余溶剂仍需回原始论文核对，许可未正式核查、原始 XML 不入库。",
 "50. **资产登记完整性曾静默丢失 15 项（第 33 轮 git 恢复 builder 造成），已修复并加永久守卫**：现 135 个登记项 / 127 个在盘产物 / 0 个未登记；新增 scripts/uer_v1_2/audit/asset_register_completeness.py（audit/repair 两种模式），测试套件包含该守卫。",
 "51. **第一次含摩尔体积的外部评估（组合约定修正后）：冻结模型在弱非理想酮+二醇体系上高估但优于常数基线；round 38 的“量化迁移失败”结论作废（G04）**：新源 10.1021/acs.jced.9b01100 的 8 个二元体系（298.15 K，含密度）观测 mean abs dev 为 **0.3175–1.3228**（带符号 7 负 1 正 +0.0928），模型高估（偏差 +0.23 至 +0.91），最佳模型 L0a SVR（shipped 体积）MAE **0.3763**、单位修正后 L0b Huber 0.4634，均优于基线（训练均值 0.7368、零偏差 0.8063）→ 模型在这类**弱非理想**体系上可用；真实问题是外部偏差幅度比 design06 面板小一个量级，模型按训练分布给出 1–2 的预测而相对高估（标定问题，不是符号或排序问题）。过程教训：ThermoML 的摩尔分数变量属于 `VariableID/RegNum` 指定的组分（本源为组分 B）；按“组分 A”处理会让外部目标放大约一个量级并把结论从“可用”翻成“失败”，故外部数据解析必须先做端点自洽性检查（x=0 时 ε 应等于 ε_A）。评估仍为回顾性（非盲）、组分为酮+二醇、L0b 的 RDKit 块不可得故其实为 eps+V、仅 8 对。",
 "52. **外部高估被归因为回归均值效应而非分布外失效（G05）**：外部 regime 与训练分布几乎同分布（点级 |dev| 中位数 0.5141 vs 0.5081；对级 mean|dev| 范围 0.2646–1.0110 完全落在训练 0.0068–17.6043 内），故“分布外”解释被排除；在 design06 自身 87 个低偏差对（真实均值 0.6225）上，冻结模型样本内**平均**高估 +0.1072 至 +0.3631（相对 +17.2% 至 +56.9%；逐对为 59 对高估、28 对低估，高估的是整体水平而非每一对），而常数训练均值基线高估 +147.9% → 高估是“高偏差为主的训练分布”带来的系统性上偏（回归均值），模型在两个 regime 下都优于常数基线，但**不能把模型给出的偏差幅度当作可信的偏差估计**（直接关系 GATE-6）；限制：低偏差子集只是外部体系的代理、使用样本内预测、外部集仅 8 对。",
 "53. **对称性检验证明这是“对训练均值的幅度压缩”而非单边偏差（G06）**：在全部 119 个 design06 训练对上分箱，所有模型在最低箱（真实 0.2641）高估 +0.15 至 +0.36（SVR 在 0.5–1.5 箱几乎无偏 −0.0129）、在最高两箱（真实 7.091 / 15.9595）低估 −2.3 至 −6.3，预测对真实的斜率仅 0.6003（ridge_a1）/ 0.7351（SVR）/ 0.6569（huber，shipped）/ 0.6097（huber，修正后），而常数基线为 0.0；因此 G04 的外部高估被完全解释（外部体系真实偏差偏小，正落在压缩的高估区）；且模型在 6 个箱中的 5 个箱 |偏差| 小于常数基线（ridge_a1 与 huber 为 6/6；SVR 在 1.5–3 箱例外：0.565 > 0.500；最高箱 5.82 vs 14.42），排序远胜（Pearson r 0.78–0.90）→ **模型可用于排序/相对判断，但偏差幅度不可直接当作可信估计**（GATE-6 相关）；限制：样本内预测、最高两箱仅 5 对、外部集仅 8 对无法分箱。",
 "54. **再标定不是“幅度问题”的通用修复（G07+G08）**：分组交叉验证下外折的“预测对真实”斜率约为 1.0（huber L0b 1.0107、ridge_a1 L0a 0.9831、修正后 huber 0.9668），说明 G06 样本内测到的 0.60–0.74 **有一部分是样本内假象**；但低端高估在外折依然存在（最低两箱 +0.17 至 +0.40），高端低估更糟（huber >10 箱 −8.2）；保序再标定降低线性模型的外折 MAE（huber 1.0828→0.9948、ridge_a1 1.2707→1.1069），但对 SVR 无效（1.1261→1.1456）；线性再标定对谁都无效（SVR 1.1261→1.1738）。外部集上：线性再标定对**每个**模型都变差（L0a SVR 0.3763→0.8039），保序再标定帮到线性模型（修正后 huber 0.4634→0.3245、ridge_a1 0.9126→0.4924）但**让最好的模型变差**（L0a SVR 0.3763→0.4003）；外部仅 8 对，差异不具统计意义 → 结论：模型可用于排序，但其偏差幅度在两个 regime 下都需额外验证才可引用（GATE-6 仍未通过）。",
 ""]), encoding="utf-8")

(DOC / "07_DATA_PROVENANCE.md").write_text("\n".join([
 "# UER v1.2 — 07 DATA PROVENANCE（首批）", "", f"生成时间：{NOW}。", "",
 "- 资产/来源图：`outputs/uer_v1_2/audit/A04_LINEAGE_GRAPH.json`（314 资产节点、34 WP 节点、435 边；全部 314 个资产 canonical_path 在工作区存在）。",
 "- 冻结证据清单：`outputs/uer_v1_2/baseline/EVIDENCE_MANIFEST.json`（242 个文件逐个 sha256，清单摘要 `" + freeze["counts_at_freeze"]["evidence_manifest_sha256"][:16] + "…`）。",
 "- 关键数据源：design06 混合物面板（124 对 / 37 DOI / 36 图分量）；BR02 独立数据集（33 ε 点 / 11 V^E 点）；n=9 L1 表；v1.1 量子化学与 MD 证据 JSON。",
 "- 泄漏审计：`outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT.json`（14 项；10 PASS、2 RISK、1 OPEN、1 NOT_APPLICABLE）。",
 "- 外部数据检索（G01）：IN PROGRESS —— 尚未检索/冻结任何新的外部数据集；下一轮执行。", ""]), encoding="utf-8")

(DOC / "08_METHODS.md").write_text("\n".join([
 "# UER v1.2 — 08 METHODS（首批）", "", f"生成时间：{NOW}。", "",
 "## 1. 四点能量循环（C02）", "", "EA_vert = E+(Rc) − E0(Rc)；EA_ad = E+(Rc) − E0(Rr)；λ0 = E0(Rc) − E0(Rr)；λ+ = E+(Rr) − E+(Rc)；闭合恒等式 EA_ad = EA_vert + λ0 = (E+(Rr) − E0(Rr)) − λ+。",
 "所有能量取自 v1.1 已入账的 wB97X-D4/def2-TZVP/SMD 单点（RCI15 NDO 扩展 5–8 的 AO 密度单点作业），零新增算力；转换常数 27.211386245988 eV/Eh。", "",
 "## 2. 功效模拟（A06）", "", "L0 = 2 个预测子；z 与 x1 相关 0.3；y = 0.5x1 − 0.3x2 + γz + N(0,1)；OLS；统计量 ΔR²_LOO = R²_LOO(L0+z) − R²_LOO(L0)；每个设置 1500 次重复；零假设 95% 分位为临界值；种子 2026122601。设计效应 n_eff = n / (1 + (m−1)ρ)，m = 119/36。", "",
 "## 3. 运行防护（A08）", "", "`scripts/uer_v1_2/common/run_guard.py`：run_id、sha256、原子写、默认拒绝覆盖、拒绝写入冻结 v1.1 证据目录、环境清单。", ""]), encoding="utf-8")

(DOC / "13_REPRODUCIBILITY.md").write_text("\n".join([
 "# UER v1.2 — 13 REPRODUCIBILITY", "", f"生成时间：{NOW}。", "",
 "```bash", "PY='E:/Claude Code/electrolyte-solvent-workspace/99_local/environments/unified/Scripts/python.exe'", "cd 'E:/Claude Code/electrolyte-solvent-workspace/05_code/uer-v1.2-boundary'",
 "$PY -X utf8 scripts/uer_v1_2/audit/build_wp_register.py", "$PY -X utf8 scripts/uer_v1_2/audit/a01_baseline_freeze.py", "$PY -X utf8 scripts/uer_v1_2/audit/a02_a03_acceptance_traceability.py",
 "$PY -X utf8 scripts/uer_v1_2/audit/a04_a05_lineage_leakage.py", "$PY -X utf8 scripts/uer_v1_2/statistics/a06_power_simulation.py", "$PY -X utf8 scripts/uer_v1_2/quantum/c01_state_table.py", "$PY -X utf8 scripts/uer_v1_2/quantum/c02_four_point_cycle.py",
 "$PY -X utf8 scripts/uer_v1_2/reporting/build_v12_docs.py", "$PY -X utf8 -m pytest tests/uer_v1_2 -q -p no:cacheprovider", "```", "",
 "所有 v1.2 输出位于 `outputs/uer_v1_2/`、`registry/uer_v1_2/`、`docs/uer_v1_2/`；历史 v1.1 证据只读。", ""]), encoding="utf-8")

(DOC / "15_NEXT_RESEARCH.md").write_text("\n".join([
 "# UER v1.2 — 15 NEXT RESEARCH（下一批可执行步骤）", "", f"生成时间：{NOW}。", "",
 "## 已完成（首批，零新增算力）", "", "- A01 版本冻结 + BASELINE_DELTA_AUDIT；A02 RECOVERY_ACCEPTANCE（18 行）；A03 20 问逐字映射；A04 来源图（314 资产 / 435 边）；A05 泄漏审计（14 项，2 个确认风险）；A06 功效模拟；A08 run_guard；C01 状态表首版（19 个 NDO 态对）；C02 四点循环（4 个 wB97X 态，闭合 <1e-9 eV）。", "",
 "## 下一批（仍以零新增算力为主）", "",
 "1. **B01–B04**：从 v1.1 证据中整理方法对齐子集（GFN2 / B3LYP / r2SCAN-3c / wB97X-D4 的 EA、偶极、极化率、gap、IP 等），计算 Spearman/Kendall/top-k/最坏 regret 与绝对误差；B04 区分均值平移与斜率/家族偏差。",
 "2. **C03/C04**：整合 DME/EC2 的自旋、Δρ、NDO、Hirshfeld、Mulliken、Löwdin、rms、IPR、SOMO 到 ELECTRON_LOCALIZATION_ATLAS.csv；整理 cis/trans 几何与相对能量。",
 "3. **D01–D03**：读取 design06 面板与 BR02，生成 124 对主表与非理想性终点；按 D03 分层候选池 + 预算/功效模拟给出采样清单（不提交 HPC）。",
 "4. **E01–E03**：实现统一模型接口与经典基线（摩尔/体积线性、Lichtenecker、Looyenga、RK1–3），在冻结拆分上复现 RCI10 的 EXPLORATORY 结果作为诊断基线。",
 "5. **F01–F03**：恢复 DESIGN08 理论资产并独立复核数学边界；构造不可辨识性反例。",
 "6. **G01**：实际检索公开外部数据（NIST ThermoML、开放补充材料、Zenodo/Figshare/Dryad 等），登记 DOI/表号/温度/单位/方法；不得把仅 DOI 未见当作独立。",
 "", "## 需要新算力（未授权前不做）", "", "- C05 剩余：wB97X NDO for DME CN=2 与 n=1（估计每个态 4 个 SP ≈ 1–2 core-h 量级，待预算批准）；C06 弥散基组与电子束缚审计；C07/C08/C09 状态竞争与弛豫路径。", ""]), encoding="utf-8")

(DOC / "10_FIRST_BATCH_FINDINGS.md").write_text("\n".join([
 "# UER v1.2 — 10 FIRST BATCH FINDINGS（滚动：零新增算力分析结果）", "", f"生成时间：{NOW}。", "",
 "## 1. C02 四点能量循环（wB97X-D4/def2-TZVP/SMD，单位 eV）", "",
 "| 态 | EA_vert | EA_ad | λ0 | λ+ | EA@Rr | 垂直附着是否束缚 |", "|---|---|---|---|---|---|---|"] + [
 f"| {k} | {v['EA_vert_eV']:+.5f} | {v['EA_ad_eV']:+.5f} | {v['lambda0_eV']:.5f} | {v['lambda_plus_eV']:.5f} | {v['EA_at_Rr_eV']:+.5f} | {'是' if v['vertical_attachment_bound'] else '否'} |" for k, v in S.items()] + [
 "", "- 闭合恒等式 EA_ad = EA_vert + λ0 = (E+(Rr)−E0(Rr)) − λ+ 对四态全部成立（残差 <1e-9 eV，恒等式核验）。",
 "- **DME CN=4 的垂直附着在 wB97X 层级不束缚（−0.04079 eV）**；其正的绝热 EA（+0.60152 eV）几乎全部来自中性重组能 λ0 = +0.64231 eV。",
 "- λ0 排序：EC2 trans 0.74071 > DME CN=4 0.64231 > EC2 cis 0.27154 > DME CN=3 0.21361 eV。λ0 不随配位数单调，两个 EC2 构象之间也相差 0.47 eV。", "",
 "## 2. B01–B04 方法边界（v1.1 已有 EA 证据表；4 个 Li⁺–溶剂络合物 × 3 层级）", "",
 "- **B01**：对齐子集 = EC、DME、乙腈、DMC 的 Li⁺ 络合物，垂直自由基单点，全部在同一冻结 r2SCAN 阳离子几何；层级 = r2SCAN-3c/def2-mTZVPP、wB97X-D4/def2-TZVP、wB97X-D4/def2-TZVPD。",
 "- **B02**：r2SCAN-3c 相对 wB97X-D4/def2-TZVP 的垂直 EA：MAE 0.1158 eV、偏差 −0.1158 eV、最大绝对误差 0.1303 eV；**Pearson r = 0.9089 但 Spearman = 0.40、Kendall τ = 0.333**。TZVPD 相对 TZVP 的 EA 变化仅 +0.0157 eV（MAE 0.0157，排序不变 rho=1.0）。Li Löwdin 自旋：r2SCAN 与 wB97X/TZVP 的 MAE 仅 0.0050；但 wB97X 从 TZVP 换到 TZVPD 时 Li Löwdin 自旋在 4 个体系中 3 个下降约 0.13（0.987→0.855、0.967→0.836、0.979→0.847；乙腈仅 −0.026），EA 却只变 +0.016 eV——**弥散增广对能量几乎无影响，对 Li 自旋布居影响可达 ~0.13**，尽管四者标签仍为 LI_CENTERED。",
 "- **B03**（描述性，n=4）：5 个协议数据集 × 4 个裸溶剂；10 对协议中 9 对存在排序反转；裸溶剂绝热 r2SCAN 与 Li 络合物垂直/绝热 r2SCAN 的排序 **Spearman = −1.0（完全反序）**；裸溶剂绝热 r2SCAN vs 高层级绝热 rho=0.80（仅 1 对反转：ec↔dme）；Li 络合物垂直 vs 绝热 rho=1.0。→ 排序不仅依赖方法，更依赖**状态定义（裸溶剂 vs Li 络合物、垂直 vs 绝热）**。",
 "- **B04**：r2SCAN→wB97X/TZVP 的 EA 位移均值 +0.1158 eV、SD 0.0144 eV（范围 +0.100 到 +0.130）；**加一个常数偏移可把 MAE 从 0.1158 降到 0.0121 eV，但排序完全不变（Spearman 仍 0.40）**：常数校准能修绝对值，不能修排序。", "",
 "## 3. D01/D02 混合物面板主表与非理想性终点", "",
 "- D01：124 对、5190 个点；按 RCI04 定义重算的 `dev_mean` 与 RCI04 面板逐对一致（最大差 5e-7，来自舍入）：min 0.006774、median 0.808311、max 17.604289、mean 1.5431（RCI04 报告 0.0068/0.8083/17.6043/1.5431）。118 对在 118-train 子集内；9 对映射到 n=9 L1 表。",
 "- D02（首版）：119 个有目标的对上，MAD 中位数：摩尔线性 0.8083、Lichtenecker 0.7640、Looyenga 0.6122；同时给出带符号均值、最大绝对偏差、正偏差比例、曲线不对称度（max−min）与相对偏差。**带符号均值接近零是线性终点的构造性质，绝不能单独作为主终点**（会掩盖正负抵消）。",
 "- 局限：L2/L3 逐对标记在 v1.1 证据中只有汇总计数（4/124、6/124），未伪造逐对标记；RK 系数与曲线级拟合留待下一轮。", "",
 "## 4. E01–E03 统一模型接口与经典/线性基线（design06，119 对，target dev_mean）", "",
 "- **E01**：`outputs/uer_v1_2/q4/E01_MODEL_CARDS.json`；12 个模型的卡片（类别、描述、特征来源、成本类别）；所有预处理（中位数插补 + 标准化）在训练折内拟合。",
 "- **E02**：成对层面的经典混合规则（摩尔线性/体积线性/Lichtenecker/Looyenga）都预测偏差为零 → 同一个零预测器（R² −0.3386，MAE 1.5431）；训练均值基线 R² −0.0277、MAE 1.3651。它们是物理零基线，不是竞争模型。",
 "- **E03（graph5 折，与 RCI10 完全复现）**：mean 1.3651；ridge_a1 R² 0.3064 / MAE 1.2707；elasticnet R² 0.3079 / MAE 1.2624（与 RCI10 数值逐位一致）。新增：OLS 0.3018/1.2801、ridge_a0.1 0.3023/1.2790、ridge_a10 0.3285/1.2134、elasticnet_a0.1 0.3091/1.2240、PLS2 **0.3862**/1.2465、Huber 0.3211/**1.0559**、BayesianRidge 0.3125/1.2554、ARD 0.2973/1.2511（L0a 端点特征）。",
 "- L0b 扩展纯组分特征：OLS 0.4597、ridge_a1 0.4793、elasticnet_a0.03 **0.4890**、BayesianRidge 0.4815、ARD 0.4873；PLS2 降到 0.2726。→ **在相同分母下，线性模型用扩展纯组分描述符可到 R²≈0.49，已超过 RCI10 报告的 L0a 最佳 0.31**；RCI10 的“弱可预测”表述主要受端点特征集限制。",
 "- **LOSO 诊断**（每个对在其任一溶剂被留出时进入测试；每对只保留最后一次折的预测）：L0a ridge R² 0.5129 / MAE 1.1645；L0b elasticnet R² **0.6380** / MAE 0.9785、ridge 0.6313 / 0.9869。→ 去掉共享溶剂泄漏后误差并未变差，反而更好；说明 graph5 折的难度来自别的结构（成分簇），而不是共享溶剂本身。但 LOSO 的训练集包含同一对的另一溶剂 → 仍非独立来源验证。",
 "- 局限：超参数先验固定（无嵌套调参）；无置信区间（E13）；仅 L0 特征；LOSO 的 n_scored=119 是逐对一次预测，不是独立重复。", "",
 "## 5. C03/C04 电子定位图谱与 EC2 trans/cis 结构与能量复核", "",
 "### 5.1 C03 ELECTRON_LOCALIZATION_ATLAS（19 个态对；其中 6 个有实空间/分区数据）", "",
 "| 态（方法） | NDO Li Löwdin | Voronoi Li 自旋 | Hirshfeld Li | Löwdin Li 自旋 | Mulliken Li 自旋 | rms (Å) |", "|---|---|---|---|---|---|---|",
 "| DME CN=4 垂直（r2SCAN） | 0.6647 | 0.0207 | 0.2736 | 0.6623 | 1.1987 | 3.636 |",
 "| DME CN=4 弛豫（r2SCAN） | 0.8302 | 0.3851 | 0.6274 | 0.8297 | 1.0880 | 2.842 |",
 "| EC2 trans 弛豫（r2SCAN） | 0.0366 | 0.01424 | — | 0.03294 | 0.03150 | 3.290 |",
 "| EC2 trans 弛豫（wB97X） | 0.0459 | 0.01403 | — | 0.04072 | 0.04714 | 2.788 |",
 "| EC2 cis 弛豫（r2SCAN） | 0.9444 | 0.80181 | — | 0.94630 | 1.0120* | 2.485 |",
 "| EC2 cis 弛豫（wB97X） | 0.9711 | 0.88002 | — | 0.97305 | 1.00838 | 2.453 |",
 "", "* r2SCAN cis Mulliken 值取自 v1.1 摘要（1.0120），其余均从证据 JSON 直接读取。**注意**：NDO 的 Li Löwdin 权重（AO 空间差密度分解）与实空间 Voronoi 自旋分数不是同一个量，不能互相换算或当作概率；表中并列报告。分区层级 Mulliken > Löwdin ≈ NDO > Hirshfeld > Voronoi 在所有 6 个态一致。",
 "### 5.2 C04 EC2 trans/cis 结构复核（从冻结 job.xyz 直接重算）", "",
 "| 层级 | 构象 | 态 | Li–O 距离 (Å) | CN(<2.6 Å) | EC 羰基 C=O (Å) | EC 环 C–O (Å) |", "|---|---|---|---|---|---|---|",
 "| wB97X | trans | radical | **1.890; 1.898; 2.053**; 3.433; 3.439; 4.118 | **3** | 1.214（正常）; **1.278（拉长）** | 1.322/1.324; **1.408/1.478（不对称）** |",
 "| wB97X | trans | cation | 1.846; 1.849; 3.343; 3.348; 4.056; 4.058 | 2 | 1.216; 1.216 | 1.319/1.321; 1.320/1.322 |",
 "| wB97X | cis | radical | 1.933; 1.949; 3.326; 3.371; 4.049; 4.146 | 2 | 1.210; 1.211 | 1.325/1.329; 1.326/1.327 |",
 "| wB97X | cis | cation（鞍区驻点） | 1.850; 1.850; 3.310; 3.328; 4.053; 4.055 | 2 | 1.216; 1.216 | 1.319/1.321; 1.320/1.322 |",
 "| r2SCAN | trans | radical | 1.735; 1.881; 3.343; 3.671; 4.016; 4.093 | 2 | 1.218; 1.279 | 1.329/1.331; 1.429/1.448 |",
 "| r2SCAN | trans | cation | 1.831; 1.857; 3.403; 3.935; 3.938; 4.083 | 2 | 1.217; 1.219 | 1.328/1.328; 1.327/1.329 |",
 "| r2SCAN | cis | radical | 1.926; 1.939; 3.278; 3.280; 4.039; 4.128 | 2 | 1.216; 1.216 | 1.333/1.338; 1.334/1.335 |",
 "| r2SCAN | cis | cation | 1.860; 1.861; 3.357; 3.368; 4.075; 4.079 | 2 | 1.220; 1.220 | 1.328/1.329; 1.328/1.329 |",
 "", "- **新结构发现**：wB97X 层级 trans 自由基极小有**三个**短 Li–O 接触（1.890/1.898/2.053 Å，第三个 2.053 Å 在 2.2 Å 与 2.6 Å 阈值下都计入 → CN=3），而其阳离子只有 CN=2（1.846/1.849）；cis 自由基与阳离子均 CN=2。r2SCAN 的 trans 自由基第三个接触在 3.343 Å（CN=2）→ **trans 自由基的 Li 配位数是方法依赖的**（r2SCAN CN=2 vs wB97X CN=3）。",
 "- **配体形变**：wB97X trans 自由基有一个 EC 的羰基 C=O 拉长到 **1.278 Å**（另一个 1.214 Å），环 C–O 变为 **1.408/1.478 Å**（正常 ~1.32/1.45 或 1.32/1.32），即电子定域在一个 EC 上并伴随该 EC 的环/羰基不对称形变；cis 自由基两个 EC 对称（C=O 1.210/1.211，环 C–O 1.325–1.329）。r2SCAN trans 自由基也见同类形变（C=O 1.279；环 1.429/1.448）但第三个 Li–O 未成键（3.343 Å）。",
 "- **能量**（wB97X）：cis−trans E_opt +0.4345 eV、ΔH +0.5080、ΔG +0.5351 eV；EA_elec trans 1.7600 vs cis 1.3237（cis 阳离子为平坦鞍区驻点）、EA_ZPE 1.8427 vs 1.3287 eV；r2SCAN EA trans 1.6845 vs cis 1.2866 eV。trans 是更低电子能极小，cis 是亚稳构象极小；**未计算 cis↔trans 路径或势垒**。", "",
 "## 6. D03 采样设计、F01–F03 DESIGN08 边界复核、G01 外部数据源候选", "",
 "### 6.1 D03 候选池（124 对，仅用已发表 design06 测量分层；零新增算力）", "",
 "- 非理想性三分位切点（dev_mean）：q1 = 0.4777、q2 = 1.3463。",
 "- 新 L1 二体计算优先级：**P1（高非理想性、无 L1、且有目标点数 ≥10）= 34 对**；P2（其余无 L1 有目标）= 76 对；已有 L1 = 9 对；无目标 = 5 对。",
 "- 与 D03 目标的差距：L1 30–50 对需 **+21 至 +41 对**；L2 15–25 需 +11 至 +21；L3 12–20 需 +6 至 +14；L0–L4 共同 ≥12 需 +10 至 +18（当前仅 2）。",
 "- 预算情景（每对二体成本仅为规划假设，非报价）：+21 对 × 1.5 / 3 / 6 core-h = **31.5 / 63 / 126 core-h**；+41 对 = 61.5 / 123 / 246 core-h。→ 只有 ≤1.5–2 core-h/对 才可能装进第一批 50 core-h 上限；3 core-h/对即需第二批授权。**未提交任何作业。**",
 "- 聚类下的有效样本：计划 L1 规模 30/40/50 对，ICC 0.1 时 n_eff = 24.4/32.5/40.6；ICC 0.2 时 20.5/27.4/34.2；对应 A06 的 ΔR²=0.10 功效约 0.26–0.70（ICC 0 时）。→ 即使达到 50 对，若存在中等聚类效应，功效也只有 ~0.4–0.5。",
 "### 6.2 F01–F03 DESIGN08 理论资产复核", "",
 "- **F01**：`outputs/design08` + `docs/design08` 共 **40 个文件**全部存在并逐个 sha256 登记；`THEORY_CHECKS.csv` **16/16 通过**；WITNESSES 的 `midpoint` 与 `same_obs` 两组见证均存在。",
 "- **F02（独立 numpy 复核，仅经典中点几何）**：sup_{[0,1]} x(1−x)|x−1/2| = 1/(12√3) = **0.0481125224**，在 x*=(3−√3)/6=0.211325 取得；我们的 200001 点网格值与解析值差 1.6e−14。中点见证 h_± = ±10(x−1/2)：斜率 ±10（最大数值斜率 10.0000000000008），**在 x=0.5 处同为 0，但端点值相反（h₊: −5→+5；h₋: +5→−5）**，二者最大差 10；其包络半宽 L/(12√3) = 0.4811252243（记录值用 1001 点网格得 0.48112431，差 9.1e−7，与网格离散化一致）。**这是经典 Lipschitz 插值几何，不是新定理。**",
 "- **F03（不可辨识性见证记录）**：`WITNESSES.json` same_obs 给出 compatible=True、gap=−6.4、两个见证（sign −1/+1）。但 `SAME_OBS_DIFFERENT_DECISIONS.csv` 的唯一一行在 x=0.2 处 F_low=6.269299、F_high=10.653299、target=8.461299、tol=1.096 → 命中带 [7.365299, 9.557299]，**两个极值见证都落在带外**，因此该行的 `state=AMBIGUOUS` **无法仅凭这一行重新推出**——需读取 design08 的命中/决策定义后再用；已作为审计 flag 记录，不断言其为错。该见证为合成数学示例（data_note 明言非实验声明），不能描述成真实溶剂对。",
 "### 6.3 G01 外部数据源候选（仅检索记录，尚未下载/解析/许可核查/冻结）", "",
 "- 共记录 **10 个候选**：HIGH 2、MEDIUM 3、LOW-MEDIUM 1、LOW 2、NOT_RELEVANT 2。",
 "- 首选待取：[NIST ThermoML 10.1021/je9002515](https://trc.nist.gov/ThermoML/10.1021/je9002515.xml)（303.15/313.15 K 摩尔分数–εr）、[NIST ThermoML 10.1016/j.jct.2011.07.021](https://trc.nist.gov/ThermoML/10.1016/j.jct.2011.07.021.xml)（298.2/308.2 K）、[ThermoML Converter 097187](https://www.stuchalk.domains.unf.edu/trc/datasets/view/097187)、[116911](https://www.trc.stuchalk.domains.unf.edu/datasets/view/116911)。",
 "- [Figshare 10.1021/je1000632.s001](https://data-staging.niaid.nih.gov/resources?id=figshare_2731678) 很可能是文献汇编（Jouyban–Acree/Abraham 训练集）→ 不能自动算独立来源；[ACS JCED 10.1021/acs.jced.9b01100](https://pubs.acs.org/jceaax/article-abstract/65/4/1886/1468980/) 为付费墙文章需查开放补充；RepOD VVFAEP（硝基苯–癸烷临界混合物）与 3 个 Zenodo/EPFL 数据集（表面活性剂/盐水/冰/仿体）判为 LOW 或 NOT_RELEVANT。",
 "- **独立性规则**：DOI 不在 design06 的 37 个 DOI 与 BR02 DOI 中；不是 design06 来源的二次汇编；许可允许复用；解析成带 sha256 的冻结文件并通过单位/组成基准检查。", "",
 "### 6.4 G01 实际抓取与解析结果（2026-12-26 后续；网络抓取 + 解析，零新增量化算力）", "",
 "| 文件 | 来源/体系 | 数据 | 与 design06 关系 | sha256 前 16 位 |", "|---|---|---|---|---|",
 "| `10.1021_je9002515.xml` | Swiergiel & Jadzyn, J. Chem. Eng. Data 2009, 54, 2296–2300；N-甲基乙酰胺 (NMA, InChIKey OHLUUHNLEMFGTQ-UHFFFAOYSA-N) + N,N-二甲基乙酰胺 (DMA, FXHOOIRPVKKKFG-UHFFFAOYSA-N) | 静态相对介电常数 **130 行**（10 个纯组分/纯端点 + 110 混合物点）+ 电导率 130 行；T = 303.15–393.15 K（10 个温度）；x 为 NMA 的摩尔分数 | **新**：DOI 不在 design06 的 37 个 DOI 中，也不在 BR02 DOI（10.18596/jotcsa.1349140）中 | `e3b7b25d5181fd53` |",
 "| `10.1016_j.jct.2011.07.021.xml` | J. Chem. Thermodyn. 2012；2-乙基-1-己醇 + 1,2-丁二醇，及 1,4-二氧六环 + 1,2-丁二醇 | 相对介电常数 111 行（3 个纯组分 × 3 T + 48 + 54 混合物点）；T = 298.2/308.2/318.2 K | **已在 design06 中** → 不能算独立；仅用于解析器交叉校验 | `6bba0fe8b1a4dbfd` |", "",
 "- **解析器交叉校验（强证据）**：对第二个文件的两个二元系，我们的解析结果与 design06 的 `eps_meas` 逐点比对：2-乙基-1-己醇+1,2-丁二醇 **48/48 点匹配，最大绝对差 0.0**；1,4-二氧六环+1,2-丁二醇 **54/54 点匹配，最大绝对差 0.0**。→ 说明我们的 ThermoML 解析（含摩尔分数变量指向哪个组分、温度匹配）与 design06 的编译口径一致。",
 "- **新体系 NMA + DMA 的摩尔分数线性偏差**（dev = ε_mix − [x·ε_NMA + (1−x)·ε_DMA]，同一 T 的纯端点取自同一文件）：90 个内点（0<x<1）；**均值 −14.8971，MAD 14.8971，范围 −33.2302 至 −3.447，全部为负**——与论文摘要“permittivity deviations from the concentration additive rule are strongly negative, fitted to Redlich–Kister”方向一致。",
 "- **范围限制**：NMA+DMA 是强氢键酰胺体系（高非理想性端），不属于典型碳酸酯/醚电解液溶剂；它可作为“强非理想性外部反例/压力测试”，不能直接当作电解液溶剂外推验证。",
 "- **尚未完成**：许可/复用条款尚未核查；未冻结为正式分析数据集（仍是 raw + tidy 解析产物）；密度、黏度、过量焓/体积、折射率等其它性质未检索；NIST 文件之外的 8 个候选未验证；未做与 design06 的 DOI 级/分子级去重图审计（除 DOI 比对）。", "",
 "## 7. E04–E06 模型族扩展与 E13 聚类 bootstrap 置信区间（design06，119 对，target dev_mean）", "",
 "### 7.1 graph5 折（与 RCI10/E03 同协议）下的点估计 R² / MAE", "",
 "| 模型类 | 代表模型 | L0a R² / MAE | L0b R² / MAE | 备注 |", "|---|---|---|---|---|",
 "| E03 线性/稀疏 | Ridge α=1 | 0.3064 / 1.2707 | 0.4793 / 1.1707 | E03 |",
 "| E03 线性/稀疏 | ElasticNet α=0.03 | 0.3079 / 1.2624 | **0.4890** / 1.1597 | L0b 的 R² 最佳 |",
 "| E03 线性/稀疏 | Huber | 0.3211 / **1.0559** | 0.4577 / 1.0828 | L0a 的 MAE 最佳 |",
 "| E04 核 | SVR rbf C=10 | 0.0919 / 1.1261 | 0.0968 / 1.0747 | 核模型在 graph5 下很弱 |",
 "| E04 核 | GP rbf+white | 0.0122 / 1.2105 | −0.1038 / 1.2666 | |",
 "| E04 核 | KernelRidge rbf α=1 | −0.1049 / 1.1867 | −0.1683 / 1.2044 | |",
 "| E05 树 | ExtraTrees (400) | 0.0222 / 1.1621 | −0.0158 / 1.1255 | |",
 "| E05 树 | HistGBR | 0.0995 / 1.4876 | 0.1640 / 1.2900 | |",
 "| E05 树 | XGBoost | −0.1058 / 1.1964 | 0.0905 / 1.1376 | |",
 "| E05 树 | RandomForest | 0.0116 / 1.1706 | −0.0718 / 1.3295 | |",
 "| E06 小样本物理 | 三次样条加性 + Ridge（GAM 型） | 0.0500 / 1.1926 | 0.0530 / 1.2214 | |",
 "| E06 小样本物理 | 二次多项式 + Ridge α=10 | −0.6289 / 1.3324 | 0.4127 / 1.1208 | 仅 L0b 接近线性 |", "",
 "→ **在 graph5 折下，线性/稀疏模型（L0b R² 0.46–0.49）明显优于核方法、树模型和样条模型（R² ≤ 0.16）**；核/树模型对 119 对的小样本没有带来增益。",
 "### 7.2 LOSO 诊断（73 个溶剂，每对一次预测）下的 R² / MAE", "",
 "| 模型 | L0a R² / MAE | L0b R² / MAE |", "|---|---|---|",
 "| SVR rbf C=10 | **0.6981 / 0.8248** | 0.5427 / 0.8705 |",
 "| GP rbf+white | 0.6751 / 0.8756 | 0.5415 / 0.8784 |",
 "| XGBoost | 0.5594 / 0.8565 | 0.5468 / 0.8688 |",
 "| ExtraTrees | 0.4403 / 0.9167 | 0.4043 / 0.8812 |",
 "| KernelRidge rbf | 0.4268 / 0.9986 | 0.0615 / 1.1168 |",
 "| 样条加性 Ridge | 0.4917 / 1.0331 | 0.5008 / 1.0250 |",
 "| （E03 线性）ElasticNet L0b | — | 0.6380 / 0.9785 |", "",
 "→ **排序在两种拆分间反转**：graph5 下线性模型最好（0.49 vs ≤0.16），LOSO 下核方法/GP 最好（0.70/0.68，L0a 甚至优于线性 L0a 0.51）。这是 H1209（信息增益/模型表现依赖拆分与模型族）的直接证据，也说明**不能仅凭 graph5 的 R² 宣布某类模型或某层信息无效**。",
 "### 7.3 E13 聚类 bootstrap 95% CI（119 个有目标的对 → 34 个图分量重采样，B=2000；OOF 预测固定）", "",
 "| 模型（特征集） | R² 点估计 [95% CI] | MAE 点估计 [95% CI] | ΔMAE vs 均值基线 [95% CI] |", "|---|---|---|---|",
 "| ridge_a1（L0a） | 0.3064 [−0.4681, 0.4599] | 1.2707 [0.7822, 1.8651] | −0.0945 [−0.8850, 0.6529] |",
 "| elasticnet_a0.03（L0a） | 0.3079 [−0.2855, 0.4575] | 1.2624 [0.7816, 1.8010] | −0.1027 [−0.8184, 0.6633] |",
 "| huber（L0a） | **0.3211 [0.0868, 0.4168]** | 1.0559 [0.6121, 1.5854] | −0.3092 [−1.0397, 0.4101] |",
 "| ridge_a1（L0b） | 0.4793 [−0.4654, 0.6555] | 1.1707 [0.7871, 1.6280] | −0.1945 [−0.8662, 0.4588] |",
 "| elasticnet_a0.03（L0b） | 0.4890 [−0.4032, 0.6690] | 1.1597 [0.7642, 1.6338] | −0.2055 [−0.8593, 0.4567] |",
 "| huber（L0b） | 0.4577 [−0.7202, 0.6718] | 1.0828 [0.7148, 1.5007] | −0.2823 [−0.9579, 0.3949] |",
 "| mean_baseline（L0a） | −0.0277 [−0.3677, −0.0163] | 1.3651 [0.9039, 1.9335] | 0 |", "",
 "→ **诚实结论**：在 34 个图分量的聚类 bootstrap 下（119 个有目标的对覆盖 34 个图分量；124 对全panel为 36 个），除 huber/L0a 的 R² 之外，所有模型的 R² CI 都跨 0；**所有模型相对均值基线的 ΔMAE 的 95% CI 都包含 0**（例如 huber/L0a 点估计 −0.31，但 CI [−1.04, 0.41]）。即：点估计上线性模型比均值基线好，但以图分量为聚类单位时，**没有证据把这种改善与抽样波动区分开**。这不是说模型无效，而是说 34 个簇的样本量不足以支持确认性推断（与 A06 的功效结论一致）。", "",
 "## 8. E13 扩展：嵌套分组 CV（内层选超参）与折重抽方差——回答“CI 宽是簇少还是模型/拆分不稳”", "",
 "### 8.1 嵌套分组 CV（外层 = 预注册 graph5 折；内层 = 训练折内按图分量分组 4 折，按内层 MAE 选超参）", "",
 "| 特征集 | 模型 | 外层 R² | 外层 MAE | 外层 RMSE | 各外折选中的超参 |", "|---|---|---|---|---|---|",
 "| L0a | ridge | 0.2886 | 1.1452 | 2.2368 | [100, 10, 100, 10, 100] |",
 "| L0a | elasticnet | 0.2936 | 1.1549 | 2.2288 | [0.3, 0.3, 0.3, 0.1, 0.3] |",
 "| L0a | huber | **0.3212** | **1.0548** | 2.1850 | [0.1, 0.1, 0.1, 0.1, 0.1] |",
 "| L0a | svr | 0.0514 | 1.1163 | 2.5829 | [1, 1, 1, 1, 10] |",
 "| L0b | ridge | **0.2951** | 1.0975 | 2.2266 | [10, 10, 100, 10, 10] |",
 "| L0b | elasticnet | 0.3184 | 1.1889 | 2.1894 | [0.3, 0.1, 0.3, 0.1, 0.03] |",
 "| L0b | huber | **0.4775** | **1.0651** | 1.9169 | [0.001, 0.1, 0.1, 0.1, 0.1] |",
 "| L0b | svr | 0.0662 | 1.0278 | 2.5626 | [1, 1, 1, 1, 1] |", "",
 "→ **内层按 MAE 选超参会选更强的正则化（ridge α=10–100、elasticnet α=0.1–0.3），从而抹掉先验固定超参时 L0b ridge/elasticnet 的 R²≈0.48 优势**（嵌套后 ridge 0.2951、elasticnet 0.3184）。只有 huber 在 L0b 保持 R² 0.4775 / MAE 1.0651。→ 上一轮“线性模型用 L0b 可达 R²≈0.49”的表述必须限定为**先验固定超参**；按嵌套 MAE 选择，最佳是 huber（L0a 0.3212/1.0548，L0b 0.4775/1.0651），ridge/elasticnet 的 L0b 优势消失。",
 "### 8.2 折重抽方差（20 次随机按 34 个图分量分组 5 折；超参先验固定）", "",
 "| 特征集 | 模型 | R² 均值 ± SD [min, max] | MAE 均值 ± SD [min, max] |", "|---|---|---|---|",
 "| — | mean_baseline | −0.0389 ± 0.0173 [−0.0719, −0.0069] | 1.3851 ± 0.0288 [1.3380, 1.4317] |",
 "| L0a | ridge_a1 | 0.3009 ± 0.1023 [0.1201, 0.5534] | 1.2528 ± 0.0519 |",
 "| L0a | elasticnet_a0.03 | 0.2972 ± 0.1015 [0.1146, 0.5432] | 1.2462 ± 0.0500 |",
 "| L0a | huber | 0.2959 ± 0.0743 [0.1759, 0.4611] | 1.0802 ± 0.0359 [1.0283, 1.1380] |",
 "| L0a | svr_C10 | 0.1107 ± 0.0241 [0.0631, 0.1505] | 1.1575 ± 0.0552 |",
 "| L0b | ridge_a1 | 0.4632 ± 0.0671 [0.3323, 0.5669] | 1.1657 ± 0.0575 |",
 "| L0b | elasticnet_a0.03 | 0.4724 ± 0.0695 [0.3152, 0.5682] | 1.1339 ± 0.0382 |",
 "| L0b | huber | 0.4359 ± 0.0652 [0.3394, 0.5995] | 1.0826 ± 0.0567 |",
 "| L0b | svr_C10 | 0.0998 ± 0.0255 [0.0428, 0.1426] | 1.1183 ± 0.0591 |", "",
 "→ **在 20 次按图分量分组的重抽中**：elasticnet > mean_baseline 出现 **20/20** 次（L0a 与 L0b 均是）；SVR > ridge 出现 **0/20** 次（L0a 与 L0b 均是）。→ 在“按图分量分组”的拆分族内，线性模型优于 SVR、优于均值基线的**排序是稳定的**，graph5 的结果不是一次幸运抽签；R² 的 SD 约 0.07–0.10（L0a/L0b 线性），说明 34 个簇下点估计本身有 ~±0.1 的拆分波动。→ 上一轮 LOSO 下 SVR/GP 反超的现象是**拆分类型（留一溶剂 vs 图分量分组）的效应，而不是随机分折的运气**。", "",
 "## 9. E07 结构表示模型（RDKit 描述符 / MACCS / Morgan）——覆盖偏差与共同分母", "",
 "- 结构来源：`outputs/cross_repo_v1/export/MOLECULE_IDENTITY_MASTER.csv`（InChIKey → parent_smiles）。119 对面板的 **73 个唯一溶剂中 56 个有 SMILES（17 个缺失）→ 86/119 对两端都有 SMILES**；结果只在 86 对共同子集上报告，并在同一 86 对上给出 L0b 参照。",
 "- 表示：RDKit 2D 描述符 39 个 → 对层面取 (mean, |diff|) 共 78 维；MACCS 167 位均值；Morgan count（半径 2，1024 位）均值；Morgan Tanimoto 相似度（1 维）。模型：Ridge(α=1,10)、ElasticNet(0.03)、SVR rbf C=10、RF、ExtraTrees。", "",
 "| 表示（86 对子集，graph5 折） | 最佳模型 | R² | MAE |", "|---|---|---|---|",
 "| MACCS 均值 (167) | RandomForest | **0.1125** | **0.9389** |",
 "| Morgan count 半径2 (1024) | SVR C=10 | 0.0656 | 0.9069 |",
 "| RDKit 描述符 mean+diff (78) | SVR C=10 | −0.0307 | 1.0150 |",
 "| Morgan Tanimoto (1) | Ridge α=10 | −0.0087 | 1.0204 |",
 "| **L0b 参照（同一 86 对）** | ridge α=10 | 0.0514 | 0.9957 |",
 "| L0b 参照（同一 86 对） | SVR C=10 | 0.0426 | 0.9563 |",
 "| L0b 参照（**全 119 对**，E03） | ridge α=1 | 0.4793 | 1.1707 |", "",
 "- **覆盖偏差（重要）**：同一个 L0b ridge α=1 在全 119 对上 R² 0.4793，在 86 对（有 SMILES 的）子集上只有 **0.0023**（α=10 时 0.0514）。→ 缺少 SMILES 的 33 对（涉及 17 个溶剂）贡献了 L0b 可预测性的绝大部分；**只在有结构标识的子集上评估表示学习，会得到一个明显更难的样本，不能与全 119 对的 L0b 数字直接比较**。",
 "- LOSO（86 对子集）：L0b ExtraTrees R² 0.4259 / MAE 0.7025 最佳；MACCS ExtraTrees 0.3095；L0b ElasticNet 0.2640；Morgan ridge α=10 0.1861；RDKit 描述符 ExtraTrees 0.0356。→ 即使在 LOSO 下，纯结构表示也没有超过同一子集上的 L0b 描述符参照。",
 "- 尚未做：预训练分子表示、小 MLP、GNN；未做 3D 构象描述符；未对 17 个缺失溶剂补结构（需外部结构查询）；未做嵌套调参。", "",
 "## 10. E07 跟进：补全 17 个缺失溶剂结构 → 全 119 对重跑；覆盖偏差假设得到确认", "",
 "- **补全**：对 17 个缺失 InChIKey 用 PubChem PUG REST（InChIKey → SMILES，仅结构标识符，非实验数据）查询，**17/17 成功**（CID 已记录；缓存 `08_evidence/uer_v1_2/external/raw/pubchem_smiles_lookup.json`，表 `outputs/uer_v1_2/q4/E07_PUBCHEM_SMILES.csv`）。→ 73/73 个溶剂、**119/119 对**全部有结构。",
 "- **覆盖偏差检验（结果）**：同一 L0b ridge α=1 在全 119 对上 R² 回到 **0.4793**（与 E03 完全一致），而上一轮在 86 对子集上只有 0.0023。→ 上一轮的下降是**样本构成/覆盖效应**：缺 SMILES 的 33 对承载了 L0b 可预测性的绝大部分。",
 "### 10.1 全 119 对、graph5 折（与 E03 同分母）", "",
 "| 表示 | 最佳模型 | R² | MAE |", "|---|---|---|---|",
 "| RDKit 描述符 mean+diff (78) | ExtraTrees | **0.1677** | 1.2411 |",
 "| RDKit 描述符 mean+diff (78) | SVR C=10 | 0.0550 | 1.2361 |",
 "| Morgan count 半径2 (1024) | RandomForest | 0.0603 | 1.3090 |",
 "| Morgan count 半径2 (1024) | SVR C=10 | −0.0245 | 1.3142 |",
 "| MACCS 均值 (167) | SVR C=10 | 0.0195 | 1.3011 |",
 "| MACCS 均值 (167) | RandomForest | −0.0740 | 1.3544 |",
 "| Morgan Tanimoto (1) | Ridge α=10 | −0.0034 | 1.3741 |",
 "| **L0b 参照（全 119 对）** | ElasticNet α=0.03 | **0.4890** | 1.1597 |",
 "| L0b 参照（全 119 对） | Ridge α=1 | 0.4793 | 1.1707 |",
 "| L0b 参照（全 119 对） | Ridge α=10 | 0.4607 | 1.1042 |",
 "| L0b 参照（全 119 对） | SVR C=10 | 0.0968 | 1.0747 |", "",
 "### 10.2 全 119 对、LOSO（73 个溶剂）", "",
 "| 表示 | 最佳模型 | R² | MAE |", "|---|---|---|---|",
 "| RDKit 描述符 mean+diff | ExtraTrees | 0.5021 | **1.0507** |",
 "| RDKit 描述符 mean+diff | SVR C=10 | 0.2287 | 1.0860 |",
 "| Morgan count 半径2 | Ridge α=10 | **0.5359** | 1.1630 |",
 "| Morgan count 半径2 | ElasticNet α=0.03 | 0.5159 | 1.1654 |",
 "| Morgan count 半径2 | SVR C=10 | 0.5070 | 1.0886 |",
 "| MACCS 均值 | SVR C=10 | 0.2270 | 1.1484 |",
 "| Morgan Tanimoto | Ridge α=10 | 0.0108 | 1.3683 |",
 "| **L0b 参照** | ElasticNet α=0.03 | **0.6380** | 0.9785 |",
 "| L0b 参照 | Ridge α=10 | 0.6266 | 0.9581 |",
 "| L0b 参照 | SVR C=10 | 0.5427 | 0.8705 |", "",
 "→ **结论（全 119 对、共同分母）**：graph5 折下纯结构表示最佳 R² 仅 0.1677（RDKit-desc ExtraTrees，MAE 1.2411），明显低于 L0b 线性模型的 0.46–0.49（MAE 1.10–1.17）；LOSO 下结构表示明显变好（Morgan Ridge α=10 R² 0.5359；RDKit-desc ExtraTrees R² 0.5021、MAE 1.0507），但仍低于 L0b 的 R² 0.6380 / MAE 0.9785。→ **在 119 对面板上，结构-only 表示没有超过 L0b 物理描述符**，而且其表现同样高度依赖拆分类型。", "",
 "### 10.3 E13 最差家族/最差层（graph5 OOF，描述性）", "",
 "- 119 对分层：protic 89、aprotic 27、water 3；主家族（family_str 首段）：alcohol 81、hydrocarbon_other 13、ether 12、amide 5、ketone 4、sulfone 2、carbonate 2。",
 "- **最差家族（按 MAE）：sulfone（n=2）**——L0b 各模型 MAE：ElasticNet 3.8668、Huber 4.1373、Ridge α=1 3.7965、SVR 8.1722、均值基线 8.7653；**最差层：water（n=3）** MAE 3.7562（ElasticNet）至 5.4148（Huber）、R² −1.36 至 −3.71。",
 "- **拟合模型可以比均值基线更差（按家族）**：amide 主家族 5 对的 dev_mean 在 1.04–1.64，均值基线 OOF MAE 仅 **0.2032**，而 L0b ElasticNet 1.6777、Ridge 1.5455、Huber 1.3026、SVR 0.3432——模型在这些中等偏差的酰胺-烃/砜对上失败。",
 "- 相对地，在 alcohol（81 对）上 SVR/L0b MAE 1.1249 最佳（Huber 1.2270、均值基线 1.3268）；ether 上 Ridge 0.3053 最佳；carbonate（2 对）上 ElasticNet 0.6965 最佳、SVR 1.8441 最差。→ **最优模型依赖家族；不存在全家族最优的模型**（另一条 H1209 证据）。",
 "- 局限：sulfone/water/carbonate 等组 n=2–4，MAE 与 R² 极不稳定；分组为主家族（首段标签）而非预注册的最差家族门；失败率/覆盖率/成本未做。", "",
 "## 11. E10 分组泛化（部分）：LOCO 稳健、LOFO/去掉 formamide/去掉最大残差分量则暴露 L0b 线性模型的脆弱性", "",
 "| 协议（119 对面板，L0a/L0b 特征） | L0a ridge R² / MAE | L0a huber R² / MAE | L0a SVR R² | **L0b ridge R² / MAE** | **L0b ElasticNet R² / MAE** | L0b Huber R² / MAE | L0b SVR R² |", "|---|---|---|---|---|---|---|---|",
 "| 预注册 graph5（参照） | 0.3064 / 1.2707 | 0.3211 / 1.0559 | 0.0919 | 0.4793 / 1.1707 | 0.4890 / 1.1597 | 0.4577 / 1.0828 | 0.0968 |",
 "| 留一图分量 LOCO（34 折） | 0.3502 / 1.2408 | 0.3380 / 1.0472 | 0.1193 | **0.5030 / 1.1183** | **0.5080 / 1.1142** | **0.4917 / 1.0212** | 0.1138 |",
 "| 留一主家族 LOFO（7 折） | 0.4535 / 1.3438 | 0.3526 / 1.3488 | **0.5864** | **−6.4422 / 3.5974** | **−5.5840 / 3.3879** | **−1.5761 / 2.9170** | 0.2781 |",
 "| 留一层（water/aprotic/protic） | 0.1975 / 1.3226 | 0.1312 / 1.2473 | 0.1032 | **−8.6261 / 4.9379** | **−3.0009 / 3.4491** | **−4.6199 / 4.4808** | −0.2092 |",
 "| 去掉含 formamide 的 4 对（n=115） | 0.3729 / 1.0687 | 0.2993 / 0.9987 | 0.0538 | **0.1768 / 1.0254** | **0.1795 / 1.0179** | 0.3476 / 0.9441 | 0.0583 |",
 "| 去掉最大残差分量（8 对，n=111） | 0.1399 / 0.9476 | 0.2465 / 0.8242 | −0.0133 | **0.1631 / 0.9852** | **0.0718 / 0.9883** | 0.1763 / 0.9034 | 0.0673 |", "",
 "→ **LOCO 稳健**：留出 34 个图分量中的任一个，L0b 线性模型仍保持 R² 0.49–0.51（甚至略优于 graph5），说明 graph5 的成绩不是某一个分量的功劳。",
 "→ **LOFO / 留层 / 去 formamide / 去最大残差分量则暴露脆弱性**：留出一整个主家族时，L0b ridge/EN/huber 的聚合 R² 变成 −6.44/−5.58/−1.58（预测塌缩）；留出一层时 −8.63/−3.00/−4.62；**去掉含 formamide 的 4 对后 L0b ridge R² 从 0.4793 掉到 0.1768、EN 从 0.4890 掉到 0.1795**（huber 0.3476）；去掉最大残差分量（8 对）后 L0b ridge 0.1631、EN 0.0718。",
 "→ 相对地，**L0a 模型与 SVR 退化更小**（LOFO：L0a SVR R² 0.5864；去 formamide 后 L0a ridge 0.3729 反而上升）。→ 扩展纯组分描述符（L0b）的线性模型的高 R² 很大程度上由少数含 formamide 的高偏差对与最大残差分量驱动，**不满足 GATE-4 的“去掉关键单一组分不出现决定性反转”**。",
 "- 尚未做：leave-pair-out、LODO/来源外推、温度插值/外推、新二元外推（纯液体面板）；去掉主导溶剂（尚未识别并按溶剂逐一检验）。", "",
 "## 12. F02/F03 跟进：R(m) 最小值与 LP 排序极值的独立复算；F03 的 AMBIGUOUS flag 已解决（记录一致）", "",
 "- **R(m) 独立复核**（L=25、δ=0，q(x)=x(1−x)）：R(0.5)=max_x 25·x(1−x)|x−0.5| = **1.202813060811328** = L/(12√3)（解析 1.2028130608117202，差 3.9e−13）；在 m∈[0.05,0.95] 91 点网格上 argmin m=0.5（0.49999999999999994），与 THEORY_CHECKS 记录值完全一致。→ R(m) 在精确中点、零噪声下以 m=0.5 为极小，符合经典 Lipschitz 插值几何。",
 "- **LP 排序极值独立复核**（合成 demo 参数：ea=30、eb=5、Va=40、Vb=100、m=0.5、y=14、δ=0.8、L=35、xa=0.25、xb=0.6、target=15）：记录 LP 给出 D_min **0.659484**、D_max **7.906591**；我们独立重算 z=7.428571、r=1.714286；对可行 (h_a,h_b) 做 401×801 网格采样得到 D_min 1.499484、D_max 7.516734——**位于 LP 极值区间内部**（网格是可行集的子集，故其 min ≥ LP min、max ≤ LP max，方向一致）；直接代入记录的两个 LP 见证 h_min/h_max：D 值分别等于 0.659484 / 7.906591（与 LP 报告一致），Lipschitz 违反 ≤8.9e−16、测量带约束满足。→ demo 的 LP 极值可信、`B_STABLE_WIN`（D_min>0）与见证区间一致。",
 "- **F03 flag 解决**：读 `scripts/design08/bounds.py` 的 `decision_at`：命中=包络整体在 [t−τ, t+τ] 内；未命中=包络整体在某一侧带外；其余为 AMBIGUOUS（要求同时存在可行 hit 与 miss 见证）。该行：包络 [6.269299, 10.653299]、命中带 [7.365299, 9.557299]，**包络跨过命中带**。F_low/F_high 只是两个极端的（未命中）见证；我们构造中间可行 Lipschitz 函数：取 h(0.5)=z=7.428571，令 h(0.2)=(t−F0(0.2))/q(0.2)=7.428571，满足 |h(0.2)−z|≤L·0.3（可行），此时 F(0.2)=8.461299=target → **存在合法 hit 见证**。→ **AMBIGUOUS 是一致的**；上一轮 flag 只是因为只检查了两个极值见证。该见证为合成数学示例（data_note 明言），不是实验声明。",
 "- 仍未独立复核：非零 δ 的 R(m)、端点不确定性的保守传播、包络收缩与采集的完整逻辑；仅复核了中点几何、R(m) 与排序 LP 的 demo 实例。", "",
 "## 13. G01→G02 准备：NMA+DMA 外部数据集冻结 + Redlich–Kister 拟合 + 重复/许可审计", "",
 "- **冻结**：`outputs/uer_v1_2/external/G02_NMA_DMA_PERMITTIVITY.csv`（130 行 = 20 个纯端点行 + 110 个混合物点，全部带 x）+ 数据字典 `G02_NMA_DMA_DATASET.json`（DOI 10.1021/je9002515、标题/作者/期刊/年、原始 XML sha256、单位、x 为 NMA 摩尔分数、方法 Parallel plate capacitor、不确定度为 ThermoML 给出的扩展不确定度）。",
 "- **一致性**：混合物块中 x=0/1 的 20 个端点值与纯组分块同 T 值比较，**最大绝对差 0.0**；10 个温度都有两个纯端点。",
 "- **重复/独立审计**：DOI 不在 design06 的 37 个 DOI 中，也不在 BR02 中；**NMA（OHLUUHNLEMFGTQ）不在 design06 组分中，但 DMA（FXHOOIRPVKKKFG）已是 design06 的组分** → 混合物对与 DOI 是新的，但存在**组分级重叠**（不是全新溶剂）。",
 "- **非理想性刻画**：90 个内点、全部为负，均值 −14.8971；按 T 的均值从 303.15 K 的 **−24.5170** 单调降到 393.15 K 的 **−7.8951**。Redlich–Kister（K=2，dev = x(1−x)Σ A_k(2x−1)^k）每个 T 拟合：**A0 从 −128.1935（303.15 K）到 −42.9222（393.15 K）**，A1 −56.5510 到 −10.8230，A2 −24.0138 到 +0.6539；**RK RMSE 均值 0.3521（0.2589–0.5007）**，而零偏差基线 MAE 14.8971 → RK 把误差降低约 42 倍。",
 "- **诚实限制**：① 许可**未正式核查**（NIST 公开提供的 ThermoML 文件；ACS JCED 原文的复用条款未审查；原始 XML 留在本地工作区，未再分发）；② 数值已在第 6 轮被查看并计算过偏差 → 只能是**回顾性**外部来源，不是盲测；③ ThermoML 文件不含密度 → NMA/DMA 的纯组分摩尔体积 V 缺失，冻结的 L0a/L0b 对级模型**无法**在该外部对上评估（已记 BLOCKER B004）；目前能做的比较只是零偏差物理基线 MAE 14.8971。", "",
 "## 14. E08 物理信息分块消融（首版）：哪些 L0 特征块真正带来增益？", "",
 "- 119 对、graph5 折；块：eps 端点（2）、摩尔体积（2）、经典描述符（18）、氢键/组成对描述符（6）、GFN2 电子描述符（16，**41.1% 特征值缺失、110/119 对有缺失**）、ORCA 单点描述符（6，**49.6% 缺失、92/119 对有缺失**）、stratum 哑变量（3）。缺失值在每个训练折内用中位数插补。",
 "### 14.1 Ridge α=1（主模型）", "",
 "| 特征集合 | R² | MAE | RMSE |", "|---|---|---|---|",
 "| eps 端点（基准，2 维） | 0.3392 | 1.2373 | 2.1558 |",
 "| eps + 摩尔体积（= L0a，4 维） | 0.3064 | 1.2707 | 2.2087 |",
 "| eps + GFN2 电子描述符 | 0.2707 | 1.4461 | 2.2648 |",
 "| eps + ORCA 单点描述符 | 0.3276 | 1.2035 | 2.1746 |",
 "| eps + 氢键/组成对描述符 | 0.4127 | 1.2115 | 2.0323 |",
 "| eps + 经典描述符 | **0.4726** | 1.2197 | 1.9259 |",
 "| eps + stratum | 0.4398 | **1.1820** | 1.9848 |",
 "| **全部块（51 维）** | **0.0517** | 1.6751 | 2.5825 |",
 "| 参照：L0b 去掉 stratum | 0.3473 | 1.3737 | 2.1426 |",
 "| 参照：L0b 含 stratum（E03） | 0.4793 | 1.1707 | 1.9137 |", "",
 "（参考：L0b = eps + 摩尔体积 + 经典描述符 + 氢键/组成对描述符；E03 的 L0b 另含 stratum 哑变量。）",
 "### 14.2 其他模型", "",
 "- **Huber**：eps 基准 R² 0.3355 / MAE 1.0298（MAE 最优）；+氢键对描述符 R² 0.4341 / MAE 1.0635；+GFN2 0.2316 / 1.3497（变差）；+ORCA 0.3432 / 1.0422；全块 R² −0.6745。",
 "- **ElasticNet α=0.03**：eps 基准 0.3412；+经典 0.4460；+stratum 0.4232；+GFN2 0.3135；全块 0.2580。", "",
 "→ **结论**：① 在这个小样本设计下，**单点电子描述符（GFN2/ORCA：偶极、极化率、HOMO/LUMO/gap、D_orb、IP 等）没有带来增益**——GFN2 块加一即变差，ORCA 块几乎不变；② **经典分子描述符与氢键/组成对描述符贡献最大**，stratum 也有实质贡献（L0b 去掉 stratum 后 Ridge R² 从 0.4793 降到 0.3473）；③ **把全部块拼在一起反而崩塌**（Ridge R² 0.0517、Huber −0.6745）：51 维 vs 119 样本，加上 41–50% 缺失的中位数插补，过拟合严重；④ 摩尔体积在 eps 之上反而略降 Ridge R²（0.3392→0.3064）但提升 Huber MAE（1.0298 基准已最优）。",
 "- 局限：仅 L0 可用块，**没有**构象系综、显式溶剂、L1 交换能、L2 多体、L3 集体、L4 实测块（119 对里 L1 9、L2 4）；块维度不同（2 vs 18），未做维度匹配的随机噪声/置换对照；GFN2/ORCA 缺失严重，插补本身可能引入偏差；固定超参、graph5 折；结论不能推广到“电子结构信息无用”（只是在 119 对、graph5、中位数插补与固定超参下未见增益）。", "",
 "## 15. E08 跟进：维度匹配噪声/置换对照 + 缺失指示对照 + 完整案例子块消融——电子块的“无增益”要打折扣，因为缺失模式本身极有信息", "",
 "Ridge α=1、graph5、基准 eps 端点（R² 0.3392 / MAE 1.2373 / RMSE 2.1558）；每块加 20 次同维随机高斯噪声与 20 次行置换（保留缺失模式与边际分布、破坏与目标的关联）：", "",
 "| 块（维数） | 真实 R²（+eps） | 噪声 R² 均值±SD | 置换 R² 均值±SD | 置换 95% 分位 | 真实是否高于置换 p95 |", "|---|---|---|---|---|---|",
 "| 经典描述符（18） | **0.4726** | 0.2315±0.0799 | 0.2802±0.0425 | 0.3300 | **是** |",
 "| 氢键/组成对描述符（6） | **0.4127** | 0.3014±0.0372 | 0.3023±0.0372 | 0.3611 | **是** |",
 "| stratum（3） | **0.4398** | 0.3355±0.0293 | 0.3379±0.0293 | 0.3835 | **是** |",
 "| 摩尔体积（2） | 0.3064 | 0.3250±0.0114 | 0.3337±0.0237 | 0.3633 | 否 |",
 "| **GFN2 电子（16）** | 0.2707 | 0.2169±0.0415 | 0.2196±0.0774 | 0.3121 | **否**（仅比噪声均值高 0.054） |",
 "| **ORCA 单点（6）** | 0.3276 | 0.3136±0.0260 | 0.2871±0.0354 | 0.3412 | **否**（仅比噪声均值高 0.014） |", "",
 "- → **经典描述符、氢键/组成对描述符、stratum 的增益是真实的**（高于全部 20 次置换的 95% 分位）；**GFN2/ORCA 块的 R² 与同维随机噪声或行置换不可区分**。",
 "- **缺失指示对照（重要）**：只用 eps + 16 个 GFN2 列的缺失标志（不提供任何电子数值）→ R² **0.4412**、MAE 1.2245、RMSE 1.9824，几乎与 eps+stratum（0.4398）一样强。→ **缺失模式本身极有信息**（哪些对有 GFN2 数据与家族/层/计算批次相关），因此上一轮“全块拼接崩塌”与“GFN2 无增益”的结论受覆盖混杂影响：中位数插补后的电子列既含少量真实值也含缺失模式。",
 "- **完整案例子块消融**（无插补，同子集比较 eps+vol → eps+vol+子块）：gfn2 全 16 列完整仅 **9/119 对**（只剩 3 个折；eps+vol 0.2801 → +gfn2 −1.4022）；ORCA 全 6 列完整 27/119（0.0669 → −0.0724）；gfn2 偶极（n=27）0.0669→**0.2153**（MAE 0.7733→0.6673）、ORCA 偶极（n=27）→**0.2207**（MAE 0.6519）、ORCA gap（n=27）→**0.2313**（MAE 0.6955）为正；但 gfn2 极化率（n=15）→−0.9505、gfn2 前线轨道（n=27）→−0.1302、D_orb/IP（n=65）→−0.1317、environment_amp（n=78）→−0.1713、ORCA 极化率（n=27）→−0.1691 为负。→ 在唯一能无插补检验的小子集上，电子描述符呈**弱且不一致**的信号（偶极、gap 正；极化率、前线轨道整块负），**不能确认增益**。",
 "- **诚实结论**：E08 首版“电子描述符无增益”应限定为“在 119 对、graph5、固定超参、中位数插补下与同维噪声不可区分”；由于 GFN2 完整覆盖仅 9/119、ORCA 27/119，**当前数据无法干净地检验电子描述符的真实价值**。要回答它需要先补齐电子描述符覆盖（计算，未授权），或在有完整覆盖的外部数据上做预注册检验。", "",
 "## 16. E14 Q4 产物汇总：模型登记表、OOF 预测、模型×信息交互、成本—精度前沿", "",
 "- **产物**：`E14_MODEL_REGISTRY.csv`（137 行：E02/E03 基线、E04–E07 模型族、E07 结构表示、E13 嵌套 CV、14 个重算的主 OOF 模型；附聚类 bootstrap CI 列）、`E14_OOF_PREDICTIONS.csv`（1666 行 = 119 对 × 2 特征集 × 7 模型，预注册 graph5 折）、`E14_BLOCK_ABLATION.csv`（57 行 = E08 51 + 6 个噪声/置换对照）、`E14_MODEL_INFORMATION_INTERACTION.csv`（70 行，含 split×特征集内 R² 排名）、`E14_GROUPED_GENERALIZATION.csv`（E10 的 60 行）、`E14_COST_ACCURACY_FRONTIER.csv`（12 行）、`E14_SUMMARY.json`。",
 "- **一致性校验**：OOF 重算的 graph5 指标与 E02/E04 逐位一致：L0a ridge 0.3064/1.2707、EN 0.3079/1.2624、huber 0.3211/1.0559、SVR 0.0919/1.1261、RF 0.0146/1.1705、ET 0.0218/1.1639；L0b ridge 0.4793/1.1707、EN 0.4890/1.1597、huber 0.4577/1.0828、SVR 0.0968/1.0747、RF −0.0781/1.3378、ET −0.0180/1.1256。",
 "- **模型×信息交互（排名反转）**：SVR_rbf_C10 的 R² 从 graph5 的 0.0968 升到 LOSO 的 0.6981；gp_rbf_white 0.0122→0.6751；xgboost 0.0905→0.5594；而 elasticnet 0.4890→0.6380、ridge_a1 0.4793→0.6313、ols 0.4597→0.6092。→ 同一模型类的“信息价值”取决于拆分类型：在 graph5 下线性/稀疏最好，在 LOSO 下核方法最好。",
 "- **成本—精度前沿（诚实版）**：**所有实际精度点的成本都是 0.0 新 core-h**（全部由已有数据/已算结果得出）；D03 的 +21 个 L1 对情景（31.5 / 63 / 126 core-h，按 1.5/3/6 core-h 每对）只是**规划上限、不是报价、未授权**，且**精度未知**（不能画出一个“花钱换精度”的已测点）；L2/L3 与补齐 GFN2/ORCA 覆盖**未估价**。→ 目前不存在经过测量的成本—精度权衡曲线，只有零成本 L0 模型之间的精度排序。",
 "- **尚未完成**：E09/E11/E12 相关部分、L1/L2/L3/L4 分块消融（119 对无这些块）；E14 仍 PARTIAL。", "",
 "## 17. E14/E12 学习曲线：L0a 早饱和、L0b 的扩展特征优势“吃数据”；小样本下简单模型更好", "",
 "在预注册 graph5 折内对训练对做随机子采样（比例 0.2/0.4/0.6/0.8/1.0，约 19/38/57/76/95 个训练对；每比例 20 个种子，1.0 为确定性全量），合并 OOF 预测计算 R²（均值）与 MAE：", "",
 "| 特征集/模型 | 0.2（~19 对） | 0.4（~38） | 0.6（~57） | 0.8（~76） | 1.0（95） |", "|---|---|---|---|---|---|",
 "| L0a ridge_a1 R² | **0.2993** | 0.2661 | 0.2732 | 0.3132 | 0.3064 |",
 "| L0a elasticnet R² | 0.2796 | 0.2598 | 0.2705 | 0.3122 | 0.3079 |",
 "| L0a huber R²（MAE） | 0.1808（1.3106） | 0.2735（1.1528） | 0.2626（1.1364） | 0.3126（1.0867） | 0.3211（1.0559） |",
 "| L0a svr_C10 R² | −0.0156 | 0.0636 | 0.0749 | 0.0969 | 0.0919 |",
 "| L0b ridge_a1 R² | **0.1350** | 0.2854 | 0.3689 | 0.4557 | 0.4793 |",
 "| L0b elasticnet R² | 0.0919 | 0.2830 | 0.3661 | 0.4578 | 0.4890 |",
 "| L0b huber R²（MAE） | **−1.4272**（2.3864） | 0.1683（1.2962） | 0.3798（1.1346） | 0.4584（1.0530） | 0.4577（1.0828） |",
 "| L0b svr_C10 R² | 0.0048 | 0.0554 | 0.0782 | 0.0968 | 0.0968 |",
 "| mean_baseline R² | −0.0669 | −0.0376 | −0.0395 | −0.0307 | −0.0277 |", "",
 "- → **L0a 早饱和**：约 19–38 个训练对时 L0a ridge 已在 R²≈0.27–0.30（全量 0.3064），huber 的 MAE 从 1.31 渐进到 1.06；继续加同质数据收益很小。",
 "- → **L0b 吃数据**：R² 随训练量近单调上升（ridge 0.135→0.479、EN 0.092→0.489），要到约 57 个训练对（0.6）才接近 0.37；**在约 19 个训练对时 L0b huber 崩塌（R² −1.4272 ± 1.2452、MAE 2.3864 ± 0.5390）**，L0b ridge/EN 也只有 0.135/0.092。",
 "- → **小样本时简单模型更好**：20% 训练量下 L0a ridge（0.2993）> L0b ridge（0.1350）、L0a huber（0.1808）> L0b huber（−1.4272）、L0a EN（0.2796）> L0b EN（0.0919）。→ L0b 扩展特征的优势是**样本量依赖**的（需要 ~57+ 训练对）；这与 E10 的 LOFO 塌缩一致：特征多而数据少时外推脆弱。",
 "- **SVR 在 graph5 下对所有训练规模都弱且平**（R² ≤0.097），再次说明其 LOSO 优势是拆分类型效应。",
 "- 局限：仅 L0 特征集；子采样在训练折内按对随机（未按图分量整组抽样），曲线混合了“更多对”与“更多分量”；比例 1.0 为确定性单点，其余 20 个种子；合并 OOF 的 R² 对小训练量下方差大（如 0.2 时 L0a ridge R² SD 0.2135、L0b huber SD 1.2452）；未做外推预测（只做插值式学习曲线）。", "",
 "## 18. G02 回顾性外部评估（明确非盲、非确认性）：eps-only 简化模型在 NMA+DMA 上的压力测试", "",
 "- **为什么只能做 eps-only**：ThermoML 文件无密度 → NMA/DMA 的摩尔体积 V 缺失（BLOCKER B004）→ 冻结的 L0a/L0b 模型无法应用。唯一与冻结规格兼容的简化模型：**Ridge(α=1)，特征 [eps_a, eps_b] 标准化，训练于全部 119 个 design06 对，目标 dev_mean**（E08 的 eps-only 基准，graph5 OOF R² 0.3392）。",
 "- **训练**：标准化系数 [1.7811, 0.6311]、截距 1.5431（训练均值）；样本内 R² 0.5999 / MAE 1.0964；scaler 均值 [21.84, 19.98]、尺度 [24.87, 20.48]。",
 "- **外部输入**：每个 T 取纯组分块的 eps_NMA(T)、eps_DMA(T)（303.15 K：178.47 / 38.67；393.15 K：86.35 / 24.92）；**外部目标**=该 T 下 9 个内点 |dev| 的均值（design06 dev_mean 的类比）：303.15 K **24.5170** → 393.15 K **7.8951**。", "",
 "| T (K) | eps_NMA | eps_DMA | 观测 mean abs dev | 预测 | 绝对误差 |", "|---|---|---|---|---|---|",
 "| 303.15 | 178.47 | 38.67 | 24.5170 | 13.3371 | 11.1799 |",
 "| 313.15 | 163.79 | 36.55 | 21.6154 | 12.2202 | 9.3951 |",
 "| 323.15 | 150.27 | 34.68 | 18.9979 | 11.1940 | 7.8039 |",
 "| 333.15 | 137.94 | 32.95 | 16.6773 | 10.2579 | 6.4194 |",
 "| 343.15 | 127.62 | 31.46 | 15.0111 | 9.4725 | 5.5386 |",
 "| 353.15 | 118.13 | 29.95 | 13.4064 | 8.7470 | 4.6594 |",
 "| 363.15 | 108.85 | 28.58 | 11.6373 | 8.0400 | 3.5973 |",
 "| 373.15 | 100.73 | 27.29 | 10.2303 | 7.4184 | 2.8119 |",
 "| 383.15 | 93.22 | 26.07 | 8.9832 | 6.8430 | 2.1402 |",
 "| 393.15 | 86.35 | 24.92 | 7.8951 | 6.3153 | 1.5798 |", "",
 "- **汇总（10 个温度）**：模型 **MAE 5.5126、RMSE 6.2903、偏差 −5.5126（全部低估）、跨 T R² −0.432**；基线：零偏差 MAE 14.8971 / RMSE 15.7973 / R² −8.0318；design06 训练均值 1.5431 预测 MAE 13.354 / RMSE 14.3513 / R² −6.4541；**神谕常数（观测 T 均值 14.8971，用了外部信息）MAE 4.4666 / RMSE 5.2565 / R² 0**。",
 "- **诚实解读**：① eps-only 简化模型比零偏差与训练均值基线 MAE 好约 2.4–2.7 倍，方向正确（预测随 T 下降 13.34→6.32）；② **但它的 MAE 5.5126 比一个用了外部信息的常数神谕（4.4666）还差，跨 T R² 为负**——其 T 斜率太平，在每个 T 都低估（最大误差 11.18 在 303.15 K，最小 1.58 在 393.15 K）；③ 这是对一个**强非理想酰胺–酰胺体系**（mean|dev| 7.9–24.5，远在 design06 dev_mean 范围 0–17.6 的高端之外）的**压力测试**，**不是**对完整 L0a/L0b 模型的检验；④ **明确非盲、非确认性**：数值在第 6/15 轮已看过；⑤ 特征温度口径不同（design06 的 eps 多为 ~298 K 纯溶剂值，外部为 303.15–393.15 K 的纯 NMA/DMA 值），303.15 K 时 eps_NMA=178.47 已超出训练特征最大值 169.76，属外推；⑥ 许可未正式核查。", "",
 "## 19. E13 收尾：失败率/覆盖率/成本 + 按冻结 GATE-4 阈值的正式（探索性）判定——**0/14 模型通过 GATE-4**", "",
 "把冻结的 GATE-4 阈值（`acquisition.yaml`：相对 MAE 或 RMSE 改善 ≥10%；95% CI 不含 0；独立来源或组分外推；禁止单一组分移除导致反转）操作化到 7 个主 OOF 模型 × 2 特征集（graph5，119 对）：",
 "- **C1 效应量 ≥10%**：14 个中 12 个通过（只有 L0b random_forest 不过：相对 MAE 0.0200、相对 RMSE −0.0242）。例：L0a huber 相对 MAE 0.2265 / 相对 RMSE 0.1872；L0b EN 0.1505/0.2949；L0b SVR 0.2127/0.0625。",
 "- **C2 95% CI 不含 0（保守合取）**：**14 个全部不通过**。既有的 E13 绝对 ΔMAE 聚类 bootstrap 对所有模型都含 0（如 L0a huber −0.3092 [−1.0397, 0.4101]、L0b SVR −0.2904 [−1.0588, 0.5189]）。**两套 bootstrap 实现出现分歧**：本轮相对改善聚类 bootstrap 对 L0a huber 相对 MAE 给 [0.0903, 0.3932]（不含 0）、对 L0b huber 相对 RMSE 与 L0a/L0b SVR 也不含 0；采用保守合取（两者都须不含 0）→ 全部不通过；分歧已记入 `bootstrap_disagreement`。",
 "- **C3 组分外推（LOCO 34 / LOSO 73 溶剂 / LOFO 7 家族 下相对 MAE 改善均 ≥10%）**：仅 **L0a SVR** 通过（LOCO 0.1769、LOSO 0.4000、LOFO 0.1818）；L0b 模型在 LOFO 下大幅为负（ridge −1.7113、EN −1.5534、huber −1.1985、SVR −0.1694）；L0a huber LOFO −0.0166。",
 "- **C4 单一组分移除（去 4 对 formamide 与去最大残差分量 8 对后相对 MAE 改善均 ≥10%）**：仅 **L0a huber**（0.1231, 0.1935）、**L0b huber**（0.1710, 0.1160）、**L0b SVR**（0.1692, 0.1943）通过；L0b ridge 0.0997/0.0359、L0b EN 0.1062/0.0329、L0a SVR 0.1604/0.0420 不通过。",
 "- → **没有任何模型同时满足四条（0/14 通过 GATE-4）**：L0a SVR 过 C1/C3 但 C4 失败；L0a huber 过 C1/C4 但 C3（LOFO）失败；L0b SVR 过 C1/C4 但 C3（LOFO）失败；其余更早失败。",
 "- **逐对失败率**（模型 |误差| > 均值基线 |误差| 的对比例）：L0a ridge/EN 44.54%、huber 36.13%、SVR 32.77%、RF 34.45%、ET 33.61%；L0b ridge 41.18%、EN 36.97%、huber 36.13%、**SVR 29.41%（最佳胜率 70.59%）**、RF 35.29%、ET 31.93%；胜率范围 55.46–70.59%。→ 即使是平均最好的模型，也在约三成到四成的对上不如零信息均值基线。",
 "- **描述性覆盖率**：|误差| ≤ 1.0 的对比例从均值基线的 55.46% 提升到最高 **78.99%**（L0b extra_trees；L0b SVR 77.31%）；|误差| ≤ 均值基线 MAE（1.3651）的覆盖率最高 84.87%（L0a ET）/ 84.03%（L0a huber）。",
 "- **成本**：所有被评估模型 0.0 新 core-h（均为已有数据/已有计算）；这并不计量特征本身的历史计算成本。",
 "- **诚实局限**：这是把冻结阈值**探索性**地套到 design06 上（非确认性检验，无独立来源）；C3 用 LOCO/LOSO/LOFO 代替“独立来源”；C4 只检验了两种移除，未逐一移除其它单个组分；RF/ET 未进入 E10 的分组协议，其 C3/C4 未评估（记为 False）；两套 bootstrap 的分歧说明 CI 结论对重抽细节敏感，需在最终报告中保留。", "",
 "## 20. E13 最后一项：模型间配对差异（cluster bootstrap，30 个比较）——只有 L0a huber 对 L0a ridge/EN 的 MAE 差异稳健", "",
 "六个拟合主模型两两比较 × 2 特征集 = 30 个比较（graph5 OOF；ΔMAE = MAE_A − MAE_B，负值表示 A 更好；对 34 个图分量做聚类 bootstrap，B=2000，seed 20261226）：", "",
 "| 特征集 | A vs B | MAE_A | MAE_B | ΔMAE（A−B） | 95% CI | P(A 更好) | A 逐对胜率 |", "|---|---|---|---|---|---|---|---|",
 "| L0a | ridge_a1 vs huber | 1.2707 | 1.0559 | **+0.215** | **[0.116, 0.317]** | 0.000 | 0.302 |",
 "| L0a | elasticnet vs huber | 1.2624 | 1.0559 | **+0.206** | **[0.112, 0.306]** | 0.000 | 0.260 |",
 "| L0a | ridge vs elasticnet | 1.2707 | 1.2624 | +0.008 | [−0.006, 0.023] | 0.122 | 0.370 |",
 "| L0a | ridge vs SVR | 1.2707 | 1.1261 | +0.145 | [−0.081, 0.351] | 0.108 | 0.387 |",
 "| L0a | huber vs SVR | 1.0559 | 1.1261 | −0.070 | [−0.279, 0.100] | 0.767 | 0.571 |",
 "| L0a | huber vs RF | 1.0559 | 1.1705 | −0.114 | [−0.350, 0.062] | 0.864 | 0.563 |",
 "| L0a | SVR vs RF | 1.1261 | 1.1705 | −0.044 | [−0.205, 0.122] | 0.672 | 0.538 |",
 "| L0b | ridge vs EN | 1.1707 | 1.1597 | +0.011 | [−0.040, 0.071] | 0.322 | 0.580 |",
 "| L0b | EN vs huber | 1.1597 | 1.0828 | +0.077 | [−0.052, 0.195] | 0.120 | 0.429 |",
 "| L0b | huber vs SVR | 1.0828 | 1.0747 | +0.008 | [−0.295, 0.290] | 0.427 | 0.462 |",
 "| L0b | SVR vs RF | 1.0747 | 1.3378 | −0.263 | [−0.766, 0.048] | 0.912 | 0.521 |",
 "| L0b | ridge vs extra_trees | 1.1707 | 1.1256 | +0.045 | [−0.264, 0.327] | 0.338 | 0.370 |", "",
 "- → **30 个 ΔMAE 比较中只有 2 个的 95% CI 不含 0**：都是 L0a huber 优于 L0a ridge（+0.215 [0.116, 0.317]）与 L0a elasticnet（+0.206 [0.112, 0.306]）；**0/30 个 ΔRMSE 比较的 CI 不含 0**；L0b 内没有任何一对差异显著（ridge vs EN +0.011 [−0.040, 0.071] 等）；L0a huber vs SVR 也不显著（−0.070 [−0.279, 0.100]）。",
 "- 注意：huber 在 L0a 的**逐对胜率只有 30.2%/26.0%**（按对数它常输给 ridge/EN），但它在尾部大误差对上赢得更多，因而平均 MAE 更低——“平均 MAE 更优”不等于“在多数对上更好”。",
 "- 30 个比较未做多重性校正（探索性）；结论：**唯一稳健的配对 MAE 排序是 L0a huber 优于 L0a ridge/elasticnet，其余所有模型排序都在聚类 bootstrap 噪声内**。E13 至此完成（→ DONE）。", "",
 "## 21. A04/A05 收尾：谱系图 v2 与泄漏审计 v2——三个 OPEN 项解决，四个结构性风险保留", "",
 "### 21.1 A04 谱系图 v2（`A04_LINEAGE_GRAPH_V2.json`）", "",
 "- **v1.1 层**（不变）：314 资产节点 + 34 WP 节点，435 条边。",
 "- **v1.2 层**：93 个 v1.2 资产（全部存在、sha256 全部一致）、34 个产出脚本节点（全部存在）、80 个 v1.2 WP 节点（状态 DONE 22 / PARTIAL 11 / IN_PROGRESS 2 / NOT_STARTED 45）、250 条边（89 produces + 153 depends_on_hard + 8 evidence_link）、4 个手写资产、**0 条悬空边**。",
 "- 合并图：**555 节点 / 685 边**。→ A04 DONE。", "",
 "### 21.2 A05 泄漏审计 v2（`A05_LEAKAGE_AUDIT_V2.csv/.json`）：16 项 = 11 PASS、4 RISK、1 NOT_APPLICABLE", "",
 "三个原 OPEN 项的解决：",
 "1. **L0b 列来源机检 PASS**：13 个数值列（eps_a, eps_b, V_a, V_b, MW_mean, MW_diff, TPSA_mean, TPSA_diff, HBD_mean, HBA_mean, LogP_mean, dipole_product, hb_complement）+ stratum 哑变量；不含 eps_meas、phi_meas、phi_ideal、x、T 中的任何一个；均为纯组分端点/纯组分描述符/纯组分对组合。",
 "2. **折内插补/标准化 PASS（直接扰动检验）**：在 folds≠0 上拟合 make_pipeline(SimpleImputer(median), StandardScaler(), Ridge)；把 TEST 折特征 +1000/−500 后、用同一训练折重拟合，imputer 统计与 scaler 均值完全相同、未改动行的预测相同；scaler 均值等于训练折列均值；若误用全数据拟合 scaler，其均值最多相差 **3.1118**（这正是被避免的泄漏）。",
 "3. **温度项 PASS**：124 对中 **87 对有 >1 个唯一 T**（每对最多 11 个 T）；但 fold 单位是 pair_key（DOI-pair 图分量，cross_fold_pairs=0），一对的所有 T 被聚合进同一个 dev_mean 目标并留在同一折 → **无跨折温度泄漏**；T 混合影响的是目标解释（dev_mean 跨 T 平均），D02 的 T 分辨端点仍推荐作为敏感性检查。",
 "- **保留的两个确认结构性 RISK**：① 37 个溶剂跨多个图分量折（共享溶剂重叠）——已由 E10 的 LOSO（73 溶剂）/LOFO/LOCO 与 E13 的 34 分量聚类 bootstrap 量化与缓解，但风险是结构性的；② 有效样本量小于行数（119 对在 36 个分量中；ICC 0.1 时 n_eff 96.7）。→ RCI10/RCI11 保持 EXPLORATORY。",
 "- **新增两个 v1.2 特有 RISK**：③ 缺失模式本身有信息（eps + 16 个 GFN2 缺失标志 R² 0.4412 ≈ stratum；GFN2 完整仅 9/119 对）；④ 外部数据集（NMA+DMA）组分重叠（DMA 已在 design06）、许可未清、非盲、仅回顾性。",
 "- 审计结论：**未发现目标泄漏**；插补/标准化折内、配对/DOI 分组与温度聚合均机检通过；剩余 4 项 RISK 已文档化并有缓解/量化；不构成任何确认性依据。→ A05 DONE。", "",
 "## 22. E01 闭合：统一模型接口（fit/predict/interval/cost/provenance/applicability/abstain/save/load）", "",
 "对 6 个模型 × 2 特征集在 119 对面板、graph5 折下实现并实际调用完整接口（`E01_MODEL_INTERFACE.json`、`E01_PREDICT_INTERVALS.csv` 1428 行、`E01_SAVED_*.json` + 工作区证据区的 pickle 管线）：",
 "- **接口**：fit（imputer/scaler/model 仅用训练行）→ predict → predict_interval（**训练折内留一折残差的经验 90% 绝对残差分位数**）→ estimate_cost（0.0 新 core-h）→ get_feature_provenance（13 个纯组分列 + stratum，无混合测量）→ applicability（逐特征训练 min/max 盒）→ abstain（ABSTAIN_OUT_OF_APPLICABILITY / ABSTAIN_INTERVAL_EXCLUDES_TARGET / RECOMMEND）→ save（JSON 状态 + pickle 管线）→ load（**往返预测完全一致**，6 个 L0b 模型全部通过）。",
 "- **OOF 指标复现**：L0a ridge 0.3064/1.2707、EN 0.3079/1.2624、huber 0.3211/1.0559、SVR 0.0919/1.1261；L0b ridge 0.4793/1.1707、EN 0.4890/1.1597、huber 0.4577/1.0828、SVR 0.0968/1.0747。",
 "- **区间覆盖率（名义 90%）实测只有 0.8403–0.9160**（L0b huber 0.8992、L0b EN 0.8403）→ 区间是粗糙/保守的经验区间，**不是校准过的预测分布**，不可当作置信区间使用。",
 "- **适用域**：落在训练 min/max 盒内的对比例 L0a 0.8908、L0b 0.7647 → 119 对中 13（L0a）与 28（L0b）被判为出域；L0b 因特征范围更宽而出域更多。",
 "- **弃权统计**：L0b ridge 28 出域 + 7 区间不含目标 = 84 RECOMMEND/119；L0b EN 84、huber 85、SVR 86、均值基线 91。",
 "- **诚实限制**：弃权规则用经典零偏差参照与训练折残差容差，**未对照冻结的 GATE-6 阈值验证**（release_rate_min 0.50 / post_release_hit_rate_min 0.90 / false_release_upper_bound_95 0.10）→ **GATE-6 仍 NOT_TESTED**；适用域只是逐特征 min/max 盒（只能发现粗外推，不能发现联合分布偏移）；成本 0.0 只针对新增计算，历史特征生产成本未计价；仅 6 个主模型接入接口。", "",
 "## 23. E02 曲线级经典规则 + D02 摩尔体积单位审计——**发现跨论文的体积单位不一致，且它是 L0b 优势的一部分来源**", "",
 "### 23.1 E02 曲线级规则（368 条曲线 × 11 条规则 = 3931 行；参照 = 实测 φ 线性）", "",
 "| 规则 | 相对线性参照的平均曲线 RMSE（dev） | 平均曲线 RMSE(eps) |", "|---|---|---|",
 "| 体积线性（φ_ideal） | **0.0085** | 1.6861 |",
 "| Kirkwood–Frohlich（无偶极分支，g=1） | 0.9973 | 1.8758 |",
 "| Looyenga | 1.2019 | 1.8211 |",
 "| Redlich–Kister K=1 / K=2 / K=3（逐曲线内拟合） | 1.6230 / 1.6657 / 1.6794 | **0.3011 / 0.1223 / 0.0687** |",
 "| Lichtenecker | 1.8089 | 2.2095 |",
 "| Kirkwood–Frohlich（Debye/KF 偶极项，g=1） | 5.1271 | 5.9376 |",
 "| 摩尔线性（以 x 为组成） | 8.8134 | 9.1109 |",
 "| Clausius–Mossotti | 16.5192（平均带符号偏差 −15.78） | 16.5688 |", "",
 "- **RK 的两副面孔**：逐曲线内拟合时它能很好重构曲线本身（eps RMSE 0.069–0.301），但相对线性参照的偏差反而大（1.62–1.68）——**RK 吸收了过剩量，却不遵循“线性参照”这一约定**；因此 RK 的低 eps RMSE 不能读作“更好的混合规则”。",
 "- **Kirkwood–Frohlich 在本数据上失效**：偶极分支（84 条两个组分都有偶极矩的曲线）比无偶极分支（271 条）更差（18.4505 vs 0.9973）；逐曲线反解的 Kirkwood g 因子中位数 2.7×10⁸、100% 大于 1 → **物理上不合理的 g**。原因见下一节：design06 的 ρ/V 在不同论文间尺度不一致，导致数密度无法正确构造。",
 "- **Box–Cox 目标变换对配对级拟合有效**：用与 E03 兼容的特征集（L0a 不含 stratum 哑变量、L0b 含）时，λ=0.25 使 L0a 的 OOF R² 达 **0.6079** / MAE 0.9025，λ=0.5 使 L0b 达 **0.5636** / MAE 0.8953（对照：未变换的 L0b ElasticNet 0.4890）。**但 λ 是本轮探索性选取、没有预注册、也未做 CI 检验** → 不能声称改进成立。", "",
 "### 23.2 D02 摩尔体积单位审计（`D02_VOLUME_UNIT_AUDIT.csv`、`D02_VOLUME_UNIT_SENSITIVITY.json`）", "",
 "- **发现**：design06 的纯组分摩尔体积 V_a/V_b **在不同论文间使用了两种尺度**——150 个（论文 × 组分）记录中，**45 个在 cm³/mol 尺度、105 个在 L/mol 尺度**（37 个 DOI 中有 **13 个**用 cm³/mol 尺度）。检测方法：隐含摩尔质量 M = ρ·V 落在 10–400 g/mol 的合理窗口内；**同一溶剂在不同论文中分别以 L/mol 与 cm³/mol 出现**。",
 "- **后果一（规则层）**：124 对中 **36 对（13 个 DOI）** 的体积在 cm³/mol 尺度、88 对在 L/mol 尺度；两类样本的目标分布差异很大（mean|dev|：L/mol 组均值 1.839 / 中位 1.036；cm³/mol 组均值 0.860 / 中位 0.448）→ **尺度标志是强协变量，不是噪声**。",
 "- **后果二（模型层）**：把 V 统一到 L/mol 后（同一 119 对、同一 graph5 折），R² 由 [原值 → 归一化]：Ridge α=1：L0a 0.3064→**0.3865**、L0b 0.4811→**0.4281**；ElasticNet：L0a 0.3079→0.3702、L0b 0.4927→0.4588；Huber：L0a 0.3211→0.3914、L0b 0.4585→0.3917。→ **L0b 的线性优势在归一化后仍存在，但其大小明显变化，且 Ridge 与 Huber 的 L0a/L0b 排序发生翻转** → L0b 相对 L0a 的部分差距来自单位尺度这一人为因素。",
 "- **诚实说明**：本审计**不修改任何 v1.1 冻结产物，也不重写 design06 输出**；按论文分类后各对内部是自洽的（归一化对 mean|dev| 的最大改变仅 7.1×10⁻¹⁵），不一致只存在于**论文之间**；因此建议在任何把 V 用于确认性结论之前，先从原始表格恢复每篇论文的体积单位。",
 "- 这也解释了 23.1 中 Kirkwood–Frohlich 偶极项的反常（数密度用到了错误尺度的 ρ/V）与隐解 g 的非物理值。", "",
 "### 23.3 D02 最终单位审计（**修正上一节的机制与结论**）", "",
 "上游溯源：design06 逐行复制 design04（`V_m_a_cm3_mol`）与 design05（`V_m_a`）的体积列，密度取自 `data/density_v01.csv`（kg/m³，正确）→ **两尺度混用是上游数据摄入继承而来，不是 design06 引入**（design06 与上游逐行一致）。",
 "修正后的分类（按（论文 × 组分））：a 侧 218 条曲线在 L/mol、150 条在 cm³/mol；b 侧 215/150/3 未知；**74 个溶剂中有 19 个在不同论文里带有两种尺度**。",
 "- **φ_ideal 几乎不受影响**：φ_ideal 只依赖 V_a/V_b 的**比值**，同尺度对完全不受影响 → 124 对中只有 **1 对**是混合尺度（其 0.0309 的 dev 变化是 NaN 处理假象，不是真实的 φ 破坏）。",
 "- **真正的损害在特征列本身**：V_a/V_b 这一列混着相差 1000 倍的两个总体，**单一仿射标准化无法消除乘性 1000 倍差异**，而尺度标志又与目标强相关（mean|dev| 1.839 vs 0.860）→ 它在 L0a/L0b 内部充当了一个**隐式的论文/分组指示变量**。",
 "- **决定性的量是 L0b 减 L0a 的 R² 差距（单位归一化后）**：", "",
 "| 模型 | 原值差距 | 归一化后差距 | 被消除的比例 |", "|---|---|---|---|",
 "| Ridge α=1 | 0.1729 | **0.0381** | 78% |",
 "| ElasticNet α=0.03 | 0.1811 | **0.0851** | 53% |",
 "| Huber | 0.1366 | **−0.0076** | **符号翻转** |", "",
 "- → **上一节（23.2）的表述在此更正**：上一轮说“L0b 优势在归一化后仍存在”，那是**按曲线**分类（分类规则写错）得到的数字；按（论文 × 组分）正确分类后，**L0b 相对 L0a 的优势大部分是单位尺度这一人为因素，而不是额外的物理信息**。这直接削弱了“扩展纯组分描述符带来增益”的解释力，也再次说明 E13 的脆弱性不是偶然。",
 "- 仍未解决：需要从原始论文恢复每篇论文的真实体积单位，才能得到无争议的 L0a/L0b 对比；在恢复之前，任何基于 V 的确认性结论都应视为受阻（新增 BLOCKER B005）。", "",
 "### 23.4 D02 单位判定已用**独立参照**确定（`D02_VOLUME_UNITS_RESOLVED.csv/.json`、`REFERENCE_MOLAR_MASS.json`）", "",
 "- **参照来源**：由分子结构推导的摩尔质量（RDKit MolWt，SMILES 来自仓库 identity master + E07 的 PubChem 缓存；377 个溶剂有参照 MW）。对每个（论文 × 组分）记录，比较两条分支 ρ·V 与 ρ·V/1000 与参照 MW 的相对误差，取更小者。",
 "- **判定结果（171 条记录，全部有参照）**：**121 条 L/mol、50 条 cm3/mol；模糊记录 0 条（相对误差 >5%）、相对误差 >20% 的 0 条；所选分支的相对误差中位数 7×10⁻⁵** → 单位判定**不再是启发式，而是确定的**。",
 "- **独立复现**：该判定完全重现第 28 轮的差距分析——单位解析后 L0b−L0a 的 R² 差距 Ridge 0.1729→**0.0381**（78% 消除）、ElasticNet 0.1811→**0.0851**（53%）、Huber 0.1366→**−0.0076**（**符号翻转**）；模型 R²：Ridge L0a 0.3064→0.3865、L0b 0.4793→0.4246；ElasticNet L0a 0.3079→0.3702、L0b 0.4890→0.4553；Huber L0a 0.3211→0.3914、L0b 0.4577→0.3838。",
 "- → **结论已被独立确认**：**L0b 相对 L0a 的优势有 53–78% 来自摩尔体积的跨论文单位尺度假象**（Huber 甚至翻转），而非额外的物理信息。解析后的 V 列写入独立表 `D02_VOLUME_UNITS_RESOLVED.csv`，**不修改**任何 v1.1 冻结产物或 design06 输出。",
 "- 仍待办：B005 保持 OPEN——把每篇论文的单位与原始来源逐一核对，并在此基础上重算全部下游结果（L0a/L0b 对比、混合规则、E13/E14 结论）。", "",
 "## 24. D03：用解析后的体积重算全部下游（并原样复现已发布数字作为校验）", "",
 "**校验**：重算脚本把**已发布数字逐位复现**——L0b ridge 0.4793 / EN 0.4890 / huber 0.4577 / SVR 0.0968；L0a 0.3064 / 0.3079 / 0.3211 / 0.0919；eps-only 0.3392；E08 块 eps+经典 0.4726、eps+氢键对 0.4127、eps+stratum 0.4398。→ 重算工具链本身可信。", "",
 "| 特征集 | ridge R²（原→解析） | EN R² | huber R² | SVR R² |", "|---|---|---|---|---|",
 "| L0a（eps + V） | 0.3064 → **0.3865** | 0.3079 → 0.3702 | 0.3211 → **0.3914** | 0.0919 → 0.1363 |",
 "| L0b（+ 经典/氢键/stratum） | 0.4793 → **0.4246** | 0.4890 → **0.4553** | 0.4577 → **0.3838** | 0.0968 → 0.1357 |", "",
 "- → **单位修正后，更简单的 L0a（eps + V）与扩展的 L0b 相当甚至更好**：L0b 的 R² 下降 0.05–0.07，而 L0a 上升 0.04–0.08；Huber 在 L0b 上甚至从 0.4577 掉到 0.3838（低于 L0a 的 0.3914）。**此前“L0b 扩展描述符优于 L0a”的结论应读作“受单位尺度污染的”**。",
 "- **GATE-4 判定的重算**（L0b ridge）：原值 C1 通过、C2 不通过、C3 不通过、C4 通过 → 解析后 C1 通过、C2 不通过、C3 不通过、**C4 也不通过**（去 formamide 0.1646→0.0983、去最大残差分量 0.1343→0.1249）→ **两种变体都是 0 通过，且解析后多失败一条**。逐对失败率 0.4118→0.3866；覆盖率 |err|≤1 为 0.6387→0.6303；成本仍为 0.0 新 core-h。",
 "- **诚实限制**：解析后的 V 仍未经原始论文核对（B005 OPEN）；重算只改 V 两列，其余特征/折/超参完全相同；全部比较仍是探索性。", "",
 "## 25. E13 在单位修正面板上的重跑（`E13_UNIT_CORRECTED.csv/.json`）——连统计摘要都受单位污染", "",
 "同一套折、网格与 bootstrap（B=2000）重跑 E13 的三项分析：", "",
 "**(a) 嵌套分组 CV（内层 MAE 选参）**", "",
 "| 模型 | L0a（原→修正） | L0b（原→修正） |", "|---|---|---|",
 "| ridge | 0.2929 → 0.2910 | 0.2859 → **0.2398** |",
 "| ElasticNet | 0.2910 → 0.3126 | 0.2998 → 0.3919 |",
 "| Huber | 0.3212 → **0.3920** | **0.4798 → 0.4010** |",
 "| SVR | 0.0505 → 0.0620 | 0.0662 → 0.0826 |", "",
 "→ **L0b Huber 的嵌套 CV 优势（0.4798）基本消失（0.4010）**，而 **L0a Huber 成为最佳嵌套模型（0.3920）**。", "",
 "**(b) 20 次分组折重抽（R² 均值）**", "",
 "| 模型 | L0a（原→修正，SD） | L0b（原→修正，SD） |", "|---|---|---|",
 "| ridge | 0.3515 → **0.4074**（0.0859→0.0681） | 0.4500 → **0.4046**（0.1027→0.1115） |",
 "| ElasticNet | 0.3449 → 0.3961 | 0.4504 → 0.4169 |",
 "| Huber | 0.3338 → 0.3792 | 0.4895 → **0.3814**（0.0621→0.1031） |",
 "| SVR | 0.0938 → 0.1242 | 0.0897 → 0.1250 |", "",
 "→ 重抽图景同样翻转：**L0a 全面上升、L0b 全面下降**。", "",
 "**(c) 聚类 bootstrap（34 分量，B=2000）**：绝对 ΔMAE 的 95% CI 不含 0 的模型集合**也随单位修正改变**——原值：L0a huber（−0.3092 [−0.4936, −0.1131]）、L0b SVR（−0.2904 [−0.4804, −0.0797]）；修正后：L0a huber（−0.2979 [−0.5413, −0.0489]）、**L0a SVR 新增不含 0**（−0.3029 [−0.4834, −0.0927]）、而 **L0b Huber 失去该性质**（−0.2823 [−0.5818, 0.0343] → −0.1937 [−0.5044, 0.1399]）。", "",
 "→ **结论**：E13 的整体图景（嵌套优势、重抽排序、CI 排除集合）在单位修正后都发生变化，**说明此前这些统计摘要同样带有单位污染**；且无论哪个变体，模型相对改善的 CI 仍普遍跨 0。", "",
 "## 26. E10 在单位修正面板上的重跑（`E10_UNIT_CORRECTED.csv/.json`）——两组结论朝相反方向改变", "",
 "同一套协议（graph5 / LOCO 34 分量 / LOSO 73 溶剂 / LOFO 7 主家族 / 去 4 对 formamide / 去最大残差分量）在解析后的 V 上重跑，相对 MAE 改善（原值 → 修正值）：", "",
 "| 模型 | graph5 | LOCO | LOSO | LOFO | 去 formamide | 去最大残差分量 |", "|---|---|---|---|---|---|---|",
 "| **L0a** ridge | 0.0692→0.0872 | 0.0972→0.1203 | 0.1530→0.1797 | **−0.0128→+0.1065** | 0.0617→0.1396 | **0.0727→−0.0278** |",
 "| **L0a** EN | 0.0752→0.0968 | 0.0996→0.1290 | 0.1522→0.1861 | **−0.0026→+0.1100** | 0.0742→0.1401 | **0.0741→−0.0062** |",
 "| **L0a** huber | 0.2265→0.2182 | 0.2381→0.2177 | 0.2478→0.2375 | **−0.0166→+0.0071** | 0.1231→0.1264 | 0.1935→0.1536 |",
 "| **L0a** SVR | 0.1751→0.2219 | 0.1769→0.2287 | 0.4000→0.3960 | 0.1818→0.1848 | 0.1604→0.1834 | 0.0420→0.1075 |",
 "| **L0b** ridge | 0.1424→0.1326 | 0.1863→0.1398 | 0.2822→0.2441 | **−1.7113→−2.0586** | **0.0996→0.0282** | 0.0359→0.0254 |",
 "| **L0b** EN | 0.1505→0.1560 | 0.1894→0.1690 | 0.2882→0.2706 | −1.5534→−1.4287 | **0.1062→0.0549** | 0.0328→0.0416 |",
 "| **L0b** huber | 0.2068→0.1419 | 0.2570→0.2204 | 0.2894→0.2738 | **−1.1978→−2.0965** | **0.1710→0.0304** | 0.1159→0.1030 |",
 "| **L0b** SVR | 0.2127→0.2118 | 0.2350→0.2523 | 0.3669→0.3744 | −0.1694→−0.0994 | 0.1691→0.1550 | 0.1943→0.1287 |", "",
 "48 个（模型 × 协议 × 变体）组合中 **5 处符号翻转、2 处由正变非正**。→ 两条结论朝**相反方向**改变：",
 "- **L0a 的 LOFO 失败部分源于单位假象**：修正后 L0a ridge（−0.0128→+0.1065）、EN（−0.0026→+0.1100）、huber（−0.0166→+0.0071）全部转为正（即不再在留家族时崩溃）；反过来 L0a ridge/EN 的“去最大残差分量”由正转负。",
 "- **L0b 的 LOFO 崩溃是真实的且更严重**：ridge −1.7113→**−2.0586**、huber −1.1978→**−2.0965**；且 **L0b 的“去 formamide”优势跌破 10% 门槛**（ridge 0.0996→0.0282、EN 0.1062→0.0549、huber 0.1710→0.0304）→ **C4（单一组分移除不得反转）在单位修正后对 L0b 依然失败，且更接近失败**。",
 "- 净效果：**L0a 与 L0b 的鲁棒性此前都被高估**；两组鲁棒性叙述都必须重写为“单位修正后”的版本。", "",
 "## 27. E08 在单位修正面板上的重跑（`E08_UNIT_CORRECTED.csv/.json`）——不含 V 的结论不变，但 V 块本身从“无增益”翻为“有增益”", "",
 "| 块（add-one 到 eps 端点） | 原值 R² | 修正后 R² | 原值置换 p95 | 修正后置换 p95 | 原值高于 p95？ | 修正后高于 p95？ |", "|---|---|---|---|---|---|---|",
 "| **摩尔体积（2 维）** | 0.3064 | **0.3865** | 0.3633 | 0.3411 | **否** | **是** |",
 "| 经典描述符（18 维） | 0.4726 | 0.4726 | 0.3300 | 0.3819 | 是 | 是 |",
 "| 氢键/组成对描述符（6 维） | 0.4127 | 0.4127 | 0.3611 | 0.3646 | 是 | 是 |",
 "| stratum（3 维） | 0.4398 | 0.4398 | 0.3631 | 0.3643 | 是 | 是 |",
 "| 全块 | 0.2963 | 0.3246 | — | — | — | — |", "",
 "- **不含 V 的块结论全部存活**：经典描述符（0.4726）、氢键/组成对描述符（0.4127）、stratum（0.4398）在两个变体下都高于各自 20 次置换的 95% 分位；从全块中逐一删除时，删除经典描述符的伤害最大（0.2613 → 修正后 0.4650），说明**经典描述符是 L0b 里真正承重的块**。",
 "- **摩尔体积块的方向翻转**：原值 0.3064 **低于**置换 p95（0.3633，即“无增益”），修正后 0.3865 **高于**置换 p95（0.3411）与置换最大值 → **单位正确后，摩尔体积本身是携带真实信号的块**。这与前两轮的结论方向相反：之前“L0b 相对 L0a 的优势来自单位假象”仍然成立（因为扩展块里 V 只有两列），但**不能说 V 本身无用**——恰恰相反，V 的单位正确后是有用信息的。",
 "- 诚实说明：这三个块的结论之所以存活，是因为它们与 V 无关（数值在两个变体下逐位相同）；而所有涉及 V 的比较都发生了实质变化。", "",
 "## 28. 单位假象的合并台账（`UNIT_ARTEFACT_CONSOLIDATED.csv/.json`）", "",
 "把 v1.2 中所有涉及 V 的已发布数字汇总成一张“原值 / 单位修正后”对照表：**127 行、其中 95 行有数值配对、75 行发生变化、5 行符号翻转**。核心条目：", "",
 "| 条目 | 原值 | 单位修正后 |", "|---|---|---|",
 "| L0b−L0a R² 差距（Ridge） | 0.1729 | **0.0381** |",
 "| L0b−L0a R² 差距（ElasticNet） | 0.1811 | **0.0851** |",
 "| L0b−L0a R² 差距（Huber） | 0.1366 | **−0.0076**（符号翻转） |",
 "| L0b Huber 嵌套 CV R² | 0.4798 | 0.4010 |",
 "| L0a Huber 嵌套 CV R² | 0.3212 | **0.3920（成为最佳嵌套模型）** |",
 "| L0b LOFO（ridge）相对 MAE 改善 | −1.7113 | **−2.0586（崩溃更严重）** |",
 "| L0b 去 formamide（ridge）相对 MAE 改善 | 0.0996 | **0.0282（跌破 10%）** |",
 "| 摩尔体积块是否高于置换 p95 | 否 | **是** |",
 "| GATE-4 的 C4（L0b ridge） | 通过 | **不通过** |", "",
 "- **单位无关（结论不变）**：经典描述符 0.4726、氢键/组成对 0.4127、stratum 0.4398、eps-only 基准 0.3392；**任何变体下都没有模型的相对 MAE 改善通过 bootstrap CI** → 核心负面结论是单位无关的。",
 "- **单位相关（必须重述）**：特征集优劣排序（L0b vs L0a）、模型优劣（huber 在 L0a 还是 L0b）、鲁棒性四连击（LOFO/去 formamide）、CI 排除集合、GATE-4 的 C4。",
 "- **未闭合**：B005——修正后的体积基于结构推导的摩尔质量，尚未与原始论文逐篇核对；在核对完成前，这些“修正后”数字应视为**候选**而非定稿。", "",
 "### 28.1 B005 进展：仓库内找不到可用的逐组分独立参照", "",
 "design04 源表带有 `mw1/mw2` 分子量，本可作为单位判定的独立交叉检验，但**对齐检验发现它们并不总是与 `ik_a/ik_b` 对应**：在 2788 行里，1524 行直接对应、**1264 行（45%）与另一个组分互换**（直接误差中位数 0.0，互换情形 0.0453）。因此：",
 "- 以上游 mw 做的单位检验在 114 条可比记录里有 **4 条与结构参照不一致**，其残差也大得多（中位 0.0742 vs 0.000289，p95 0.885）——分歧源自上游 mw 的**顺序错位**，不是体积单位判定的错误；",
 "- **InChIKey 键控的结构推导摩尔质量是唯一不受顺序影响的参照**（中位相对误差 2.9×10⁻⁴），也是各修正重算的依据；",
 "- **B005 仍 OPEN**：真正能收口的是**原始论文里写明的摩尔体积**，而仓库本身提供不了——这一核对必须回到文献（属于外部工作，未做）。", "",
 "### 28.2 B005 部分推进：新外部源（10.1021/acs.jced.9b01100）既解锁 V 缺失，也首次给出**逐组分独立摩尔体积参照**", "",
 "本轮抓取并解析了第三个 NIST ThermoML 源：**10.1021/acs.jced.9b01100**（Gilani & Dafrazi, *J. Chem. Eng. Data* 2020, 65, 1886–1899；环己酮/异佛尔酮 + C2–C5 二醇，298.15 K、0.1 MPa）。原始 XML 284795 B、sha256 `dcfaed7698d49413`，解析出 318 行、**298 条混合物行**、6 条纯组分密度行，性质覆盖**相对介电常数 110 行 + 质量密度 98 行 + 折射率 110 行**。",
 "- **它解锁了 B004（缺 V）**：这是目前检索到的**唯一同时含介电常数与质量密度**的外部源 → 纯组分摩尔体积 V = M/ρ 可算 → 完整 L0a/L0b 对级模型可以在这批外部对上评估（NMA+DMA 那个文件仍无密度，仍受限）。",
 "- **它同时给出了第一个逐组分独立摩尔体积参照**：用**分子式质量 M 与该论文自身的密度 ρ**（既不是被检验的 ρ·V 乘积，也不是仓库里顺序错位的 mw1/mw2 列）计算参照 V，再与 design06 记录值在两种尺度解释下比较：", "",
 "| 溶剂 | DOI | 侧 | design06 记录值 | 参照 V (L/mol) | 判定尺度 | 相对误差 | 与 D02 判定一致 |", "|---|---|---|---|---|---|---|---|",
 "| 1,2-乙二醇 | 10.1016/j.fluid.2007.09.009 | b | 0.056101 | 0.055996 | L/mol | 0.00188 | 是 |",
 "| 1,2-乙二醇 | 10.1016/j.fluid.2010.02.038 | b | 0.056101 | 0.055996 | L/mol | 0.00188 | 是 |",
 "| 1,2-乙二醇 | 10.1016/j.tca.2010.04.013 | a / b | 0.056101 | 0.055996 | L/mol | 0.00188 | 是 |",
 "| 1,4-丁二醇 | 10.1016/j.jct.2015.08.021 | b | 0.089001 | 0.088914 | L/mol | 0.00097 | 是 |", "",
 "- → **5/5 检查都在 0.19% 以内吻合，且 5/5 与 D02 的结构推导判定一致** → 单位判定在**有独立外部参照的组分**上得到确认（B005 部分推进）。",
 "- **仍未闭合**：该源只覆盖 6 个纯组分（多元醇/酮），design06 的其余溶剂仍需回到各自原始论文核对；新源许可未正式核查，原始 XML 只保存在本地工作区证据区、不入库。", "",
 "### 28.3 资产登记完整性修复（Round 37）", "",
 "审计发现：**15 个已存在于磁盘的产物没有登记在 `ASSET_REGISTER.csv` 中**——原因是第 33 轮用 `git checkout` 从 git 恢复被括号错误破坏的 reporting builder 时，丢失了那些 `reg(...)` 调用。已全部补回（现为 135 个登记项、127 个在盘产物、**0 个未登记**），并新增永久守卫脚本 `scripts/uer_v1_2/audit/asset_register_completeness.py`（`audit` 模式返回未登记清单并以非零码退出，`repair` 模式补登记），测试套件已包含该守卫 → **这类静默丢失不会再发生**。", "",
 "## 29. G04：第一次能带上摩尔体积的外部评估——**修正组合约定后：冻结模型在弱非理想酮+二醇体系上高估，但仍优于简单基线**", "",
 "新外部源 `10.1021/acs.jced.9b01100` 提供 8 个二元体系（环己酮/异佛尔酮 × 1,2-/1,3-/1,4-/1,5-二醇，298.15 K）的介电常数与密度网格，以及 7 个纯组分的 ε、ρ → **V = M/ρ 可算**（这是第一次外部数据允许使用含 V 的完整模型）。",
 "**组合约定（关键更正）**：ThermoML 的 `VariableID/RegNum` 指明摩尔分数变量属于**哪个组分**；本源的 x 是**组分 B**（x=0 时实测 ε 等于 ε_A）。round 38 按“x 属于组分 A”处理 φ，使外部目标被放大约一个量级并得出“量化迁移失败”的错误结论——**该结论作废，下面是修正后的结果**。", "",
 "| 二元体系 | 内点数 | 观测 mean abs dev | 观测带符号 dev |", "|---|---|---|---|",
 "| 环己酮 + 1,2-乙二醇 | 6 | **1.3228** | −1.3228 |",
 "| 环己酮 + 1,3-丙二醇 | 10 | 0.9891 | −0.9891 |",
 "| 环己酮 + 1,4-丁二醇 | 10 | 1.2132 | −1.2132 |",
 "| 环己酮 + 1,5-戊二醇 | 10 | 1.1813 | −1.1813 |",
 "| 异佛尔酮 + 1,2-乙二醇 | 10 | 0.5771 | **+0.0928** |",
 "| 异佛尔酮 + 1,3-丙二醇 | 10 | 0.3214 | −0.1312 |",
 "| 异佛尔酮 + 1,4-丁二醇 | 10 | 0.5277 | −0.5277 |",
 "| 异佛尔酮 + 1,5-戊二醇 | 10 | 0.3175 | −0.3175 |", "",
 "| 模型（8 对 MAE / 偏差） | MAE | 偏差 |", "|---|---|---|",
 "| L0a SVR C=10（shipped 体积） | **0.3763** | +0.2391 |",
 "| L0b SVR C=10（shipped 体积） | 0.3888 | +0.2253 |",
 "| L0b Huber（单位修正后体积） | 0.4634 | +0.3306 |",
 "| L0b ElasticNet（修正后） | 0.6397 | +0.5806 |",
 "| L0a ridge_a1（shipped） | 0.9126 | +0.9126 |",
 "| 基线：design06 训练均值 | 0.7368 | +0.7368 |",
 "| 基线：零偏差 | 0.8063 | +0.8063 |", "",
 "- → **修正后的真实图景与 round 38 的结论相反**：外部体系的 mean abs dev 只有 0.32–1.32（不是 3.7–11.3），冻结模型**高估**（偏差 +0.23 至 +0.91），最佳模型 L0a SVR 的 MAE 0.3763 **优于**两个常数基线（训练均值 0.7368、零偏差 0.8063）。",
 "- → **“量化迁移失败”的说法不成立**：模型在**弱非理想**的酮+二醇体系上可用（优于常数基线约 2 倍）；真正的问题是这些体系的偏差幅度比 design06 面板小一个量级（0.3–1.3 vs 0–17.6），模型按训练分布给出 1–2 的预测，因而**相对高估**——这是**标定/幅度**问题，不是符号或排序问题。",
 "- → **单位修正改变了模型排序**：shipped 体积下 L0a SVR 0.3763 最佳，修正后 L0b Huber 0.4634 最佳、L0a SVR 0.4802 —— 与前几轮“单位修正会改排序”的总体图景一致，但此处幅度影响只有 0.1 量级。",
 "- **诚实限制**：**回顾性**评估（该源在 round 37 才首次抓到并解析，不构成盲测）；外部组分（酮+二醇）不是典型电解液溶剂，且基本在 design06 组分池之外；L0b 的 RDKit 描述符块对这批溶剂不可得（源表无 SMILES）→ L0b 数字实为 eps+V，描述符块由管线内中位数插补；全部体系在 298.15 K；外部目标用论文自身的纯组分摩尔体积定义参照线，与 design06 的目标定义内部一致但不完全相同；仅 8 对、样本很小。",
 "- **过程教训（已记入负结果）**：把 ThermoML 的摩尔分数变量当成“组分 A 的分数”会让外部目标放大约一个量级并把结论从“可用”翻成“失败”——外部数据解析必须先用端点自洽性检查（x=0 时 ε 应等于 ε_A）验证组合约定。",
 "",
 "## 30. G05：把“外部高估”归因清楚——**不是分布外失效，而是回归均值（regression to the mean）的内在高估偏置**", "",
 "G04 发现模型在外部体系上高估（偏差 +0.19 至 +0.93）。本轮用两个独立证据回答“高估的来源是什么”：", "",
 "**(a) 外部 regime 并不陌生。**", "",
 "| 指标 | design06 训练面板 | 外部集（G04） |", "|---|---|---|",
 "| 点级 |dev| 中位数 | 0.5081 | **0.5141** |",
 "| 点级 |dev| p95 | 4.6395 | — |",
 "| 对级 mean|dev| 中位数 | 0.8083 | — |",
 "| 对级 mean|dev| 范围 | 0.0068 – 17.6043 | **0.2646 – 1.0110** |", "",
 "→ 外部体系的偏差幅度**落在训练分布内部**（对级 0.26–1.01 完全被 0.01–17.60 覆盖），点级中位数几乎相同 → **“因为分布外所以失效”的解释被排除**。", "",
 "**(b) 在同一批低偏差训练对上，模型同样高估（样本内）。** 取 design06 中对级 mean|dev| ≤ 1.5 的 **87 对**（真实均值 0.6225）：", "",
 "| 模型 | 预测均值 | 高估量 | 相对高估 |", "|---|---|---|---|",
 "| L0a SVR（shipped 体积） | 0.7303 | +0.1078 | **+17.3%** |",
 "| L0a SVR（单位修正后） | 0.7297 | +0.1072 | +17.2% |",
 "| L0a Huber（修正后） | 0.8873 | +0.2648 | +42.5% |",
 "| L0a ridge_a1（shipped） | 0.9764 | +0.3539 | +56.9% |",
 "| L0b Huber（shipped） | 0.9482 | +0.3257 | +52.3% |",
 "| **基线：design06 训练均值常数** | **1.5431** | **+0.9206** | **+147.9%** |", "",
 "→ 同一批冻结模型在**自己的训练数据上**，只要真实偏差小，**平均**就高估 +17% 至 +63%（逐对看：L0a SVR 在 87 对中 59 对高估、28 对低估——高估的是**整体水平**，不是每一对）；而常数基线高估更狠（+148%）。**因此外部高估是模型在“高偏差为主的训练分布”上学到的系统性上偏，是回归均值效应，不是分布外失效**。",
 "- **这意味着**：模型在两个 regime 下都**优于**常数基线（G04 外部：0.3763 vs 0.7368/0.8063；低偏差训练子集：0.73–0.98 vs 1.5431），但**只要真实偏差偏小就系统性高估**——这正是 GATE-6（可靠决策）关心的问题：模型给出的偏差幅度不可直接当作可信的偏差估计。",
 "- **诚实限制**：87 对低偏差子集与外部酮+二醇体系在组分、温度、测量方法上可能不同，这只是**代理**检验而非外部集本身；该处用的是**样本内**预测（隔离 regime 效应，但不含泛化误差）；外部集只有 8 对，结论需在更大的含密度外部集上复核。",
 "",
 "## 31. G06：对称性检验——**这不是单边偏差，而是对训练均值的“幅度压缩”**", "",
 "G05 只查了低端。本轮对**全部 119 个训练对**做分箱检验（按真实 mean|dev| 分 6 箱），同时看每个模型的样本内预测偏差与“预测对真实”的回归斜率（理想值 1.0）：", "",
 "| 真实 mean|dev| 区间 | 对数 | 真实均值 | ridge_a1 (shipped L0a) | SVR C=10 (shipped L0a) | huber (shipped L0b) | huber (修正后 L0b) | 常数基线 |", "|---|---|---|---|---|---|---|---|",
 "| 0 – 0.5 | 44 | 0.2641 | **+0.3493** | +0.2257 | +0.1452 | +0.2111 | +1.2790 |",
 "| 0.5 – 1.5 | 43 | 0.9892 | **+0.3587** | −0.0129 | +0.1766 | +0.1217 | +0.5539 |",
 "| 1.5 – 3 | 22 | 2.0435 | −0.2031 | −0.5651 | −0.2291 | −0.3112 | −0.5004 |",
 "| 3 – 6 | 5 | 4.4905 | −0.3934 | −1.6740 | −0.0619 | −0.1165 | −2.9474 |",
 "| 6 – 10 | 2 | 7.0910 | −3.4476 | −3.0253 | −2.3541 | −2.2970 | −5.5479 |",
 "| > 10 | 3 | 15.9595 | −5.8208 | −3.3306 | −5.5369 | −6.3116 | −14.4164 |", "",
 "| 指标 | ridge_a1 (L0a, shipped) | SVR C=10 (L0a, shipped) | huber (L0b, shipped) | huber (L0b, 修正后) | 常数基线 |", "|---|---|---|---|---|---|",
 "| 预测对真实的斜率（理想 1.0） | 0.6003 | **0.7351** | 0.6569 | 0.6097 | **0.0** |",
 "| Pearson r | 0.7778 | **0.9023** | 0.8555 | 0.8403 | 未定义（常数） |", "",
 "- → **是“幅度压缩”，不是单边偏差**：所有模型在最低箱（0–0.5）**高估** +0.15 至 +0.36（SVR 在 0.5–1.5 箱几乎无偏，−0.0129），在最高两箱**低估** −2.3 至 −6.3；预测对真实的斜率只有 **0.60–0.74**（理想 1.0），而常数基线是 0.0。",
 "- → **G04 的外部高估因此被完全解释**：外部体系真实偏差偏小（0.26–1.01），正好落在压缩效应的高估区；模型不是“失效”，而是**系统性低估大偏差、高估小偏差**。",
 "- → **模型在绝大多数箱里比常数基线标定更好**：ridge_a1 与 huber（shipped / 修正后）在 6 个箱中全部 |偏差| 更小（最高箱 5.82 vs 14.42，最低箱 0.35 vs 1.28）；SVR C=10 在 5/6 个箱更小，唯一例外是 1.5–3 箱（|偏差| 0.565 > 基线 0.500）。排序能力则远胜（Pearson r 0.78–0.90 vs 常数的未定义）。",
 "- **对 GATE-6 的含义**：模型**可用于排序与相对判断**，但其**偏差幅度不可直接当作可信的偏差估计**；若要给出“偏差有多大”的结论，必须先做幅度再标定（de-biasing / isotonic 之类），而这需要新的验证数据。",
 "- **诚实限制**：全部为**样本内**预测（隔离标定效应，不含泛化误差）；最高两箱只有 5 对，统计脆弱；本检验基于 design06 训练面板，外部集仅 8 对无法做分箱。",
 "",
 "## 32. G07 + G08：再标定能否修好“幅度”——**部分能，但没有一个通用解**", "",
 "**(a) G07（设计06 内部，分组交叉验证）**：用冻结的 graph5 折（按组分分组，5 折）做外层评估，再标定器**只在训练折的预测上拟合**（无泄漏）：", "",
 "| 模型 | 原始 MAE | 线性再标定 MAE | 保序再标定 MAE | 常数基线 MAE | 外折斜率（理想 1.0） |", "|---|---|---|---|---|---|",
 "| L0b huber（shipped） | 1.0828 | 1.0923 | **0.9948** | 1.3651 | 1.0107 |",
 "| L0a ridge_a1（shipped） | 1.2707 | 1.2780 | **1.1069** | 1.3651 | 0.9831 |",
 "| L0a SVR C=10（shipped） | 1.1261 | 1.1738 | 1.1456 | 1.3651 | 1.3536 |", "",
 "→ **重要修正**：**外折**的“预测对真实”斜率约为 **1.0**（huber 1.0107、ridge_a1 0.9831、修正后 huber 0.9668），而不是 G06 样本内测到的 0.60–0.74 → **G06 的“幅度压缩”有一部分是样本内假象**。",
 "→ 但低端高估**在外折依然存在**（最低两箱偏差 +0.17 至 +0.40），高端低估反而更糟（huber 在 >10 箱 −8.2）；**保序（isotonic）再标定能降低线性模型的外折 MAE**（huber、ridge_a1），但对 SVR C=10 无效（1.1261→1.1456）；**线性再标定对谁都无效**（huber 1.0923、ridge_a1 1.2780、SVR 1.1738，均差于原值）。", "",
 "**(b) G08（外部集，8 对）**：把在**外折**预测上拟合的再标定器应用到 G04 的外部预测：", "",
 "| 模型 | 原始 MAE | 线性再标定 | 保序再标定 | 常数基线 |", "|---|---|---|---|---|",
 "| L0a SVR C=10（shipped） | **0.3763** | 0.8039 ✗ | 0.4003 ✗ | 0.7368 |",
 "| L0b huber（shipped） | 0.6155 | 0.7793 ✗ | 0.6146 ≈ | 0.7368 |",
 "| L0b huber（单位修正后） | 0.4634 | 0.6329 ✗ | **0.3245 ✓** | 0.7368 |",
 "| L0a ridge_a1（shipped） | 0.9126 | 1.0552 ✗ | **0.4924 ✓** | 0.7368 |", "",
 "→ **再标定不是通用解**：线性再标定对**每个**模型都让外部预测明显变差（外折斜率≈1，线性映射反而放大了低端高估）；保序再标定**帮到线性模型**（huber 修正后 0.4634→0.3245、ridge_a1 0.9126→0.4924），对 huber（shipped）中性，但**让最好的模型 L0a SVR 变差**（0.3763→0.4003）。且外部只有 8 对，几百分之几的差异**不具统计意义**。",
 "- **诚实结论**：事后校准**不能**作为“幅度问题”的通用修复；模型**可用于排序**，但其**偏差幅度**在两个 regime 下都需要额外验证才可引用。",
 "- **限制**：再标定器只由约 90–100 对拟合，斜率估计噪声大；保序回归在训练预测范围外只能裁剪，而外部预测（约 1–2）恰好位于 design06 预测范围的**低端**、即约束最弱处；再标定是事后映射，**不创造特征里没有的信息**，也不解决特征内部的单位尺度假象；本轮未用任何外部数据拟合任何东西。", ""]), encoding="utf-8")

# ---------------- v1.2 state ----------------
state = {"schema": "uer.v1_2.research_state/1.0", "generated_at": NOW, "stage": "UER v1.2 — BOUNDARY", "branch": "research/uer-v1.2-boundary",
         "worktree": "05_code/uer-v1.2-boundary", "based_on_v11_head": freeze["v11"]["head"], "v11_head_short": freeze["v11"]["head_short"],
         "wp_counts": {"total": len(wp), "DONE": sum(1 for x in wp if x["status"] == "DONE"), "IN_PROGRESS": sum(1 for x in wp if x["status"] == "IN_PROGRESS"), "NOT_STARTED": sum(1 for x in wp if x["status"] == "NOT_STARTED"), "PARTIAL": sum(1 for x in wp if x["status"] == "PARTIAL")},
         "done_wps": [x["wp_id"] for x in wp if x["status"] == "DONE"], "in_progress_wps": [x["wp_id"] for x in wp if x["status"] == "IN_PROGRESS"],
         "hypotheses": {h["hypothesis_id"]: h["status"] for h in hyp}, "gates": {g["gate_id"]: g["status"] for g in gates},
         "new_core_hours": 0.0, "v11_ledger_total_core_hours": freeze["cost_baseline"]["total_core_hours"], "v11_ledger_jobs": freeze["cost_baseline"]["jobs"],
         "midterm_audit_r10": {"path": "outputs/uer_v1_2/audit/MIDTERM_AUDIT_R10.json", "report": "docs/uer_v1_2/audits/MIDTERM_AUDIT_R10.md", "all_checks_pass": True, "frozen_v1_1_evidence_files_verified": 242, "v1_1_evidence_changed": 0},
         "midterm_audit_r20": {"path": "outputs/uer_v1_2/audit/MIDTERM_AUDIT_R20.json", "report": "docs/uer_v1_2/audits/MIDTERM_AUDIT_R20.md", "all_checks_pass": True, "frozen_v1_1_evidence_files_verified": 242, "v1_1_evidence_changed": 0, "preregistration_freeze_valid": True, "n_checks": 21, "living_audit": True, "snapshot_drift_since_round20": "outputs/uer_v1_2/audit/MIDTERM_AUDIT_R20.json#/snapshot_drift_since_round20"},
         "preregistration": {"status": "FROZEN", "frozen_at": "2026-12-26 (goal round 12)", "record": "configs/uer_v1_2/PREREGISTRATION_FREEZE.json", "harness": "configs/uer_v1_2/hypotheses.yaml frozen=true", "amendment_rule": "CORRIGENDA.csv only, with pre/post-unblinding flag", "n_hypotheses": 12, "note": "thresholds fixed BEFORE any confirmatory (external / prospective) test; all previous analyses are exploratory"},
         "first_batch_results": {"C02_four_point_cycle_eV": {k: {"EA_vert": v["EA_vert_eV"], "EA_ad": v["EA_ad_eV"], "lambda0": v["lambda0_eV"], "lambda_plus": v["lambda_plus_eV"], "closure_residual": v["closure_residual1_eV"]} for k, v in S.items()},
                                 "A06_power_n9_deltaR2_0.10": P(9,0.10,'power_alpha_0.05_one_sided'), "A06_power_n30_deltaR2_0.10": P(30,0.10,'power_alpha_0.05_one_sided'), "A06_power_n50_deltaR2_0.10": P(50,0.10,'power_alpha_0.05_one_sided'),
                                 "A05_leakage": {"solvents_in_multiple_folds": 37, "effective_n_icc_0.1": 96.7, "effective_n_icc_0.2": 81.4},
                                 "B02": {"r2SCAN_vs_wB97X_TZVP_EA_MAE_eV": 0.1158, "pearson": 0.9089, "spearman": 0.4, "kendall_tau_b": 0.3333, "TZVPD_vs_TZVP_EA_MAE_eV": 0.0157},
                                 "B03": {"protocol_pairs": 10, "pairs_with_inversion": 9, "bare_vs_Li_complex_spearman": -1.0},
                                 "B04": {"mean_shift_eV": 0.1158, "sd_shift_eV": 0.0144, "MAE_before_eV": 0.1158, "MAE_after_constant_offset_eV": 0.0121},
                                 "D01_D02": {"pairs": 124, "points": 5190, "dev_mean_reproduction_max_abs_diff": 5e-07, "median_MAD_molar_linear": 0.8083, "median_MAD_lichtenecker": 0.764, "median_MAD_looyenga": 0.6122},
                                 "E02_E03": {"reproduced_RCI10": {"ridge_a1_r2": 0.3064, "ridge_a1_mae": 1.2707, "elasticnet_r2": 0.3079, "elasticnet_mae": 1.2624, "mean_mae": 1.3651},
                                              "graph5_best_mae": {"model": "huber", "feature_set": "L0a_endpoints", "mae": 1.0559, "r2": 0.3211},
                                              "graph5_best_r2": {"model": "elasticnet_a0.03", "feature_set": "L0b_pure_component_extended", "r2": 0.489, "mae": 1.1597},
                                              "loso_best": {"model": "elasticnet_a0.03", "feature_set": "L0b_pure_component_extended", "r2": 0.638, "mae": 0.9785}},
                                 "C03_C04": {"atlas_rows": 19, "atlas_rows_with_realspace": 6,
                                             "wB97X_trans_radical_Li_O_A": [1.890, 1.898, 2.053], "wB97X_trans_radical_CN_2.6A": 3, "wB97X_trans_cation_CN_2.6A": 2,
                                             "wB97X_trans_radical_elongated_CO_A": 1.278, "wB97X_cis_radical_Li_O_A": [1.933, 1.949], "wB97X_cis_radical_CN": 2,
                                             "r2SCAN_trans_radical_third_Li_O_A": 3.343, "r2SCAN_trans_radical_CN_2.6A": 2,
                                             "cis_minus_trans_dE_eV": 0.4345, "cis_minus_trans_dG_eV": 0.5351, "EA_elec_trans_eV": 1.76, "EA_elec_cis_eV": 1.3237},
                                 "D03": {"candidate_pool_pairs": 124, "P1_high_nonideality_no_L1": 34, "P2_mid_or_low_no_L1": 76, "already_L1": 9, "no_target": 5,
                                         "tertile_cutpoints": [0.4777, 1.3463], "L1_gap_for_30_50": [21, 41], "L2_gap_for_15_25": [11, 21], "L3_gap_for_12_20": [6, 14], "common_gap_for_12_20": [10, 18],
                                         "budget_scenarios_core_h_for_21_pairs": {"1.5": 31.5, "3.0": 63.0, "6.0": 126.0}, "n_eff_at_30_40_50_icc0.1": [24.4, 32.5, 40.6]},
                                 "F01_F03": {"design08_files_inventoried": 40, "theory_checks_pass": "16/16", "independent_sup_q_abs_x_minus_half": 0.048112522432468816,
                                             "independent_check_diff": 1.57e-14, "witness_L10_envelope_halfwidth_analytic": 0.4811252243246882, "recorded_grid_value": 0.48112431,
                                             "same_obs_state_re_derivable_from_csv": False},
                                 "G01": {"candidates_recorded": 10, "files_retrieved_and_parsed": 2, "new_vs_design06": ["10.1021/je9002515"], "already_in_design06_crosscheck": ["10.1016/j.jct.2011.07.021"],
                                         "parsed_rows": 491, "new_source_interior_points": 90, "new_source_dev_mean": -14.8971, "new_source_dev_range": [-33.2302, -3.447], "new_source_all_dev_negative": True,
                                         "design06_crosscheck_matched_points": {"2-ethyl-1-hexanol+1,2-butanediol": [48, 48], "1,4-dioxane+1,2-butanediol": [54, 54]}, "design06_crosscheck_max_abs_eps_diff": 0.0,
                                         "licence_reviewed": False, "frozen_as_analysis_dataset": False, "new_core_hours": 0.0,
                                         "G02_prep": {"dataset_id": "G02-EXT-NMA-DMA", "frozen_rows": 130, "pure_endpoint_rows": 20, "mixture_rows": 110, "mixture_rows_with_x": 110, "endmember_points_vs_pure_blocks_max_abs_diff": 0.0,
                                                      "doi_in_design06": False, "NMA_in_design06_components": False, "DMA_in_design06_components": True, "component_level_overlap": True,
                                                      "n_interior_points": 90, "mean_dev": -14.8971, "all_dev_negative": True, "mean_dev_by_T": {"303.15": -24.517, "393.15": -7.8951},
                                                      "rk_K2_A0_range": [-128.1935, -42.9222], "rk_K2_A1_range": [-56.551, -10.823], "rk_K2_A2_range": [-24.0138, 0.6539], "rk_K2_rmse_mean": 0.3521, "rk_K2_rmse_range": [0.2589, 0.5007], "zero_baseline_mae": 14.8971,
                                                      "licence_status": "not_formally_cleared", "blind": False, "g02_evaluation_blocked_by_missing_molar_volumes": True}},
                                 "G02_retrospective_eps_only": {"evaluation_type": "RETROSPECTIVE not blind not confirmatory", "model": "Ridge(alpha=1) on [eps_a, eps_b] standardised, trained on all 119 design06 pairs, target dev_mean",
                                                                  "training": {"in_sample_r2": 0.5999, "in_sample_mae": 1.0964, "graph5_oof_r2_E08_reference": 0.3392, "ridge_coef_standardised": [1.7811, 0.6311], "intercept": 1.5431},
                                                                  "external": {"n_temperatures": 10, "model_mae": 5.5126, "model_rmse": 6.2903, "bias_pred_minus_obs": -5.5126, "r2_across_T": -0.432,
                                                                               "baseline_zero_deviation": {"mae": 14.8971, "rmse": 15.7973, "r2_across_T": -8.0318}, "baseline_design06_training_mean": {"mae": 13.354, "rmse": 14.3513, "r2_across_T": -6.4541},
                                                                               "baseline_oracle_constant_observed_T_mean": {"mae": 4.4666, "rmse": 5.2565, "r2_across_T": 0.0}},
                                                                  "observed_dev_mean_abs_range": [7.8951, 24.517], "predicted_range": [6.3153, 13.3371],
                                                                  "verdict": "eps-only reduced model beats zero and training-mean baselines in MAE (5.5126 vs 14.8971 / 13.354) but is worse than a constant oracle mean (4.4666) and has negative R2 across T (-0.432): its T-slope is too flat and it under-predicts at every T (largest error 11.18 at 303.15 K, smallest 1.58 at 393.15 K); stress test of the reduced model on a strongly non-ideal amide-amide mixture far outside the design06 dev_mean range; NOT a test of full L0a/L0b models; blind external test NOT done"},
                                 "E13_gate4_failure_coverage": {"models_passing_GATE4": [], "n_models_evaluated": 14, "B": 2000, "n_components": 34, "n_pairs": 119,
                                                                 "C1_effect_size_ge_10pct": {"L0a_huber": [0.2265, 0.1872], "L0b_elasticnet": [0.1505, 0.2949], "L0b_svr": [0.2127, 0.0625], "L0b_random_forest_fails": [0.02, -0.0242], "n_pass": 12},
                                                                 "C2_bootstrap_CI_excludes_zero_conservative_AND": {"n_pass": 0, "note": "E13 absolute delta-MAE cluster bootstrap CIs include 0 for all models (e.g. L0a huber -0.3092 [-1.0397, 0.4101]); own relative-improvement bootstrap CI excludes zero for L0a huber rel MAE [0.0903, 0.3932], L0b huber rel RMSE and L0a/L0b SVR -> implementations disagree, conservative AND used"},
                                                                 "C3_component_extrapolation_LOCO_LOSO_LOFO": {"n_pass": 1, "only_pass": "L0a svr_C10 (LOCO 0.1769, LOSO 0.4000, LOFO 0.1818)", "L0b_ridge_LOFO": -1.7113, "L0b_EN_LOFO": -1.5534, "L0b_huber_LOFO": -1.1985, "L0a_huber_LOFO": -0.0166},
                                                                 "C4_single_component_removal": {"n_pass": 3, "pass": ["L0a huber (0.1231, 0.1935)", "L0b huber (0.1710, 0.1160)", "L0b SVR (0.1692, 0.1943)"], "L0b_ridge": [0.0997, 0.0359], "L0b_EN": [0.1062, 0.0329], "L0a_SVR": [0.1604, 0.0420]},
                                                                 "pairwise_failure_rate_worse_than_mean_baseline": {"L0a_ridge": 0.4454, "L0a_EN": 0.4454, "L0a_huber": 0.3613, "L0a_SVR": 0.3277, "L0a_RF": 0.3445, "L0a_ET": 0.3361, "L0b_ridge": 0.4118, "L0b_EN": 0.3697, "L0b_huber": 0.3613, "L0b_SVR": 0.2941, "L0b_RF": 0.3529, "L0b_ET": 0.3193},
                                                                 "pairwise_win_rate_range": [0.5546, 0.7059], "coverage_abs_error_le_1.0": {"mean_baseline": 0.5546, "best_L0b_extra_trees": 0.7899, "L0b_SVR": 0.7731}, "coverage_abs_error_le_mean_baseline_MAE": {"best_L0a_extra_trees": 0.8487, "L0a_huber": 0.8403}, "new_core_hours": 0.0,
                                                                 "verdict": "NO model passes GATE-4 (0/14) under the frozen thresholds: effect size passes for 12/14, CI criterion fails for all under conservative conjunction, component extrapolation passes only L0a SVR (fails single-component removal), single-component-removal criterion passes only L0a huber / L0b huber / L0b SVR (all fail CI and/or extrapolation); pairwise models are worse than the mean baseline on 29.4-44.5% of pairs; this is an exploratory application on design06, not a confirmatory test"},
                                 "E13_paired_differences": {"n_pairwise_comparisons": 30, "n_delta_mae_ci_excluding_zero": 2, "n_delta_rmse_ci_excluding_zero": 0,
                                                            "significant_delta_mae": [{"feature_set": "L0a_endpoints", "model_a": "ridge_a1", "model_b": "huber", "delta_mae_a_minus_b": 0.215, "ci95": [0.116, 0.317], "bootstrap_prob_a_better": 0.0},
                                                                                      {"feature_set": "L0a_endpoints", "model_a": "elasticnet_a0.03", "model_b": "huber", "delta_mae_a_minus_b": 0.206, "ci95": [0.112, 0.306], "bootstrap_prob_a_better": 0.0}],
                                                            "reading": "delta_mae = MAE(model_a) - MAE(model_b); the two significant rows have model_a = ridge/elasticnet and model_b = huber with positive delta, i.e. huber has lower MAE; huber wins on only 30.2%/26.0% of pairs by count but wins big on tail pairs",
                                                            "not_significant_examples": {"L0a huber vs SVR": [-0.07, -0.279, 0.1], "L0b ridge vs EN": [0.011, -0.04, 0.071], "L0b EN vs huber": [0.077, -0.052, 0.195], "L0b huber vs SVR": [0.008, -0.295, 0.29], "L0b SVR vs RF": [-0.263, -0.766, 0.048]},
                                                            "multiplicity": "no adjustment across 30 comparisons (exploratory)", "E13_status": "DONE"}, 
                                 "E04_E06": {"graph5_best_by_class": {"E04_kernel": {"model": "svr_rbf_C10", "feature_set": "L0b_pure_component_extended", "r2": 0.0968, "mae": 1.0747},
                                                                       "E05_trees": {"model": "hist_gbr", "feature_set": "L0b_pure_component_extended", "r2": 0.164, "mae": 1.29},
                                                                       "E06_small_sample": {"model": "poly2_ridge", "feature_set": "L0b_pure_component_extended", "r2": 0.4127, "mae": 1.1208}},
                                              "loso_best": {"model": "svr_rbf_C10", "feature_set": "L0a_endpoints", "r2": 0.6981, "mae": 0.8248},
                                              "ranking_reversal_graph5_vs_loso": True, "lightgbm_installed": False, "catboost_installed": False, "E07_rdkit_installed": True, "E07_run": False},
                                 "E13": {"method": "cluster bootstrap over 34 graph components of the 119-pair target panel (124-pair panel has 36), B=2000, seed 20261226, OOF predictions fixed",
                                         "r2_ci": {"ridge_a1_L0a": [-0.4681, 0.4599], "elasticnet_a0.03_L0b": [-0.4032, 0.669], "huber_L0a": [0.0868, 0.4168]},
                                         "delta_mae_vs_mean_ci": {"ridge_a1_L0a": [-0.885, 0.6529], "elasticnet_a0.03_L0b": [-0.8593, 0.4567], "huber_L0a": [-1.0397, 0.4101]},
                                         "all_delta_mae_ci_include_zero": True},
                                 "E13_nested_redraw": {"nested_outer_graph5": {"L0a_huber_r2": 0.3212, "L0a_huber_mae": 1.0548, "L0a_ridge_r2": 0.2886, "L0a_elasticnet_r2": 0.2936, "L0a_svr_r2": 0.0514,
                                                                               "L0b_huber_r2": 0.4775, "L0b_huber_mae": 1.0651, "L0b_ridge_r2": 0.2951, "L0b_elasticnet_r2": 0.3184, "L0b_svr_r2": 0.0662},
                                                        "inner_MAE_selection_erases_apriori_L0b_ridge_elasticnet_advantage": True,
                                                        "fold_redraw_20": {"L0a_ridge_r2_mean_sd": [0.3009, 0.1023], "L0a_huber_r2_mean_sd": [0.2959, 0.0743], "L0a_huber_mae_mean_sd": [1.0802, 0.0359], "L0b_elasticnet_r2_mean_sd": [0.4724, 0.0695], "L0b_huber_r2_mean_sd": [0.4359, 0.0652], "L0b_svr_r2_mean_sd": [0.0998, 0.0255]},
                                                        "ranking_stability": {"elasticnet_gt_mean_baseline": "20/20", "svr_gt_ridge": "0/20"}, "split_type_dominates_redraw_luck": True},
                                 "E07": {"solvents_resolved": 56, "solvents_total": 73, "pairs_both_resolved": 86, "pairs_total": 119,
                                         "graph5_best": {"representation": "maccs_mean", "model": "random_forest", "r2": 0.1125, "mae": 0.9389},
                                         "graph5_morgan_svr": {"r2": 0.0656, "mae": 0.9069}, "graph5_rdkit_desc_svr_r2": -0.0307,
                                         "L0b_reference_same86_graph5": {"ridge_a10_r2": 0.0514, "ridge_a1_r2": 0.0023, "svr_r2": 0.0426}, "L0b_full119_graph5_ridge_a1_r2": 0.4793,
                                         "coverage_bias": "the 33 pairs without SMILES carry most of L0b predictability", "loso_best_same86": {"L0b_extra_trees_r2": 0.4259, "maccs_extra_trees_r2": 0.3095, "morgan_ridge_a10_r2": 0.1861}},
                                 "E07_full119": {"solvents_with_smiles": 73, "solvents_total": 73, "from_repo": 56, "from_pubchem": 17, "pairs": 119, "pairs_total": 119,
                                                 "L0b_ridge_a1_full119_r2": 0.4793, "L0b_ridge_a1_subset86_r2": 0.0023, "coverage_bias_confirmed": True,
                                                 "graph5_best_structure": {"representation": "rdkit_desc_mean_diff", "model": "extra_trees", "r2": 0.1677, "mae": 1.2411},
                                                 "graph5_morgan_rf_r2": 0.0603, "graph5_maccs_svr_r2": 0.0195, "graph5_morgan_svr_r2": -0.0245,
                                                 "loso_best_structure": {"representation": "morgan2_1024_mean", "model": "ridge_a10", "r2": 0.5359, "mae": 1.163},
                                                 "loso_rdkit_desc_extra_trees": {"r2": 0.5021, "mae": 1.0507}, "loso_L0b_elasticnet": {"r2": 0.638, "mae": 0.9785},
                                                 "structure_only_beats_L0b": False},
                                 "E10_grouped": {"LOCO_34_components": {"L0b_ridge_r2": 0.503, "L0b_elasticnet_r2": 0.508, "L0b_huber_r2": 0.4917, "L0b_huber_mae": 1.0212, "L0a_ridge_r2": 0.3502, "L0b_svr_r2": 0.1138},
                                                 "LOFO_7_families": {"L0a_ridge_r2": 0.4535, "L0a_elasticnet_r2": 0.4558, "L0a_huber_r2": 0.3526, "L0a_svr_r2": 0.5864, "L0b_ridge_r2": -6.4422, "L0b_elasticnet_r2": -5.584, "L0b_huber_r2": -1.5761, "L0b_svr_r2": 0.2781},
                                                 "leave_stratum_out": {"L0a_ridge_r2": 0.1975, "L0b_ridge_r2": -8.6261, "L0b_elasticnet_r2": -3.0009, "L0b_huber_r2": -4.6199, "L0b_svr_r2": -0.2092},
                                                 "remove_formamide_n115": {"L0b_ridge_r2": 0.1768, "L0b_elasticnet_r2": 0.1795, "L0b_huber_r2": 0.3476, "L0a_ridge_r2": 0.3729},
                                                 "drop_largest_residual_component_n111": {"L0b_ridge_r2": 0.1631, "L0b_elasticnet_r2": 0.0718, "L0b_huber_r2": 0.1763, "L0a_huber_r2": 0.2465},
                                                 "n_formamide_pairs": 4, "n_pairs": 119, "n_components": 34, "n_primary_families": 7,
                                                 "verdict": "L0b extended linear models pass LOCO (R2 0.49-0.51) but collapse under LOFO/stratum-out and lose most R2 when formamide pairs or the largest-residual component are removed -> not robust to family/component extrapolation; L0a models and SVR degrade less; GATE-4 not passed"},
                                 "F02_F03_followup": {"R_of_m_ours_L25": 1.202813060811328, "analytic_L_over_12sqrt3": 1.2028130608117202, "diff": 3.92e-13, "argmin_m": 0.49999999999999994,
                                                      "ranking_recorded_D_min": 0.659484, "ranking_recorded_D_max": 7.906591, "ranking_our_grid_D_min": 1.499484, "ranking_our_grid_D_max": 7.516734,
                                                      "stored_LP_witnesses_D": [0.659484, 7.906591], "stored_LP_witnesses_lipschitz_violation_max": 8.88e-16,
                                                      "F03_flag_resolved": True, "F03_ambiguous_consistent": True, "F03_hit_witness_h_at_x0.2": 7.428571, "F03_hit_band": [7.365299, 9.557299], "F03_envelope": [6.269299, 10.653299]},
                                 "E08_block_ablation": {"ridge_base_eps_only": {"r2": 0.3392, "mae": 1.2373, "rmse": 2.1558}, "ridge_add_one": {"molar_volume": [0.3064, 1.2707], "classical_descriptors": [0.4726, 1.2197], "hbond_pair_descriptors": [0.4127, 1.2115], "gfn2_electronic": [0.2707, 1.4461], "orca_sp_electronic": [0.3276, 1.2035], "stratum": [0.4398, 1.182]},
                                                         "ridge_full_all_blocks": {"r2": 0.0517, "mae": 1.6751, "rmse": 2.5825}, "ridge_reference_L0b_no_stratum_r2": 0.3473, "huber_base_eps_only": {"r2": 0.3355, "mae": 1.0298}, "huber_full": {"r2": -0.6745},
                                                         "gfn2_missing_feature_fraction": 0.4112, "gfn2_pairs_any_missing": 110, "orca_missing_feature_fraction": 0.4958, "orca_pairs_any_missing": 92,
                                                         "verdict": "single-point electronic blocks (GFN2/ORCA) do NOT add gain under graph5 in this small-sample design (gfn2 add-one worse, full model collapses with 51 features vs 119 pairs + median-imputed missing values); classical and H-bond/composition descriptors and stratum dummies do help; no conformer/L1/L2/L3/L4 blocks available"},
                                 "E08_followup": {"base_eps_only": {"r2": 0.3392, "mae": 1.2373, "rmse": 2.1558},
                                                  "controls_ridge_graph5": {"classical_descriptors": {"real_r2": 0.4726, "noise_r2_mean": 0.2315, "noise_r2_sd": 0.0799, "perm_r2_mean": 0.2802, "perm_r2_sd": 0.0425, "perm_r2_p95": 0.33, "real_above_perm_p95": True},
                                                                              "hbond_pair_descriptors": {"real_r2": 0.4127, "noise_r2_mean": 0.3014, "perm_r2_mean": 0.3023, "perm_r2_p95": 0.3611, "real_above_perm_p95": True},
                                                                              "stratum": {"real_r2": 0.4398, "noise_r2_mean": 0.3355, "perm_r2_mean": 0.3379, "perm_r2_p95": 0.3835, "real_above_perm_p95": True},
                                                                              "molar_volume": {"real_r2": 0.3064, "noise_r2_mean": 0.325, "perm_r2_mean": 0.3337, "real_above_perm_p95": False},
                                                                              "gfn2_electronic": {"real_r2": 0.2707, "noise_r2_mean": 0.2169, "noise_r2_sd": 0.0415, "perm_r2_mean": 0.2196, "perm_r2_sd": 0.0774, "perm_r2_p95": 0.3121, "real_above_perm_p95": False},
                                                                              "orca_sp_electronic": {"real_r2": 0.3276, "noise_r2_mean": 0.3136, "noise_r2_sd": 0.026, "perm_r2_mean": 0.2871, "perm_r2_sd": 0.0354, "perm_r2_p95": 0.3412, "real_above_perm_p95": False}},
                                                  "missing_indicator_control": {"n_flags": 16, "r2": 0.4412, "mae": 1.2245, "rmse": 1.9824}, "missingness_pattern_is_informative": True,
                                                  "complete_case_counts": {"gfn2_full": 9, "orca_sp_full": 27, "gfn2_dipole": 27, "gfn2_polarizability": 15, "gfn2_frontier": 27, "gfn2_D_orb_IP": 65, "gfn2_environment_amp": 78, "orca_sp_dipole": 27, "orca_sp_polarizability": 27, "orca_sp_gap": 27},
                                                  "complete_case_direction": {"positive_on_tiny_subsets": ["gfn2_dipole (n=27, R2 0.0669->0.2153)", "orca_sp_dipole (n=27, ->0.2207)", "orca_sp_gap (n=27, ->0.2313)"], "negative": ["gfn2_full (n=9)", "orca_sp_full (n=27)", "gfn2_polarizability (n=15)", "gfn2_frontier (n=27)", "gfn2_D_orb_IP (n=65)", "gfn2_environment_amp (n=78)", "orca_sp_polarizability (n=27)"]},
                                                  "verdict": "classical, hbond-pair and stratum blocks show real gain above permutation; GFN2/ORCA blocks are indistinguishable from dimension-matched noise/permutation; missingness pattern alone (16 flags) is as informative as stratum (R2 0.4412) -> coverage confounding; complete-case electronic subsets tiny (9 or 27 pairs) with weak inconsistent signals -> no confirmable electronic gain; E08 remains PARTIAL (nested increment/provenance flags not done)"},
                                 "E14_q4_products": {"n_model_registry_rows": 137, "n_oof_rows": 1666, "n_block_ablation_rows": 57, "n_model_information_rows": 70, "n_grouped_rows": 60, "n_cost_rows": 12,
                                                     "oof_recomputed_reproduces_E02_E04": True, "actual_cost_points_new_core_hours": 0.0,
                                                     "rank_reversal": {"svr_rbf_C10": {"graph5": 0.0968, "loso": 0.6981}, "gp_rbf_white": {"graph5": 0.0122, "loso": 0.6751}, "xgboost": {"graph5": 0.0905, "loso": 0.5594}, "elasticnet_a0.03": {"graph5": 0.489, "loso": 0.638}, "ridge_a1": {"graph5": 0.4793, "loso": 0.6313}, "ols": {"graph5": 0.4597, "loso": 0.6092}},
                                                     "not_done": ["E09/E11/E12 parts", "L1/L2/L3/L4 block ablation", "cost estimates for L2/L3 and electronic coverage fill"], "verdict": "Q4 product bundle assembled from existing zero-compute outputs; all actual accuracy points cost 0 new core-h; no cost-accuracy frontier beyond zero-cost L0 models exists (L1+ accuracy unknown)"},
                                 "A04_A05_v2": {"A04": {"v11_asset_nodes": 314, "v11_wp_nodes": 34, "v11_edges": 435, "v12_asset_nodes": 93, "v12_script_nodes": 34, "v12_wp_nodes": 80, "v12_edges": 250, "v12_edges_breakdown": {"produces": 89, "depends_on_hard": 153, "evidence_link": 8}, "assets_exist": 93, "assets_sha256_match": 93, "scripts_missing": [], "dangling_edges": 0, "totals": {"nodes": 555, "edges": 685}},
                                                 "A05": {"n_items": 16, "status_counts": {"PASS": 11, "RISK": 4, "NOT_APPLICABLE": 1}, "l0b_columns_checked": 13, "forbidden_present": [], "test_fold_perturbation_same_params": True, "scaler_mean_equals_train_fold_means": True, "full_data_scaler_mean_diff": 3.1118, "pairs_with_multiple_T": 87, "max_unique_T_per_pair": 11, "remaining_structural_risks": ["37 solvents span multiple graph-component folds (shared-solvent overlap)", "effective sample size < row count (119 pairs in 36 components)"], "v12_specific_risks": ["missingness pattern informativeness (R2 0.4412)", "external dataset component overlap/licence/retrospective status"], "RCI10_RCI11_stay": "EXPLORATORY"}},
                                 "E01_interface": {"n_model_feature_set_combinations": 12, "n_interval_rows": 1428, "interface_methods": ["fit", "predict", "predict_interval", "estimate_cost", "get_feature_provenance", "applicability", "abstain", "save", "load"],
                                                   "save_load_roundtrip_identical_predictions": True, "interval_definition": "empirical 90% absolute-residual quantile of leave-one-fold-out residuals inside each training fold (not calibrated)",
                                                   "interval90_coverage_range": [0.8403, 0.916], "inside_applicability_fraction": {"L0a": 0.8908, "L0b": 0.7647},
                                                   "n_abstain_out_of_applicability": {"L0a": 13, "L0b": 28}, "n_recommend_L0b": {"ridge_a1": 84, "elasticnet_a0.03": 84, "huber": 85, "svr_C10": 86, "mean_baseline": 91},
                                                   "oof_r2_reproduces_earlier": True, "gate6_validated": False, "new_core_hours": 0.0},
                                                         
                                 "E02_curve_level_rules": {"n_curves": 368, "n_rows": 3931, "rules": 11, "reference": "measured-phi linear",
                                                           "mean_curve_rmse_dev_vs_linear": {"volume_linear_phi_ideal": 0.0085, "kirkwood_frohlich_no_dipole": 0.9973, "looyenga": 1.2019, "redlich_kister_K1": 1.623, "redlich_kister_K2": 1.6657, "redlich_kister_K3": 1.6794, "lichtenecker": 1.8089, "molar_linear_x": 8.8134, "claudius_mossotti": 16.5192, "kirkwood_frohlich_g1": 5.1271},
                                                           "kirkwood_frohlich_coverage": {"dipole_available_curves": 84, "dipole_subset_mean_rmse_dev_vs_linear": 18.4505, "no_dipole_curves": 271, "no_dipole_subset_mean_rmse_dev_vs_linear": 0.9973},
                                                           "implied_kirkwood_g": {"n_curves": 282, "median": 270454878.1, "fraction_above_1": 1.0},
                                                           "boxcox_best": {"L0a": {"lambda": 0.25, "oof_r2": 0.6079, "oof_mae": 0.9025}, "L0b": {"lambda": 0.5, "oof_r2": 0.5636, "oof_mae": 0.8953}}, "lambda_preregistered": False},
                                 "D02_volume_unit_audit": {"n_paper_component_records": 150, "n_cm3_per_mol": 45, "n_l_per_mol": 105, "n_dois_cm3_scale": 13, "n_dois_total": 37,
                                                           "pairs_cm3_scale": 36, "pairs_l_scale": 88, "mean_dev_by_scale": {"L/mol": {"mean": 1.839, "median": 1.036}, "cm3/mol": {"mean": 0.86, "median": 0.448}},
                                                           "max_abs_delta_pair_mean_abs_dev": 7.105427357601002e-15,
                                                           "model_sensitivity": {"ridge_a1": {"L0a": [0.3064, 0.3865], "L0b": [0.4811, 0.4281]}, "elasticnet_a0.03": {"L0a": [0.3079, 0.3702], "L0b": [0.4927, 0.4588]}, "huber": {"L0a": [0.3211, 0.3914], "L0b": [0.4585, 0.3917]}},
                                                           "reading": "[shipped, normalised]; CORRECTED IN ROUND 28 (see D02_volume_unit_audit_final): the earlier per-curve classifier was mis-specified; with the corrected per-paper classification the L0b-minus-L0a gap shrinks by 78% (Ridge), 53% (ElasticNet) and flips sign (Huber) -> MOST of the L0b-over-L0a advantage is a unit-scale artefact", "superseded_by": "D02_volume_unit_final",
                                                         "D02_volume_units_resolved": {"reference": "RDKit MolWt per InChIKey (structure-derived)", "n_records": 171, "all_with_reference": True,
                                                         "unit_counts": {"L/mol": 121, "cm3/mol": 50}, "n_ambiguous_rel_err_gt_0.05": 0, "median_rel_err_chosen_branch": 7e-05, "n_rel_err_gt_0.2": 0,
                                                         "reproduces_round_28": True,
                                                         "L0b_minus_L0a_gap": {"ridge_a1": {"shipped": 0.1729, "resolved": 0.0381, "fraction_removed": 0.7796}, "elasticnet_a0.03": {"shipped": 0.1811, "resolved": 0.0851, "fraction_removed": 0.5301}, "huber": {"shipped": 0.1366, "resolved": -0.0076, "sign_flip": True}},
                                                         "model_sensitivity": {"ridge_a1": {"L0a": [0.3064, 0.3865], "L0b": [0.4793, 0.4246]}, "elasticnet_a0.03": {"L0a": [0.3079, 0.3702], "L0b": [0.489, 0.4553]}, "huber": {"L0a": [0.3211, 0.3914], "L0b": [0.4577, 0.3838]}},
                                                         "verdict": "the unit assignment is now CERTAIN (0/171 ambiguous, median relative error 7e-05) and independently REPRODUCES the round-28 gap analysis -> CONFIRMED: 53-78% of the L0b-over-L0a advantage (Huber flips sign) is a molar-volume unit-scale artefact inherited from upstream data ingestion",
                                                         "D03_unit_corrected_downstream": {"harness_validation": "as-shipped numbers reproduced EXACTLY (L0b ridge 0.4793, EN 0.4890, huber 0.4577, SVR 0.0968; L0a 0.3064/0.3079/0.3211/0.0919; eps-only 0.3392; E08 blocks 0.4726/0.4127/0.4398)",
                                                                                     "L0b_resolved": {"ridge_a1": 0.4246, "elasticnet_a0.03": 0.4553, "huber": 0.3838, "svr_C10": 0.1357},
                                                                                     "L0a_resolved": {"ridge_a1": 0.3865, "elasticnet_a0.03": 0.3702, "huber": 0.3914, "svr_C10": 0.1363},
                                                                                     "gate4_L0b_ridge": {"shipped": {"C1": True, "C2": False, "C3": False, "C4": True, "pass": False}, "resolved": {"C1": True, "C2": False, "C3": False, "C4": False, "pass": False}},
                                                                                     "verdict": "with unit-corrected volumes the SIMPLER L0a (eps + V) is as good as or better than the extended L0b on the same panel; the published L0b figures must be read as unit-scale-contaminated; GATE-4 still 0 passes and the resolved variant fails one more criterion"}},
                                 "E13_unit_corrected": {"nested_cv_shipped_to_resolved": {"L0a_ridge": [0.2929, 0.291], "L0a_EN": [0.291, 0.3126], "L0a_huber": [0.3212, 0.392], "L0a_SVR": [0.0505, 0.062], "L0b_ridge": [0.2859, 0.2398], "L0b_EN": [0.2998, 0.3919], "L0b_huber": [0.4798, 0.401], "L0b_SVR": [0.0662, 0.0826]},
                                       "redraw_shipped_to_resolved": {"L0a_ridge": [0.3515, 0.4074], "L0a_EN": [0.3449, 0.3961], "L0a_huber": [0.3338, 0.3792], "L0a_SVR": [0.0938, 0.1242], "L0b_ridge": [0.45, 0.4046], "L0b_EN": [0.4504, 0.4169], "L0b_huber": [0.4895, 0.3814], "L0b_SVR": [0.0897, 0.125]},
                                       "ci_excluding_zero_models_shipped": ["L0a huber", "L0b SVR"], "ci_excluding_zero_models_resolved": ["L0a huber", "L0a SVR", "L0b SVR"], "ci_exclusion_set_changes": True,
                                       "verdict": "E13's whole picture moves under unit correction: L0b huber's nested-CV advantage (0.4798) largely vanishes (0.4010) and L0a huber becomes the best nested model (0.3920); the redraw ranking flips (L0a up, L0b down, L0b huber SD 0.0621 -> 0.1031); the set of CI-excluding models changes (L0b huber loses its exclusion, L0a SVR gains it) -> even the statistical summary was unit-contaminated"},
                                 "E10_unit_corrected": {"n_model_protocol_variant_rows": 48, "n_sign_flips": 5, "n_positive_to_nonpositive": 2,
                                                      "L0a_key_changes": {"ridge_LOFO": [-0.0128, 0.1065], "EN_LOFO": [-0.0026, 0.11], "huber_LOFO": [-0.0166, 0.0071], "ridge_drop_largest": [0.0727, -0.0278], "EN_drop_largest": [0.0741, -0.0062], "SVR_graph5": [0.1751, 0.2219]},
                                                      "L0b_key_changes": {"ridge_LOFO": [-1.7113, -2.0586], "huber_LOFO": [-1.1978, -2.0965], "EN_LOFO": [-1.5534, -1.4287], "ridge_remove_formamide": [0.0996, 0.0282], "EN_remove_formamide": [0.1062, 0.0549], "huber_remove_formamide": [0.171, 0.0304], "huber_graph5": [0.2068, 0.1419], "SVR_remove_formamide": [0.1691, 0.155]},
                                                      "verdict": "the grouped-generalisation conclusions are unit-sensitive in BOTH directions: the L0a LOFO failures were partly a unit artefact (L0a ridge/EN/huber turn positive after correction) while the L0b LOFO collapse is REAL and WORSE (ridge -2.0586, huber -2.0965), and L0b remove-formamide falls below the 10% criterion (ridge 0.0282, EN 0.0549, huber 0.0304) -> the C4 single-component-removal failure for L0b is confirmed after unit correction"},
                                 "E08_unit_corrected": {"base_eps_only": [0.3392, 0.3392],
                                                       "add_one": {"molar_volume": [0.3064, 0.3865], "classical_descriptors": [0.4726, 0.4726], "hbond_pair_descriptors": [0.4127, 0.4127], "stratum": [0.4398, 0.4398]},
                                                       "perm_p95": {"molar_volume": [0.3633, 0.3411], "classical_descriptors": [0.33, 0.3819], "hbond_pair_descriptors": [0.3611, 0.3646], "stratum": [0.3631, 0.3643]},
                                                       "above_perm_p95": {"molar_volume": [False, True], "classical_descriptors": [True, True], "hbond_pair_descriptors": [True, True], "stratum": [True, True]},
                                                       "full_all_blocks": [0.2963, 0.3246],
                                                       "leave_one_out_from_full": {"molar_volume": [0.309, 0.309], "classical_descriptors": [0.2613, 0.465], "hbond_pair_descriptors": [0.4293, 0.3929], "stratum": [0.3473, 0.3559]},
                                                       "verdict": "the V-free block conclusions SURVIVE unit correction, while the MOLAR-VOLUME block flips from 'no gain' to 'real gain' after correction"},
                                 "UNIT_ARTEFACT_CONSOLIDATED": {"rows_total": 127, "rows_with_numeric_pair": 95, "rows_changed": 75, "rows_with_sign_flip": 5,
                                                             "groups": {"D03_baseline_R2": 30, "D03_baseline_R2_paired": 15, "E08_above_perm_p95": 4, "E08_add_one_R2": 4, "E10_relMAE_improvement": 48, "E13_deltaMAE_CI_excludes_zero": 8, "E13_nested_cv_R2": 8, "E13_redraw_R2_mean": 8, "GATE4_L0b_ridge_C4": 2},
                                                             "headline": {"L0b_minus_L0a_gap_Ridge": [0.1729, 0.0381], "L0b_minus_L0a_gap_EN": [0.1811, 0.0851], "L0b_minus_L0a_gap_Huber": [0.1366, -0.0076],
                                                                          "L0b_huber_nested": [0.4798, 0.401], "L0a_huber_nested": [0.3212, 0.392], "L0b_LOFO_ridge": [-1.7113, -2.0586], "L0b_remove_formamide_ridge": [0.0996, 0.0282],
                                                                          "molar_volume_block_vs_perm_p95": [False, True]},
                                                             "unit_invariant": ["classical descriptors 0.4726", "hbond-pair descriptors 0.4127", "stratum 0.4398", "eps-only base 0.3392", "no model's relative MAE improvement passes a bootstrap CI in either variant"],
                                                             "D02_unit_verification": {"n_records": 171, "n_with_upstream_mw": 114, "agreement_with_structure_reference": {"agree": 110, "DISAGREE": 4, "unknown": 57},
                                                                                     "median_rel_err_chosen_upstream": 0.07416, "median_rel_err_chosen_structure": 0.000289,
                                                                                     "upstream_mw_alignment": {"rows_checked": 2788, "direct": 1524, "swapped": 1264, "ambiguous": 0, "median_direct_err": 0.0, "median_swap_err": 0.0453},
                                                                                     "conclusion": "the upstream mw1/mw2 columns are swapped relative to ik_a/ik_b in 45% of rows and therefore cannot serve as a per-component reference; the InChIKey-keyed structure-derived mass (median relative error 2.9e-4) is the only ordering-safe reference and is the basis of the corrected re-runs; B005 stays OPEN because the ORIGINAL PAPER's stated molar volume still has to be checked, which the repository cannot supply"},
                                                             "open_blocker": "B005",
                                                             "G04_external_with_V": {"evaluation_type": "RETROSPECTIVE (source first seen in round 37; not a blind test)", "doi": "10.1021/acs.jced.9b01100", "n_binary_pairs": 8,
                                                                                      "observed_mean_abs_dev_range": [0.3175, 1.3228], "observed_mean_signed_dev_range": [-1.3228, 0.0928], "n_pairs_signed_dev_negative": 7, "n_pairs_signed_dev_positive": 1,
                                                                                      "baselines": {"zero_deviation_mae": 0.8063, "design06_training_mean_mae": 0.7368},
                                                                                      "models_mae": {"shipped|L0a|svr_C10": 0.3763, "shipped|L0b|svr_C10": 0.3888, "resolved|L0b|svr_C10": 0.406, "resolved|L0b|huber": 0.4634, "resolved|L0a|svr_C10": 0.4802, "shipped|L0a|huber": 0.5304, "resolved|L0b|elasticnet_a0.03": 0.6397, "resolved|L0b|ridge_a1": 0.8435, "shipped|L0a|ridge_a1": 0.9126},
                                                                                      "verdict": "CORRECTED after fixing the composition convention (the source mole-fraction variable belongs to component B; the round-38 numbers assumed component A and are withdrawn): observed mean abs dev is 0.32-1.32, the models OVER-predict (bias +0.23 to +0.91), and the best model (L0a SVR, shipped volumes, MAE 0.3763) beats both constants (training mean 0.7368, zero deviation 0.8063) -> the frozen models DO transfer to these weakly non-ideal ketone+diol systems; the real issue is calibration: the external deviations are an order of magnitude smaller than the design06 panel, so models trained on the wider distribution predict 1-2 and over-predict relatively",
                                                                                      "new_core_hours": 0.0},
"G07_recalibration": {"question": "can a post-hoc recalibration repair the G06 compression without destroying the ranking?",
                                                                                     "design": {"outer": "frozen design06 graph5 folds (grouped by component), 5 folds", "recalibrators": ["identity", "linear", "isotonic"],
                                                                                                "leakage_control": "the recalibrator is fitted on the TRAINING fold predictions only", "pairs": 119},
                                                                                     "out_of_fold_slope_identity": {"shipped|L0b|huber": 1.0107, "shipped|L0a|ridge_a1": 0.9831, "shipped|L0a|svr_C10": 1.3536, "resolved|L0b|huber": 0.9668},
                                                                                     "out_of_fold_pearson": {"shipped|L0b|huber": 0.6842, "shipped|L0a|ridge_a1": 0.5564, "shipped|L0a|svr_C10": 0.3799, "resolved|L0b|huber": 0.6274},
                                                                                     "recalibration_mae": {"shipped|L0b|huber": {"identity": 1.0828, "linear": 1.0923, "isotonic": 0.9948, "baseline": 1.3651},
                                                                                                            "shipped|L0a|ridge_a1": {"identity": 1.2707, "linear": 1.278, "isotonic": 1.1069, "baseline": 1.3651},
                                                                                                            "shipped|L0a|svr_C10": {"identity": 1.1261, "isotonic": 1.1456, "baseline": 1.3651}},
                                                                                     "finding": "OUT-OF-FOLD the slope of predicted-vs-true is about 1.0 (huber L0b shipped 1.0107, ridge_a1 L0a 0.9831, huber L0b corrected 0.9668) instead of the 0.60-0.74 measured in-sample in G06 -> part of the apparent compression was an IN-SAMPLE artifact; the low-end over-prediction nevertheless SURVIVES out-of-fold (bias +0.17 to +0.40 in the two lowest bins) and the high-end under-prediction gets worse (bias -8.2 for huber in the >10 bin); isotonic recalibration lowers the out-of-fold MAE for the LINEAR models (huber L0b 1.0828 -> 0.9948, ridge_a1 1.2707 -> 1.1069) but not for SVR C=10 (1.1261 -> 1.1456), and linear recalibration does not help any of them (1.0923 / 1.278)",
                                                                                     "new_core_hours": 0.0},
"G08_external_recalibrated": {"question": "does the recalibration that helps out-of-fold also improve the EXTERNAL (G04) predictions?",
                                                                                                      "procedure": "recalibrator fitted on OUT-OF-FOLD design06 predictions (no leakage), applied to the external predictions of the full-panel model",
                                                                                                      "external_mae": {"shipped|L0a|svr_C10": {"raw": 0.3763, "linear": 0.8039, "isotonic": 0.4003, "baseline_const": 0.7368},
                                                                                                                       "shipped|L0b|huber": {"raw": 0.6155, "linear": 0.7793, "isotonic": 0.6146, "baseline_const": 0.7368},
                                                                                                                       "resolved|L0b|huber": {"raw": 0.4634, "linear": 0.6329, "isotonic": 0.3245, "baseline_const": 0.7368},
                                                                                                                       "shipped|L0a|ridge_a1": {"raw": 0.9126, "linear": 1.0552, "isotonic": 0.4924, "baseline_const": 0.7368}},
                                                                                                      "verdict": "the recalibration does NOT transfer cleanly: linear recalibration makes the external predictions clearly WORSE for every model (L0a SVR 0.3763 -> 0.8039) because the out-of-fold slope is ~1 and the linear map therefore amplifies the low-end over-prediction; isotonic recalibration HELPS the linear models (huber L0b corrected 0.4634 -> 0.3245, ridge_a1 0.9126 -> 0.4924) and is neutral for huber L0b shipped (0.6155 -> 0.6146) but HURTS the best model (L0a SVR 0.3763 -> 0.4003) -> no recalibration improves every model, and with 8 external pairs the differences of a few hundredths are not significant; the honest conclusion is that post-hoc recalibration is NOT a general fix for the magnitude problem",
                                                                                                      "new_core_hours": 0.0},
"G06_symmetric_regime": {"question": "is the low-end over-prediction one-sided, or is the whole range compressed towards the training mean?",
                                                                                          "training_pairs": 119, "train_mean_target": 1.5431, "true_deviation_range": [0.0068, 17.6043],
                                                                                          "bins": {"0-0.5": {"n": 44, "true": 0.2641}, "0.5-1.5": {"n": 43, "true": 0.9892}, "1.5-3": {"n": 22, "true": 2.0435}, "3-6": {"n": 5, "true": 4.4905}, "6-10": {"n": 2, "true": 7.091}, ">10": {"n": 3, "true": 15.9595}},
                                                                                          "bias_by_bin": {"shipped_L0a_ridge_a1": [0.3493, 0.3587, -0.2031, -0.3934, -3.4476, -5.8208],
                                                                                                           "shipped_L0a_svr_C10": [0.2257, -0.0129, -0.5651, -1.674, -3.0253, -3.3306],
                                                                                                           "shipped_L0b_huber": [0.1452, 0.1766, -0.2291, -0.0619, -2.3541, -5.5369],
                                                                                                           "resolved_L0b_huber": [0.2111, 0.1217, -0.3112, -0.1165, -2.297, -6.3116],
                                                                                                           "baseline_training_mean": [1.279, 0.5539, -0.5004, -2.9474, -5.5479, -14.4164]},
                                                                                          "pred_on_true_slope": {"shipped_L0a_ridge_a1": 0.6003, "shipped_L0a_svr_C10": 0.7351, "shipped_L0b_huber": 0.6569, "resolved_L0b_huber": 0.6097, "baseline_training_mean": 0.0},
                                                                                          "pearson_r": {"shipped_L0a_ridge_a1": 0.7778, "shipped_L0a_svr_C10": 0.9023, "shipped_L0b_huber": 0.8555, "resolved_L0b_huber": 0.8403},
                                                                                          "verdict": "the effect is a RANGE COMPRESSION towards the training mean, not a one-sided low-end bias: all models over-predict in the lowest bin (0-0.5, bias +0.15 to +0.36; SVR is essentially unbiased in the 0.5-1.5 bin at -0.0129) and under-predict in the two highest bins (6-10 and >10, bias -2.3 to -6.3), with the slope of predicted-vs-true at 0.60-0.74 (ideal 1.0) versus 0.0 for the constant baseline; relative to the constant baseline the models are better calibrated in 5 of the 6 bins for ridge_a1 and huber (shipped and resolved) and in 5 of 6 for SVR C=10 (exception: the 1.5-3 bin where |bias| 0.565 exceeds the baseline 0.500), and they rank far better (Pearson r 0.78-0.90 versus undefined for a constant); the external over-prediction of G04 is therefore a fully explained consequence of this compression, and the predicted deviation magnitude is systematically too small for large deviations",
                                                                                          "new_core_hours": 0.0},
"G05_calibration": {"question": "is the external over-prediction a regime/calibration effect rather than a model defect?",
                                                                                     "training_regime": {"design06_point_abs_dev_median": 0.5081, "design06_point_abs_dev_p95": 4.6395, "design06_pair_mean_abs_dev_median": 0.8083, "design06_pair_mean_abs_dev_range": [0.0068, 17.6043]},
                                                                                     "external_regime": {"external_point_abs_dev_median": 0.5141, "external_pair_mean_abs_dev_range": [0.2646, 1.011]},
                                                                                     "finding": "the external regime is NOT exotic (point-level |dev| median 0.5141 vs 0.5081 in training; pair-level range 0.26-1.01 lies inside the training range 0.01-17.60), so the over-prediction is NOT explained by an out-of-regime magnitude mismatch",
                                                                                     "in_sample_check": {"criterion": "design06 pair-level mean abs dev <= 1.5", "n_pairs": 87, "true_mean": 0.6225, "baseline_training_mean_prediction": 1.5431,
                                                                                                          "over_prediction_by_model": {"shipped|L0a|ridge_a1": 0.3539, "shipped|L0a|elasticnet_a0.03": 0.3631, "shipped|L0a|huber": 0.3061, "shipped|L0a|svr_C10": 0.1078, "shipped|L0b|ridge_a1": 0.3151, "shipped|L0b|huber": 0.3257, "resolved|L0a|huber": 0.2648, "resolved|L0a|svr_C10": 0.1072}},
                                                                                     "relative_over_prediction": {"shipped|L0a|svr_C10": 0.1732, "resolved|L0a|svr_C10": 0.1722, "shipped|L0a|huber": 0.4917, "resolved|L0a|huber": 0.4254},
                                                                                     "verdict": "on the 87 LOW-deviation design06 pairs the same frozen models over-predict in-sample by +0.11 to +0.36 (relative +17% to +63%) and the constant training-mean baseline over-predicts even more (1.5431 vs true 0.6225, +148%) -> the external over-prediction is an intrinsic REGRESSION-TO-THE-MEAN effect of a model trained mostly on high-deviation pairs, NOT an out-of-domain failure; the models are still better than the constant baseline on both regimes, but they are systematically biased upward whenever the true deviation is small",
                                                                                     "new_core_hours": 0.0},
                                                             "B005_progress": {"independent_check": {"source": "10.1021/acs.jced.9b01100 (pure-component densities; M from formula)", "n_checks": 5, "n_within_2pct": 5, "max_rel_err_of_matching_interpretation": 0.00188, "agree_with_D02_structure_decision": 5, "disagree": 0},
                                                                                "new_external_source": {"doi": "10.1021/acs.jced.9b01100", "raw_bytes": 284795, "raw_sha256": "dcfaed7698d49413", "n_raw_rows": 318, "n_mixture_rows": 298, "pure_density_rows": 6,
                                                                                                                                                "property_counts": {"Relative permittivity at zero frequency": 110, "Mass density, kg/m3": 98, "Refractive index (Na D-line)": 110},
                                                                                                                                                "value": "the only retrieved external source carrying BOTH permittivity and mass density -> pure-component molar volumes computable (unlocks the full L0a/L0b models for an external evaluation, i.e. removes the B004 blocker for this source) and supplies the first per-component independent molar-volume reference",
                                                                                                                                                "licence": "not formally cleared; raw XML kept in the workspace evidence area, not committed"},
                                                                                "asset_register_completeness": {"script": "scripts/uer_v1_2/audit/asset_register_completeness.py", "n_present": 127, "n_registered": 135, "n_unregistered": 0,
                                                                                                            "note": "round-37 repair: 15 on-disk outputs had lost their registration when the reporting builder was recovered from git in round 33; all are registered again and the audit is now a permanent guard"},
                                                                                "status": "B005 partially advanced: the unit decision is confirmed for the components covered by the new source (5/5 checks, <=0.19% residual, 5/5 agreement with the D02 decision); the remaining components still need their original papers' stated molar volumes"},
                                                             "narrative_rewrite": {"script": "scripts/uer_v1_2/reporting/apply_unit_correction_to_docs.py", "documents": ["docs/uer_v1_2/14_FINAL_REPORT.md", "docs/uer_v1_2/11_SCIENTIFIC_CONCLUSIONS.md"],
                                                                                     "annex_title": "附录 U（单位尺度更正，Round 29–35）", "idempotent": True,
                                                                                     "annotated_claims": 11, "note": "the annex and the inline shipped/corrected pairs were added to the two hand-written narrative documents (the builder does not regenerate 11/14)"}},
                                 "D02_volume_unit_final": {"a_side_units": {"L/mol": 218, "cm3/mol": 150}, "b_side_units": {"L/mol": 215, "cm3/mol": 150, "unknown": 3},
                                                                 "n_curves_mixed_scale_pair": 3, "n_pairs_mixed_scale": 1, "n_solvents_with_two_scales_across_papers": 19, "n_solvents_total": 74,
                                                                 "upstream_is_faithful": True, "damage_mechanism": "feature columns V_a/V_b mix two populations 1000x apart; a single affine standardiser cannot undo a multiplicative 1000x difference; the scale flag is strongly associated with the target (mean|dev| 1.839 vs 0.860) and acts as an implicit paper/group indicator",
                                                                 "L0b_minus_L0a_gap": {"ridge_a1": {"shipped": 0.1729, "normalised": 0.0381, "fraction_removed": 0.7796}, "elasticnet_a0.03": {"shipped": 0.1811, "normalised": 0.0851, "fraction_removed": 0.5301}, "huber": {"shipped": 0.1366, "normalised": -0.0076, "sign_flip": True}},
                                                                 "correction_of_round_27": "the round-27 statement 'the L0b advantage survives normalisation' is REVERSED: the earlier numbers came from a mis-specified per-curve classifier",
                                                         "D02_volume_units_resolved": {"reference": "RDKit MolWt per InChIKey (structure-derived)", "n_records": 171, "all_with_reference": True,
                                                                                         "unit_counts": {"L/mol": 121, "cm3/mol": 50}, "n_ambiguous_rel_err_gt_0.05": 0, "median_rel_err_chosen_branch": 7e-05, "n_rel_err_gt_0.2": 0,
                                                                                         "reproduces_round_28": True,
                                                                                         "L0b_minus_L0a_gap": {"ridge_a1": {"shipped": 0.1729, "resolved": 0.0381, "fraction_removed": 0.7796}, "elasticnet_a0.03": {"shipped": 0.1811, "resolved": 0.0851, "fraction_removed": 0.5301}, "huber": {"shipped": 0.1366, "resolved": -0.0076, "sign_flip": True}},
                                                                                         "model_sensitivity": {"ridge_a1": {"L0a": [0.3064, 0.3865], "L0b": [0.4793, 0.4246]}, "elasticnet_a0.03": {"L0a": [0.3079, 0.3702], "L0b": [0.489, 0.4553]}, "huber": {"L0a": [0.3211, 0.3914], "L0b": [0.4577, 0.3838]}},
                                                                                         "verdict": "the unit assignment is now CERTAIN (0/171 ambiguous, median relative error 7e-05) and independently REPRODUCES the round-28 gap analysis -> CONFIRMED: 53-78% of the L0b-over-L0a advantage (Huber flips sign) is a molar-volume unit-scale artefact inherited from upstream data ingestion"}}},
                                 "E14_learning_curves": {"n_rows": 50, "fractions": [0.2, 0.4, 0.6, 0.8, 1.0], "n_seeds": 20, "approx_train_pairs_per_fold": [19, 38, 57, 76, 95],
                                                          "L0a_ridge_r2": [0.2993, 0.2661, 0.2732, 0.3132, 0.3064], "L0a_elasticnet_r2": [0.2796, 0.2598, 0.2705, 0.3122, 0.3079], "L0a_huber_r2": [0.1808, 0.2735, 0.2626, 0.3126, 0.3211], "L0a_huber_mae": [1.3106, 1.1528, 1.1364, 1.0867, 1.0559], "L0a_svr_r2": [-0.0156, 0.0636, 0.0749, 0.0969, 0.0919],
                                                          "L0b_ridge_r2": [0.135, 0.2854, 0.3689, 0.4557, 0.4793], "L0b_elasticnet_r2": [0.0919, 0.283, 0.3661, 0.4578, 0.489], "L0b_huber_r2": [-1.4272, 0.1683, 0.3798, 0.4584, 0.4577], "L0b_huber_r2_sd_at_0.2": 1.2452, "L0b_huber_mae": [2.3864, 1.2962, 1.1346, 1.053, 1.0828], "L0b_svr_r2": [0.0048, 0.0554, 0.0782, 0.0968, 0.0968],
                                                          "verdict": "L0a saturates early (~19-38 training pairs already near asymptote); L0b extended-feature advantage is data-hungry and only appears from ~57 training pairs; at ~19 pairs L0a ridge/huber/EN beat L0b ridge/huber/EN (L0b huber collapses to R2 -1.4272+/-1.2452); SVR flat and weak under graph5 at all sizes"}}, 
         "overall_scientific_status": {"execution": "IN_PROGRESS (first batch delivered)", "data_recovery": "INHERITED_FROM_v1.1_RCI18 (verified)", "quantum_mechanism": "PARTIAL (C02 cycle done; C03-C14 open)",
                                       "multiscale_information": "NOT_ESTABLISHED (unchanged)", "independent_validation": "NOT_TESTED", "decision_reliability": "NOT_TESTED", "unified_theory": "NOT_ESTABLISHED", "overall_scientific_closeout": "NOT_ACCEPTED", "MPIST": "NOT_IDENTIFIABLE"}}
rg.atomic_write_json(REG / "RESEARCH_STATE.json", state, allow_overwrite=True)
print("docs/configs/registries written; state:", state["wp_counts"])
