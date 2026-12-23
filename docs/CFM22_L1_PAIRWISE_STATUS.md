# CFM22 — L1 家族依赖性确认（当前可执行部分 + 诚实缺口）

## 可执行部分：真实二体相互作用特征表（来自既有 168 个 dimer/trimer ORCA 作业）
脚本 `cfm22_pair_features.py` → `docs/L1_PAIR_ENERGY_TABLE.csv`、`08_evidence/.../CFM22_L1_PAIR_FEATURES.json`。
- 目录中 179 个 dimer/tri/monomer 目录；**有能量可解析的 175 个**（monomer 10、dimer 21 含可用单体配对）；`dE = E(AB) − E(A) − E(B)`（kcal/mol，r²SCAN-3c 层级既有结果）。
- **甲酰胺参与的异二聚体结合更强**：dE 中位数 **−10.411 kcal/mol**（n=5，范围 −14.765…−7.720）vs 非甲酰胺 **−7.358 kcal/mol**（n=16，范围 −11.760…−3.849）。
- **协同代理量**（synergy_proxy = dE_AB − ½(dE_AA + dE_BB)，仅对同二聚体参考齐全的配对计算）：甲酰胺参与中位数 **+0.935**（n=4，最大 +3.995）vs 非甲酰胺 **+0.180**（n=7，范围 −1.827…+0.867）。→ 甲酰胺相关配对在**特征空间**确实表现出更大的非加和性。
- **样本量极小（n=4 vs n=7），仅特征层面，不能推断统计显著性。**

## RCI06/RCI11 更正（2026-12-23）：历史 n=9 特征与标签已恢复，ΔR² 可复现但仅为探索性
- **原"标签表不存在"结论作废**：n=9 表就在 `08_evidence/07_分子间相互作用/U11_C10_SYNERGY_VS_NONIDEALITY.csv`（10 行；排除 1 个 saddle 行 `ethanol+formamide` 后余 9 个 verified_minimum 对），并配有 `U11_H01_INFO_GAIN.json`、`_SENSITIVITY.json`、`_BOOTSTRAP.json`、`_JACKKNIFE.json`、`_EXCHANGEABILITY_AUDIT.json`。恢复表见 `docs/RCI06_N9_L1_TABLE.csv`。
- **复现**：LOO R²（L0：eps_lo, eps_hi）= **0.2107**；L0+|DE_ex| = **0.6959**；ΔR² = **0.4852**（2000 次置换 p=0.0075；历史报告 p=0.0055，因置换随机数实现略有差异）；与历史 H01 完全一致到 4 位小数。
- **共享溶剂分组复验（RCI11）**：9 对共享 7 个溶剂、构成 **2 个连通分量**（dmso+water 孤立；其余 8 对通过 dmf/乙醇胺/乙二醇/甲酰胺/乙醇相连；dmf、乙醇胺度数 4，甲酰胺度数 3）。Leave-one-solvent-out 分组预测：L0 R² 0.4049 → L0+L1 R² 0.8097（ΔR² +0.4048，MAE 2.253→1.436）；但删除不同溶剂会使 LOO ΔR² 在 **−0.192（删甲酰胺）到 +0.864（删乙醇胺）** 间变化，bootstrap 95% CI [−0.126, 0.901] 含 0。
- **结论**：ΔR² 的 LOO 数值可复现，但**不是来源独立的确认**；9 对抽样高度共享溶剂，只能作为探索性证据（EXPLORATORY_POSITIVE_ON_LOO_ONLY）。原 CFM22 的"NOT_ESTIMABLE"应改为"可复现但非独立确认"；真正的独立确认需要更多不共享溶剂的二元对。

## 原表述（已更正）：L1 的 ΔR² 增益**不可估计（NOT_ESTIMABLE）**
- 历史上 n=9 探索性结果（ΔR²=+0.485，名义置换 p=0.0055，bootstrap 95% CI [−0.126,0.901]；删除甲酰胺后 ΔR²=−0.192）**依赖 9 个二元混合物的 dev_mean 标签表**。当前工作区快照中该混合标签表**不存在**（已检索 06_data、07_runs/00_作业索引/ML、08_evidence、ML worktree data；仅找到 `U11_P1_L1_NEWPAIR.json` 的单条新配对记录 n-propanol+formamide）。
- 因此 **不能复现也不能反驳 ΔR² 的甲酰胺依赖**；`CFM22_L1_PAIR_FEATURES.json` 明确记录 `NOT_ESTIMABLE` 及解锁条件（恢复混合标签表或从原始 DOE 来源重算 dev_mean）。
- 该缺口如实报告，不用特征空间的协同代理量替代模型增益。
