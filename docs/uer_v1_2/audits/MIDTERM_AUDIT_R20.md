# UER v1.2 — BOUNDARY 中期综合审计 #2（Round 20 / 120）

生成时间：2026-12-26T17:23:40+08:00；脚本 `scripts/uer_v1_2/audit/midterm_audit_r20.py`；零新增算力。

## 1. 机器检查：21/21 通过

| 检查 | 结果 |
|---|---|
| wp_total_80 | PASS |
| wp_status_counts_match_state | PASS |
| wp_counts_consistent_with_state_total | PASS |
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
| preregistration_frozen_and_9_file_hashes_still_valid | PASS |
| negative_results_items_contiguous_from_1 | PASS |
| n_tests_defined_at_least_31 | PASS |
| first_batch_26_wps_no_NOT_STARTED | PASS |
| first_batch_counts_recorded | PASS |
| negative_results_items_at_least_33 | PASS |
| overall_conclusion_unchanged | PASS |

- v1.2 HEAD `a3828e3f`（工作树有本轮未提交改动，且全部位于 v1.2 目录内）；v1.1 HEAD `bce3ae5d`（工作树干净）。
- v1.1 冻结证据：242 个文件逐个 sha256 与冻结清单比对，变更 0、缺失 0；清单摘要与冻结时一致。
- v1.2 注册资产 96 个（除本次审计自身输出外全部存在且 sha256 一致）；v1.2 新增 core-h = 0.0。
- 预注册冻结记录：FROZEN，9 个文件哈希仍全部有效；12 条假说仍全为 PROPOSED。

## 2. 工作包状态

总计 80：{'DONE': 24, 'PARTIAL': 11, 'NOT_STARTED': 45}

首批 26 个 WP：{'DONE': 19, 'PARTIAL': 7}

| 首批 WP | 状态 |
|---|---|
| V12-A01 | DONE |
| V12-A02 | DONE |
| V12-A03 | DONE |
| V12-A04 | DONE |
| V12-A05 | DONE |
| V12-A06 | DONE |
| V12-A07 | DONE |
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

## 3. Round 10 审计以来的新进展（10 轮）
- E10 grouped generalisation: LOCO (34 components) robust for L0b linear (R2 0.49-0.51) but LOFO/stratum-out collapse (R2 -1.6 to -8.6) and removing the 4 formamide-containing pairs drops L0b ridge R2 0.4793->0.1768, EN 0.4890->0.1795; removing the largest-residual component (8 pairs) gives 0.1631/0.0718; L0a models and SVR degrade less -> GATE-4 'no decisive reversal on removing a key single component' not met.
- A07 preregistration FROZEN (goal round 12): 9 rule-bearing files hashed in PREREGISTRATION_FREEZE.json, hypotheses remain PROPOSED; all prior analyses exploratory.
- E13 worst-family/stratum: worst family sulfone (n=2) MAE 3.80-8.77; worst stratum water (n=3) 3.76-5.41; amide-primary 5 pairs mean baseline MAE 0.2032 beats all fitted models (EN 1.6777) -> models can be worse than the mean baseline on a family; best model differs by family.
- E13 nested CV + fold redraw (rounds 7-8): inner MAE selection erases a-priori L0b ridge/EN advantage (0.4793/0.4890 -> 0.2951/0.3184), only Huber keeps L0b R2 0.4775; 20 grouped redraws: elasticnet>mean baseline 20/20, SVR>ridge 0/20 -> graph5 ranking stable, LOSO reversal is a split-type effect.
- E07 RDKit structure representations (rounds 9-10): resolved 17 missing SMILES via PubChem -> 73/73 solvents, 119/119 pairs; coverage-bias test confirmed (L0b ridge_a1 R2 back to 0.4793 from 0.0023 on the 86-pair subset); structure-only models best graph5 R2 0.1677 (RDKit-desc ET), LOSO best 0.5359 (Morgan ridge_a10) vs L0b 0.4890/0.6380 -> no gain over L0b.
- F02/F03 follow-up (round 14): R(0.5)=1.202813060811328=L/(12 sqrt3) (diff 3.9e-13), argmin m=0.5; ranking LP demo extremes consistent with stored witnesses; F03 AMBIGUOUS flag RESOLVED as consistent (intermediate feasible hit witness exists) -> earlier flag was a false alarm.
- G01->G02 prep (round 15): NMA+DMA external dataset frozen (130 rows; endmember diff 0.0; DOI new, DMA component overlap; RK K=2 A0 -128.19->-42.92, RMSE mean 0.3521 vs zero baseline 14.8971; licence not cleared; retrospective only; molar volumes missing -> BLOCKER B004).
- E08 block ablation + controls (rounds 16-17): classical descriptors, hbond-pair descriptors and stratum beat permutation p95; GFN2/ORCA blocks indistinguishable from dimension-matched noise/permutation; missing-indicator control (16 flags) R2 0.4412 ~ stratum -> missingness pattern informative; GFN2 complete only 9/119 pairs, ORCA 27/119 -> electronic descriptor value cannot be cleanly tested at current coverage.
- E14 Q4 product bundle (rounds 18-19): 137-row model registry, 1666-row OOF predictions (reproduce E02/E04 exactly), block ablation 57 rows, model x information interaction 70 rows (rank reversal), grouped generalisation 60 rows, cost-accuracy frontier 12 rows (all actual points 0 new core-h; D03 scenarios 31.5/63/126 core-h are planning ceilings not quotes, accuracy unknown), learning curves 50 rows: L0a saturates early; L0b advantage needs ~57+ training pairs; at ~19 pairs L0b huber collapses to R2 -1.4272.

