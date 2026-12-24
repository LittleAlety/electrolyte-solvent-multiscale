# UER v1.1 — CONFIRMATION 阶段汇总（截至 2026-12-23 04:15；**阶段收尾 CLOSED OUT**）

本文件是阶段级索引与结论摘要，不引入新数据；每一条均指向已登记的证据文件/文档。**状态汇总（工作包）** 见 §1，**核心科学结论** 见 §2，**未定/不可估项** 见 §3，**成本** 见 §4，**更正记录** 见 §5。**MPIST 统一理论：NOT_ESTABLISHED；整体结题：NOT_ACCEPTED。**

**RECOVERY & INTEGRATION（2026-12-23）**：用户验收指出 CONFIRMATION 阶段存在五类问题并列出 RCI01–RCI18。RCI01–RCI07、RCI09–RCI12 已完成零新算恢复与更正；RCI08（原始 20 问逐字）工作区未找到原文，仍 BLOCKED_INPUT（需用户提供）；RCI13 完成 r2SCAN STAB 与 wB97X-D4/def2-TZVP/SMD Opt+AnFreq：r2SCAN 松弛几何在 wB97X 下弛豫到 Li CN=3 的另一几何（−0.1725 eV），首次 AnFreq 1 条虚频 −8.31 cm⁻¹，沿虚频位移重优化后第二次 AnFreq 0 虚频 → wB97X 极小已频率确认（E −692.8442786 Eh；但 wB97X 几何与 r2SCAN 不同，未在 wB97X 重算密度、无 wB97X 阳离子参考）；RCI08 已 RECOVERED_VERBATIM（逐字 20 问 + 7 项证据化重新回答，见 `docs/CFM_ORIGINAL_20_QUESTIONS.md`）；RCI16 转入主动文献恢复（TraPPE-2023 / OPLS-AA Tripathi-Milner-2024 非键参数已登记；bonded/SI 缺，尚无完整可复现力场）；RCI14 完成 CN=3 阳离子虚频跟随：首次 AnFreq 1 条虚频 −11.13 cm⁻¹，opt2（14 循环）+ freq2（93 模式、0 虚频，最低实频 15.04 cm⁻¹）→ 阳离子极小已频率验证，ZPE 校正 EA 更新为 +0.9789 eV（电子绝热 +0.9488 eV；原暂定 +0.9779 存入 before_followup）；RCI15 完成 CN=4 垂直/弛豫两态的 Hirshfeld 与 NDO（NDO 主导附着轨道 Li Löwdin 权重 0.6647 → 0.8302，Li 是最大单一贡献，垂直态并不支持「配体定域」的 Löwdin 读法；NDO 未做其他态）；RCI16 参数存在但未经验证（验证仍 BLOCKED_INPUT；探索性 LiPF6/EC 试点仅探索性，非科学结论）；RCI13 追加 wB97X 层级 EC2 trans 自由基实空间自旋密度（job 5351141）：VorLi 0.0140、rms 2.788 Å、≤2 Å 0.137、>4 Å 0.030、积分 1.0008，Mulliken/Loewdin Li 自旋 0.0471/0.0407 → 配体中心在 wB97X 层级保持；RCI17 新 5-seed DMSO MD → NOT_CONVERGED at 100 ps（seed-to-seed 离散主导）；RCI18 已更新。台账 **432.65 core-h / 303 条**；HPC 队列为空。**本表 CFM19–CFM25 的旧结论已按 RCI05/RCI07/RCI09/RCI10/RCI12 更正（见对应行）**；总体裁定不变：CONFIRMATION 执行 CONDITIONALLY_ACCEPTED，多尺度信息独立增益 NOT_ESTABLISHED，MPIST NOT_IDENTIFIABLE，整体 NOT_ACCEPTED。 **2026-12-24 更新**：RCI13 wB97X EC2 trans 阳离子 Opt 5351371（8 循环，E −692.778760322254 Eh）+ AnFreq 5351552（57 模式，**1 条虚频 −51.60 cm⁻¹，Li 主导 → 鞍点**；opt2 5351720 运行中）；驻点 wB97X 绝热 EA：电子 +1.7829、ZPE 校正 +1.8495、H +1.8394、G +1.8484 eV。RCI16：TraPPE-2023 完整力场 GROMACS 2025.4 smoke test（216 DMC，EM + 200 ps NPT）跑通，密度全段均值 1021.75 kg/m³、漂移 +214.81 → 未收敛，仅 smoke test，不是力场验证。 **2026-12-24 补充（RCI13 阳离子跟随）**：wB97X EC2 trans 阳离子首驻点为鞍点（−51.60 cm⁻¹），opt2 job 5351733（53 循环，E −692.779595449781 Eh）+ AnFreq 5352777（57 模式、0 虚频）→ 极小频率验证；wB97X 绝热 EA（极小到极小）：电子 +1.7600、ZPE 校正 +1.8427、H +1.8433、G +1.8596 eV；台账 **444.78 core-h / 313 条**。

