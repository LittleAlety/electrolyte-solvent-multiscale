# UER v1.2 — 05 STATISTICAL ANALYSIS PLAN

生成时间：2026-12-26T17:43:50+08:00。

## 1. 模型比较原则

- 主分析固定一个可解释模型（Ridge 或预注册的内层选择规则）；所有预处理、插补、模型选择、特征选择与校准都在训练折内完成。
- 报告：MAE、RMSE、R²、Spearman、Kendall、配对差、簇置信区间、最差家族表现、失败率、覆盖率、成本。
- 同一信息块在不同模型族（线性/稀疏/核/树/小样本物理模型）中的增益必须分别报告；禁止只跑一个 Ridge 就宣布某层物理信息无效。

## 2. 拆分与泄漏

- 随机拆分只作诊断；LOO 只作历史复现；确认性结论用 LOSO/LOFO/LODO/leave-pair-out/leave-component-out 或独立来源。
- A05 已确认：design06 的 5 个 DOI 图分量折之间有 37 个溶剂跨折出现（共享溶剂泄漏未被折定义排除）；119 对只有约 81–97 个有效独立样本。因此 RCI10/RCI11 只能 EXPLORATORY。

## 3. 功效（A06）

见 `outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.csv`；n=9 的功效 0.119–0.451（ΔR² 0.10–0.50），n=30 为 0.415–0.995，n=50 为 0.670–1.000。

## 4. 多重检验

- 12 条主假说：Holm–Bonferroni FWER 0.05；探索性：BH FDR 0.10 并标注未校正。
