# CFM12 / CFM13 / CFM14 / CFM20 — 未启动项的输入与可行性状态（如实记录，零新增计算）

日期：2026-12-23。本文件记录 CONFIRMATION 阶段结束时仍未启动/未取得输入的四项，逐项给出**为什么没做、已有什么替代证据、要解锁需要什么**。四项**均未消耗 ORCA 核时或 MD 时间**（CFM27 台账 384.16 core-h / 279 条中无对应作业）。

## CFM12 — 更高层级的高点频率（**DONE for n=2 CN=3 at wB97X-D4/def2-TZVP/SMD（2026-12-23 04:12）；其余态未做**）

- **最终结果（2026-12-23 04:12）**：CFM12 的 CN=3 分支全部正常完成（自由基 Opt 5300338、实空间密度 5301726、自由基 AnFreq 5301725、阳离子 Opt 5301368），并顺带完成 CN=4 阳离子 AnFreq（5301372）。要点：wB97X/TZVP 下 CN=3 还原态**频率验证极小**（93 模式、0 虚频，最低实频 13.46 cm⁻¹ 较软），**LI_CENTERED_COMPACT**（VorLi 0.542940、rms 2.515931 Å、Loewdin Li 0.890020），**电子绝热 EA +0.9494 eV**；CN=4 仍比 CN=3 低 0.1423 eV（电子能）；**CN=4 的 ZPE 校正绝热 EA = +0.6161 eV**（RCI01 更正；H 基 0.6125、G 基 0.6394）。CN=3 的 ZPE 校正 EA 仍 NOT_ESTIMABLE（无 CN=3 阳离子频率）。证据 `CFM12_CN3_WB97X_RESULTS.json` / `CFM12_CN3_WB97X_RESULT.md`；成本合计 17.3778 core-h（CFM12 四作业）+ 2.4922（CN=4 阳离子 AnFreq）= 19.8700 core-h。
- **未做的部分**：其余态（n=1 四态、n=2 CN=2、EC2 trans/cis、n=3）的更高层级频率未做；CN=3、EC2、n=3 的 ZPE 校正 EA 仍 NOT_ESTIMABLE。

- **2026-12-23 更新**：CFM12 已启动。第一个目标选 **n=2 CN=3（双齿+单齿 DME）还原态**——r2SCAN 下频率已验证且紧凑（VorLi 0.3851、rms 2.842 Å、Loewdin 0.8679、附着 0.7978）但为 ESCALATE（阈值敏感）；wB97X/TZVP 下只有固定几何垂直 SP。作业 **5300338** `cfm12_cn3_wb97x_radical_opt`：`! wB97X-D4 def2-TZVP TightSCF SlowConv Opt SMD(acetonitrile)`，电荷 0 多重度 2，33 原子，从 `results/orca_jobs/ea20_li_dme2_radical_opt/job.xyz`（r2SCAN CN=3 松弛自由基，E=−625.101977039783 Eh，Li–O 1.996/2.002/2.009 Å）出发，4 核、4 h 上限。完成后视结果做 AnFreq（频率验证）与实空间自旋密度 cube，并计算绝热 EA（需 wB97X CN=3 阳离子能量）。证据 `CFM12_CN3_WB97X_RADICAL_OPT.json`（资产 `ASSET-U11-CFM12-CN3-WB97X-RADICAL-OPT`）。运行中未记账。
- **目标（既有计划）**：对 r2SCAN-3c/SMD 下尚未在更高层级验证的还原态补 wB97X/TZVP（或更高）频率/热化学，确认 r2SCAN 的频率结论不是层级伪影。相关候选：n=1 单齿四态、n=2 CN=2/CN=3/CN=4、EC2 trans/cis 等。
- **本阶段已完成的替代/部分证据**：
  - CFM08 阶段三：wB97X-D4/def2-TZVP 下 **CN=4 两双齿 DME 还原自由基**完成 Opt（5293824，10.1811 core-h）+ 实空间密度（5298169，0.5422）+ 解析 AnFreq（5298796，4.5678）→ **93 模式、0 虚频、最低实频 36.17 cm⁻¹、ZPE 0.29017932 Eh**，绝热 EA +0.6015 eV —— 相当于对最关键的弥散/紧凑争议态做了"更高层级频率验证"（但属于 CFM08，不是完整的 CFM12 扫描）。
  - CFM03 紧格点 NumFreq（5285862）在 r2SCAN-3c/SMD 上验证 n=2 CN=2 弛豫态极小；CFM10 的 EC2 trans/cis 自由基在 r2SCAN-3c/SMD 上 0 虚频；CFM09 B 自由基 r2SCAN AnFreq 0 虚频（5292593）。