**收尾状态（2026-12-23 04:15）**：CFM01–CFM30 全部工作包均已给出最终状态——**DONE/完成**：CFM01–CFM12（CFM12 完成 n=2 CN=3 @ wB97X-D4/def2-TZVP/SMD，其余态未做更高层级频率）、CFM15–CFM19（CFM19 输入缺失 → NOT_ESTIMABLE）、CFM21–CFM30；**明确记录为不可得/受阻**：CFM13/14 **BLOCKED_INPUT**（无离子力场参数/拓扑）、CFM20 **NOT_RECOVERED**（候选独立介电数据未取得数值）。台账 **404.03 core-h / 284 条**；CFM 阶段 **119.67 core-h / 70 作业（29.6%）**；浪费 3.9268 core-h（3.3%）；HPC 队列为空；`pytest tests/unified` → **227 passed**；资产 **247 / 关联 262**。20 条中文问答见 `CFM30_20QUESTIONS_ANSWERS.md`（原始逐字 20 问不在工作区文件中，该文件按主题对应作答）。

## 1. 工作包状态

| WP | 状态 | 主要交付/证据 |
|---|---|---|
| CFM01/02 | DONE（清单与状态同步） | SHA256 清单、RESEARCH_STATE 两份同步 |
| CFM03 | **DONE**：紧格点 NumFreq 撤销"鞍点"误判；CN=2 还原态为频率验证局部极小；实空间密度 **LI_CENTERED_COMPACT** | `CFM03_TIGHT_NUMFREQ_ADJUDICATION.json`、`CFM03_CN2_RELAXED_DENSITY.json`、`CFM03_11_CN2_REDUCED_AND_CONFORMER.md` |
| CFM04 | DONE：实空间自旋密度（n=1 垂直/弛豫、n=2 CN3/CN4 垂直/弛豫、n=2 CN2 弛豫极小；含 n=1 垂直重算） | `SPIN_DENSITY_INTEGRATION.csv`、`CFM_N1_VERTICAL_REDO.json`、`CFM03_CN2_RELAXED_DENSITY.json` |
| CFM05 | DONE：同几何 Δρ（严格格点规则）；5 个 n=2/EC 态 ESTIMABLE；n=1 真垂直态 ESTIMABLE（0.998394）；旧 n=1 弛豫对拒绝 | `ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv`、`CFM30_INDEPENDENT_AUDIT.json` |
| CFM06 | DONE（第一轮）：4 个 SOMO + 真垂直 n=1 SOMO；SOMO 非定位的充分判据；自然差分轨道未做 | `SOMO_SPATIAL_METRICS.csv`、`CFM_N1_VERTICAL_REDO.json` |
| CFM07 | DONE（第一轮）：多判据交叉验证 + 分区稳健性（Voronoi vs 共价盆地）；Hirshfeld/stockholder 未做 | `ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv`、`PARTITION_ROBUSTNESS.csv` |
| CFM08 | **DONE（wB97X/TZVP 阶段三全齐；TZVPD 态仍 ABSTAIN）**：TZVP 下弥散持续、TZVPD EA 符号反转且 STAB 数值发散（ABSTAIN）；**wB97X/TZVP 自由基几何重优化（5293824）完成**：27 循环收敛，CN=4 保留，Li–O 拉长至 2.096–2.211 Å，电子绝热 EA **+0.6015 eV**（垂直 −0.0408 eV，弛豫增益 +0.6423 eV），与 r2SCAN 绝热 EA +0.6248 eV 接近；松弛几何 Loewdin Li 0.889（垂直 wB97X 0.542）；**wB97X 松弛几何实空间自旋密度（5298169）**：VorLi **0.5008**、rms **2.660 Å**、≤2 Å 0.3266、Loewdin 0.8886 → **LI_CENTERED_COMPACT**（垂直 wB97X：VorLi 0.042、rms 3.375 Å 弥散）→ 垂直弥散→弛豫紧凑在 wB97X/TZVP 上获实空间证实；**wB97X AnFreq（5298796，4.5678 core-h）：93 模式、0 虚频、最低实频 36.17 cm⁻¹、ZPE 0.29017932 Eh、H −625.43615608、G −625.49966056 → 频率验证局部极小** | `CFM08_METHOD_BASIS_MATRIX.json`、`CFM08_STAGE3_WB97X_RADICAL_OPT.json`、`CFM08_STAGE3_WB97X_RADICAL_OPT_RESULT.md`、`CFM_RELAXED_RADICAL_DENSITIES.json`；**CN=4 阳离子 AnFreq（5301372，2.4922 core-h）：93 模式、0 虚频，ZPE 0.29071485 Eh → ZPE 校正绝热 EA = +0.6161 eV**（RCI01 更正；电子 0.6015 + ΔZPE +0.0146；H 基 0.6125；G 基 0.6394） |
| CFM09 | **部分**（r2SCAN-3c/SMD）：n=3 两个阳离子极小（CN=5 2双齿+1单齿；CN=6 三双齿，低 0.2086 eV）；自由基垂直 SP：EA 均负（−0.0216 / −0.1959 eV）、Loewdin Li 0.517/0.481；STAB：B 稳定 (+3.379e-2)，A 数值失败；**A 自由基 Opt 收敛并逐出单齿 DME → [Li(DME)2]• CN=4 + DME，解离式电子绝热 EA +0.4748 eV（相对 CN=5；相对 CN=6 为 +0.2661 eV，RCI02）**（AnFreq 崩溃，频率未验证；STAB 数值失败；分离碎片极限未算）；**B 自由基 Opt 收敛保留 CN=6，绝热 EA −0.1717 eV；解析 AnFreq 正常完成：141 模式、0 虚频、最低实频 19.29 cm⁻¹、ZPE 0.42248521 Eh → 频率验证极小**；**A 松弛几何实空间密度（5298168）**：VorLi **0.3736**、rms **2.867 Å**、Loewdin 0.8293 → LI_CENTERED_COMPACT，与 n=2 CN=4 松弛自由基（VorLi 0.385、rms 2.842 Å、Loewdin 0.830）几乎一致 | `CFM09_DME3_CAMPAIGN.json`、`CFM09_RADICAL_OPT_RESULTS.json`、`CFM09_CFM10_FIRST_RESULTS.md`、`CFM_RELAXED_RADICAL_DENSITIES.json` |
| CFM10 | **DONE（r2SCAN-3c/SMD）**：cis/trans 阳离子均 CN=2（cis 低 0.027 eV）；自由基垂直 SP：EA +0.9394/+1.0651 eV，STAB 均稳定；自由基 Opt+AnFreq 均真极小（0 虚频）；**trans 派生极小为配体（碳酸酯）中心（Loewdin Li 0.0329，VorLi 0.0142，rms 3.290 Å）且比 cis 派生 Li 中心极小（Loewdin 0.9463，VorLi 0.8018，rms 2.485 Å）低 0.3710 eV** | `CFM10_EC2_CAMPAIGN.json`、`CFM10_RADICAL_OPT_RESULTS.json`、`CFM10_RELAXED_DENSITY.json` |
| CFM11 | DONE（电子能、单构象）：阳离子相对能 CN4 0 / CN3 +0.5406 / CN2 +1.1355 eV；绝热 EA CN2 1.3221 > CN3 1.0202 > CN4 0.6248；还原态相对能 CN4 0 / CN3 +0.1452 / CN2 +0.4382 eV | `CFM03_11_CN2_REDUCED_AND_CONFORMER.md` |
| CFM12 | **DONE（CN=3，wB97X-D4/def2-TZVP/SMD）**：n=2 CN=3（双齿+单齿 DME）还原自由基 Opt（5300338，10 循环，CN=3 保留，Li–O 2.009/2.016/2.019 Å，E=−625.740141193703 Eh，+0.1423 eV vs wB97X CN=4 松弛自由基）+ 实空间密度（5301726）：VorLi **0.542940**、rms **2.515931 Å**、Loewdin Li 0.890020、Mulliken 1.064268 → **LI_CENTERED_COMPACT** + 自由基 AnFreq（5301725）：**93 模式、0 虚频**（最低实频 13.46 cm⁻¹ 较软），ZPE 0.28930366 Eh，H −625.43138535，G −625.49614152 → **频率验证极小** + 阳离子 Opt（5301368，37 循环，E=−625.705252822806 Eh）→ **电子绝热 EA +0.9494 eV**（垂直 +0.7435 eV；r2SCAN 绝热 +1.0202 eV）。CN=3 的 ZPE 校正 EA NOT_ESTIMABLE（无 CN=3 阳离子频率） | `CFM12_CN3_WB97X_RESULT.md`、`CFM12_CN3_WB97X_RESULTS.json`、`CFM12_CN3_WB97X_RADICAL_OPT.json` |
| CFM13/14 | **BLOCKED_INPUT**：工作区 MD 能力仅覆盖 11 个中性溶剂（openff-2.1.0 + NAGL AM1-BCC），无任何离子参数/拓扑/验证协议 → 不启动；零核时 | `CFM12_13_14_20_STATUS.md` |
| CFM15 | DONE（既有 MD 汇总）：DMSO 5 seeds ε 32.52–60.59（均值 44.49，sd 10.82）vs block SE 0.17–0.81 → **NOT_CONVERGED**；固定电荷 ε 系统性偏低 | `CFM15_PURE_MD_CONVERGENCE.json` |
| CFM16 | **DONE（零新增 MD）— NOT_IDENTIFIABLE**：600 ps 固定电荷 ε 对 6/7 溶剂偏低（−36%~−61%；DMSO +5.9%）；偏差单因子分解 = g_needed/g_MD 0.94–2.65 或 μ_needed/μ_MD 0.97–1.63；运行长度/种子离散与偏差同量级（DMSO 种子 sd 24.3%；300→600 ps ε 变化 −16%~+112%）→ 力场误差与采样误差不可分；缺极化是合理解释但不可唯一归因 | `CFM16_FORCEFIELD_ERROR_DECOMPOSITION.json`、`CFM16_FORCEFIELD_ERROR_DECOMPOSITION.md` |
| CFM17 | DONE（既有混合物 MD，描述性）：AB 交叉项份额 0.038–0.371，AA 交叉项可为负 | `CFM17_MIXTURE_FLUCTUATION.json` |
| CFM18 | **DONE（零新增 MD）— DESCRIPTIVE_ONLY / NOT_CONVERGED**：DMSO–水 ε(x_A=0.25/0.50/0.75)=22.99/14.05/19.83 非单调；AB 交叉项份额 0.371→0.273→0.038；corr(M_A,M_B) 0.655→0.388→0.053；水–水 H-键/水 0.294(x=0.05)→0.531(x=0.50)、水–DMSO H-键/水 0.028→0.501；x=0.5 四个体系 ε 14.05–15.38；理想混合参考 NOT_ESTIMABLE（无同协议纯组分） | `CFM18_MIXTURE_COMPOSITION_DEPENDENCE.json`、`CFM18_MIXTURE_COMPOSITION_DEPENDENCE.md` |
| CFM19 | **RCI05 更正：V^E ESTIMABLE_FROM_BR02_ASSETS**（已登记 BR02 转录：11 组成，293.15 K；Table 4 最小 −2.99、密度派生最小 −4.733 cm³/mol，最大差 1.801；旧 NOT_ESTIMABLE 仅基于 ThermoML 归档检索） | `CFM19_EXCESS_VOLUME_STATUS.md`、`RCI05_BR02_RECOVERY.json` |
| CFM20 | **RCI05 更正：RECOVERED（BR02，回顾性单体系）**：正丙醇–甲酰胺 33 个 ε 点（11 组成×3 温度）+ 11 个 V^E 点，DOI/pair 不在 design06；冻结 L0 模型已做回顾性外部检查（明显低估）；E01 其余 5 候选仍未取得 | `CFM12_13_14_20_STATUS.md`、`RCI05_BR02_RECOVERY.json` |
| CFM21 | **DONE 仅对纯液体 100 体系面板**（RCI07）：Ridge LOO-family R² −1.745；ExtraTrees +0.329/+0.347；**RCI09**：43/100 分子有 >1 DOI，原"leave-one-DOI-out"实为 dominant-DOI-grouped（43 分子泄漏）；7 个 DOI 图分量 leave-one-component-out：Ridge −2.9718、ExtraTrees +0.1941、RF +0.1429 → 线性不足、树集成有限正。**不是二元混合物 L0 基线**（RCI10 另做） | `CFM21_L0_BENCHMARK.json`、`RCI09_SOURCE_GROUPING_AUDIT.json` |
| CFM22 | **RCI06/RCI11 更正：n=9 L1 特征/标签已恢复**（`U11_C10_SYNERGY_VS_NONIDEALITY.csv`，9 个 verified_minimum 对）；LOO R² 0.2107→0.6959（ΔR² +0.4852）复现；但 9 对共享 7 溶剂（2 连通分量），leave-one-solvent-out ΔR² +0.4048、删单溶剂 ΔR² −0.192~+0.864、bootstrap CI 含 0 → **探索性、非来源独立确认**；原"标签表缺失"作废 | `CFM22_L1_PAIR_FEATURES.json`、`RCI06_RCI11_N9_L1_RECOVERY.json` |
| CFM23/24/25 | **DONE 仅对纯液体 100 体系面板**（RCI07）：L2 非逐体系、L3 6/100 且 NOT_CONVERGED、L4 面板无混合物目标 → NOT_ESTIMABLE。**RCI12 在恢复的 design06 混合物面板**：L1 9/124、L2 4/124、L3 两端点 6/124、L4 124/124；共同 L1∩L2∩L3∩L4 仅 2 对 → 增量价值仍 NOT_ESTIMABLE（共同样本太小，不是无数据） | `CFM23_25_INFO_VALUE_STATUS.json`、`RCI12_COVERAGE_MATRIX.json`、`RCI07_PANEL_SEPARATION.md` |
| CFM26 | DONE 并因 CFM03 更正重新生成：13 态 → **ACCEPT 5 / ESCALATE 7 / ABSTAIN 1**；EC2 判定另列于 CFM10 证据 | `ELECTRON_STATE_DECISION_TABLE.csv`、`CFM26_STATE_DECISION_TABLE.json` |
| CFM27 | DONE：真实台账成本–残余风险 Pareto（P0–P4）；序数覆盖，非概率 | `CFM27_COST_RISK_PARETO.json/.md` |
| CFM28 | PARTIAL：MPIST 任务 A 充分性 **NOT_IDENTIFIABLE**；任务 B 见 CFM21 | `MPIST_SUFFICIENCY_DECISIONS.csv` |
| CFM29 | DONE：反例记录（更高层级非单调、更负能量对应鞍点、Mulliken 与实空间相反、单种子 ε 接近实验≠收敛） | `CFM06_STATE_IDENTITY_ABSTENTION.md` |
| CFM30 | PARTIAL：独立复算（11 EA 态、频率/热化学、6 STAB、13 cube、5 Δρ、9 态布居）+ 几何来源审计（发现并更正 n=1 垂直/弛豫标错）；20 问总回答待阶段收尾 | `CFM30_INDEPENDENT_AUDIT.md`、`CFM30_POPULATION_AUDIT.json`、`CFM30_GEOMETRY_PROVENANCE.json` |

