# UER v1.2 — 03 HYPOTHESIS REGISTER（12 条候选假说）

生成时间：2026-12-26T16:03:37+08:00；来源 `registry/uer_v1_2/HYPOTHESIS_STATUS.csv`。

| ID | 假说 | 状态 | 相关 WP | 主检验 |
|---|---|---|---|---|
| H1201 | Single-molecule surrogate sufficiency | PROPOSED | B02,B03,B04,B08 | Spearman/Kendall/top-k/worst-case regret + MAE against higher-level reference; per property and family |
| H1202 | Differential-response failure | PROPOSED | B04,B07,C13 | Error of predicted vs reference response (EA vertical/adibatic, solvation shifts) vs static correlation; design-time predictors |
| H1203 | Configurational dependence of reduced-electron localisation | PROPOSED | C03,C04,C10 | Li Loewdin weight of dominant attachment NDO and real-space VorLi spin; relaxed states; EC2 trans vs cis, DME CN=4..1 |
| H1204 | Relaxation-induced electron redistribution | PROPOSED | C02,C08,C09,C06 | Four-point cycle (EA_vert, EA_ad, lambda0, lambda+), along-path Li weight/spin, root tracking, basis comparison |
| H1205 | Applicability domain of single-molecule information | PROPOSED | B07,D08,E10 | Held-out-family / leave-one-solvent-out error vs design-time descriptors; abstention risk-coverage |
| H1206 | Independent gain of two-body exchange energy | PROPOSED | D07,D08,E08,E10 | Paired out-of-fold error difference (L0 vs L0+L1) with grouped CV; nested increments; permutation/noise controls |
| H1207 | Many-body information necessity | PROPOSED | D09,D10,D16 | Many-body expansion truncation error vs tolerance; independent gain beyond L0+L1 |
| H1208 | Collective correlation and dielectric response | PROPOSED | D12,D13,D14 | Var(M) self/cross decomposition closure; g_K; block/seed variance components |
| H1209 | Model dependence of information gain | PROPOSED | E08,E09,E11 | Block ablation across model families; same-denominator panels; interaction terms |
| H1210 | Physics information vs a few measurements under cost | PROPOSED | F04,F05,F08 | Risk reduction per core-h vs per measurement; cost-decision frontier (scenario analysis for prices) |
| H1211 | Ex-ante identifiable information boundary | PROPOSED | F06,F07 | Risk-coverage curves: release rate, post-release hit rate, false-release rate, worst family |
| H1212 | Unified sufficiency theory | PROPOSED | G04,G06,G07 | Cross-task transfer of dimensionless boundary quantities on frozen independent tests |

说明：状态 `PROPOSED` = 候选假说，尚未检验；`SUPPORTED` / `CONDITIONALLY_SUPPORTED` / `NOT_SUPPORTED` / `NOT_IDENTIFIABLE` 只在预注册主检验完成后填写。允许 H1212 被否定。