- **为何未启动**：wB97X-D4/def2-TZVP 单个 33 原子自由基的 Opt+AnFreq+密度实测 15.29 core-h（约 2.5–3.5 h 墙钟）；对剩余 6–8 个态（部分需重新 Opt 才有 wB97X 驻点）估计 60–120 core-h，且 49 原子体系的解析 Hessian 已出现数值崩溃（CFM09 A）。本阶段预算优先给了 CFM03/08/09/10 的关键闭环；CFM12 未在剩余预算内执行。**未做任何 CFM12 作业。**
- **解锁条件**：先对目标态在 wB97X/TZVP 重优化（每个 ~10 core-h），再做 AnFreq（每个 ~4–10 core-h）；或对选定的 1–2 个态定向验证（约 15–30 core-h）。

## CFM13 / CFM14 — 含盐体系的液相 MD（RCI16：2026-12-24 转入主动文献恢复；OpenFF+NAGL 试点仅探索性）

- **目标（既有计划）**：在含 Li⁺ 盐（如 LiPF6/LiTFSI/LiBF4/LiFSI/LiClO4）的电解液中做 MD，检验离子对溶剂化/介电的影响。
- **输入核查（工作区）**：
  - `07_runs/07_液相MD/u11_md_capability/U11_D02_MD_CAPABILITY.json`：MD 能力测试 **仅覆盖 11 个中性溶剂**（water、acetonitrile、dmso 等），力场 `openff-2.1.0.offxml` + 电荷模型 `openff-gnn-am1bcc-1.0.0.pt`（NAGL AM1-BCC）；**没有任何离子的参数/拓扑**。
  - 对 `scripts/`、`docs/`、`07_runs/07_液相MD/` 的检索：LiPF6/LiTFSI/LiBF4/LiFSI/LiClO4 只出现在 legacy 文献笔记/审计脚本中，**没有可用的离子力场参数文件、没有含盐 MD 拓扑、没有含盐 MD 的验证协议**。
  - 既有全部 MD 运行（D02/D03/D04/BR21/S23/S25 等）都是 216 分子中性溶剂或二元中性混合物，固定电荷、无盐。
- **结论（RCI16 更正，2026-12-23）**：**参数存在但未经验证**。openff-2.1.0 的 SMIRKS 用原子序数 `[#3+1:1]` 写了 Li⁺ 的 LibraryCharge（+1 e）与 vdW（σ 1.826 Å、ε 0.028 kcal/mol），也有卤素参数；NAGL 可赋 PF6⁻/TFSI⁻/FSI⁻ 电荷；系统能构建。但这些是通用中性有机 SAGE 参数、**无任何 Li⁺/阴离子实验验证**，因此**含盐 MD 仍不能作为已验证结论**（验证状态 BLOCKED_INPUT）。作为"工作流能否跑通"的**探索性**试点已运行（RCI16_SALT_MD_PILOT.json：100 EC + 6 LiPF6，Li–O 配位 ~2.3、接触离子对 Li–F ~0.215 nm），仅探索性、不作科学结论。**解锁条件**：合法来源、带验证数据的 Li⁺/阴离子参数（电荷、LJ、极化选择、与溶剂的组合规则）+ 验证协议（Li–O RDF/配位数、密度、电导对照）。

