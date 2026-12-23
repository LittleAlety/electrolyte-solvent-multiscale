# UER v1.1 — RECOVERY & INTEGRATION 统一证据审计（RCI18；2026-12-23 首轮进展）

本文件汇总用户验收意见列出的 RCI01–RCI18 的执行状态、更正内容、证据文件与仍开放项。**不宣布 UER 整体科学结题**：CONFIRMATION 执行阶段 CONDITIONALLY_ACCEPTED；DME 垂直弥散—弛豫集中 CONDITIONALLY_SUPPORTED；EC 配体中心还原态为重要新证据、待高层级确认；多尺度信息独立增益 NOT_ESTABLISHED；MPIST NOT_IDENTIFIABLE；整体 NOT_ACCEPTED。

## 1. RCI01–RCI09（P0）状态

| 编号 | 任务 | 状态 | 关键结果/证据 |
|---|---|---|---|
| RCI01 | ZPE 校正 EA 符号勘误 | **DONE** | CN=4 wB97X/TZVP：EA_ZPE = EA_elec + (ZPE_cat − ZPE_rad) = 0.6015 + 0.0146 = **+0.6161 eV**（原 +0.5869 错）；H 基 +0.6125、G 基 +0.6394 不变；已改 JSON/md/脚本/状态/测试。`RCI01_RCI03_CORRIGENDUM.md` |
| RCI02 | n=3 统一初态参考 | **DONE** | A 解离候选：相对 CN=5 +0.4748 eV；相对最低阳离子 CN=6 **+0.2661 eV**；B 保留 CN=6：相对 CN=6 −0.1717 eV（相对 CN=5 +0.0370）；A 比 B 低 0.4378 eV。A 频率未验证、STAB 数值失败、分离碎片极限未算 → 非已确定首选路径。`CFM09_*` 的 `channel_energy_references`、`RCI01_RCI03_CORRIGENDUM.md` |
| RCI03 | Δρ 可估/不可估冲突 | **DONE** | 可估：n1 真垂直 0.998394、n2 CN3 vertical 0.99965、n2 CN4 vertical 0.99974、n2 CN4 relaxed 0.99962，及 150³ 0.999544、wB97X 120³ 0.999574（5 个合法 n=2 变体 + n1）。不可估/未算：n2 CN2 relaxed、TZVPD、EC2 trans/cis、CFM09 A、CFM09 B、旧 n1 错配对、n2 CN3 relaxed r2SCAN。CFM26 CN3 relaxed 抄写行（VorLi 0.3851/rms 2.842）已置空；判定不变。`RCI03_DRHO_ESTIMABILITY_AUDIT.json/.md/.csv` |
| RCI04 | 恢复 design06 118/124 体系 | **DONE** | `outputs/design06` 已在仓库：5190 点、4323 interior、368 曲线、124 对、37 DOI、36 个 pair–DOI 图分量；非 external 119 对（全部有 dev_mean）；BR02 训练口径 118 对（n≥8）。`points.csv.gz`/`main_tasks.csv.gz` 原始 SHA256 与 manifest 一致；`curves.csv`/`data_diagnostics.json` 仅 LF/CRLF 行尾差异（LF→CRLF 后 SHA256 精确匹配）。`RCI04_DESIGN06_PANEL_RECOVERY.json`、`RCI04_DESIGN06_PAIR_PANEL.csv` |
| RCI05 | 恢复 BR02 独立实验数据 | **DONE** | 全部 8 个 BR02/H01/C10 登记资产存在；EPS 33 行（11 组成 × 3 温度）、DERIVED 11 行、V^E Table 4 与密度派生值齐（最小 −2.99 vs −4.733 cm³/mol，最大差 1.801）。DOI 与 pair 均不在 design06。**更正 CFM19（V^E 可估）与 CFM20（独立数据已恢复，回顾性）**。`RCI05_BR02_RECOVERY.json` |
| RCI06 | 恢复 n=9 L1 特征/标签 | **DONE** | 来自 `U11_C10_SYNERGY_VS_NONIDEALITY.csv`（9 个 verified_minimum 对，排除 ethanol+formamide saddle）；`docs/RCI06_N9_L1_TABLE.csv`。复现 H01：LOO R² 0.2107 → 0.6959，ΔR² 0.4852（p=0.0075，2000 置换）；**CFM22 的"标签不存在"作废**。`RCI06_RCI11_N9_L1_RECOVERY.json` |
| RCI07 | 纯液体 vs 混合物面板分离 | **DONE** | `RCI07_PANEL_SEPARATION.json/.md`：面板 A（纯液体 100）、B（design06 124 对）、C（BR02）、D（MD 7 溶剂）严格分开；更正 CFM19–25 作用域。 |
| RCI08 | 原始 20 问逐字恢复 | **BLOCKED_INPUT / NOT_RECOVERED_VERBATIM** | 工作区检索无原始逐字清单；仅 `CFM30_20QUESTIONS_ANSWERS.md`（按主题自拟）；需用户提供原文或文件路径。`RCI08_ORIGINAL_QUESTIONS_STATUS.md` |
| RCI09 | 完整 DOI 与共享溶剂分组审计 | **DONE** | 纯液体面板：43/100 分子有 >1 DOI（最多 11）；dominant-DOI LODO 泄漏 43/100；完整分子–DOI 图 7 分量（最大 60 分子）；leave-one-component-out：Ridge −2.9718、ExtraTrees +0.1941、RF +0.1429、ElasticNet −0.6177、HGB +0.0046。design06：main folds 是 pair–DOI 图分量（36，跨 fold 无 shared pair/DOI），但 **37 个溶剂出现在多个 fold**；加入共享溶剂边后 124 对合并为 **1 个连通分量** → solvent-identity-independent split NOT_ESTIMABLE。`RCI09_SOURCE_GROUPING_AUDIT.json`、`RCI09_PURE_PANEL_DOI_COMPONENTS.csv` |

