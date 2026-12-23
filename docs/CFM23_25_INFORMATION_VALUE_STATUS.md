# CFM23 / CFM24 / CFM25 — L2 / L3 / L4 增量信息价值：数据覆盖与可辨识性状态

日期：2026-12-22。状态：**NOT_ESTIMABLE（对冻结 100 体系介电面板）**——零新增 ORCA 计算、零模型拟合、零 ΔR²。脚本 `scripts/uer_v1.1/cfm23_25_information_value_status.py`；证据 `08_evidence/07_分子间相互作用/CFM23_25_INFO_VALUE_STATUS.json`（登记 `ASSET-U11-CFM23-25-INFO-VALUE-STATUS`）；覆盖表 `docs/CFM23_25_LEVEL_COVERAGE.csv`；测试 `tests/unified/test_cfm23_25_info_value.py`。

## 1. 定义（先固定，与 `UER_V1_1_INFO_LEVELS.md` 一致）

增量信息价值 `V_k = L(M_{k−1}) − L(M_k)`，其中两个模型必须在**相同测试样本、相同划分、相同模型选择协议**下比较；`η_k = V_k / C_k`。层级：L0 分子结构/单分子；L1 二体相互作用；L2 多体相互作用（三体 E(3)、非加和偶极/极化率）；L3 液体集体行为（偶极交叉关联、Kirkwood g、RDF、MD 介电）；L4 目标混合物实测性质（≥1 个组成）。

目标面板：`06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv`，**100 个纯液体体系**，目标 `eps_mean`（293–303 K 静态介电常数），键为 InChIKey。

## 2. 磁盘上实际存在的特征/数据（脚本实数）

| 层级 | 覆盖 | 与 100 体系面板的交集 | 状态 |
|---|---|---|---|
| L0（结构描述符 + H-bond 块） | 100/100 | 100% | AVAILABLE；CFM21 强基线：ExtraTrees 分组外 R² +0.329/+0.347，线性 Ridge −1.745/−2.643 → L0 跨家族不足 |
| L1（二体 dE） | 16 个真实二聚体 / 21 对（簇模型）；历史 n=9 混合标签表缺失 | 0 个面板体系的逐体系特征 | NOT_ESTIMABLE_FOR_MODEL_GAIN（CFM22） |
| L2（三体） | 24 个母三聚体簇（4 个二元对 × 6 个组成/构象：AAA、AAB、AAB_tw30、AAB_tw60、ABB、BBB）；其中 **16 个优化收敛**、24 个有能量；含片段共 144 个 `tri_*` 目录均有能量并正常终止 | **0 个面板体系的逐体系 L2 特征**；三聚体只涉及 6 个纯溶剂组分（dmso、water、ethanol、formamide、ethylene_glycol、dmf） | NOT_ESTIMABLE_FOR_MODEL_GAIN |
| L3（液体集体行为 / MD） | 7 个纯溶剂有 MD 介电汇总（DMSO、乙腈、DMF、乙醇、乙二醇、甲酰胺、甲醇）；水只有 H-bond 汇总无纯 MD ε；混合物 MD 仅 4 个二元对 6 个组成（DMSO–水 ×0.25/0.50/0.75；DMF–甲酰胺、乙醇–甲酰胺、乙二醇–甲酰胺各 ×0.50） | 7 个纯溶剂中 **6 个在面板**（乙腈不在）：**6/100 = 6%**；且 CFM15 判定 **NOT_CONVERGED**（DMSO 5 seeds ε 32.52–60.59，均值 44.49、sd 10.82，而 block SE 仅 0.17–0.81；固定电荷 ε 系统性偏低） | NOT_ESTIMABLE_FOR_MODEL_GAIN |
| L4（混合物实测） | 冻结面板只有纯液体静态介电，**没有混合物组成目标**；MD 混合物是模拟不是实测；历史混合物实验数据不在冻结面板快照 | 0 | NOT_APPLICABLE_ON_FROZEN_PANEL |

三聚体母簇的 4 个二元对：`dmso–water`、`ethanol–formamide`、`ethylene_glycol–formamide`、`formamide–dmf`。其中 `*_tw30`、`*_tw60` 是扭曲角扫描点（非独立优化收敛），16/24 收敛指其余母簇。三聚体与片段的能量在盘上存在，但**本轮不据此计算 E(3) 或 L2 特征**：它们不是面板体系的逐体系描述符，且把簇模型能量映射为 100 个纯液体的 L2 特征没有定义。

