# RCI17 — MD 历史输出被误覆盖事故记录与恢复说明（2026-12-23）

**结论先行**：在为本轮（RECOVERY round 4）探索 RCI17 多种子 MD 成本时，`scripts/uer_v1.1/md_dipole_decomposition.py` 被直接运行做计时基准；该脚本把输出固定写到 `07_runs/07_液相MD/u11_dipole/U11_D04_<solvent>_dipole_decomp.json`，**覆盖了历史甲醇 216 分子 / 30 ps 平衡 + 200 ps 生产的文件**。已根据已登记证据重建该文件的派生量；**丢失的 5 个原始字段置为 null（不编造）**；覆盖时产生的 64 分子 / 10 ps 基准输出**无效、已丢弃**。已给脚本加 `--tag` 防护，历史文件不会被再次覆盖。**未影响任何已登记证据、台账或结论**（CFM16 甲醇行重跑后数值不变）。

## 1. 事故经过

- 时间：2026-12-23 ~16:01 CST（本地）。
- 操作：为估算 RCI17 多种子 MD 的 CPU 成本，运行了
  `md_dipole_decomposition.py --solvent methanol --n-mol 64 --equil-ps 2 --prod-ps 10 --seed 991 --platform CPU`
  以及一次 `--platform OpenCL --seed 991` 的对比测试。
- 问题：脚本的 `OUT` 固定为 `07_runs/07_液相MD/u11_dipole/`，输出文件名固定为 `U11_D04_<solvent>_dipole_decomp.json`，**不含 seed / n_mol / 时长 / tag**，因此两次运行都写到了同一路径 `U11_D04_methanol_dipole_decomp.json`。
- 被覆盖的文件：历史 **216 分子甲醇、30 ps 平衡 + 200 ps 生产、10000 采样** 的偶极分解结果（`n_molecules 216, equil_ps 30.0, prod_ps 200.0, n_samples 10000, box_edge_nm 2.439, kirkwood_g 2.946, block_se 0.533, epsilon_same_run 15.213, cross_over_total 0.6606004705486984`）。它是 **CFM15 `PURE_MD_CONVERGENCE` 的 `run_length_sensitivity.methanol`** 以及 **CFM16 误差分解** 的数据源之一。

## 2. 恢复来源与恢复字段

- 来源（均为已登记证据，互相一致）：
  - `08_evidence/07_分子间相互作用/CFM15_PURE_MD_CONVERGENCE.json` → `run_length_sensitivity.methanol` / rows 中 run `U11_D04_methanol_dipole_decomp`；
  - `07_runs/07_液相MD/u11_dipole/U11_D04_METHANOL_LENGTH_CONVERGENCE.json`；
  - `U11_L3_GK_LEDGER.json`、`U11_STATUS_SNAPSHOT.json`（kirkwood_g 2.946、g_se 0.533、eps_md_same_run 15.213、prod_ps 200、n_molecules 216）。
- 已恢复：
  | 字段 | 值 |
  |---|---|
  | n_molecules | 216 |
  | equil_ps / prod_ps | 30.0 / 200.0 |
  | n_samples | 10000 |
  | box_edge_nm | 2.439 |
  | kirkwood_g | 2.946 |
  | kirkwood_g_block_se | 0.533 |
  | epsilon_same_run | 15.213 |
  | cross_over_total | 0.6606004705486984 |
- **丢失并置 null（不可恢复的原始量）**：`self_term_sum_mu2`、`cross_term`、`total_M2`、`mean_mu2_per_molecule`、`timing_s`。文件内新增 `provenance_RCI17_RECOVERY` 块，说明事故、恢复来源、丢失字段与无效输出。
- 被覆盖时写下的基准结果（64 分子、10 ps 生产、seed 991、eps 2.832、g 2.364）**无效**，仅留在会话日志，不进入任何证据或结论。

## 3. 验证

- 重跑 `scripts/uer_v1.1/cfm16_forcefield_error_decomposition.py` 后，CFM16 的甲醇 `run_length_sensitivity` 行保持：`eps_short 15.213`, `g_short 2.946`, `g_short_se 0.533`, `eps_600ps 14.81`, `g_600ps 2.513`, `eps_change_short_to_600ps_pct -2.65`。
- 该文件位于 `07_runs/`（不入 git），重建副本只在本地磁盘；已登记证据（CFM15/CFM16 JSON）本身未被修改结论。`register_v11_assets.py` 会在提交前刷新所有登记资产 SHA256。

## 4. 防护（已落盘）

- `md_dipole_decomposition.py` 新增 `--tag`：设置后输出 `U11_D04_<solvent>_<tag>_dipole_decomp.json`，并在文件内记录 `tag` 与运行参数（`model` 块）；**不设置 `--tag` 时仍写历史文件名**（保持向后兼容，但 RCI17 及以后的一切新运行必须带 `--tag`）。
- 同时修复：CPU/OpenCL 上报 `Switching distance must satisfy 0 <= r_switch < r_cutoff` 的问题（PME 时 `setSwitchingDistance(cut*0.9)`）；`OPENMM_CPU_THREADS` 通过 CPU 平台 `Threads` 属性生效。
- 教训：任何会写固定文件名的历史脚本，在基准测试/新实验前必须确认输出路径不含受保护的历史文件；新运行一律用带 tag/seed 的独立文件名。

## 5. 对结论的影响

- **无结论性影响**：CFM15 的 NOT_CONVERGED、CFM16 的采样与偏差同量级判断均基于已登记证据，未变。
- 但该事故本身作为数据完整性问题记录在 `RESEARCH_STATE.corrigenda` 与 RCI18 审计 §5，供后续审计追溯。
