# -*- coding: utf-8 -*-
"""A01/A07 infrastructure: build the 80-WP register, dependency graph, hypothesis register and gate status for UER v1.2.

Outputs (all under the v1.2 worktree):
  registry/uer_v1_2/WP_REGISTER.csv, WP_DEPENDENCIES.csv, HYPOTHESIS_STATUS.csv, GATE_STATUS.csv
  configs/uer_v1_2/hypotheses.yaml (minimal, machine-readable preregistration skeleton)
"""
from __future__ import annotations
import csv, io, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
REG = ROOT / "registry/uer_v1_2"
CFG = ROOT / "configs/uer_v1_2"
REG.mkdir(parents=True, exist_ok=True)
CFG.mkdir(parents=True, exist_ok=True)

# (wp_id, title, deps, cost_class, status, short_note)
# cost_class: zero_new_compute | small_compute (<= 10 core-h) | medium_compute (<= 50) | large_compute (>50, needs gate)
W = [
 ("A01", "Version freeze: HEAD/parent/branch/evidence hashes/env/seeds/cost baseline", [], "zero_new_compute", "DONE", "outputs/uer_v1_2/baseline/BASELINE_FREEZE.json + docs/uer_v1_2/01_BASELINE_AUDIT.md + BASELINE_DELTA_AUDIT.md"),
 ("A02", "Independent RECOVERY acceptance of RCI01-RCI18 (EXECUTED/SUPPORTED/... per task)", ["A01"], "zero_new_compute", "DONE", "registry/uer_v1_2/RECOVERY_ACCEPTANCE.csv"),
 ("A03", "Original 20-question verbatim mapping Q1-Q5 x 20 questions x evidence x hypotheses x WPs", ["A01"], "zero_new_compute", "DONE", "docs/uer_v1_2/02_QUESTION_TRACEABILITY.csv"),
 ("A04", "Data asset and provenance graph (molecule..calculation/trajectory)", ["A01"], "zero_new_compute", "IN_PROGRESS", "lineage graph from registry CSVs; first version written"),
 ("A05", "Label and leakage audit (target-as-input, derived descriptors, cross-fold leakage, duplicate records, ...)", ["A01", "A04"], "zero_new_compute", "IN_PROGRESS", "leakage checklist + first machine checks on RCI10/11 evidence"),
 ("A06", "Statistical power and effective sample size simulation", ["A01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.json/csv: n=9 power 0.119@dR2=0.10; n=30 0.415; n=50 0.670; design06 n_eff 96.7 (ICC 0.1) / 81.4 (ICC 0.2)"),
 ("A07", "Preregistration and counterfactual tests for H1201-H1212 (frozen in Git)", ["A03", "A06"], "zero_new_compute", "DONE", "FROZEN 2026-12-26 (goal round 12): configs/uer_v1_2/PREREGISTRATION_FREEZE.json records sha256 of the frozen configs (hypotheses.yaml frozen=true, endpoints.yaml, splits.yaml, qc.yaml, compute_budget.yaml, acquisition.yaml) and registry tables; docs/uer_v1_2/04_PREREGISTRATION.md carries the FROZEN header with thresholds (H1201-H1212 primary tests, MDE from A06 power, alpha plan Holm 0.05 / BH FDR 0.10, stop rules); amendment only via registry/uer_v1_2/CORRIGENDA.csv with pre/post-unblinding flag"),
 ("A08", "Data protection and execution environment (run_id, atomic write, refuse overwrite, cost/state registry)", ["A01"], "zero_new_compute", "DONE", "scripts/uer_v1_2/common/run_guard.py + tests/uer_v1_2"),
 ("B01", "Method alignment: comparable subsets across GFN2/B3LYP/r2SCAN-3c/wB97X-D4", ["A01", "A02"], "zero_new_compute", "DONE", "first aligned subset: 4 Li+-solvent complexes x 3 levels (r2SCAN-3c, wB97X-D4/def2-TZVP, def2-TZVPD), vertical SP at frozen r2SCAN cation geometry, EA + Li spin; outputs/uer_v1_2/q1/B01_METHOD_ALIGNMENT.csv; GFN2/B3LYP alignment not yet included"),
 ("B02", "Property-dependent surrogate accuracy (mu, alpha, HOMO, LUMO, gap, IP, EA, oxidation free energy)", ["B01"], "zero_new_compute", "PARTIAL", "EA_vertical + Li spin + localization done (outputs/uer_v1_2/q1/B02_SURROGATE_ACCURACY.csv): r2SCAN-3c vs wB97X-D4/TZVP EA MAE 0.1158 eV (bias -0.1158), Pearson 0.9089, Spearman 0.4; TZVPD vs TZVP EA MAE 0.0157 eV; other properties not yet aligned"),
 ("B03", "Ranking stability: Spearman/Kendall/top-k/pairwise inversion/worst-case regret/decision margin", ["B01"], "zero_new_compute", "DONE", "descriptive only (n=4): outputs/uer_v1_2/q1/B03_RANK_STABILITY.csv over 5 protocol datasets x 4 solvents; 9/10 protocol pairs have inversions; bare-adiabatic vs Li-complex ranks anti-correlated (rho -1.0); no statistical power claimed"),
 ("B04", "Absolute value vs difference separation (offset, scaling, family bias, heteroscedasticity)", ["B01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q1/B04_ABSOLUTE_VS_DIFFERENCE.csv: r2SCAN->wB97X EA shift +0.1158 +/- 0.0144 eV; constant offset cuts MAE 0.1158 -> 0.0121 eV but leaves rank correlation 0.4 unchanged"),
 ("B05", "Conformer sufficiency: primary vs minimum vs ensemble", ["B02"], "zero_new_compute", "NOT_STARTED", ""),
 ("B06", "Method cost vs accuracy (MAE, robust flips, failure probability, core-h)", ["B02"], "zero_new_compute", "NOT_STARTED", ""),
 ("B07", "Extrapolation and surrogate-failure early warning from design-time visible information", ["B02", "B03"], "zero_new_compute", "NOT_STARTED", ""),
 ("B08", "Q1 boundary atlas: PROPERTY_METHOD_BOUNDARY.csv, RANK_CERTIFICATION_ATLAS.csv, CONFORMER_SUFFICIENCY_MAP.csv", ["B02", "B03", "B04", "B05", "B06", "B07"], "zero_new_compute", "NOT_STARTED", ""),
 ("C01", "Integrate all electronic-state evidence into STATE_TRANSITION_TABLE.csv", ["A02"], "zero_new_compute", "PARTIAL", "first version: 19 NDO-characterised state pairs (r2SCAN + wB97X) in outputs/uer_v1_2/q2/STATE_TRANSITION_TABLE.csv; Hirshfeld/real-space spin states and n=3 channels to append"),
 ("C02", "Same-geometry energy cycle: EA_vert, EA_ad, lambda0, lambda+ and closure check", ["C01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q2/C02_FOUR_POINT_CYCLE.json/csv (wB97X: EC2 trans, EC2 cis, DME CN=4, DME CN=3)"),
 ("C03", "DME electron-localisation review (real-space spin, same-geometry dRho, NDO, Hirshfeld, Mulliken, Loewdin, rms, IPR, SOMO)", ["C01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q2/ELECTRON_LOCALIZATION_ATLAS.csv: 19 NDO state pairs merged with real-space Voronoi/rms/Hirshfeld/Mulliken/Loewdin spin for the 6 states where v1.1 evidence exists (DME CN=4 r2SCAN vertical+relaxed; EC2 trans/cis relaxed r2SCAN + wB97X); other 13 rows NDO-only; no dRho/IPR/SOMO re-extraction here"),
 ("C04", "EC trans/cis review (geometries, Li-O coordination, C-O bonds, ring deformation, electronic attribution, relative energies)", ["C01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q2/EC2_TRANS_CIS_REVIEW.csv + EC2_TRANS_CIS_ENERGETICS.csv: Li-O distances recomputed from 8 frozen job.xyz; wB97X trans radical has THREE short Li-O contacts (1.890/1.898/2.053 A, CN=3) while trans cation has CN=2 (1.846/1.849) and cis radical/cation CN=2; trans radical has one elongated C=O (1.278 vs 1.214 A) and asymmetric ring C-O (1.408/1.478); r2SCAN trans radical third contact 3.343 A (CN=2) -> coordination of trans radical is method-dependent; cis-trans dE 0.4345 eV, dG 0.5351 eV, EA_elec trans 1.7600 vs cis 1.3237 eV"),
 ("C05", "DME higher-level NDO completion (CN=3 done at wB97X; CN=2 and n=1 pending)", ["C01"], "small_compute", "NOT_STARTED", "wB97X DME CN=3 relaxed+vertical already delivered in v1.1 rounds 53-54; CN=2 and n=1 remain"),
 ("C06", "Finite-basis and electron-binding audit (def2-TZVP vs augmented basis, SCF stability, root switching)", ["C01"], "medium_compute", "NOT_STARTED", ""),
 ("C07", "State competition and initial guesses (Li-centred, ligand-centred, mixed, diffuse, dissociative)", ["C06"], "medium_compute", "NOT_STARTED", ""),
 ("C08", "Geometry relaxation paths (DME CN=4, EC2 trans, EC2 cis; 7-11 points; reuse optimisation trajectories)", ["C01", "C02"], "zero_new_compute", "NOT_STARTED", "interpolated geometries are NOT a true reaction path"),
 ("C09", "Electronic-state conversion mechanism discrimination (continuous polarisation vs root crossing vs basis artefact ...)", ["C07", "C08"], "zero_new_compute", "NOT_STARTED", ""),
 ("C10", "Same-composition conformer counterexample EC2 cis/trans; cis cation shallow saddle evidence grade", ["C04"], "zero_new_compute", "NOT_STARTED", ""),
 ("C11", "Local energy-competition criteria usable before reduction (vertical EA, Li ESP, CN, asymmetry, acceptor orbital energy, ...)", ["C03", "C04", "C08"], "zero_new_compute", "NOT_STARTED", ""),
 ("C12", "Prospective predictions for new systems frozen before computation", ["C11", "A07"], "medium_compute", "NOT_STARTED", ""),
 ("C13", "Environment-model sensitivity (gas, equilibrium SMD, non-equilibrium vertical response, explicit shell, counter-ion)", ["C06"], "medium_compute", "NOT_STARTED", ""),
 ("C14", "Q2 scientific verdict: ELECTRON_LOCALIZATION_ATLAS.csv, RELAXATION_PATHS.csv, STATE_COMPETITION_REPORT.md, ELECTRON_ATTACHMENT_BOUNDARY.md, FROZEN_ELECTRONIC_PREDICTIONS.csv", ["C03", "C04", "C05", "C08", "C09", "C10", "C11", "C12", "C13"], "zero_new_compute", "NOT_STARTED", ""),
 ("D01", "124-pair master table with identity/family/T/composition/endpoints/experimental properties/source/L0-L4 coverage", ["A02", "A04"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q3/D01_PAIR_MASTER.csv (124 pairs, 5190 points; dev_mean reproduced max|diff| 5e-7; L1 flag for 9 pairs; L2/L3 per-pair flags not in v1.1 evidence)"),
 ("D02", "Redefine non-ideality endpoints (molar/volume/Lichtenecker/Looyenga/relative/signed/MAD/max/integral/RK/asymmetry)", ["D01"], "zero_new_compute", "PARTIAL", "outputs/uer_v1_2/q3/D02_NONIDEALITY_ENDPOINTS.csv: molar-linear MAD median 0.8083, Lichtenecker 0.7640, Looyenga 0.6122, signed mean, max abs, asymmetry, relative; RK coefficients and curve-level fitting still open"),
 ("D03", "Expanded common-sample design (stratified candidate pool; L1 30-50, L2 15-25, L3 12-20, L0-L4 >=12)", ["D01", "A06"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q3/D03_CANDIDATE_POOL.csv (124 pairs; P1 high-nonideality no-L1 with >=10 points: 34; P2: 76; already L1: 9; no target: 5) + D03_SAMPLING_DESIGN.json (gaps L1 +21/+41, L2 +11/+21, L3 +6/+14, common +10/+18; budget scenarios 21 pairs x 1.5/3/6 core-h = 31.5/63/126 core-h - planning only; n_eff at planned L1 sizes 30/40/50 = 24.4/32.5/40.6 at ICC 0.1)"),
 ("D04", "Dimer conformer search (AA, AB, BB; multiple physical orientations; cheap prescreen then DFT)", ["D03"], "large_compute", "NOT_STARTED", ""),
 ("D05", "Two-body energy definitions (binding, exchange, deformation, ZPE, thermal, free energy, BSSE)", ["D01"], "zero_new_compute", "NOT_STARTED", ""),
 ("D06", "Dimer ensembles (lowest E, lowest G, Boltzmann, conformer-pool sensitivity, degeneracy)", ["D04", "D05"], "zero_new_compute", "NOT_STARTED", ""),
 ("D07", "Two-body electronic response descriptors (induced dipole/polarisability, charge redistribution, quadrupole, H-bond geometry, EDA)", ["D05", "D06"], "medium_compute", "NOT_STARTED", ""),
 ("D08", "Strict two-body gain validation (L0 vs L0+|dEex| vs ...; LOSO/LOFO/LOO-DOI/remove-formamide/water/dominant-solvent)", ["D02", "D03", "D07", "A07"], "zero_new_compute", "NOT_STARTED", ""),
 ("D09", "Three-body systems and strict many-body expansion with frozen fragment geometries", ["D05"], "medium_compute", "NOT_STARTED", ""),
 ("D10", "Many-body truncation and response (three-body energies/dipoles/polarisability, four-body sensitivity)", ["D09"], "medium_compute", "NOT_STARTED", ""),
 ("D11", "Liquid-phase simulation protocol recovery (force fields, charge schemes, versions, domains)", ["A02"], "zero_new_compute", "NOT_STARTED", ""),
 ("D12", "MD convergence study (multi-seed, size, NPT density, fixed-density production, length, autocorrelation, ESS, block length, variance decomposition)", ["D11"], "medium_compute", "NOT_STARTED", "existing trajectories first; RCI17 5-seed 100 ps DMSO NOT_CONVERGED"),
 ("D13", "Dielectric response physical decomposition (Var(M) self + cross terms; g_K; G_K(r); closure)", ["D12"], "zero_new_compute", "NOT_STARTED", ""),
 ("D14", "Liquid-phase multiscale mechanism tests with competing explanations (correlation != causation)", ["D07", "D13"], "zero_new_compute", "NOT_STARTED", ""),
 ("D15", "Salt-containing electrolyte boundary (RDF, CN, CIP, aggregation, diffusion, NE vs collective conductivity, finite size)", ["D11", "D12"], "medium_compute", "NOT_STARTED", ""),
 ("D16", "Q3 boundary atlas: MULTISCALE_COMMON_PANEL.csv, PAIR_INTERACTION_ATLAS.csv, MANY_BODY_TRUNCATION.csv, LIQUID_RESPONSE_DECOMPOSITION.csv, MD_CONVERGENCE_ATLAS.csv, MICRO_MACRO_BOUNDARY.md", ["D02", "D08", "D10", "D14", "D15"], "zero_new_compute", "NOT_STARTED", ""),
 ("E01", "Unified model interface (fit/predict/predict_interval/estimate_cost/provenance/applicability/abstain/save/load)", ["A08"], "zero_new_compute", "PARTIAL", "first version: outputs/uer_v1_2/q4/E01_MODEL_CARDS.json + pipeline wrappers (imputer+scaler+model fitted inside training folds); full predict_interval/applicability/abstain/save-load interface still to complete"),
 ("E02", "Classical physics and empirical baselines (molar/volume linear, Lichtenecker, Looyenga, Clausius-Mossotti, Kirkwood-Frohlich, CRAFT-eps, RK1-3, Box-Cox/RK)", ["E01"], "zero_new_compute", "PARTIAL", "outputs/uer_v1_2/q4/E02_E03_BASELINES.csv: mean baseline (R2 -0.0277, MAE 1.3651) and zero-deviation classical mixing rules (all identical zero predictor at pair level; R2 -0.3386, MAE 1.5431); RK/Box-Cox/CRAFT-eps and curve-level rules still to implement"),
 ("E03", "Linear and sparse models (OLS, Ridge, ElasticNet, PLS, Huber, Bayesian Ridge, ARD)", ["E01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q4/E02_E03_BASELINES.csv: 9 linear/sparse models x 2 feature sets under graph5 folds (reproduces RCI10 exactly: ridge_a1 R2 0.3064 MAE 1.2707, elasticnet R2 0.3079 MAE 1.2624, mean MAE 1.3651) + LOSO diagnostic; best graph5 MAE: Huber/L0a 1.0559 (R2 0.3211); best R2: elasticnet/L0b 0.4890; LOSO L0b elasticnet R2 0.6380 MAE 0.9785"),
 ("E04", "Kernel methods (Kernel Ridge, SVR, GP with kernels, heteroscedastic GP)", ["E01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q4/E04_E07_MODEL_FAMILIES.csv: kernel ridge (rbf/linear), SVR rbf, GP rbf+white x 2 feature sets, graph5 folds: best SVR/L0b R2 0.0968 MAE 1.0747, GP/L0a R2 0.0122; LOSO: SVR/L0a R2 0.6981 MAE 0.8248, GP/L0a R2 0.6751 -> kernel models weak under graph5 but strong under LOSO; heteroscedastic GP not run"),
 ("E05", "Tree models (RF, ExtraTrees, GBR, HistGBR, XGBoost, LightGBM, CatBoost if available)", ["E01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q4/E04_E07_MODEL_FAMILIES.csv: RF, ExtraTrees, GradientBoosting, HistGBR, XGBoost run (LightGBM and CatBoost NOT installed); graph5 best HistGBR/L0b R2 0.1640 MAE 1.2900, ExtraTrees/L0b MAE 1.1255 (R2 -0.0158), RF/L0a R2 0.0116; LOSO XGBoost/L0a R2 0.5594 MAE 0.8565, ExtraTrees/L0a R2 0.4403"),
 ("E06", "Small-sample physics models (GAM, splines, low-order interactions, hierarchical Bayes, mixed effects, residual learning, multi-task)", ["E01"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q4/E04_E07_MODEL_FAMILIES.csv: additive cubic spline + Ridge (GAM-like) and degree-2 polynomial + Ridge run x 2 feature sets; graph5 spline/L0a R2 0.0500 MAE 1.1926, poly2/L0b R2 0.4127 MAE 1.1208; hierarchical Bayes/mixed effects/multi-task not run"),
 ("E07", "Structure and representation models (Morgan, RDKit descriptors, traceable pretrained embeddings, pair representations, small MLP, GNN if data allow)", ["E01"], "zero_new_compute", "DONE", "first version: outputs/uer_v1_2/q4/E07_RDKit_REPRESENTATIONS.csv + E07_SUMMARY.json; SMILES from outputs/cross_repo_v1/export/MOLECULE_IDENTITY_MASTER.csv: 56/73 unique solvents of the 119-pair panel resolved (17 missing) -> 86/119 pairs both-resolved subset; representations: RDKit 2D descriptors mean+|diff| (78 features), MACCS mean (167), Morgan count radius2 1024 mean, Morgan Tanimoto (1); models Ridge(1/10), ElasticNet(0.03), SVR C=10, RF, ExtraTrees; graph5 on 86 pairs: best MACCS+RF R2 0.1125 MAE 0.9389, Morgan+SVR R2 0.0656 MAE 0.9069, RDKit-desc SVR R2 -0.0307, Tanimoto ~-0.01; L0b reference on the SAME 86 pairs: ridge_a10 R2 0.0514, SVR 0.0426 (vs ridge_a1 0.4793 on the full 119 pairs!) -> the 33 pairs without SMILES carry most of the L0b predictability; LOSO on 86: L0b ExtraTrees R2 0.4259 MAE 0.7025, MACCS ExtraTrees 0.3095, Morgan ridge_a10 0.1861; pretrained embeddings / MLP / GNN not run ; FULL-119 FOLLOW-UP: 17 missing SMILES resolved via PubChem PUG REST (cached in 08_evidence/uer_v1_2/external/raw/pubchem_smiles_lookup.json, CIDs recorded) -> 73/73 solvents, 119/119 pairs; E07_FULL119_REPRESENTATIONS.csv: L0b ridge_a1 back to R2 0.4793 (same as full-panel E03) confirming the 86-pair drop (0.0023) was a coverage/subset effect; structure-only on full 119 graph5: best RDKit-desc ExtraTrees R2 0.1677 MAE 1.2411, Morgan RF 0.0603, MACCS SVR 0.0195, Morgan SVR -0.0245 -> still far below L0b linear (0.46-0.49); LOSO on 119: Morgan ridge_a10 R2 0.5359 MAE 1.163, RDKit-desc ExtraTrees 0.5021 MAE 1.0507 vs L0b elasticnet 0.6380 MAE 0.9785 -> L0b still best"),
 ("E08", "Physics-information block ablation (add-one, leave-one-out, nested increment, noise controls, permutation, provenance flags, missingness)", ["E01", "D07"], "zero_new_compute", "NOT_STARTED", ""),
 ("E09", "Same-denominator and coverage panels (complete, full-coverage, fixed train/test, missing-fallback, new-family)", ["E01", "A05"], "zero_new_compute", "NOT_STARTED", ""),
 ("E10", "Strict grouped generalisation (random diagnostic, LOO reproduction, LODO, LOSO, LOFO, leave-pair-out, leave-component-out, new-binary extrapolation, temperature interpolation/extrapolation, source extrapolation)", ["E01", "A05"], "zero_new_compute", "PARTIAL", "outputs/uer_v1_2/q4/E10_GROUPED_GENERALISATION.csv (60 rows) + E10_GROUPED_GENERALISATION.json: on the 119-pair design06 panel for mean_baseline, ridge_a1, elasticnet_a0.03, huber, svr_C10 x L0a/L0b: LOCO (34 graph components): L0b ridge R2 0.5030 MAE 1.1183, elasticnet 0.5080/1.1142, huber 0.4917/1.0212, SVR 0.1138/1.0515; L0a ridge 0.3502, huber 0.3380; LOFO (7 primary families): L0a ridge 0.4535 EN 0.4558 huber 0.3526 SVR 0.5864, but L0b models COLLAPSE: ridge R2 -6.4422 MAE 3.5974, EN -5.5840/3.3879, huber -1.5761/2.9170, SVR 0.2781/1.5516; leave-one-stratum-out (water/aprotic/protic): L0a ridge 0.1975, EN 0.1900, huber 0.1312, SVR 0.1032; L0b ridge -8.6261, EN -3.0009, huber -4.6199, SVR -0.2092; remove-formamide (4 pairs dropped, n=115): L0b ridge R2 0.4793->0.1768, elasticnet 0.4890->0.1795, huber 0.4577->0.3476; L0a ridge 0.3064->0.3729; drop-largest-residual-component (8 pairs dropped, n=111): L0b ridge 0.1631, EN 0.0718, huber 0.1763, L0a huber 0.2465 -> L0b extended linear models are fragile to family/stratum extrapolation and to removing formamide or the largest-residual component; L0a models and SVR survive better; LOSO already done in E03-E07; LODO/source extrapolation/temperature interpolation/new-binary extrapolation/leave-pair-out on the pure-liquid panel not done"),
 ("E11", "Model capacity x information interaction (which features matter for which model class; redundancy L1 vs L2)", ["E08", "E09"], "zero_new_compute", "NOT_STARTED", ""),
 ("E12", "Learning curves by independent component/source (no counting repeated T/composition as new samples)", ["E01"], "zero_new_compute", "NOT_STARTED", ""),
 ("E13", "Model selection and statistical inference (nested grouped CV; paired differences; cluster CIs; worst-family; failure rate; coverage; cost)", ["E01", "A06"], "zero_new_compute", "PARTIAL", "outputs/uer_v1_2/q4/E13_CLUSTER_BOOTSTRAP_CI.csv (cluster bootstrap over 34 components, B=2000: all delta-MAE vs mean-baseline CIs include 0; only huber/L0a R2 CI excludes 0); E13_NESTED_CV.csv (nested grouped CV, inner MAE selection: L0a huber R2 0.3212 MAE 1.0548, ridge 0.2886, elasticnet 0.2936, SVR 0.0514; L0b huber R2 0.4775 MAE 1.0651, ridge 0.2951 (alpha 10-100), elasticnet 0.3184, SVR 0.0662 -> inner selection erases the a-priori L0b ridge/elasticnet R2 ~0.48 advantage); E13_FOLD_REDRAW_VARIANCE.csv (20 random grouped 5-fold redraws of 34 components: L0a ridge R2 0.3009+/-0.1023, huber 0.2959+/-0.0743 MAE 1.0802+/-0.0359, SVR 0.1107+/-0.0241; L0b elasticnet 0.4724+/-0.0695, huber 0.4359+/-0.0652; SVR>ridge in 0/20 redraws; elasticnet>mean baseline in 20/20) -> graph5-type ranking stable across redraws; worst-family/failure-rate/coverage/cost not yet done ; worst-family/stratum done (E13_WORST_FAMILY.csv: strata protic 89 / aprotic 27 / water 3; primary families alcohol 81, hydrocarbon_other 13, ether 12, amide 5, ketone 4, sulfone 2, carbonate 2; worst family by MAE = sulfone (n=2) 3.87-8.77 depending on model; worst stratum = water (n=3) MAE 3.76-5.41; on amide-primary 5 pairs mean baseline MAE 0.2032 beats all fitted models 1.30-1.68 -> models can be worse than the mean baseline on a family); failure-rate/coverage/cost still not done"),
 ("E14", "Q4 products: MODEL_REGISTRY.csv, OOF_PREDICTIONS, BLOCK_ABLATION.csv, MODEL_INFORMATION_INTERACTION.csv, GROUPED_GENERALIZATION.csv, LEARNING_CURVES.csv, COST_ACCURACY_FRONTIER.csv, PHYSICAL_INFORMATION_VALUE.md", ["E02", "E03", "E04", "E05", "E06", "E07", "E08", "E09", "E10", "E11", "E12", "E13"], "zero_new_compute", "NOT_STARTED", ""),
 ("F01", "Recover DESIGN08 theoretical assets (Lipschitz envelope, L_crit, double witness, LP ordering, reachability, worst-case loss, budget, recovery error)", ["A02"], "zero_new_compute", "DONE", "outputs/uer_v1_2/q5/F01_DESIGN08_ASSET_INVENTORY.csv: 40 files (outputs/design08 + docs/design08) with sha256; THEORY_CHECKS.csv 16/16 pass; witnesses groups midpoint/same_obs present; no asset missing"),
 ("F02", "Independent proof check of the mathematical boundary (necessary/sufficient conditions, endpoints, minimax, noise propagation, tightness, counterexamples)", ["F01"], "zero_new_compute", "PARTIAL", "independent numpy check of the classical midpoint geometry: sup x(1-x)|x-1/2| = 1/(12 sqrt3) at x*=(3-sqrt3)/6 (dense grid diff 1.6e-14); witnesses h=+/-10(x-1/2) slopes +/-10, share midpoint 0 but OPPOSITE endpoints (-5/+5 vs +5/-5); envelope halfwidth L/(12 sqrt3)=0.48112522 (recorded 1001-grid 0.48112431, diff 9.1e-7); FOLLOW-UP (F02_F03_FOLLOWUP.json): independent numpy re-derivation of R(m) for L=25, delta=0: R(0.5)=1.202813060811328 = L/(12 sqrt3) (diff 3.9e-13), argmin m=0.5 on a 91-point grid, matching THEORY_CHECKS; independent feasible-grid sampling of the ranking demo (ea=30, eb=5, Va=40, Vb=100, m=0.5, y=14, delta=0.8, L=35, xa=0.25, xb=0.6, target=15): recorded LP D_min 0.659484 / D_max 7.906591, our grid (401x801) reaches D_min 1.499484 / D_max 7.516734 (inside the LP range as expected for a subset sampling), stored LP witnesses reproduce D exactly (0.659484/7.906591) and satisfy Lipschitz/band constraints (viol 8.9e-16) -> LP extremes consistent; still not independently re-derived: nonzero-delta R(m), endpoint-uncertainty conservative propagation, reachability/legality beyond the demo"),
 ("F03", "Non-identifiability construction (mathematical witness vs physically feasible vs experimentally observed)", ["F01"], "zero_new_compute", "DONE", "same_obs compatible=True gap=-6.4 with two witnesses (sign -1/+1); CSV state AMBIGUOUS at x=0.2 has F_low=6.269299, F_high=10.653299, target=8.461299 tol=1.096 -> hit band [7.365299, 9.557299]; both extreme witness values lie OUTSIDE that band; FLAG RESOLVED 2026-12-26 (F02_F03_FOLLOWUP.json): reading scripts/design08/bounds.py decision_at shows hit = envelope entirely inside [t-tau, t+tau], miss = envelope entirely outside on one side, AMBIGUOUS otherwise. The envelope [6.269299, 10.653299] spans the hit band [7.365299, 9.557299]; F_low/F_high are the two extreme (both miss) witnesses, and an intermediate feasible Lipschitz function with h(0.5)=z and h(0.2)=(t-F0(0.2))/q(0.2)=7.428571 is a legal HIT witness (|h(0.2)-z| <= L*0.3) with F(0.2)=target -> AMBIGUOUS is CONSISTENT; earlier flag was due to testing only the two extreme witnesses; witness is synthetic, not an experimental real solvent pair"),
 ("F04", "Value of information and risk reduction (Value = Risk(I)-Risk(J); per core-h; per experiment; cost per correct decision)", ["F01", "A06"], "zero_new_compute", "NOT_STARTED", ""),
 ("F05", "Information acquisition strategies P0-P10", ["F04"], "zero_new_compute", "NOT_STARTED", ""),
 ("F06", "Ex-ante risk identification (threshold, global bound, local quantile, quantile regression, GP uncertainty, ensemble disagreement, conformal, Mondrian, risk-controlled selective prediction, hierarchical risk, physical envelope)", ["F04", "A05"], "zero_new_compute", "NOT_STARTED", ""),
 ("F07", "Risk-coverage boundary (overall hit rate, release rate, post-release risk, false release rate, coverage, abstention, worst family)", ["F06"], "zero_new_compute", "NOT_STARTED", ""),
 ("F08", "Realistic cost model (core-h, wall-clock, queue, retries, human, experiment prep, endpoint/mixture measurement; scenario analysis only for unknown prices)", ["F04"], "zero_new_compute", "NOT_STARTED", ""),
 ("F09", "Joint property design (epsilon, viscosity, oxidation stability evidence, reduced-state legality; Pareto/feasible-set/worst-case; no arbitrary weighted score)", ["F04", "F05"], "zero_new_compute", "NOT_STARTED", ""),
 ("F10", "Inverse-design real-grid replay (1104 historical tasks; b=0..3; identical visible points; no answer leakage)", ["F03", "F06"], "zero_new_compute", "NOT_STARTED", ""),
 ("F11", "Runnable design program (CLI + Python API; RECOMMEND/REQUEST_CALCULATION/REQUEST_EXPERIMENT/ABSTAIN/UNRESOLVED; no uncalibrated probabilities)", ["F05", "F07", "F09"], "zero_new_compute", "NOT_STARTED", ""),
 ("F12", "Q5 minimum-information atlas (MINIMUM_INFORMATION_ATLAS.csv, RISK_COVERAGE.csv, DECISION_BOUNDARIES.csv, ADAPTIVE_ACQUISITION.csv, MULTIPROPERTY_FEASIBILITY.csv, COST_DECISION_FRONTIER.csv, DESIGN_CLI_GUIDE.md, MINIMUM_SUFFICIENT_INFORMATION.md)", ["F04", "F05", "F06", "F07", "F08", "F09", "F10", "F11"], "zero_new_compute", "NOT_STARTED", ""),
 ("G01", "Independent data discovery (NIST ThermoML, open supplements, repositories, Zenodo/Figshare/Dryad, theses; DOI/table/T/units/method/frequency/uncertainty/duplicate relation)", ["A01"], "zero_new_compute", "PARTIAL", "2 NIST ThermoML XML files downloaded+parsed (raw in 08_evidence/uer_v1_2/external/raw, sha256 recorded): 10.1021/je9002515 NMA+DMA permittivity+conductivity 303.15-393.15 K = NEW vs design06 (not among 37 DOIs nor BR02), 90 interior mixture points, mole-fraction linear deviation mean -14.8971 (range -33.23..-3.45, all negative); 10.1016/j.jct.2011.07.021 = ALREADY in design06 (2-ethyl-1-hexanol+1,2-butanediol 48 pts; 1,4-dioxane+1,2-butanediol 54 pts) -> cross-check only, our parsed eps_meas matches design06 exactly (max abs diff 0.0); 8 other candidates unverified; density/viscosity/excess properties not retrieved; licence not formally reviewed. G01->G02 PREP (goal round 15): external dataset G02-EXT-NMA-DMA frozen as outputs/uer_v1_2/external/G02_NMA_DMA_PERMITTIVITY.csv (130 rows = 20 pure endpoints + 110 mixture points, all with x; mixture-block endmember points match pure blocks exactly, max abs diff 0.0) + data dictionary G02_NMA_DMA_DATASET.json (DOI, title, authors, journal, year, raw sha256, units, x component basis, method, uncertainty) + duplicate audit: DOI new, NMA (OHLUUHNLEMFGTQ) not in design06 components, DMA (FXHOOIRPVKKKFG) IS already a design06 component -> component-level overlap; Redlich-Kister K=2 fits per T (G02_NMA_DMA_RK_FITS.csv): A0 from -128.1935 (303.15 K) to -42.9222 (393.15 K), A1 -56.5510 to -10.8230, A2 -24.0138 to +0.6539; RK RMSE mean 0.3521 (range 0.2589-0.5007) vs zero-deviation baseline MAE 14.8971; mean dev per T from -24.5170 (303.15 K) to -7.8951 (393.15 K); licence NOT formally cleared (NIST ThermoML public file; ACS JCED reuse terms not reviewed); dataset values already seen in round 6 -> RETROSPECTIVE only, not a blind test; G02 evaluation blocked because ThermoML gives no density -> pure-component molar volumes V for NMA/DMA missing (BLOCKER B004); G01 stays PARTIAL"),
 ("G02", "External blind test (dev/historical test/seen external/unblinded external isolated; freeze then one-time unblinding; retrospective if already seen)", ["G01", "A05", "E13"], "zero_new_compute", "NOT_STARTED", ""),
 ("G03", "New experimental protocol and frozen candidates (0/1/2-point budgets; wet-lab not done => NOT_TESTED)", ["G01", "A07"], "zero_new_compute", "NOT_STARTED", ""),
 ("G04", "Multiscale information-boundary theory (dimensionless error/tolerance, response/uncertainty, gain/cost, decision loss/budget)", ["B08", "C14", "D16", "E14", "F12"], "zero_new_compute", "NOT_STARTED", ""),
 ("G05", "Competing theories and novelty search (real papers/DOIs/methods/domains/limitations; NOVELTY_MATRIX.csv, COMPETING_THEORIES.md)", ["A01"], "zero_new_compute", "NOT_STARTED", ""),
 ("G06", "Strongest counterexamples and independent review (sign-reversed systems, remove key samples, change splits/models/cost assumptions/state criteria)", ["G04"], "zero_new_compute", "NOT_STARTED", ""),
 ("G07", "Paper-level deliverables (Paper A/B/C candidates; abstract, question, hypothesis, methods, results, evidence grade, counterexample, limits, contribution, figures)", ["G04", "G06"], "zero_new_compute", "NOT_STARTED", ""),
 ("G08", "Final scientific review (Q1-Q5, verbatim 20 questions, 12 hypotheses, 80 WPs, all open items; direct answer + evidence + competing explanation + boundary + unresolved + verdict + next best information)", ["G04", "G06", "G07"], "zero_new_compute", "NOT_STARTED", ""),
]
assert len(W) == 80, len(W)
ids = [w[0] for w in W]
assert len(set(ids)) == 80
by_id = {w[0]: w for w in W}

# validate dependencies exist and graph is acyclic
edges = []
for wp in W:
    for d in wp[2]:
        assert d in by_id, (wp[0], d)
        edges.append((wp[0], d))
# topological sort (Kahn) to prove acyclicity
indeg = {i: 0 for i in ids}
adj = {i: [] for i in ids}
for a, b in edges:  # a depends on b: edge b -> a
    adj[b].append(a); indeg[a] += 1
from collections import deque
q = deque([i for i in ids if indeg[i] == 0]); order = []
while q:
    n = q.popleft(); order.append(n)
    for m in adj[n]:
        indeg[m] -= 1
        if indeg[m] == 0: q.append(m)
assert len(order) == 80, "dependency graph has a cycle"

SQ = {"A": "INFRA", "B": "Q1", "C": "Q2", "D": "Q3", "E": "Q4", "F": "Q5", "G": "INTEGRATION"}
MODULE = {"A": "A-audit-design", "B": "B-q1-single-molecule", "C": "C-q2-electronic-state", "D": "D-q3-liquid-multibody", "E": "E-q4-machine-learning", "F": "F-q5-decision", "G": "G-integration-validation"}

buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["wp_id", "title", "module", "scientific_question", "dependencies", "expected_compute_cost", "status", "note", "evidence_path"])
for wp in W:
    w.writerow([f"V12-{wp[0]}", wp[1], MODULE[wp[0][0]], SQ[wp[0][0]], ";".join(wp[2]), wp[3], wp[4], wp[5], ""])
(REG / "WP_REGISTER.csv").write_text(buf.getvalue(), encoding="utf-8")

buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["wp_id", "depends_on", "dep_type"])
for a, b in edges:
    w.writerow([f"V12-{a}", f"V12-{b}", "hard"])
(REG / "WP_DEPENDENCIES.csv").write_text(buf.getvalue(), encoding="utf-8")

H = [
 ("H1201", "Single-molecule surrogate sufficiency", "Cheap electronic-structure methods may have ranking sufficiency but not absolute-error sufficiency for some properties; test property x family x tolerance x rank-position interaction.", "PROPOSED", "B02,B03,B04,B08", "Spearman/Kendall/top-k/worst-case regret + MAE against higher-level reference; per property and family"),
 ("H1202", "Differential-response failure", "Static electronic-structure correlation does not guarantee transferable environmental response; response SNR, residual variance and covariance may partially predict differential failure risk.", "PROPOSED", "B04,B07,C13", "Error of predicted vs reference response (EA vertical/adibatic, solvation shifts) vs static correlation; design-time predictors"),
 ("H1203", "Configurational dependence of reduced-electron localisation", "Reduced-electron location is determined by local coordination, ligand accepting ability and geometric relaxation; same-composition states with different electronic centres exist.", "PROPOSED", "C03,C04,C10", "Li Loewdin weight of dominant attachment NDO and real-space VorLi spin; relaxed states; EC2 trans vs cis, DME CN=4..1"),
 ("H1204", "Relaxation-induced electron redistribution", "The opposite relaxation directions in DME and EC arise from electronic-state energy competition and structural reorganisation; must separate continuous polarisation, true state exchange, SCF root switching and finite-basis artefacts.", "PROPOSED", "C02,C08,C09,C06", "Four-point cycle (EA_vert, EA_ad, lambda0, lambda+), along-path Li weight/spin, root tracking, basis comparison"),
 ("H1205", "Applicability domain of single-molecule information", "L0 is conditionally task-sufficient for weakly non-ideal systems; failure risk in strongly associated systems is partly predictable from design-time visible information.", "PROPOSED", "B07,D08,E10", "Held-out-family / leave-one-solvent-out error vs design-time descriptors; abstention risk-coverage"),
 ("H1206", "Independent gain of two-body exchange energy", "After controlling single-molecule properties, family, source and sample composition, two-body exchange energy reduces dielectric-nonideality prediction risk in part of chemical space.", "PROPOSED", "D07,D08,E08,E10", "Paired out-of-fold error difference (L0 vs L0+L1) with grouped CV; nested increments; permutation/noise controls"),
 ("H1207", "Many-body information necessity", "L2 has task value only if two-body approximation error exceeds tolerance and many-body corrections give independent cross-system gain.", "PROPOSED", "D09,D10,D16", "Many-body expansion truncation error vs tolerance; independent gain beyond L0+L1"),
 ("H1208", "Collective correlation and dielectric response", "Orientational correlation, dipole fluctuations and intermolecular fluctuations explain part of L0/L1 failure modes; sampling error, force-field error and physical mechanism must be separated.", "PROPOSED", "D12,D13,D14", "Var(M) self/cross decomposition closure; g_K; block/seed variance components"),
 ("H1209", "Model dependence of information gain", "Predictive gain of microscopic physical information depends on model capacity, regularisation, training distribution and missingness; gain is not stable across models.", "PROPOSED", "E08,E09,E11", "Block ablation across model families; same-denominator panels; interaction terms"),
 ("H1210", "Physics information vs a few measurements under cost", "One high-quality mixture measurement may reduce design risk more effectively than a higher single-molecule level.", "PROPOSED", "F04,F05,F08", "Risk reduction per core-h vs per measurement; cost-decision frontier (scenario analysis for prices)"),
 ("H1211", "Ex-ante identifiable information boundary", "Design-time visible physical and statistical information can identify some tasks that need calculation, measurement or abstention.", "PROPOSED", "F06,F07", "Risk-coverage curves: release rate, post-release hit rate, false-release rate, worst family"),
 ("H1212", "Unified sufficiency theory", "Electronic-structure ranking, dielectric prediction and inverse design can be expressed in one task-risk/information-cost framework; cross-task transferable quantitative criteria must survive frozen independent tests. H1212 may be falsified.", "PROPOSED", "G04,G06,G07", "Cross-task transfer of dimensionless boundary quantities on frozen independent tests"),
]
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["hypothesis_id", "short_name", "statement", "status", "work_packages", "primary_test"])
for h in H:
    w.writerow(list(h))
(REG / "HYPOTHESIS_STATUS.csv").write_text(buf.getvalue(), encoding="utf-8")

G = [
 ("GATE-0", "Data and audit", "PARTIAL", "baseline frozen (A01), RECOVERY_ACCEPTANCE (A02) and 20-question traceability (A03) done; lineage/leakage audit in progress"),
 ("GATE-1", "Surrogate method boundary", "NOT_TESTED", "B01-B08 not yet run"),
 ("GATE-2", "Electronic-state mechanism", "NOT_TESTED", "C01-C14: only C02 four-point cycle done; no frozen prospective prediction yet"),
 ("GATE-3", "Multiscale common data", "NOT_TESTED", "D01-D03 not yet run"),
 ("GATE-4", "Information gain", "NOT_TESTED", "E01-E14 not yet run"),
 ("GATE-5", "MD and liquid evidence", "NOT_TESTED", "D11-D15 not yet run; v1.1 RCI17 5-seed 100 ps DMSO NOT_CONVERGED"),
 ("GATE-6", "Reliable decisions", "NOT_TESTED", "F06-F07 not yet run"),
 ("GATE-7", "Cost and minimum information", "NOT_TESTED", "F04/F08/F12 not yet run"),
 ("GATE-8", "External validation", "NOT_TESTED", "G01 source inventory started; no external data frozen yet"),
 ("GATE-9", "Unified theory and contribution", "NOT_TESTED", "G04-G07 not yet run"),
]
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["gate_id", "name", "status", "note"])
for g in G:
    w.writerow(list(g))
(REG / "GATE_STATUS.csv").write_text(buf.getvalue(), encoding="utf-8")

# configs: hypotheses.yaml (machine-readable preregistration skeleton; thresholds to be frozen in A07 after A06 power simulation)
lines = ["# UER v1.2 hypothesis register (machine-readable mirror of registry/uer_v1_2/HYPOTHESIS_STATUS.csv)",
         "# status PROPOSED = candidate; thresholds frozen only in A07 commit. Do not edit after freezing without a CORRIGENDA entry.", "version: 1",
         "frozen: true", "frozen_at: '2026-12-26 (UER v1.2 goal round 12)'", "freeze_record: configs/uer_v1_2/PREREGISTRATION_FREEZE.json", "amendment_rule: 'any change after freeze must be recorded in registry/uer_v1_2/CORRIGENDA.csv with a pre-unblinding/post-unblinding flag'", "hypotheses:"]
for h in H:
    lines += [f"  {h[0]}:", f"    short_name: {h[1]}", "    status: PROPOSED", f"    work_packages: [{h[4]}]", f"    primary_test: \"{h[5]}\""]
(CFG / "hypotheses.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")

print("WPs", len(W), "edges", len(edges), "topo ok", len(order) == 80)
from collections import Counter
print("status", dict(Counter(w[4] for w in W)))
print("hypotheses", len(H), "gates", len(G))