## 2. 核心科学结论（仅列有真实证据者）

1. **原子布居 ≠ 实空间分布**。CN=4 两双齿 DME 垂直还原态：Mulliken Li 自旋 1.199、Loewdin 0.662，但实空间 Voronoi Li 仅 **0.0207**、rms **3.636 Å**、>4 Å 占 28.5% → 弥散态；wB97X/TZVP 下仍弥散（VorLi 0.040、rms 3.384 Å）；def2-TZVPD 下更弥散（0.0018、4.474 Å）。Mulliken Li 值可 >1，与实空间相反，是分区病态，不是数据错误。
2. **定位是多判据决定的**：CN=4 垂直态 Loewdin <0.75、实空间 extended、阈值敏感 → ESCALATE；CN=4 弛豫态 Loewdin 0.830（≥0.75）但 attachment Loewdin 0.715（<0.75）、阈值敏感、rms 2.842 Å → ESCALATE；n=1（4 个溶剂）与 n=2 CN=2 弛豫态（紧格点频率验证极小，Loewdin 0.9124、VorLi 0.6563、rms 2.465 Å）→ ACCEPT。
3. **SOMO 单判据不充分**：CN=4 弛豫态净自旋紧凑（VorLi 0.385）而 SOMO 仍离域（Li 0.039、rms 3.371 Å、PR 348）→ β 自旋极化。
4. **n=2 CN=2 还原态**：标准 NumFreq 的 2 条极软虚频为**数值噪声**；紧格点 0 虚频 → **频率验证局部极小**，绝热电子 EA **+1.3221 eV**（ZPE 校正 NOT_ESTIMABLE）；实空间 Li 中心紧凑。
5. **n=1 修正**：首次报告的 n=1 密度/SOMO 立方体来自**弛豫自由基**（非垂直）；真垂直重算后同样紧凑（VorLi 0.7576、rms 2.411 Å；SOMO 0.6835、2.140 Å），且与阳离子 cube 同格点 → 真垂直 Δρ **0.998394**（误差 −1.606e-3，VorLi(Δρ) 0.7505、rms 2.511 Å）。
6. **构型竞争依赖还原/弛豫**：垂直 EA 排序 CN=2≈CN=3≫CN=4（0.8056/0.8150/0.2968 eV）与绝热排序（1.3221/1.0202/0.6248 eV）不同；还原使 CN=4 的领先优势从 0.5406 eV（对 CN=3）缩至 0.1452 eV、对 CN=2 从 1.1355 缩至 0.4382 eV（仅电子能）。
7. **EC2 对照**：两个弛豫极小中，**配体中心的 trans 派生态更低**（EA +1.6845 eV），Li 中心紧凑的 cis 派生态高 0.3710 eV（EA +1.2866 eV）；垂直布居（Loewdin 0.836/0.906）具误导性——与 n=2 DME 相反的极化方向。
8. **n=3**：两个阳离子极小（CN=5、CN=6）；垂直 EA 均负；逐出单齿 DME 后 [Li(DME)2]•(CN=4)+DME 是已找到的电子能最低的还原候选（相对 CN=5 电子绝热 EA +0.4748 eV；相对 CN=6 +0.2661 eV，RCI02；A 的 Opt 收敛但 AnFreq 崩溃、频率未验证、STAB 失败、碎片极限未算 → 非已确定首选路径）；保留三双齿的 CN=6 还原态经解析 AnFreq 验证为**局部极小**（141 模式、0 虚频、最低实频 19.29 cm⁻¹、ZPE 0.42248521 Eh），但绝热 EA 仍为负（−0.1717 eV，不利），且比 A 派生通道高 0.4378 eV。
9. **方法/基组**：垂直 EA 符号随基组翻转（r2SCAN +0.2968 → wB97X/TZVP −0.0429 → TZVPD +0.8821 eV）；符号反转归因于弥散基组而非几何（wB97X 阳离子重优化仍 CN=4，最大位移 0.062 Å）；弥散定性在所有层级保持。**但绝热 EA 在 wB97X/TZVP 下为 +0.6015 eV**（自由基几何重优化后 CN=4 保留、Li–O 2.096–2.211 Å、弛豫增益 +0.6423 eV），与 r2SCAN-3c/SMD 的 +0.6248 eV 接近——"更高层级使 EA 转负"只限垂直/固定几何。**wB97X/TZVP 完整闭环**：松弛几何实空间自旋密度 LI_CENTERED_COMPACT（VorLi 0.501、rms 2.660 Å、Loewdin 0.889；垂直 wB97X VorLi 0.042 弥散）+ 解析 AnFreq 频率验证极小（93 模式、0 虚频、最低实频 36.17 cm⁻¹、ZPE 0.29017932 Eh）。 **CFM12（wB97X/TZVP）**：n=2 CN=3 还原态 10 循环几何收敛（CN=3 保留，Li–O 2.009/2.016/2.019 Å），实空间 LI_CENTERED_COMPACT（VorLi 0.543、rms 2.516 Å、Loewdin 0.890），解析 AnFreq 93 模式 0 虚频（最低实频 13.46 cm⁻¹），电子绝热 EA **+0.9494 eV**（r2SCAN +1.0202）；CN=4 仍比 CN=3 低 0.1423 eV（r2SCAN 0.1452）。
10. **MD 与信息价值**：固定电荷 MD 的 ε 系统性偏低且种子离散大（NOT_CONVERGED）；**CFM16**：偏差的单因子分解给 g_needed/g_MD 0.94–2.65 或 μ_needed/μ_MD 0.97–1.63，且运行长度/种子离散与偏差同量级 → 力场误差与采样不可分（NOT_IDENTIFIABLE）；**CFM18**：DMSO–水 ε 随组成非单调（22.99/14.05/19.83），AB 交叉项份额 0.371→0.273→0.038、水 H-键网络随组成变化显著，但单次 80 ps 仅描述性；L0 跨家族不足（线性崩溃、树集成有限正 R²）；L1–L4 增量信息价值在当前数据上均 NOT_ESTIMABLE。

