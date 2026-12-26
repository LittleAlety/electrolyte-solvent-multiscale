# UER v1.2 — BOUNDARY 中期综合审计（Round 10 / 120）

生成时间：2026-12-26T15:51:15+08:00；脚本 `scripts/uer_v1_2/audit/midterm_audit_r10.py`；零新增算力。

## 1. 机器检查：17/17 通过

| 检查 | 结果 |
|---|---|
| wp_total_80 | PASS |
| wp_status_counts_match_state | PASS |
| all_registered_v12_assets_except_own_audit_outputs_exist_and_hash_match | PASS |
| n_v12_assets_registered | PASS |
| v1_1_evidence_manifest_242_files_unchanged | PASS |
| n_v1_1_evidence_files_checked | PASS |
| v1_1_manifest_digest_equals_freeze_digest | PASS |
| v1_1_worktree_head_unchanged_bce3ae5d | PASS |
| v1_1_worktree_clean | PASS |
| v1_2_uncommitted_changes_only_inside_v12_areas | PASS |
| v1_2_new_core_hours_zero | PASS |
| hypotheses_12_all_PROPOSED | PASS |
| gates_10_gate0_partial_rest_not_tested | PASS |
| negative_results_items_1_to_25_present | PASS |
| n_tests_defined_at_least_22 | PASS |
| first_batch_26_wps_no_NOT_STARTED | PASS |
| overall_conclusion_unchanged | PASS |

- v1.2 HEAD `e0f3dfa1`（工作树有本轮未提交改动，且全部位于 docs/uer_v1_2、outputs/uer_v1_2、registry/uer_v1_2、scripts/uer_v1_2、tests/uer_v1_2 内）；v1.1 HEAD `bce3ae5d`（工作树干净）。
- v1.1 冻结证据：242 个文件逐个 sha256 与冻结清单比对，变更 0、缺失 0；清单摘要与冻结时一致。
- v1.2 注册资产 60 个全部存在且 sha256 一致；v1.2 新增 core-h = 0.0。

## 2. 工作包状态

总计 80：{'DONE': 20, 'IN_PROGRESS': 3, 'PARTIAL': 8, 'NOT_STARTED': 49}

| 首批 26 个 WP | 状态 |
|---|---|
| V12-A01 | DONE |
| V12-A02 | DONE |
| V12-A03 | DONE |
| V12-A04 | IN_PROGRESS |
| V12-A05 | IN_PROGRESS |
| V12-A06 | DONE |
| V12-A07 | IN_PROGRESS |
| V12-A08 | DONE |
| V12-B01 | DONE |
| V12-B02 | PARTIAL |
| V12-B03 | DONE |
| V12-B04 | DONE |
| V12-C01 | PARTIAL |
| V12-C02 | DONE |
| V12-C03 | DONE |
| V12-C04 | DONE |
| V12-D01 | DONE |
| V12-D02 | PARTIAL |
| V12-D03 | DONE |
| V12-E01 | PARTIAL |
| V12-E02 | PARTIAL |
| V12-E03 | DONE |
| V12-F01 | DONE |
| V12-F02 | PARTIAL |
| V12-F03 | DONE |
| V12-G01 | PARTIAL |

首批计数：{'DONE': 16, 'IN_PROGRESS': 3, 'PARTIAL': 7}

## 3. 中期科学判断（诚实版）

**已经建立的：**
- v1.1 RECOVERY evidence is frozen and unchanged (242 files sha256 verified); v1.2 work is additive in a separate worktree/branch; zero new quantum compute used.
- C02 four-point cycle closes for EC2 trans/cis and DME CN=4/CN=3 at wB97X; DME CN=4 vertical EA is negative (-0.0408 eV) with adiabatic EA carried by lambda0 (0.6423 eV).
- C04: trans EC2 radical coordination is method-dependent (wB97X CN=3 with third Li-O 2.053 A vs r2SCAN CN=2), ligand-centred trans radical has one elongated C=O (1.278 A) and asymmetric ring C-O.
- E03-E07/E13: linear/sparse models on L0b beat kernel/tree/spline and structure-only representations under graph5-type grouped splits; ranking reverses under LOSO; inner MAE selection erases the a-priori L0b ridge/elasticnet advantage; cluster bootstrap over 34 components shows no statistically distinguishable delta-MAE vs mean baseline; structure-only representations stay below L0b on the full 119-pair panel.
- G01: two NIST ThermoML files retrieved and parsed; 10.1021/je9002515 (NMA+DMA) is a new external source with strongly negative deviations (mean -14.8971, all negative, 90 interior points); the other file is already in design06 and cross-validates the parser exactly (48/48, 54/54, max diff 0.0).
- F02: independent numpy check confirms the classical Lipschitz midpoint geometry (1/(12 sqrt3)); F03 flags that the SAME_OBS_DIFFERENT_DECISIONS row cannot be re-derived from the CSV alone.

**尚未建立的：**
- No Gate beyond GATE-0 PARTIAL is passed; GATE-1..9 NOT_TESTED.
- No multiscale independent information gain (NOT_ESTABLISHED); MPIST NOT_IDENTIFIABLE; overall NOT_ACCEPTED.
- No prospective prediction frozen yet (C12), no relaxation path/barrier (C08/C09), no external blind test (G02), no new L1/L2/L3 data (D04-D10 not started), no wet-lab (G03).
- The 12 hypotheses remain PROPOSED; no confirmatory test has been run; preregistration thresholds are not yet frozen (A07 IN_PROGRESS).

**资源**：v1.2 used 0 new core-h so far; the 50/200/500 core-h figures are planning ceilings only and no HPC job was submitted.

**下一批最有价值动作**：
- freeze A07 preregistration (thresholds already drafted with A06 power input)
- G01: licence review + freeze NMA+DMA as external test set + fetch 2-3 more ThermoML sources
- E13 remaining: worst-family / failure-rate / coverage / cost
- F02: extend independent check to LP ranking and R(m)
- E08: structure + L0b block ablation

## 4. 产物清单

- 文档（docs/uer_v1_2/*.md）：00_MASTER_PLAN.md, 01_BASELINE_AUDIT.md, 03_HYPOTHESIS_REGISTER.md, 04_PREREGISTRATION.md, 05_STATISTICAL_ANALYSIS_PLAN.md, 06_RESOURCE_BUDGET.md, 07_DATA_PROVENANCE.md, 08_METHODS.md, 09_NEGATIVE_RESULTS.md, 10_FIRST_BATCH_FINDINGS.md, 11_SCIENTIFIC_CONCLUSIONS.md, 13_REPRODUCIBILITY.md, 15_NEXT_RESEARCH.md, audits/BASELINE_DELTA_AUDIT.md, audits/MIDTERM_AUDIT_R10.md
- 负结果条目：25 条（1–25）；测试函数：23 个（pytest 22 passed，见本轮测试输出）。
- 脚本 23 个：a01_baseline_freeze.py, a02_a03_acceptance_traceability.py, a04_a05_lineage_leakage.py, b01_b04_method_boundary.py, build_wp_register.py, midterm_audit_r10.py, run_guard.py, d01_d02_pair_master_endpoints.py, g01_fetch_thermoml.py, g01_source_candidates.py, g01_thermoml_analysis.py, e01_e03_baselines.py, e04_e07_e13_model_families.py, e07_full119_rdkit.py, e07_rdkit_representations.py, e13_nested_cv_fold_variance.py, c01_state_table.py, c02_four_point_cycle.py, c03_c04_atlas.py, build_v12_docs.py, a06_power_simulation.py, d03_candidate_pool.py, f01_f03_design08_review.py
