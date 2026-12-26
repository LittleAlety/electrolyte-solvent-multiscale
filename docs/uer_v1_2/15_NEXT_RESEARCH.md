# UER v1.2 — 15 NEXT RESEARCH（下一批可执行步骤）

生成时间：2026-12-26T17:58:03+08:00。

## 已完成（首批，零新增算力）

- A01 版本冻结 + BASELINE_DELTA_AUDIT；A02 RECOVERY_ACCEPTANCE（18 行）；A03 20 问逐字映射；A04 来源图（314 资产 / 435 边）；A05 泄漏审计（14 项，2 个确认风险）；A06 功效模拟；A08 run_guard；C01 状态表首版（19 个 NDO 态对）；C02 四点循环（4 个 wB97X 态，闭合 <1e-9 eV）。

## 下一批（仍以零新增算力为主）

1. **B01–B04**：从 v1.1 证据中整理方法对齐子集（GFN2 / B3LYP / r2SCAN-3c / wB97X-D4 的 EA、偶极、极化率、gap、IP 等），计算 Spearman/Kendall/top-k/最坏 regret 与绝对误差；B04 区分均值平移与斜率/家族偏差。
2. **C03/C04**：整合 DME/EC2 的自旋、Δρ、NDO、Hirshfeld、Mulliken、Löwdin、rms、IPR、SOMO 到 ELECTRON_LOCALIZATION_ATLAS.csv；整理 cis/trans 几何与相对能量。
3. **D01–D03**：读取 design06 面板与 BR02，生成 124 对主表与非理想性终点；按 D03 分层候选池 + 预算/功效模拟给出采样清单（不提交 HPC）。
4. **E01–E03**：实现统一模型接口与经典基线（摩尔/体积线性、Lichtenecker、Looyenga、RK1–3），在冻结拆分上复现 RCI10 的 EXPLORATORY 结果作为诊断基线。
5. **F01–F03**：恢复 DESIGN08 理论资产并独立复核数学边界；构造不可辨识性反例。
6. **G01**：实际检索公开外部数据（NIST ThermoML、开放补充材料、Zenodo/Figshare/Dryad 等），登记 DOI/表号/温度/单位/方法；不得把仅 DOI 未见当作独立。

## 需要新算力（未授权前不做）

- C05 剩余：wB97X NDO for DME CN=2 与 n=1（估计每个态 4 个 SP ≈ 1–2 core-h 量级，待预算批准）；C06 弥散基组与电子束缚审计；C07/C08/C09 状态竞争与弛豫路径。