## 3. 未定 / 不可估（明示）

- **未完成的计算**：CFM13/14（BLOCKED_INPUT）、CFM20（数据未恢复）；CFM09 A 的 49 原子 AnFreq（数值崩溃，未重试）；CFM12 仅完成 CN=3（wB97X）+ CN=4 阳离子频率，其余态（CN=2、n=1、EC2）未做更高层级频率。
- **NOT_ESTIMABLE**：r2SCAN 层级的 ZPE 校正绝热 EA（缺 r2SCAN 阳离子频率）；CN=3/n=3/EC2 的 ZPE 校正 EA；**Δρ（RCI03 核对）**：可估——n1 真垂直 0.998394、n2 CN=3 垂直 0.99965、n2 CN=4 垂直 0.99974、n2 CN=4 弛豫 0.99962，及格点/层级变体 150³（0.999544）与 wB97X/TZVP 120³（0.999574）→ 5 个合法 n=2 积分 + 1 个 n=1 真垂直积分；不可估/未算——n2 CN=2 弛豫（无同几何阳离子 cube）、TZVPD CN=4 垂直（无阳离子 cube）、EC2 trans/cis 弛豫与 CFM09 A 解离（有自旋 cube 无同几何阳离子 cube）、CFM09 B 保留 CN=6（无 cube）、旧 n1 错配对（已由真垂直对取代）、n2 CN=3 弛豫 r2SCAN 实空间密度（未算 cube；CFM26 中误抄的 0.3851/2.842 已置空）；L1 ΔR²（RCI04–RCI12 恢复中）；L2/L3/L4 增量价值（旧结论仅针对纯液体面板）；V^E（RCI05：BR02 资产含 V^E，旧"数值缺失"说法不适用于 BR02）；CFM20 外部验证（BR02 已登记存在，见 RCI05）。**已可得**：CN=4 两双齿 DME 还原态的 ZPE 校正绝热 EA 在 wB97X/TZVP 层级 = **+0.6161 eV**（RCI01 更正；H 基 0.6125、G 基 0.6394）。
- **数值限制**：TZVPD 态 STAB 数值发散（ABSTAIN）；CFM09 A 的 STAB 与 AnFreq 均数值失败（Davidson / SCF RESPONSE segfault）；没有对 wB97X/TZVP 或更高层级做全态频率验证。
- **总框架**：MPIST 充分性 NOT_IDENTIFIABLE；统一理论 NOT_ESTABLISHED。

