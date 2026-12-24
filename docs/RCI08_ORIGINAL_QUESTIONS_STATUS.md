# RCI08 — 原始 20 问逐字恢复状态（已解除阻塞：RECOVERED_VERBATIM）

日期：2026-12-24。状态：**RECOVERED_VERBATIM** —— 用户于 2026-12-24 提供了 UER v1.1 — CONFIRMATION 原始执行 Prompt 第十五部分「最终科学问题」的 20 问逐字权威文本；本仓库已按原文保存并重新回答。

## 1. 权威逐字文本与交付物

- **逐字原文 + 基于真实证据的重新回答**：`docs/CFM_ORIGINAL_20_QUESTIONS.md`
  - 每条包含：原文（逐字，不改写编号 1–20）→ 直接回答 → 定量科学证据 → 数据与证据 ID → 竞争解释 → 适用域 → 尚未解决的问题 → 最终科学判定。
- **机器可读证据**：`08_evidence/07_分子间相互作用/RCI08_ORIGINAL_20_QUESTIONS_RECOVERED.json`（逐字 questions 数组 + answers_summary 判定）。
- 此前的 `docs/CFM30_20QUESTIONS_ANSWERS.md` 是按主题自拟的 FAQ，**不再作为验收依据**，仅保留为历史主题索引（文件头已注明）。

## 2. 原检索与阻塞历史（保留以备审计）

- 2026-12-23 曾全面检索工作区（`docs/`、`00_project_management/`、`01_literature/`、`02_literature_search/`、`04_research_topics/`、`09_papers/`、`03_ai_logs/`、`scripts/`、`tests/`、`outputs/` 及文件名），未找到原始 20 问；当时唯一替代物是自拟 FAQ，故如实标为 `NOT_RECOVERED_VERBATIM / BLOCKED_INPUT`。
- 2026-12-24 用户在恢复指令中给出逐字 20 问 → 阻塞解除，状态更新为 `RECOVERED_VERBATIM`。

## 3. 20 问判定速览（详见 `CFM_ORIGINAL_20_QUESTIONS.md`）