## CFM20 — 独立实验介电数据的恢复（**RCI05 更正：BR02 已恢复；其他候选仍未取得**）

- **目标**：恢复不属于训练集（ThermoML_full_2020-09-30 快照，74 个 DOI）的独立实验介电常数数据，用做 L0/L1 等的外部验证。
- **已有筛查（`08_evidence/07_分子间相互作用/U11_E01_INDEPENDENT_SOURCE_CANDIDATES.md`）**：列出 5 个候选（2022–2024 年发表的二元混合物介电/过量介电研究：1-烷醇+强极性共溶剂 arXiv 2024；甘油+DMA DOI 10.1016/j.matpr.2023.04.300；氯丁烷+1,4-二氧六环 TDR 2023；三正辛胺+正己烷 2022；叔丁醇+2-丙醇 Zenodo 2023），**均为候选、全文/数值表未获取**。
- **RCI05 更正（2026-12-23）**：CFM20 的"零数据、未恢复"结论**不成立**。指定 DOI 10.18596/jotcsa.1349140 的原文表格早已被转录并登记为 BR02 独立资产：`U11_BR02_PROPANOL_FORMAMIDE_EPS.csv`（33 个静态 ε 点 = 11 组成 × 3 温度 293.15/298.15/303.15 K）、`_DERIVED.csv`（11 组成，含 ε、密度、nD、V^E、超额/偏差量）、JSON、QC 审计、冻结 L0 模型与回顾性检查。DOI 与 pair（正丙醇–甲酰胺）均不在 design06 中（RCI05 复算独立 InChIKey/pair 检查通过）。证据 `RCI05_BR02_RECOVERY.json`。
- **BR02 回顾性外部检查**：冻结 design06-only L0 模型（point-level MAE：Ridge 12.62、GPR 11.57、零基线 11.57；system dev_mean：observed 11.569、Ridge 8.087、GPR 2.121）——L0 端点模型对强非理想体系明显低估（RCI10 进一步：以 119 对 design06 训练的 eps 端点模型预测 BR02 dev_mean 仅 4.38–5.66，误差 −6 ~ −7）。这是**回顾性、单体系**检查，不是盲测，也不是广泛外部基准。
- **仍未恢复**：E01 筛查的另外 5 个候选（2022–2024 年二元/混合物介电研究）未取得原始数值，仍为候选、未进入分析。
- **影响**：CFM21 的纯液体 L0 结论只适用于 100 纯液体面板（见 RCI07）；CFM22 的 n=9 L1 表已恢复（RCI06/RCI11：历史 LOO ΔR² +0.485 可复现，但共享溶剂分组后仍为探索性，非独立确认）；CFM23–25 的旧 NOT_ESTIMABLE 只针对纯液体面板，混合物面板覆盖与共同样本见 RCI12；K6（L0 跨家族不足）仍开放。

**2026-12-24 追加（RCI16 文献恢复）**：已从开放获取文献恢复并登记两套电解液力场的非键参数与协议——TraPPE 扩展（Luo et al. JPCB 2023, 127, 2224；LiPF6 + EC/PC/DMC/DEC/DME，UA，σ/ε/q 完整）与 OPLS-AA 调参（Tripathi & Milner Chem Sci 2024, 15, 16176；LiPF6 + DMC，含 5 个特殊交叉对、背景介电 ε=2）。仍缺 SI/GitHub 键合文件、组合规则显式声明、OPLS-TM 的 EC 参数及 Lehnert 2025 的缩放/参数表 → 尚无完整可复现力场；验证限电荷中性算术校验，MD 复现/验证未运行。**OpenFF-2.1.0 + NAGL 盐 MD 试点保持 EXPLORATORY ONLY**，不追认。详见 `docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md`、`08_evidence/07_分子间相互作用/ELECTROLYTE_FORCE_FIELD_*`。
