# CFM22 — L1 家族依赖性确认（当前可执行部分 + 诚实缺口）

## 可执行部分：真实二体相互作用特征表（来自既有 168 个 dimer/trimer ORCA 作业）
脚本 `cfm22_pair_features.py` → `docs/L1_PAIR_ENERGY_TABLE.csv`、`08_evidence/.../CFM22_L1_PAIR_FEATURES.json`。
- 目录中 179 个 dimer/tri/monomer 目录；**有能量可解析的 175 个**（monomer 10、dimer 21 含可用单体配对）；`dE = E(AB) − E(A) − E(B)`（kcal/mol，r²SCAN-3c 层级既有结果）。
- **甲酰胺参与的异二聚体结合更强**：dE 中位数 **−10.411 kcal/mol**（n=5，范围 −14.765…−7.720）vs 非甲酰胺 **−7.358 kcal/mol**（n=16，范围 −11.760…−3.849）。
- **协同代理量**（synergy_proxy = dE_AB − ½(dE_AA + dE_BB)，仅对同二聚体参考齐全的配对计算）：甲酰胺参与中位数 **+0.935**（n=4，最大 +3.995）vs 非甲酰胺 **+0.180**（n=7，范围 −1.827…+0.867）。→ 甲酰胺相关配对在**特征空间**确实表现出更大的非加和性。
- **样本量极小（n=4 vs n=7），仅特征层面，不能推断统计显著性。**

## 诚实缺口：L1 的 ΔR² 增益**不可估计（NOT_ESTIMABLE）**
- 历史上 n=9 探索性结果（ΔR²=+0.485，名义置换 p=0.0055，bootstrap 95% CI [−0.126,0.901]；删除甲酰胺后 ΔR²=−0.192）**依赖 9 个二元混合物的 dev_mean 标签表**。当前工作区快照中该混合标签表**不存在**（已检索 06_data、07_runs/00_作业索引/ML、08_evidence、ML worktree data；仅找到 `U11_P1_L1_NEWPAIR.json` 的单条新配对记录 n-propanol+formamide）。
- 因此 **不能复现也不能反驳 ΔR² 的甲酰胺依赖**；`CFM22_L1_PAIR_FEATURES.json` 明确记录 `NOT_ESTIMABLE` 及解锁条件（恢复混合标签表或从原始 DOE 来源重算 dev_mean）。
- 该缺口如实报告，不用特征空间的协同代理量替代模型增益。