## 2. RCI10–RCI12（P1，零新算）状态

| 编号 | 任务 | 状态 | 关键结果 |
|---|---|---|---|
| RCI10 | L0 混合物强基线重跑 | **DONE** | design06 119 个有 dev_mean 对，pre-registered 5 图分量 fold。L0a 端点（eps_a,eps_b,V_a,V_b）：Ridge R² 0.3064/MAE 1.2707；ElasticNet 0.3079/1.2624；RF 0.0076；ExtraTrees 0.0208；HGB 0.0995。L0b 加纯组分描述符（MW/TPSA/HBD/HBA/LogP/dipole_product/hb_complement/stratum）：Ridge 0.4793、ElasticNet 0.4890、RF −0.0541、ExtraTrees −0.0067、HGB 0.1640。**BR02 外部（eps 端点模型）**：预测 dev_mean 4.38（Ridge）/5.66（RF）/5.40（ET）vs 观测 11.569（低估 −5.9 ~ −7.2）→ L0 端点模型对强非理想体系失败。`RCI10_MIXTURE_L0_BASELINE.json`、`RCI10_L0_PAIR_METRICS.csv` |
| RCI11 | L1 共同样本增量价值复验 | **DONE（探索性，非独立确认）** | 9 对：LOO ΔR² +0.4852 复现；共享溶剂图 2 分量（dmso+water 孤立 + 8 对连通）；leave-one-solvent-out：L0 R² 0.4049 → L0+L1 0.8097（ΔR² +0.4048）；删单个溶剂的 LOO ΔR² 范围 **−0.192（删 formamide）~ +0.8635（删 ethanolamine）**；bootstrap 95% CI [−0.126, 0.901] 含 0。结论：EXPLORATORY_POSITIVE_ON_LOO_ONLY / NOT_SOURCE_INDEPENDENT。 |
| RCI12 | L2/L3 真实共同样本覆盖矩阵 | **DONE** | 纯液体面板：L0 100/100、L1 0、L2 0、L3 6/100、L4 0。design06：L0 124/124、L1 9/124（7.3%）、L2 4/124（3.2%）、L3 两端点 6/124（4.8%）、L4 124/124；**L1∩L2∩L3∩L4 共同样本 2 对**（dmf+formamide、ethylene_glycol+formamide）→ 增量价值仍 NOT_ESTIMABLE（样本太小，不是无数据）。BR02：L0 有、L1/L2 无、L3 仅 formamide 端在 7 溶剂集、L4 11 组成。`RCI12_COVERAGE_MATRIX.json/.csv` |

## 3. RCI13–RCI17（P1，需计算/数据）状态

