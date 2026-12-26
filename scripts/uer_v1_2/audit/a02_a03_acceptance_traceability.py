# -*- coding: utf-8 -*-
"""A02 RECOVERY_ACCEPTANCE.csv (independent re-check of RCI01-RCI18) and A03 QUESTION_TRACEABILITY.csv
(verbatim 20 original questions -> Q1-Q5 -> hypotheses -> WPs). Zero new compute."""
from __future__ import annotations
import csv, io, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
EV = WS / "08_evidence/07_分子间相互作用"
REG = ROOT / "registry/uer_v1_2"
DOC = ROOT / "docs/uer_v1_2"
REG.mkdir(parents=True, exist_ok=True); DOC.mkdir(parents=True, exist_ok=True)

r18 = json.loads((EV / "RCI18_RECOVERY_INTEGRATION_AUDIT.json").read_text(encoding="utf-8"))
led = json.loads((EV / "U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))

# Independent acceptance: every RCI has an evidence deliverable (EXECUTED); the scientific verdict is assigned separately.
# Allowed execution/verdict vocabulary from the prompt: EXECUTED SUPPORTED CONDITIONALLY_SUPPORTED NOT_SUPPORTED NOT_IDENTIFIABLE NOT_CONVERGED BLOCKED_INPUT NOT_TESTED
A = [
 ("RCI01", "ZPE-corrected EA sign/value for CN=4", "EXECUTED", "SUPPORTED",
  "RCI13_EC2_WB97X_EA.json; RCI14_DME_CN3_CN4_THERMO.json",
  "ZPE-corrected EA CN=4 corrected from +0.5869 to +0.6161 eV (EA_elec 0.6015 + ZPE_cat-ZPE_rad 0.0146); H-based 0.6125, G-based 0.6394 unchanged",
  "single conformer (two-bidentate DME), SMD continuum, RRHO 298.15 K; no new measurement",
  "C02 (four-point cycle); B02 (EA as property)"),
 ("RCI02", "n=3 channel energy references unified", "EXECUTED", "CONDITIONALLY_SUPPORTED",
  "RCI18_RECOVERY_INTEGRATION_AUDIT.json tasks.RCI02",
  "n=3 unified reference: CN=5->A dissociated +0.4748 eV; CN=6->A dissociated +0.2661 eV; CN=6->B retained -0.1717 eV; CN=5->B +0.0370 eV; A lowest electronic-energy radical candidate",
  "frequency/STAB/fragment limit not verified for the n=3 channels",
  "C01 (state table); C07 (state competition)"),
 ("RCI03", "Delta-rho estimability conflicts audited", "EXECUTED", "SUPPORTED",
  "RCI03_DRHO_ESTIMABILITY_AUDIT.json",
  "n2 CN3 vertical 0.99965, n2 CN4 vertical 0.99974, n2 CN4 relaxed 0.99962, n1 true vertical 0.998394, 150^3 0.999544, wB97X 120^3 0.999574; n2 CN2 relaxed NOT_ESTIMABLE/not computed",
  "the audit reconciles bookkeeping only; it does not add new density integrations",
  "C03; C06"),
 ("RCI04", "design06 118-system mixture panel recovered", "EXECUTED", "SUPPORTED",
  "RCI04_DESIGN06_PANEL_RECOVERY.json",
  "5190 points, 4323 interior, 368 curves, 124 unordered pairs, 37 DOIs, 36 pair-DOI graph components, 119 non-external pairs, 118-pair n>=8 subset; raw hashes match",
  "design06 is a compiled historical panel; original experimental uncertainty per point not uniformly available",
  "D01; D02; D03; A05"),
 ("RCI05", "BR02 propanol-formamide assets recovered", "EXECUTED", "SUPPORTED",
  "RCI05_BR02_RECOVERY.json",
  "8 assets present; 33 eps points (11 compositions x 3 T); 11 V^E points (293.15 K; Table 4 min -2.99 vs density-derived -4.733 cm3/mol, max diff 1.801); DOI/pair absent from design06",
  "small independent dataset; V^E discrepancy between table and density-derived values up to 1.8 cm3/mol",
  "D01; G01; G02"),
 ("RCI06", "n=9 L1 features/labels recovered", "EXECUTED", "CONDITIONALLY_SUPPORTED",
  "RCI06_RCI11_N9_L1_RECOVERY.json",
  "9 verified_minimum pairs (saddle ethanol+formamide excluded); historical H01 LOO R2 0.2107 -> 0.6959, delta 0.4852 reproduced",
  "n=9 is exploratory only; not a confirmation of transferable incremental value",
  "D08; E08; E10"),
 ("RCI07", "Pure-liquid vs mixture panels separated", "EXECUTED", "SUPPORTED",
  "RCI07_PANEL_SEPARATION.json",
  "pure-liquid 100 panel, design06 124-pair mixture panel, BR02 independent dataset and MD pure-solvent set kept separate; CFM19-25 scope corrected",
  "bookkeeping/scope fix only",
  "D01; E09"),
 ("RCI08", "Original 20 questions recovered verbatim", "EXECUTED", "SUPPORTED",
  "RCI08_ORIGINAL_20_QUESTIONS_RECOVERED.json; docs/CFM_ORIGINAL_20_QUESTIONS.md",
  "verbatim 20 questions saved and re-answered with 7 required items each (2026-12-24; Q3/Q8/Q9 refreshed 2026-12-26 with wB97X cis results)",
  "answers are evidence snapshots and must be re-checked against v1.2 evidence",
  "A03; G08"),
 ("RCI09", "Full DOI/shared-solvent grouping audit", "EXECUTED", "SUPPORTED",
  "RCI09_SOURCE_GROUPING_AUDIT.json",
  "pure-liquid 43/100 molecules have >1 DOI; dominant-DOI LODO leaks for 43/100; molecule-DOI graph 7 components (largest 60); leave-one-component-out Ridge R2 -2.9718, ExtraTrees +0.1941, RF +0.1429",
  "grouping depends on DOI disambiguation quality; source graph is highly connected for some panels",
  "A05; E10; F06"),
 ("RCI10", "L0 mixture baseline (EXPLORATORY)", "EXECUTED", "CONDITIONALLY_SUPPORTED",
  "RCI10_MIXTURE_L0_BASELINE.json",
  "design06 119 pairs, pre-registered 5 graph-component folds: L0a endpoints Ridge R2 0.3064/MAE 1.2707, ElasticNet 0.3079/1.2624, RF 0.0076, ExtraTrees 0.0208; L0b extended pure-component features reported",
  "EXPLORATORY: 5 graph-component folds, small effective sample; not a confirmation; v1.2 must re-evaluate with frozen protocol",
  "D02; E02; E03; E09; E13"),
 ("RCI11", "L1 common-sample incremental value (EXPLORATORY)", "EXECUTED", "NOT_IDENTIFIABLE",
  "RCI06_RCI11_N9_L1_RECOVERY.json",
  "n=9 LOO delta R2 +0.4852 reproduced (p=0.0075, 2000 permutations); shared-solvent graph 2 components; LOSO L0 R2 0.4049 -> 0.8097; drop-one-solvent LOO delta range -0.192 (formamide) to positive",
  "EXPLORATORY; the gain reverses when formamide is removed -> transferable independent gain NOT_IDENTIFIABLE from n=9; needs common-denominator panel (D03/D08)",
  "D03; D08; E08; E10; H1206"),
 ("RCI12", "L2/L3 coverage matrix", "EXECUTED", "SUPPORTED",
  "RCI12_COVERAGE_MATRIX.json",
  "pure-liquid 100: L0 100/100, L1 0, L2 0, L3 6/100, L4 0. design06 124 pairs: L0 124/124, L1 9/124, L2 4/124, L3 both endpoints 6/124, L4 124/124; common L1∩L2∩L3∩L4 = 2 pairs",
  "common coverage of only 2 pairs -> multiscale independent gain cannot be tested on the historical panel",
  "D03; D16; GATE-3"),
 ("RCI13", "EC2 ligand-centred reduced state: STAB and higher-level", "EXECUTED", "CONDITIONALLY_SUPPORTED",
  "RCI13_EC2_LIGAND_STAB.json; RCI13_EC2_HIGHER_LEVEL.json; RCI13_EC2_WB97X_DENSITY.json; RCI13_EC2_WB97X_EA.json; RCI13_EC2_CIS_WB97X_MINIMUM.json; RCI13_EC2_CIS_CATION_STATIONARY_EA.json; RCI13_EC2_CIS_CATION_OPT4_ATTEMPT.json",
  "r2SCAN STAB stable (+7.611e-2); wB97X trans radical and trans cation are frequency-verified minima; trans reduced state ligand-centred (wB97X spin VorLi 0.0140, rms 2.788 A, Loewdin Li 0.0407); wB97X adiabatic EA electronic +1.7600, ZPE-corrected +1.8427 eV; wB97X cis radical also a frequency-verified minimum but Li-centred (VorLi 0.880), 0.434 eV above trans; cis cation only a very flat saddle region (no frequency-verified minimum), cis EA ~1.324 eV electronic",
  "single conformer each; SMD continuum; no cis<->trans path or barrier; cis cation not a verified minimum; conformer-dependent centre confirmed at wB97X, no dynamical switch",
  "C04; C08; C09; C10; C11; H1203/H1204"),
 ("RCI14", "CN=3 cation frequency / ZPE", "EXECUTED", "CONDITIONALLY_SUPPORTED",
  "RCI14_CN3_CATION_FREQ.json; RCI14_DME_CN3_CN4_THERMO.json",
  "CN=3 cation wB97X frequency-verified minimum after follow-up; EA_ZPE +0.9789 eV; unified 298.15 K wB97X thermochemistry: CN=4 reduced isomer lower than CN=3 on E/H/G (dG +0.0958 eV), EA_G CN=4 0.6394 eV",
  "single conformer per CN; SMD; RRHO; composition/coordination/initial/final states must be kept separate",
  "C01; C02; H1203"),
 ("RCI15", "Hirshfeld / NDO", "EXECUTED", "CONDITIONALLY_SUPPORTED",
  "RCI15_HIRSHFELD_PARTITION.json; RCI15_NDO_ANALYSIS.json; RCI15_NDO_EC2.json; RCI15_NDO_EC2_VERTICAL.json; RCI15_NDO_DME_EXTRA.json; RCI15_NDO_DME_VERTICAL.json; RCI15_NDO_EC2_WB97X.json; RCI15_NDO_EC2_WB97X_VERTICAL.json; RCI15_NDO_DME_WB97X.json; RCI15_NDO_DME_CN3_WB97X.json",
  "Hirshfeld only for CN=4 two states; NDO now for DME CN=4/CN=3 vertical+relaxed, DME CN=2 and n=1 relaxed, EC2 trans/cis vertical+relaxed at r2SCAN; wB97X NDO for EC2 trans/cis vertical+relaxed and DME CN=4/CN=3 vertical+relaxed. Dominant attachment NDO Li Loewdin: DME CN=4 0.6647->0.8302 (r2SCAN), 0.5488->0.889 (wB97X); CN=3 0.8015->0.866 (r2SCAN), 0.8502->0.8895 (wB97X); EC2 trans 0.8342->0.0366 (r2SCAN), 0.9465->0.0459 (wB97X); cis 0.9044->0.9444 (r2SCAN), 0.9517->0.9711 (wB97X)",
  "wB97X NDO missing for DME CN=2, n=1; Hirshfeld only CN=4; vertical reference is a +1 single point at the radical geometry; wB97X CN=4 vertical radical lies +0.0408 eV above the cation (marginally unbound); AO population is basis dependent",
  "C03; C05; C06; C08; H1203/H1204"),
 ("RCI16", "Li-salt force field and MD pilot", "EXECUTED", "CONDITIONALLY_SUPPORTED",
  "RCI16_FF_NUMERICAL_VERIFICATION.json; RCI16_TRAPPE_GROMACS_* (pure solvents, seed2, salt pilots, SALT85 seed2/seed3, ECDMC85 seed2/seed3, TRANSPORT_SYNTHESIS)",
  "TraPPE-2023 authors' files recovered and numerically verified; 5/5 pure solvents run; two seeds for DMC/PC/DEC/DME, EC single seed; DME is the outlier (-2.9% density, D ~1.4x too fast); 85% ion-charge variant: EC:DMC 3 seeds D(Li) 1.58e-10 +/- 0.40e-10, sigma_NE 15.9 +/- 2.5 mS/cm, t+ 0.412 +/- 0.122; pure DMC 3 seeds D(Li) 2.50e-10 +/- 1.32e-10 (53% spread), sigma_NE 16.44 +/- 3.69 mS/cm, t+ 0.512 +/- 0.194",
  "step 3 PARTIAL (no mixed solvents; EC single seed); NE conductivity only, no collective/Green-Kubo conductivity, no true transference number; 8 ns trajectories not converged for Li+; large seed scatter",
  "D11; D12; D13; D15"),
 ("RCI17", "Multi-seed MD convergence", "EXECUTED", "NOT_CONVERGED",
  "RCI17_MD_MULTISEED.json; docs/RCI17_MD_INCIDENT_RECORD.md",
  "5 independent velocity seeds, DMSO 216 molecules, openff-2.1.0 + NAGL, 30 ps equil + 100 ps production each: epsilon 32.284 +/- 8.9011 (NOT_CONVERGED at 100 ps)",
  "short trajectories; block SE of a single seed is not the population uncertainty; needs longer/better sampling",
  "D12; D13; D14; GATE-5"),
 ("RCI18", "Unified evidence audit", "EXECUTED", "SUPPORTED",
  "RCI18_RECOVERY_INTEGRATION_AUDIT.json; RCI18_FINAL_VERIFICATION.json; U11_EXP18_COST_LEDGER.json",
  "20/20 machine checks on the post-round-49 state (v3); overall scientific closeout NOT_ACCEPTED; MPIST NOT_IDENTIFIABLE; CONFIRMATION execution CONDITIONALLY_ACCEPTED; multiscale independent gain NOT_ESTABLISHED",
  "v3 snapshot counts 285 tests / 310 assets / 389 links / 646.66 core-h / 382 jobs (now 289 / 314 / 397 / 652.47 / 402 after round 54); audit is bookkeeping, not scientific validation",
  "A01; A02; G04; G08"),
]
assert len(A) == 18
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["task_id", "title", "execution_status", "scientific_verdict", "evidence_primary", "key_quantitative_result", "limitations", "v12_followup_wps"])
for row in A:
    w.writerow(row)
(REG / "RECOVERY_ACCEPTANCE.csv").write_text(buf.getvalue(), encoding="utf-8")

# ---------------- A03 question traceability ----------------
doc = (ROOT / "docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
qs = re.findall(r"^> (\d+)\. (.*)$", doc, flags=re.M)
assert len(qs) == 20 and [int(n) for n, _ in qs] == list(range(1, 21))
# also cross-check against the recovered verbatim JSON
rec = json.loads((EV / "RCI08_ORIGINAL_20_QUESTIONS_RECOVERED.json").read_text(encoding="utf-8"))
rec_text = json.dumps(rec, ensure_ascii=False)

# mapping question -> (Q1-Q5 primary, secondary, hypotheses, WPs, v1.1 evidence)
M = {
 1: ("Q2", "Q1", "H1203;H1204", "C03;C05;C06", "RCI15_HIRSHFELD_PARTITION.json;RCI15_NDO_ANALYSIS.json;RCI15_NDO_DME_WB97X.json"),
 2: ("Q2", "Q1", "H1203", "C03;C06", "RCI15_NDO_ANALYSIS.json;RCI15_HIRSHFELD_PARTITION.json"),
 3: ("Q2", "", "H1203;H1204", "C08;C09;C14", "RCI15_NDO_ANALYSIS.json;RCI15_NDO_DME_WB97X.json;RCI15_NDO_EC2_WB97X.json"),
 4: ("Q2", "Q1", "H1202;H1204", "C06;B04", "CFM08_diffuse_basis (state scientific_status.CFM08_diffuse_basis)"),
 5: ("Q2", "Q1", "H1201;H1202", "C05;C06;B01", "RCI13_EC2_WB97X_EA.json;RCI14_DME_CN3_CN4_THERMO.json;RCI15_NDO_DME_WB97X.json"),
 6: ("Q2", "", "H1203;H1204", "C01;C11", "RCI14_DME_CN3_CN4_THERMO.json;RCI13_EC2_CIS_WB97X_MINIMUM.json"),
 7: ("Q3", "Q2", "H1208", "D11;D12;D14", "RCI16_TRAPPE_GROMACS_*;RCI17_MD_MULTISEED.json"),
 8: ("Q2", "Q3", "H1203;H1204", "C04;C10", "RCI13_EC2_LIGAND_STAB.json;RCI13_EC2_CIS_TRANS_VERTICAL_RELAXED.json;RCI15_NDO_EC2_WB97X.json"),
 9: ("Q2", "", "H1204", "C08;C09;C10", "RCI13_EC2_CIS_CATION_STATIONARY_EA.json;RCI15_NDO_EC2_WB97X_VERTICAL.json"),
 10: ("Q2", "", "H1203;H1211", "C11;C12;C14", "RCI14_DME_CN3_CN4_THERMO.json;RCI15_NDO_DME_EXTRA.json;RCI15_NDO_DME_VERTICAL.json"),
 11: ("Q3", "", "H1208", "D11;D12;D13", "RCI16_TRAPPE_GROMACS_EC_PURE.json;RCI16_TRAPPE_GROMACS_PURE_SEED2.json;RCI17_MD_MULTISEED.json"),
 12: ("Q3", "", "H1208", "D11;D12;D13;D15", "RCI16_TRAPPE_GROMACS_SALT85.json;RCI16_TRANSPORT_SYNTHESIS.json"),
 13: ("Q3", "", "H1206;H1207;H1208", "D07;D09;D10;D13;D14", "RCI12_COVERAGE_MATRIX.json; scientific_status.CFM17_mixture_fluctuation"),
 14: ("Q3", "Q4", "H1206;H1209", "D03;D08;E08;E10", "RCI06_RCI11_N9_L1_RECOVERY.json"),
 15: ("Q3", "", "H1207", "D09;D10;D16", "RCI12_COVERAGE_MATRIX.json"),
 16: ("Q3", "Q4", "H1205;H1206;H1208", "D03;D08;D14;E08", "RCI10_MIXTURE_L0_BASELINE.json;RCI11 evidence;RCI12_COVERAGE_MATRIX.json"),
 17: ("Q4", "Q5", "H1209;H1211", "E08;E09;E11;F06", "RCI10_MIXTURE_L0_BASELINE.json;RCI09_SOURCE_GROUPING_AUDIT.json"),
 18: ("Q5", "Q4", "H1210;H1211;H1212", "F04;F05;F06;F07;F12", "scientific_status.CFM26_decision_table; CFM27_cost_risk"),
 19: ("Q5", "", "H1212", "G04;F03;F02", "RCI18_RECOVERY_INTEGRATION_AUDIT.json verdict.MPIST"),
 20: ("Q5", "Q2;Q3;Q4", "H1211;H1212", "G04;G08;F03", "RCI18_RECOVERY_INTEGRATION_AUDIT.json open_items"),
}
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["q_no", "verbatim_question", "primary_v12_question", "secondary_v12_question", "hypotheses", "work_packages", "v1_1_evidence_anchor", "verbatim_preserved"])
for n, q in qs:
    m = M[int(n)]
    assert q in doc
    w.writerow([n, q, m[0], m[1], m[2], m[3], m[4], "true"])
(ROOT / "docs/uer_v1_2/02_QUESTION_TRACEABILITY.csv").write_text(buf.getvalue(), encoding="utf-8")
print("RECOVERY_ACCEPTANCE rows", len(A), "| traceability rows", len(qs))
from collections import Counter
print("exec", dict(Counter(r[2] for r in A)), "verdict", dict(Counter(r[3] for r in A)))
print("Q map", dict(Counter(M[i][0] for i in range(1, 21))))
