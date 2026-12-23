# RCI08 — 原始 20 问逐字恢复状态（诚实结果：NOT_RECOVERED_VERBATIM）

日期：2026-12-23。状态：**原始逐字 20 问未在工作区找到；需要用户提供原始问题清单或原始任务书文件。** 本文件记录检索范围、找到的替代物及其局限，不用重建文本冒充原文。

## 1. 已执行的检索（2026-12-23，零计算）

检索词（含中文/英文，覆盖大小写与变体）：`20 个问题`、`20个问题`、`20 问`、`20问`、`二十问`、`二十个问题`、`20 questions`、`twenty questions`、`Q20`、`Q01`、`Q1.`；以及 `CFM30`、`CFM01`、`CFM27`、`CONFIRMATION`、`UER v1.1`、`电子亲和能`。

检索位置与结果：
- `05_code/electrolyte-solvent-multiscale/docs/**`：仅发现阶段总结、CFM30 独立审计与 `CFM30_20QUESTIONS_ANSWERS.md`（这些是本阶段自己写的回答/摘要，不是原始 20 问来源）。
- `00_project_management/**`：未发现 CFM 任务书或 20 问清单；命中的是更早期 ML/HB 计划文件中的"20 个"无关表述（如 20 个新体系、20 个 salt/ion pair）。
- `01_literature/**`、`02_literature_search/**`、`04_research_topics/**`、`09_papers/**`：未发现 UER v1.1 CONFIRMATION 的 20 问文本。
- `03_ai_logs/**`（含 `01_原始会话/HB/DSH会话归档-2026-11-22-LEAD与lead2.md`、`DSH会话归档-2026-12-18-全部会话.md`、`05_会话摘要与交接/**`）：检索 `CFM30/CFM01/20问/20 questions/Q20/...` 无相关命中；这些归档属于 HB/ML 旧阶段。
- `05_code/electrolyte-solvent-multiscale/scripts/**`、`tests/**`、`outputs/**`：只有本阶段的 `cfm*`/`rci*` 脚本与测试，没有问题清单文件。
- 文件名检索：`*question*`、`*20问*`、`*cfm*` 等：未发现原始 20 问文件。

## 2. 现有替代物及其局限

- `docs/CFM30_20QUESTIONS_ANSWERS.md`（已在前一轮编写）：20 条按主题自拟的问答（电子结构定域、方法/基组、构型竞争、n=3/EC2、液相/MD、L0–L4、MPIST/可辨识性）。它不是逐字原文，问题措辞与顺序由作者按阶段主题组织；**不能当作原始 20 问的逐字恢复**。
- `docs/CFM_CONFIRMATION_STAGE_SUMMARY.md`、`CFM30_INDEPENDENT_AUDIT.md`：阶段级审计与结论，不是问题清单。

## 3. 判定与所需输入

- **RCI08 status = NOT_RECOVERED_VERBATIM（blocked by missing input）**。
- 请用户提供以下任意之一：(a) 原始 20 问的逐字文本（聊天记录/任务书粘贴）；(b) 包含原始 20 问的文件路径（若在受管工作区之外，请给出可读路径）；(c) 原始提示的 PDF/Markdown 附件。
- 收到原文后，将逐条建立 `Q原始编号 → 原文 → 当前证据/裁定 → 是否已由真实证据回答或 NOT_ESTIMABLE → 对应 RCI/CFM 产物` 的对照表，并重新验收；在此之前不宣称 RCI08 完成。

## 4. 当前可交付的临时映射（非逐字）

以下 20 个主题取自 `CFM30_20QUESTIONS_ANSWERS.md`，仅作为**占位索引**，等待原文后替换/重排：
Q1 n=1/n=2 还原密度与自旋变化；Q2 Mulliken/Loewdin 与实空间冲突；Q3 高层级下 CN=4 垂直弥散是否持续；Q4 垂直/绝热 EA 与基组符号反转；Q5 n=2 CN=2 是否极小；Q6 n=1 密度/SOMO 可靠性；Q7 n=1 同几何 Δρ；Q8 SOMO 单判据；Q9 多判据规则与 13 态表；Q10 哪些态 ACCEPT；Q11 构型竞争排序；Q12 n=3 配位数与还原产物；Q13 EC2 电子落点；Q14 垂直 vs 绝热差异；Q15 EA 随 n 的趋势；Q16 纯液体 MD 收敛；Q17 混合物偶极交叉项；Q18 L0 纯液体基线；Q19 L1–L4 增量价值；Q20 MPIST/统一理论状态。