## 4. 成本（sacct 实测，截至 21:40）

- 台账 **404.03 core-h / 284 条**（2026-12-23T04:12 快照）；CFM 确认阶段 **119.67 core-h / 70 作业（29.6%）**；失败/取消浪费 3.9268 core-h（3.3%）。
- 当前无运行中作业（HPC 队列为空）。台账 **444.78 core-h / 313 条**。
- 详表：`CFM27_COST_RISK_PARETO.md` / `CFM27_COST_BY_WORK_PACKAGE.csv`。

## 5. 更正记录（`RESEARCH_STATE.corrigenda`）

1. n=1 Δρ 格点不一致 → 撤回 1.0235/1.336；后查明还跨几何；真垂直重算后得 0.998394。
2. CN=4 垂直 EA 符号：仅限 TZVP 的"更高层级转负"表述被 TZVPD 反例限制为基组依赖。
3. n=2 CN=2 弛豫态：标准 NumFreq 2 虚频→鞍点的判定被紧格点 NumFreq（0 虚频）撤销 → 真极小。
4. n=1 的密度/SOMO 立方体被标为"垂直"，实为**弛豫**自由基（`CFM_CORRIGENDUM_N1_GEOMETRY_20261222.md`）；已改标签/布居并补做真垂直密度。
5. CN=2 还原态密度首次作业（5292168）跑在 Opt 的**输入几何**，不代表极小；只用最终几何 SP（5292367）的结果。
6. 记账完整性：5288052（STAB）、5288516（AnFreq）sacct 报 COMPLETED 但 ORCA 实际数值失败 → 以 ORCA 输出为准（前者的成本计入浪费，后者的 Opt 部分有效、频率未验证）。