| # | 问题（逐字原文见交付文件） | 最终判定（简） |
|---|---|---|
| 1 | CN=4 电子附着后真实电子密度变化发生在哪里 | 支持（含分区依赖）：垂直弥散（VorLi 0.0207、rms 3.636 Å）→ 弛豫向 Li 收缩但仍扩展（VorLi 0.3851、rms 2.842 Å）；非 Li 定域、非单溶剂定域 |
| 2 | 自旋密度与片段净电子数变化为何给出不同判定 | 已解释：不同物理量（α−β 自旋 vs 总电子变化）；CN=4 弛豫自旋 Löwdin 0.830 vs 附着 0.715；两者都真实，另有分区/阈值依赖 |
| 3 | 差异属于电子重排还是电子接受中心改变 | 尚未验证 / NOT_ESTABLISHED：观测为几何弛豫驱动的连续电子重排；EC2 cis/trans 仅示构型依赖的中心差异 |
| 4 | 增广基组是否改变电子态身份 | 基组敏感：TZVPD 使垂直 EA −0.0429→+0.8821 eV、密度更弥散（VorLi 0.040→0.0018、rms 3.384→4.474 Å）；STAB 数值发散→ABSTAIN，身份尚未验证 |
| 5 | 更高层级方法是否保持 CN=4 的 EA 边界现象 | 结果不支持：wB97X 绝热 EA +0.6015（ZPE +0.6161）vs r2SCAN +0.6248；负 EA 边界仅垂直/冻结几何/TZVP 特异；TZVPD 垂直 +0.8821 |
| 6 | 还原前后不同配位构型的竞争是否改变 | 单构象电子能层面会改变：CN=4 仍最低但优势 0.54/1.14→0.15/0.44 eV；n=3 A 解离（CN=4+DME）vs B 保留 CN=6（A 派生低 0.4378 eV）；EC2 排序反转 |
| 7 | 现有人工团簇是否具有液相结构代表性 | 尚未验证：无验证力场的显式溶剂配位统计；RCI16 盐试点仅探索性；纯液体 MD 未收敛 |
| 8 | DME 中的现象是否可以迁移至 EC | 不可直接迁移：EC2 trans 派生 r2SCAN 为配体中心（VorLi 0.0142、Loewdin 0.0329、EA +1.6845 eV），与 DME 相反；RCI13 wB97X 频率验证极小但未算密度 |
| 9 | 是否存在可认证的电子接受中心转换 | 不存在 / NOT_ESTABLISHED |
| 10 | 是否存在足够证据建立临界配位数 | NOT_IDENTIFIABLE：仅离散 CN 的少数构象；EA 随 CN 单调下降但无阈值/自由能/系综 |
| 11 | 代表性纯液体介电常数能否实现收敛 | NOT_CONVERGED：600 ps 5-seed ε 44.49±10.82；新 100 ps 5-seed ε 32.284±8.9011、g 3.428±1.2365；种子间离散主导（ε sd/block SE 10.4×） |
| 12 | 固定电荷模型的主要误差来源是什么 | NOT_IDENTIFIABLE：μ 或 g 各自可闭合偏差；采样离散同量级；固定电荷/极化/Kirkwood 近似共同作用 |
| 13 | 二元混合物的 AA/AB/BB 贡献如何改变 | 描述性：AB 份额随组成 0.371→0.273→0.038（DMSO–水）；AA −0.065 到 +0.080；BB 正 0.081–0.321；80 ps 无误差棒/未收敛→定量证据不足 |
| 14 | 二体交换能的增益是否仍依赖甲酰胺 | 是：n=9 LOO ΔR² +0.4852（p=0.0075）但去甲酰胺 −0.192；bootstrap CI [−0.126, 0.901]；探索性、非来源独立 |
| 15 | 三体非加和响应是否具有独立预测价值 | 当前证据不足 / NOT_ESTIMABLE：L2 4/124，共同样本 2 对 |
| 16 | 液相信息能否修复纯组分信息造成的预测失败 | 尚未验证：L0 在 BR02 外部失败（预测 4.38–5.66 vs 观测 11.569）；L1 仅 9 对探索性；BR02 无液体特征无法检验 |
| 17 | 是否存在获得新物理信息却降低预测性能的情况 | 是：去甲酰胺 ΔR² −0.192；L0b 使 RF 0.0076→−0.0541、ET 0.0208→−0.0067；严格来源分组下 Ridge −2.9718 |
| 18 | 对不同任务，最低充分信息集合是什么 | NOT_ESTABLISHED：L1 9/124、L2 4/124、L3 6/124、共同 2 对；纯液体 L3 6/100 且未收敛 |
| 19 | MPIST 是否具有跨任务、跨体系的真实预测或决策价值 | NOT_IDENTIFIABLE / NOT_ESTABLISHED：13 态 ACCEPT 5/ESCALATE 7/ABSTAIN 1；整体 NOT_ACCEPTED |
| 20 | 哪些核心科学问题目前仍然不可辨识 | 15 项清单：不可辨识（临界 CN、固定电荷误差归因、MPIST 价值）；尚未验证（中心转换、团簇代表性、DME→EC、增广基组身份、液相修复、最低充分集合、EC2 wB97X EA/密度、其他态 NDO、验证离子力场）；不可估/证据不足（三体/L2–L4 增量价值、Q13 收敛定量） |

## 4. 备注

- RCI08 的逐字恢复不改变总体科学裁定：CONFIRMATION CONDITIONALLY_ACCEPTED；DME 垂直弥散—弛豫集中 CONDITIONALLY_SUPPORTED；EC 配体中心还原态为重要新证据待高层级确认；多尺度信息独立增益 NOT_ESTABLISHED；MPIST NOT_IDENTIFIABLE；overall scientific closeout NOT_ACCEPTED。
- 本文件不再标 BLOCKED_INPUT；RCI16 的文献参数恢复属于独立子任务（见 `ELECTROLYTE_FORCE_FIELD_*` 与 RCI18）。