## 3. 结论（含负结果）

1. **V_L2、V_L3、V_L4 对当前冻结 100 体系介电面板均 NOT_ESTIMABLE**。原因不是"信息无价值"，而是**特征覆盖与目标面板不相交**：L2 只有 4 个二元对的簇模型；L3 只有 6/100 个面板体系有（且未收敛的）MD 汇总；L4 面板没有混合物目标。按定义在相同测试样本上比较的前提无法满足，任何 ΔR² 数字都会是跨样本比较的伪结果（与 CFM22 拒绝把 n=9 与 n=118 比较同一原则）。
2. **不拟合任何模型、不报告任何 ΔR²、p 值或 η**。也不把 L3 的 6 个溶剂与 L0 的全面板结果比较来"估计"增量价值。
3. **不能据此排序 L1/L2/L3/L4 的信息价值**；`MPIST` 充分性仍 NOT_IDENTIFIABLE（CFM28），统一理论仍 NOT_ESTABLISHED。
4. 已有的正向/负向线索只作描述性记录：CFM17 显示混合物偶极涨落交叉项随组成显著变化（DMSO–水 x=0.25 AB 份额 0.371 → x=0.75 仅 0.038），说明集体项在物理上不可忽略；CFM15 显示固定电荷 MD 的 ε 系统性偏低且种子离散大。两者都**不构成** L3 增量预测价值的估计。

## 4. 解锁条件（诚实列出）

- **L4**：需要冻结一个含混合物实测介电（指定组成、温度）的目标面板；当前快照没有。
- **L3**：需要 (a) 与目标面板逐体系对齐的收敛 MD 特征（更多种子/更长生产，先解决 CFM15 的 NOT_CONVERGED 与固定电荷偏低），(b) 足够数量的面板体系有该特征（现为 6/100）。
- **L2**：需要为目标定义可计算的 many-body 描述符（例如对每个目标体系/组成定义三体簇），或把目标改成含混合组成的实测性质；当前 24 个三聚体簇只是 4 个二元对的方法学探针。
- 解锁后再按固定协议计算 `V_k` 与 `η_k`，并预先声明模型、划分与不确定性。

## 5. 诚实边界

覆盖计数来自当前磁盘快照（`07_runs/07_液相MD/{u11_dipole,u11_mixture}`、`results/orca_jobs/tri_*`、冻结面板 CSV、identity 表）；RDKit 生成的 InChIKey 用于判定 MD 溶剂是否在面板。未检索付费/外部数据库；未尝试用外部混合物数据拼凑 L4。**本文件是数据可得性与可辨识性结论，不是"集体效应不重要"的证据。**


## RCI07/RCI12 作用域更正（2026-12-23）

- **本文件对 L2/L3/L4 的 NOT_ESTIMABLE 结论只针对纯液体 100 体系面板 A**（`panel_dielectric_static_293_303K_v1.csv`）；它不是对二元混合物面板的结论。此前 CFM21 用纯液体 `log10(eps_mean)` 目标替代历史 design06 二元混合物 `dev_mean` 目标是研究目标偏移，不能互相替代。
- **恢复的 design06 二元混合物面板 B（124 对）**：L0 124/124；L1（|DE_ex|）9/124；L2（三体 E3）4/124；L3（两端点均在 7 个 MD 纯溶剂中）6/124；L4（混合物组成实测目标本身）124/124。**L1∩L2∩L3∩L4 共同样本仅 2 对**（dmf+formamide、ethylene_glycol+formamide）→ 增量信息价值仍 **NOT_ESTIMABLE**，但原因是共同样本太小，而不是"没有混合物数据"。详见 `RCI12_COVERAGE_MATRIX.json` / `.csv` 与 `RCI07_PANEL_SEPARATION.md`。
- **历史 n=9 L1 表已恢复**（RCI06/RCI11）：LOO ΔR² +0.4852 可复现，但共享溶剂分组后仍为探索性、非独立确认；CFM22 旧的"标签表不存在"已作废。
- **BR02 独立数据已恢复**（RCI05）：33 个 ε 点 + 11 个 V^E 点；CFM19 的 V^E NOT_ESTIMABLE 与 CFM20 的"零数据"均已更正（见 `CFM19_EXCESS_VOLUME_STATUS.md`、`CFM12_13_14_20_STATUS.md`、`RCI05_BR02_RECOVERY.json`）。