## 4. 中期科学判断（诚实版）

**已经建立的：**
- v1.1 RECOVERY evidence frozen and unchanged (242 files sha256 verified twice, rounds 10 and 20); v1.2 work is additive in a separate worktree/branch; zero new quantum compute used (0.0 core-h).
- Within the 119-pair design06 panel under the pre-registered graph5 folds: classical pure-component descriptors + H-bond/composition pair descriptors + stratum dummies carry real signal (above permutation); L0b linear/sparse models reach R2 0.46-0.49 (fixed a-priori hyperparameters) but this is sensitive to nested hyperparameter selection, to family/stratum extrapolation, to removing formamide pairs or the largest-residual component, and to training size (needs ~57+ pairs).
- Rankings reverse under LOSO (SVR/GP best); 20 grouped redraws show graph5-type ranking is stable -> split type dominates.
- Structure-only representations and single-point electronic descriptor blocks do not show gain over L0 classical descriptors in the tested settings, but electronic-block conclusions are confounded by 59-92% missingness and missingness pattern informativeness.
- External NMA+DMA ThermoML source is frozen with dictionary and duplicate audit; non-ideality strongly negative, magnitude decreasing with T, well described by Redlich-Kister K=2 (RMSE 0.35 vs zero baseline 14.90); not blind, licence not cleared, no molar volumes -> no model-level external evaluation yet.

**尚未建立的：**
- No Gate beyond GATE-0 PARTIAL is passed; GATE-1..9 NOT_TESTED.
- No multiscale independent information gain (NOT_ESTABLISHED); MPIST NOT_IDENTIFIABLE; overall NOT_ACCEPTED.
- No prospective prediction frozen (C12), no relaxation path/barrier (C08/C09), no blind external test (G02), no new L1/L2/L3 data (D04-D10 not started), no wet-lab (G03), no cost-accuracy trade-off measurement (only zero-cost points).
- The 12 hypotheses remain PROPOSED; no confirmatory test has been run; preregistration is frozen for future confirmatory work only.

**资源**：v1.2 used 0 new core-h in 19 completed goal rounds; the 50/200/500 core-h figures and the 31.5/63/126 core-h D03 scenarios are planning ceilings only, not quotes or authorization; no HPC job was submitted.

**下一批最有价值动作**：
- G02: find independent density/molar-volume source for NMA/DMA or pre-register an eps-only reduced model, then a clearly labelled RETROSPECTIVE external evaluation
- E13 remaining: failure rate / coverage / cost under frozen thresholds
- E08 remaining: nested increment, provenance flags; electronic descriptor coverage is a compute blocker (not authorized)
- Draft the final report / update 11_SCIENTIFIC_CONCLUSIONS with post-round-10 findings; keep NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE

## 5. 产物清单

- 文档（docs/uer_v1_2）：00_MASTER_PLAN.md, 01_BASELINE_AUDIT.md, 03_HYPOTHESIS_REGISTER.md, 04_PREREGISTRATION.md, 05_STATISTICAL_ANALYSIS_PLAN.md, 06_RESOURCE_BUDGET.md, 07_DATA_PROVENANCE.md, 08_METHODS.md, 09_NEGATIVE_RESULTS.md, 10_FIRST_BATCH_FINDINGS.md, 11_SCIENTIFIC_CONCLUSIONS.md, 12_NOVELTY_ASSESSMENT.md, 13_REPRODUCIBILITY.md, 14_FINAL_REPORT.md, 15_NEXT_RESEARCH.md, audits/BASELINE_DELTA_AUDIT.md, audits/MIDTERM_AUDIT_R10.md, audits/MIDTERM_AUDIT_R20.md
- 负结果条目：37 条（1–37）；测试函数：37 个；脚本 37 个。
