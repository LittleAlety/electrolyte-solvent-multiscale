# RCI07 — 纯液体面板与二元混合物面板的彻底分离（RECOVERY & INTEGRATION，2026-12-23）

本文件纠正 CONFIRMATION 阶段 CFM21/CFM23–25 的**研究目标偏移**：它们用"100 个纯液体的静态介电常数"面板替代了历史"二元混合物介电非理想性"面板。两个研究都成立，但必须分开命名、分开引用、分开评价。

## 1. 三个面板（互不替代）

| 面板 | 文件/位置 | 样本 | 目标 | 主要用途 |
|---|---|---|---|---|
| **A. 纯液体静态介电面板（冻结 100 体系）** | `06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv` | 100 个纯溶剂 | `eps_mean` / `log10(eps_mean)` | CFM21 的 L0 结构描述符基线；CFM23–25 旧的 L3 覆盖 6/100 |
| **B. design06 二元混合物面板（历史 118/119/124 体系）** | `outputs/design06/data/points.csv.gz`（5190 点）、`curves.csv`（368 曲线）、`folds/main_folds.csv` | 124 对（37 DOI、36 个 pair–DOI 图分量）；非 external 119 对；**BR02 训练口径 118 对（n≥8）** | 点级 `dev = eps_meas − (phi_meas·eps_a + (1−phi_meas)·eps_b)`；对级 `dev_mean = mean(|dev|)` | 历史二元混合物介电非理想性研究：CFM19/20/22 的恢复对象；RCI04/RCI10/RCI11/RCI12；BR02 的冻结 L0 训练集 |
| **C. BR02 独立实验数据集（正丙醇–甲酰胺）** | `08_evidence/07_分子间相互作用/U11_BR02_PROPANOL_FORMAMIDE*` | 1 个二元对，11 组成 × 3 温度（33 个 ε 点）；11 个 V^E 点（293.15 K） | 静态 ε；V^E | 独立外部回顾性验证（DOI 10.18596/jotcsa.1349140，不在 design06） |
| D. MD 纯溶剂汇总（L3 数据） | `07_runs/07_液相MD/u11_dipole/U11_D04_*_600ps_decomp.json` 等 | 7 个纯溶剂（DMSO、DMF、乙腈、甲醇、乙醇、乙二醇、甲酰胺） | MD ε / Kirkwood g / cross term | CFM15/16/17/18；不是 E 面板的实测 L4 |

**关键事实**：A 与 B 的目标、样本、特征和问题都不同。A 的"100 纯液体"不能被当作 B 的"118 二元混合物"的替代；B 也不能被说成"没有数据"。

## 2. 对旧结论的作用域更正

1. **CFM21（L0 基准）**：结果（Ridge LOO-family R² −1.745；ExtraTrees +0.329/+0.347；目标 `log10(eps_mean)`）**只对面板 A 有效**，不是二元混合物非理想性的 L0 基准。CFM21 的"leave-one-DOI-out"实际是**dominant-DOI-grouped**验证：100 个分子中 43 个有来自 >1 DOI 的观测，43 个测试分子仍可通过非主导 DOI 与训练集共享来源（RCI09）。面板 B 的 L0 混合物基线见 RCI10。
2. **CFM22（L1）**："历史 n=9 L1 标签表缺失、ΔR² 不可估"**不成立**：n=9 特征与标签实际存在于 `U11_C10_SYNERGY_VS_NONIDEALITY.csv`（10 行，排除 1 个 saddle 得 9 对），并有 `U11_H01_*` 全套审计。CFM22 的"当前快照中该混合标签表不存在"是检索失败。恢复与复验见 RCI06/RCI11。
3. **CFM23–25（L2/L3/L4 信息价值）**：`NOT_ESTIMABLE` 结论**只对面板 A（纯液体 100 体系）成立**：L2 的 4 个二元对三元体特征不是逐体系特征；L3 只有 6/100 在面板且 MD NOT_CONVERGED；L4 面板无混合物目标。**不能据此说"混合物面板 L1–L4 不可估"**。在恢复的面板 B 上：L1 覆盖 9/124 对、L2 4/124、L3 6/124（两端点都在 7 溶剂 MD 集）、L4 124/124（目标本身）；L1∩L2∩L3∩L4 共同样本仅 **2 对**（dmf+formamide、ethylene_glycol+formamide）→ 增量价值仍 NOT_ESTIMABLE，但原因是共同样本太小，不是"无数据"。见 RCI12。
4. **CFM19（V^E）**："指定 DOI 不在本地 ThermoML 归档、数值被剥离 → V^E NOT_ESTIMABLE"**忽略了已登记的 BR02 资产**：同一 DOI 10.18596/jotcsa.1349140 的原文表格已被转录并登记为 `U11_BR02_PROPANOL_FORMAMIDE_{EPS,DERIVED}.csv`。V^E 可估：11 个组成（293.15 K），Table 4 最小 −2.99 cm³/mol，密度派生最小 −4.733 cm³/mol，二者最大差 1.801 cm³/mol（数据质量警示）。见 RCI05。
5. **CFM20（独立数据）**："未恢复独立实验介电数据"**不成立**：BR02 独立数据集已存在（正丙醇–甲酰胺，33 个 ε 点、11 个 V^E 点，DOI 与 pair 均不在 design06）；冻结 L0 模型已对它做过回顾性外部检查（详见 RCI05）。但只有 1 个体系、且为回顾性（非盲测），不能夸大为广泛外部验证。
6. **CFM27 / 阶段总结 / FAQ**：相关"NOT_ESTIMABLE / NOT_RECOVERED"表述已按本文件更新。

## 3. 计数口径（design06）

- **124**：面板 B 的全部二元对（含 5 个 external pair）。
- **119**：非 external pair（124 − 5 external）；这 119 对全部有可用 `dev_mean`；5 个 external pair 的 `eps_meas/phi` 缺失（无 `dev_mean`），属于外部曲线/任务，不进入 RCI10 的对级基线（RCI10 n=119）。
- **118**：`U11_BR02_FROZEN_L0_MODELS.json` 的训练子集口径——对全部 design06 点 dropna 后，按 pair 聚合、保留点数 n≥8 的对（`br02_frozen_l0_models.py` 中 `g = g[g.n >= 8]`）。RCI04 复算得到 118 对。
- **124/119/118 不矛盾**，只是分母口径不同。详见 `RCI04_DESIGN06_PAIR_PANEL.csv` 与 `RCI04_DESIGN06_PANEL_RECOVERY.json`。

## 4. 面板 C（BR02）与 E01 候选

BR02 是已获得、已登记、可复算的独立数据集（元数据 + 数值表）。`U11_E01_INDEPENDENT_SOURCE_CANDIDATES.md` 中列出的另外 5 个候选（2022–2024 年二元体系研究）仍未取得数值，继续记为候选、不进入任何分析。BR02 的 ε 不确定度约 3%（厂商），V^E 的 Table 4 与密度派生值存在系统差（最大 1.801 cm³/mol），使用时必须同时报告这两个质量限制。