- **RCI14（CN=3 阳离子频率及 ZPE 校正）— DONE_WITH_LIMITATION**：job **5322095** 完成（00:32:30，2.1667 core-h，TERMINATED NORMALLY）：93 模式，但**有 1 条虚频 −11.13 cm⁻¹**（最低实频 19.00、48.55、55.78、57.75、80.58）→ wB97X 下 **CN=3 阳离子是浅鞍点，不是频率验证极小**。**暂定**值：电子绝热 EA +0.9492 eV（AnFreq 能量）/ +0.9494 eV（Opt 能量）；**ZPE 校正 EA +0.9779 eV**（ΔZPE = +0.0287 eV）；H 基 +0.9508 eV；G 基 +1.0187 eV。→ CN=3 的 ZPE 校正 EA 由 NOT_ESTIMABLE 变为**可估但暂定**；需在 wB97X 下重优化阳离子（或调整收敛判据）才是验证极小。证据 `RCI14_CN3_CATION_FREQ.json`。
- **RCI13（EC 配体中心弛豫态 STAB 及高层级补证）— DONE（含限制）：r2SCAN-3c/SMD STAB 稳定 + wB97X-D4/def2-TZVP/SMD Opt/AnFreq 完成 → wB97X 极小已用频率确认（0 虚频）**：job **5322096**（r2SCAN STAB，00:01:07，0.0744 core-h）：在 trans 派生配体中心松弛极小几何上最低稳定性本征值 **+7.611e-02 → 波函数稳定**（E=−692.267320806796 Eh，S²=0.753746）。**高层级**：从该 r2SCAN 几何出发，**wB97X-D4/def2-TZVP/SMD Opt（job 5325047，03:28:57，13.9299 core-h，72 循环收敛）** 得到不同几何（Li–O 1.891/1.898/2.052 Å，CN=3；r2SCAN 为 1.735/1.881 Å，CN=2；该 r2SCAN 几何上 wB97X 单点 −692.837942 Eh → 弛豫 −0.1725 eV；E=−692.844282211021 Eh，S²=0.753241）→ **r2SCAN 松弛几何在 wB97X 下不是驻点**。在该 wB97X 几何上 **AnFreq（job 5329584，00:23:31，1.5678 core-h）**：57 模式、**1 条虚频 −8.31 cm⁻¹**（H 主导、最软；最低实频 14.79、25.75、51.48、63.13、120.2 cm⁻¹；ZPE 0.15258675 Eh，H −692.67856159，G −692.73166590）→ 该几何在 wB97X 下是浅鞍点，不是频率验证极小。**沿虚频模式位移 0.15 Å（最大原子位移）后重优化（opt2，job 5330237，00:25:20，1.6889 core-h，9 循环收敛）** 回到几乎相同几何（Li–O 1.890/1.898/2.053 Å；E=−692.844278556 Eh，S²=0.753243；比第一次高 3.7e-6 Eh≈0.0001 eV）；**第二次 AnFreq（job 5331720，00:26:31，1.7678 core-h）**：57 模式、**0 虚频**（最低实频 12.59、25.23、27.37、50.36、63.86 cm⁻¹；ZPE 0.15266344 Eh，H −692.67761366，G −692.73272114）→ **wB97X-D4/def2-TZVP/SMD 的极小已用频率确认**。**限制**：(1) wB97X 极小几何与 r2SCAN 松弛几何不同（Li CN 2→3），是高层级的另一个驻点；(2) 未在 wB97X 重算自旋/电子密度，"配体中心"标签属 r2SCAN 密度分析；(3) 无 wB97X EC2 阳离子参考，不导出 wB97X EA。证据 `RCI13_EC2_LIGAND_STAB.json`、`RCI13_EC2_HIGHER_LEVEL.json`。
- **RCI15（Hirshfeld 与自然差分轨道）— PARTIAL_DONE**：已完成 CN=4 两双齿 DME 还原态（垂直/弛豫两形态）的 **Hirshfeld（stockholder）自旋布居**（jobs 5322556/5322557，r2SCAN-3c/SMD，共 0.1978 core-h）：**Li Hirshfeld 自旋 0.2736（垂直）vs 0.6274（弛豫）**，总自旋 0.9997。分区层级 Mulliken > Hirshfeld/Loewdin > Voronoi 保持；垂直态在所有分区下都不是 Li 定域 → Mulliken>1 是分区伪影，弥散性质对分区稳健。**未做**：自然差分轨道（需波函数/密度矩阵级分析，不能仅凭 cube 完成）；n=1/CN=2/CN=3/EC2 的 Hirshfeld 未跑。证据 `RCI15_HIRSHFELD_PARTITION.json`。
- **RCI16（合法 Li 盐力场参数与最小 MD 试点）— 参数存在但未经验证 + 已做探索性 MD 试点**：**更正**——此前"无 Li 参数"是错的（SMIRKS 用原子序数写法 `[#3+1:1]`，不是元素符号 "Li"）。openff-2.1.0/unconstrained-2.1.0/2.2.1 有 Li+ 的 LibraryCharge（+1 e）与 vdW（σ 1.826342 Å、ε 0.0279896 kcal/mol）以及卤素参数；NAGL（openff-gnn-am1bcc-1.0.0.pt）可给 PF6⁻/TFSI⁻/FSI⁻ 赋电荷（和 −1.0），系统可构建。**但这些是通用中性有机 SAGE 参数，工作区没有任何 Li⁺/阴离子参数的实验验证** → 验证状态仍 BLOCKED_INPUT。已运行**探索性**最小 MD 试点（`rci16_li_salt_md_pilot.py`）：100 EC + 6 Li⁺ + 6 PF6⁻（1048 原子，盒边 2.3458 nm，假设密度 1.25 g/cm³，298.15 K），3 个 seed ×（10 ps 平衡 + 40 ps 生产）+ 1 个 seed ×（20 ps 平衡 + 120 ps 生产），CPU。结果：Li–O 第一峰 0.195–0.205 nm，Li–O 配位数 2.09/2.13/2.34/2.49（均值 2.26，sd 0.19，n−1）；Li–F 第一峰 0.215 nm，Li–F 配位数 5.33/4.97/4.83/4.64（均值 4.94，sd 0.29，n−1）→ 接触离子对。**仅探索性**：通用未验证离子参数、轨迹短且未做收敛检查、无 NPT；**不能**作为真实 LiPF6/EC 电解液结构或电导的证据；RCI16 验证状态仍 BLOCKED_INPUT。证据 `RCI16_LI_SALT_FF_AUDIT.json`、`RCI16_SALT_MD_PILOT.json`。
- **RCI17（多种子 MD 收敛与误差分离）— DONE（结果 NOT_CONVERGED at 100 ps）**：新跑 5 个独立速度 seed 的 DMSO 216 分子固定电荷 MD（openff-2.1.0 + NAGL，PME，与 U11-D04 相同设置；30 ps 平衡 + 100 ps 生产，每 seed 500 采样，CPU 16 线程本地；seed 20261231–20261235）。新系综：**ε = 32.284 ± 8.9011**（sd，n=5；范围 21.5452–43.5955，CV 27.6%）；**Kirkwood g = 3.428 ± 1.2365**（范围 1.8991–5.0662，CV 36.1%）；cross/total = 0.673 ± 0.128。**误差分离**：between-seed ε sd 8.9011 vs 运行内 8 块平均 SE 0.8572（比值 10.4×）；g sd 1.2365 vs 块平均 SE 0.7207（比值 1.7×；逐 seed 块 SE 0.41–1.21，本身大且不稳）→ **seed-to-seed 离散主导误差预算**，单次运行的块 SE 不是 ε 的有效不确定度。与 CFM15 的 NOT_CONVERGED 一致；CFM16 的固定电荷介电偏差分解仍 NOT_IDENTIFIABLE。历史 600 ps 5-seed 系综（ε 44.49 ± 10.82、g 2.696 ± 0.724）与本次 100 ps **长度不匹配，仅描述性对比**（新 ε 均值偏低但 sd 8.9，二者重叠，不能归因于运行长度）。**不主张**已收敛的介电常数或“所需运行长度”。证据 `RCI17_MD_MULTISEED.json`；事故记录 `RCI17_MD_INCIDENT_RECORD.md`。

## 4. 更正与作用域变化总览

- ZPE 校正 EA：+0.5869 → **+0.6161 eV**（RCI01）。
- n=3：+0.4748（CN=5 参考）→ 同时报告 **+0.2661**（CN=6 统一参考）；表述从"首选通道"降为"电子能最低候选，未频率/STAB/碎片极限验证"（RCI02）。
- Δρ：n2 CN3 vertical、n2 CN4 vertical/relaxed 可估；n2 CN2 relaxed/TZVPD/EC2/CFM09 A/CFM09 B/旧 n1 对不可估或未算；n2 CN3 relaxed r2SCAN 密度未算，CFM26 抄写值已清（RCI03）。
- CFM19：V^E **ESTIMABLE_FROM_BR02_ASSETS**（11 组成；Table 4 −2.99 vs 密度派生 −4.733，差 1.801）。
- CFM20：BR02 **RECOVERED**（33 ε 点 + 11 V^E 点；回顾性、单体系）；E01 其他 5 候选仍未取得。
- CFM21：仅纯液体面板；dominant-DOI 分组有泄漏（43/100），改称 dominant-DOI-grouped validation；7 分量重算结果见 RCI09。
- CFM22：n=9 表已恢复；历史 LOO ΔR² 0.4852 可复现；共享溶剂复验仍为探索性、非独立确认。
- CFM23–25：NOT_ESTIMABLE 仅对纯液体面板 A；design06 混合物面板 B 覆盖 L1 9/124、L2 4/124、L3 6/124、L4 124/124，共同样本 2 对。
- CFM26：CN=3 relaxed r2SCAN VorLi/rms 抄写错误已置空；判定 ACCEPT 5 / ESCALATE 7 / ABSTAIN 1 不变。

## 5. 计算成本、测试与 Git

- 台账：**425.42 core-h / 292 条**（RCI13 高层级新增 5325047 Opt 13.9299、5329584 AnFreq 1.5678、5330237 opt2 1.6889、5331720 freq2 1.7678 core-h；另含 5322096 STAB 0.0744、5322556/5322557 RCI15 Hirshfeld 0.1978、5322095 RCI14 2.1667 core-h）；HPC 队列为空（2026-12-23 21:30 CST 核对）；CFM 阶段 119.67 core-h / 70 作业，29.6%；浪费 3.9268 core-h，3.3%。
- 已无运行中作业（HPC 队列为空）。**RCI17 新 MD**：5 seeds ×（30 ps 平衡 + 100 ps 生产）DMSO 216 分子，本地 CPU（OpenMM，16 线程），每 seed 墙钟 170–277 s，2026-12-23 16:12–16:31 CST 完成；不属 ORCA 作业，台账 core-h 不变（406.47 / 288）。
- **数据完整性事故（RCI17，2026-12-23 ~16:01）**：为 RCI17 做成本基准时直接运行 `md_dipole_decomposition.py`（`--n-mol 64 --prod-ps 10 --seed 991`），该脚本固定写 `U11_D04_methanol_dipole_decomp.json`，覆盖了历史 216 分子 / 30 ps + 200 ps 甲醇文件（CFM15 `run_length_sensitivity.methanol` 与 CFM16 数据源）。已据 `CFM15_PURE_MD_CONVERGENCE.json` 等已登记证据重建派生量（eps 15.213、g 2.946、se 0.533、cross_over_total 0.6606、200 ps、216 分子、10000 采样），丢失的 5 个原始字段（self_term_sum_mu2、cross_term、total_M2、mean_mu2_per_molecule、timing_s）**置 null 不编造**；覆盖时的基准输出（64 分子、10 ps、eps 2.832、g 2.364）无效已弃用。重跑 CFM16 脚本后甲醇行不变（−2.65%）。脚本已加 `--tag` 防护（新运行写独立文件名），详见 `docs/RCI17_MD_INCIDENT_RECORD.md`。档案在 `07_runs/`（不入 git），仅本地磁盘。**无结论性影响。**
- 测试与资产在提交前由 register_v11_assets.py 刷新并用 `pytest tests/unified -q -p no:cacheprovider` 验证（见 git 提交信息与 state）。

## 6. 仍需用户/后续轮次

1. **RCI08**：请提供原始 20 问逐字文本或文件路径；否则只能保留按主题重建的 FAQ（不冒充原文）。
2. **RCI13/RCI14**：RCI13 已完成 r2SCAN STAB 与 wB97X-D4/def2-TZVP/SMD Opt+AnFreq（含虚频跟随重优化与第二次 AnFreq）→ wB97X 极小频率确认（0 虚频，E −692.8442786 Eh），但 wB97X 几何与 r2SCAN 松弛几何不同（Li CN 3 vs 2），且未在 wB97X 重算密度；RCI14：CN=3 阳离子含 1 条 −11.13 cm⁻¹ 虚频 → 浅鞍点，CN=3 ZPE 校正 EA 暂定 +0.9779 eV。若需验证的 CN=3 阳离子极小，应在 wB97X 下重优化并重跑 AnFreq。
3. **RCI15/RCI16/RCI17**：Hirshfeld 已做（NDO 仍开放）；RCI16 参数存在但未经验证（验证仍 BLOCKED_INPUT；探索性试点已做，非科学结论）；RCI17 多种子 MD 已跑 → **NOT_CONVERGED at 100 ps**（seed-to-seed 离散主导）。若需要收敛的介电常数，需更长/更好的采样（远超本轮本地 CPU 预算）。
4. **RCI18**：本文件已按 RCI13–RCI17 的结果更新（2026-12-23）；总体裁定不变（NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE）。
