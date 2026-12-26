# UER v1.2 — BOUNDARY：14 FINAL REPORT（草案，Round 24/120；非结题）

生成时间：2026-12-26（goal round 24）；分支 `research/uer-v1.2-boundary`；worktree `05_code/uer-v1.2-boundary`（基线 v1.1 `research/uer-v1.0` @ `bce3ae5d`，未触碰）。
**总体裁定不变：overall scientific closeout = NOT_ACCEPTED；MPIST = NOT_IDENTIFIABLE；multiscale independent information gain = NOT_ESTABLISHED；unified theory = NOT_ESTABLISHED。GATE-0 = PARTIAL；GATE-1..9 = NOT_TESTED。** 本文件是 24 轮工作后的汇总草案，不是确认性结论，也不替代各专项文档与输出文件。

## 1. 目标与执行摘要

目标：恢复最新仓库状态、冻结基线、在不覆盖 v1.1 冻结证据的前提下审计 RCI01–18 验收结论；建立 80-WP 寄存器/依赖图、12 条假说寄存器与预注册；实际执行第一批零新增量化算力分析（A01–A08、B01–B04、C01–C04、D01–D03、E01–E03、F01–F03、G01 源搜索），记录证据、测试、成本与诚实的负面/局限发现；除非证据通过冻结门，否则保持 NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE。

执行结果（Round 24 时点）：
- 80 个 WP：**DONE 25 / PARTIAL 10 / IN_PROGRESS 0 / NOT_STARTED 45**；首批 26 个 WP：**DONE 20 / PARTIAL 6 / IN_PROGRESS 0**（无 NOT_STARTED、无 IN_PROGRESS）。
- **v1.2 新增量化算力 0.0 core-h**；未提交任何 HPC 作业；v1.1 台账 652.47 core-h / 402 jobs 未动；v1.1 冻结证据 242 个文件 sha256 在 Round 10 与 Round 20 两次审计中均未变。
- 12 条假说全部仍为 **PROPOSED**；预注册已于 goal round 12 **FROZEN**（9 个规则文件哈希，假说仍 PROPOSED；此前所有分析均为探索性）。
- 测试：`tests/uer_v1_2` **35 passed**；v1.1 `tests/unified` 289 项可收集、未改动。
- 负结果 **38 条**；文档 15 份；注册资产 91 项（Round 20 审计时 83 项，其后新增 G02 回顾性评估、E13 GATE-4 与配对差异、E13 配对等）；v1.2 脚本位于 `scripts/uer_v1_2/`，输出位于 `outputs/uer_v1_2/`。

## 2. 已完成的工作（按任务组）

**A 组（基线、审计、预注册、规划）**：A01 冻结 v1.1 基线（HEAD `bce3ae5d`，242 文件 sha256 清单 `71cbefcee0d7…`）；A02/A03 逐条审计 RCI01–18 验收结论并建立问题追踪（`RECOVERY_ACCEPTANCE.csv`：9 SUPPORTED、7 CONDITIONALLY_SUPPORTED、RCI11 NOT_IDENTIFIABLE、RCI17 NOT_CONVERGED）；A04/A05 谱系图（314 资产 + 34 WP 节点、435 边）与泄漏审计（14 项：10 PASS、2 RISK、1 OPEN、1 N/A；design06 119 对有目标的对覆盖 34 个图分量、37 个溶剂跨折、cross_fold_pairs=0、DOI 不跨折）——A04/A05 已于 Round 25 闭合（A04 v2：555 节点/685 边、0 悬空边；A05 v2：16 项 = 11 PASS / 4 RISK / 1 N/A，三个 OPEN 项解决）；A06 功效模拟（n=9 power@ΔR²=0.10 仅 0.119；n=30 0.415；n=50 0.670；119 对聚类后 ICC 0.1 时 n_eff 96.7）；A07 预注册冻结（9 个规则文件 sha256；阈值：H1201–H1212、Holm 0.05 / BH FDR 0.10、GATE-4 相对改善 ≥10% 且 95% CI 不含 0 等）；A08 计算台账/资源预算（50/200/500 core-h 只是规划上限、非授权）。

**B 组（方法边界）**：B01 四个 Li⁺–溶剂络合物 × 3 层级对齐；B02 r2SCAN-3c vs wB97X-D4/def2-TZVP 垂直 EA：MAE 0.1158 eV、偏差 −0.1158、最大 0.1303、Pearson 0.9089、**Spearman 0.40、Kendall 0.3333**；常数偏移把 MAE 降到 0.0121 eV 但排序不变；TZVP→TZVPD 只动 EA +0.0157 eV，却使 Li Löwdin 自旋 MAE 0.1055（3/4 体系降约 0.13）；B03 排序稳定性：5 协议 × 4 溶剂，10 对协议 9 对反转；裸溶剂绝热 vs Li 络合物垂直/绝热 r2SCAN Spearman −1.0；B04 绝对值 vs 差分：差分响应可比、绝对值不可迁移。

**C 组（电子态/四点循环/配位）**：C01 19 个 NDO 态对（r2SCAN + wB97X）；C02 四点循环在 wB97X 下闭合 <1e−9 eV：EC2 trans EA_vert +1.01933 / EA_ad +1.76003 / λ0 0.74071 / λ+ 2.16869；cis +1.05219 / +1.32373 / 0.27154 / 0.00301；**DME CN=4 EA_vert −0.04079（不束缚）/ EA_ad +0.60152 / λ0 0.64231**；DME CN=3 +0.73523 / +0.94884 / 0.21361 / 0.12138；C03/C04：wB97X trans EC2 自由基 Li–O 1.890/1.898/**2.053** → CN=3，而 r2SCAN 第三接触 3.343 → CN=2（**方法依赖**）；trans 阳离子 CN=2；cis 自由基/阳离子 CN=2；trans 自由基一个 EC 羰基 C=O 拉长到 1.278 Å、环 C–O 1.408/1.478 不对称；cis 对称；能量 cis−trans E_opt +0.4345、ΔG +0.5351 eV；EA_elec trans 1.7600 vs cis 1.3237；→ **"弛豫使 Li 定域增强"不普适**（DME 增强，EC2-trans 崩塌，cis 保持 Li 中心）。C 组后续（C05–C14）需新算力，未做。

**D 组（液相宏观数据）**：D01 124 对 / 5190 点主表（dev_mean 复现 RCI04，最大差 5e−7；min 0.006774 / median 0.808311 / max 17.604289 / mean 1.5431）；D02 非理想性终点（119 有目标对 MAD 中位数：Looyenga 0.6122 < Lichtenecker 0.7640 < 摩尔线性 0.8083）；D03 候选池 124 行 + 采样设计（P1=34 对；到 30/50 对需 +21/+41 对；情景 31.5/63/126 core-h 只是规划；ICC 0.1 时 30/40/50 对 n_eff 24.4/32.5/40.6）；D04–D16 需新算力/实验，未做。

**E 组（物理信息 ML 与统计推断）**——本阶段最实质进展：
- E01：统一模型接口（fit/predict/predict_interval/estimate_cost/provenance/applicability/abstain/save/load）完整实现并实际调用，save/load 往返预测一致；区间为未校准的经验 90% 残差分位（实测覆盖 0.8403–0.9160），弃权规则未对照 GATE-6 验证；E02–E03：逐位复现 RCI10（mean MAE 1.3651；ridge_a1 R² 0.3064 / MAE 1.2707；elasticnet 0.3079/1.2624；Huber/L0a MAE 1.0559；graph5 下 L0b ElasticNet R² 0.4890 / MAE 1.1597（**单位修正后 0.4553 / 1.1522**）；LOSO 下 SVR/L0a R² 0.6981 / MAE 0.8248、GP/L0a 0.6751）。
- E04–E07：graph5 下线性/稀疏最佳、核/树/样条弱；LOSO 下排序反转（核方法最佳）；嵌套分组 CV（内层按 MAE 选超参）使 L0b ridge/EN 的 ~0.49 优势消失（0.2951/0.3184），仅 Huber 保持 L0b R² 0.4775（**单位修正后 L0b Huber 0.4010、L0a Huber 0.3920 反而最佳**）；20 次分组折重抽 elasticnet>均值基线 20/20、SVR>ridge 0/20 → graph5 型排序稳定、LOSO 反转是拆分类型效应；E07 补全 17 个 PubChem SMILES → 73/73 溶剂、119/119 对；覆盖偏差被证实（L0b ridge_a1 回到 0.4793 vs 86 对子集 0.0023）；结构-only 最佳 graph5 R² 0.1677（RDKit-desc ET）、LOSO 0.5359（Morgan Ridge α=10），仍低于 L0b（0.4890/0.6380；单位修正后 0.4553/0.6380）。
- E08：分块消融 + 20 次同维噪声/置换对照：经典描述符（0.4726）、氢键/组成对（0.4127）、stratum（0.4398）真实高于置换 p95；GFN2（0.2707 vs p95 0.3121）与 ORCA（0.3276 vs p95 0.3412）与噪声不可区分；**缺失指示对照 R² 0.4412 ≈ stratum** → 缺失模式本身极有信息；GFN2 完整仅 9/119 对、ORCA 27/119 → 电子描述符价值在当前覆盖下无法干净检验。
- E10：LOCO（34 分量）L0b 线性稳健（R² 0.49–0.51）；LOFO/留层塌缩（−1.6 至 −8.6）；去掉 4 对 formamide 后 L0b ridge 0.4793→0.1768、EN 0.4890→0.1795；去掉最大残差分量（8 对）→0.1631/0.0718；L0a 与 SVR 退化较小。**单位修正后方向相反**：L0a 的 LOFO 失败部分消失（ridge −0.0128→+0.1065），而 L0b 的 LOFO 崩溃更严重（ridge −1.7113→−2.0586、huber −1.1978→−2.0965），且 L0b 的“去 formamide”优势跌破 10%（ridge 0.0996→0.0282）。
- E12/E14：学习曲线（L0a 早饱和；L0b 需 ~57+ 训练对；~19 对时 L0b huber R² −1.4272 ± 1.2452）；Q4 产物包（137 行模型登记表、1666 行 OOF 预测与 E02/E04 逐位一致、57 行块消融、70 行模型×信息交互含排名反转、60 行分组泛化、12 行成本—精度前沿、50 行学习曲线）。
- E13：聚类 bootstrap（34 分量，B=2000）所有 ΔMAE vs 均值基线 CI 含 0；最差家族 sulfone（n=2）MAE 3.80–8.77、最差层 water（n=3）3.76–5.41；amide 主家族 5 对上均值基线 MAE 0.2032 优于所有拟合模型；逐对失败率 29.41–44.54%（最佳 L0b SVR 29.41%、胜率 70.59%）；覆盖率 |err|≤1.0 从 55.46% 到最高 78.99%（L0b ET）；**按冻结 GATE-4 阈值的探索性判定：0/14 模型通过**（C1 效应量 12/14；C2 保守合取 0/14，两套 bootstrap 有分歧；C3 组分外推仅 L0a SVR；C4 单一组分移除仅 L0a huber、L0b huber、L0b SVR）；配对差异 30 个比较仅 2 个 ΔMAE CI 不含 0（L0a huber 优于 L0a ridge/EN；huber 逐对胜率仅 30.25%/26.05%），0/30 个 ΔRMSE 显著，L0b 无显著配对差异。

**F 组（理论资产与决策）**：F01 DESIGN08 40 文件 sha256、THEORY_CHECKS 16/16 pass；F02 独立 numpy 复核：sup x(1−x)|x−1/2| = 1/(12√3) = 0.0481125224（x*=(3−√3)/6，密网格差 1.6e−14），见证 h_±=±10(x−1/2) 共享中点但端点相反，包络半宽 0.48112522；R(m) 复核：R(0.5)=1.202813060811328=L/(12√3)（差 3.9e−13，argmin m=0.5）；排序 LP demo：记录 D_min 0.659484 / D_max 7.906591，存储见证 D 值精确重现、约束满足（违反 8.9e−16），独立可行网格采样 1.499484/7.516734 位于 LP 区间内；F02 仍 PARTIAL（非零 δ、端点不确定性传播、可达性/合法性、采集包络未独立复核）；F03：AMBIGUOUS flag 已解决为记录一致（包络跨过命中带，中间可行 hit 见证存在；上一轮 flag 为误报）→ DONE。F04–F12（风险—覆盖率、最小信息集、成本临界比、决策策略）未做。

**G 组（外部数据）**：G01 10 个候选源记录，2 个 NIST ThermoML XML 下载解析（`10.1021/je9002515` NMA+DMA 新 DOI；`10.1016/j.jct.2011.07.021` 已在 design06 → 解析器交叉校验逐点一致 48/48、54/54，max diff 0.0）；G02 准备：NMA+DMA 外部集冻结（130 行 = 20 纯端点 + 110 混合物点；端点差 0.0；DOI 新但 DMA 组分已在 design06 → 组分级重叠；RK K=2：A0 −128.1935→−42.9222、RMSE 均值 0.3521 vs 零偏差基线 14.8971；许可未清；非盲）；**G02 回顾性 eps-only 外部评估**：Ridge(α=1)[eps_a, eps_b] 在 NMA+DMA 10 个温度上预测 13.3371→6.3153，观测 mean|dev| 24.5170→7.8951；MAE 5.5126、RMSE 6.2903、偏差 −5.5126、跨 T R² −0.432；零偏差基线 14.8971、训练均值基线 13.354、**神谕常数 4.4666（模型比它还差）**；L0a/L0b 因缺摩尔体积 V 仍无法评估（BLOCKER B004）→ G02 PARTIAL（盲外部测试未做）。

## 3. 诚实结论（可以说什么 / 不能说什么）

**可以说的**：
1. v1.1 RECOVERY 证据冻结且未变（242 文件哈希两次审计）；v1.2 为独立 worktree/分支上的可加工作，0.0 新 core-h。
2. 在 design06 119 对面板、预注册 graph5 折下：经典纯组分描述符 + 氢键/组成对描述符 + stratum 携带真实信号（高于置换 p95）；L0b 线性/稀疏模型 R² 0.46–0.49（先验固定超参；**单位修正后 0.38–0.46，且与 L0a 的差距缩小到 0.04–0.09，Huber 甚至翻转**）。
3. 该优势对**嵌套超参选择**（L0b ridge/EN 降到 0.30/0.32，仅 Huber 保持 0.4775；**单位修正后 L0b Huber 降到 0.4010**）、**家族/层外推**（LOFO/留层塌缩）、**去掉含 formamide 的 4 对或最大残差分量**（R² 降到 0.16–0.18）以及**训练样本量**（需 ~57+ 对；~19 对时 L0b huber 崩塌）高度敏感。
4. 排序在 LOSO 下反转（SVR/GP 最佳）；20 次分组重抽显示 graph5 型排序稳定 → **拆分类型主导**。
5. 聚类 bootstrap 下所有模型相对均值基线的 ΔMAE 95% CI 含 0；按冻结 GATE-4 阈值探索性判定 **0/14 通过**；配对比较仅 L0a huber 对 L0a ridge/EN 的 MAE 优势稳健（且逐对胜率仅 30%/26%）；模型在 29–45% 的对上不如均值基线。
6. 结构-only 表示在完整 119 对上未超过 L0b（**单位修正后 L0b 0.4553，仍高于 L0a 0.3702**）；电子单点块与同维噪声不可区分，且缺失模式本身有信息（完整覆盖仅 9/119 与 27/119）→ 电子描述符价值在当前覆盖下无法干净检验。
7. 外部 NMA+DMA 数据已冻结并刻画（强负偏差、随 T 减小、RK K=2 拟合良好）；最简 eps-only 模型只能捕捉趋势方向，定量上低于神谕常数且 R² 为负；非盲、非确认性；L0a/L0b 因缺 V 未评估。

**不能说的**：不能通过任何 Gate（GATE-1..9 仍 NOT_TESTED；GATE-4 的 0/14 是探索性应用，不改门状态）；不能声称任何假说被确认（12 条全 PROPOSED）；不能声称统一理论成立、多尺度独立增益成立、MPIST 可识别；不能把点估计/探索性结果当确认性证据；不能把 D03 情景成本当报价；不能把 NMA+DMA 回顾性评估当盲测或外部验证通过；不能把合成 DESIGN08 见证当真实溶剂反例。

## 4. 资源与成本

- v1.2 新增量化算力 **0.0 core-h**；未提交任何 HPC 作业；v1.1 台账 652.47 core-h / 402 jobs 未动。
- 规划上限 50/200/500 core-h 与 D03 情景 31.5/63/126 core-h 均**不是授权、不是报价**；L2/L3 与补齐 GFN2/ORCA 覆盖未估价。
- 非算力外部访问：17 次 PubChem PUG REST 结构查询（17 个 InChIKey→SMILES，缓存于 `08_evidence/uer_v1_2/external/raw/pubchem_smiles_lookup.json`）；2 个 NIST ThermoML XML（原始文件在本地工作区，未再分发）。

## 5. 尚未完成与阻塞

- **首批未闭合（Round 25 后）**：B02、D02、E01、E02、E07、E08、E10、E14、F02、G01、G02 等 11 个 PARTIAL 的具体剩余项见 `registry/uer_v1_2/WP_REGISTER.csv` 备注；A04、A05 已闭合。
- **BLOCKERS**：B005（摩尔体积跨论文尺度混用：仓库内无可用逐组分独立参照，需回到原始论文核对；所有“单位修正后”数字为候选）；B001（外部数据集不足，部分由 G01 新源缓解但仅 1 个新 DOI）；B002（wB97X NDO 缺 DME CN=2、n=1 → 需新 HPC，未授权）；B003（无湿实验 → G03 NOT_TESTED）；B004（NMA+DMA 无密度 → 缺 V → L0a/L0b 无法外部评估）。
- **需新算力（未授权、未提交）**：C05–C14（NDO 补全、弥散基组/电子束缚审计、弛豫路径/势垒、前瞻预测）；D04–D16（L1/L2/L3 新对、新二元/温度外推）；补齐 GFN2/ORCA 电子覆盖；小规模 L1 二体试点。
- **外部**：许可正式核查；盲外部测试数据（未见过、含完整 V/密度）；湿实验（G03）。
- **文档**：`12_NOVELTY_ASSESSMENT.md`（新颖性评估，草案）；本文件为 Round 24 起草、Round 25 更新计数，后续轮次若继续工作应继续更新。

## 6. 复现与审计

- 重建：`"$PY" -X utf8 scripts/uer_v1_2/audit/build_wp_register.py` → `"$PY" -X utf8 scripts/uer_v1_2/reporting/build_v12_docs.py`；测试：`"$PY" -X utf8 -m pytest tests/uer_v1_2 -q -p no:cacheprovider`（35 passed）。
- 两次中期审计：`outputs/uer_v1_2/audit/MIDTERM_AUDIT_R10.json`、`MIDTERM_AUDIT_R20.json`（19/19 checks PASS）；冻结清单 `outputs/uer_v1_2/baseline/EVIDENCE_MANIFEST.json`（242 文件 sha256）。
- 详细发现见 `docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md`（§1–20）、负结果 `09_NEGATIVE_RESULTS.md`（1–36 条）、中期结论 `11_SCIENTIFIC_CONCLUSIONS.md`、可复现性 `13_REPRODUCIBILITY.md`、下一步 `15_NEXT_RESEARCH.md`。

---

## 附录 U（单位尺度更正，Round 29–35）

**背景**：design06 的纯组分摩尔体积 V_a/V_b 在不同论文之间混用了两种尺度（L/mol 与 cm³/mol；150 个（论文 × 组分）记录中 45 个在 cm³/mol 尺度，74 个溶剂中 19 个在不同论文里带有两种尺度）。该问题继承自上游数据摄入（design06 逐行复制 design04/design05 的体积列），并非 v1.2 引入。

**判定**：用 **InChIKey 键控的结构推导摩尔质量**（RDKit MolWt，来自仓库 identity master + E07 的 PubChem 缓存）判定每条记录的单位分支（ρ·V 对 L/mol、ρ·V/1000 对 cm³/mol）。171 条记录全部有参照，**模糊 0 条**（相对误差 >5%），所选分支的相对误差中位数 **2.9×10⁻⁴**。

**影响台账**（`outputs/uer_v1_2/q4/UNIT_ARTEFACT_CONSOLIDATED.csv`，127 行；其中 95 行有数值配对、**75 行变化、5 行符号翻转**）：

| 条目 | 原值 | 单位修正后 |
|---|---|---|
| L0b−L0a R² 差距（Ridge） | 0.1729 | **0.0381** |
| L0b−L0a R² 差距（ElasticNet） | 0.1811 | **0.0851** |
| L0b−L0a R² 差距（Huber） | 0.1366 | **-0.0076**（符号翻转） |
| L0b Huber 嵌套 CV R² | 0.4798 | 0.401 |
| L0a Huber 嵌套 CV R² | 0.3212 | **0.392**（成为最佳嵌套模型） |
| L0b LOFO（ridge）相对 MAE 改善 | -1.7113 | **-2.0586**（崩溃更严重） |
| L0b 去 formamide（ridge） | 0.0996 | **0.0282**（跌破 10%） |
| 摩尔体积块高于置换 p95？ | 否 | **是** |
| GATE-4 的 C4（L0b ridge） | 通过 | **不通过** |

**单位无关（结论不变）**：classical descriptors 0.4726；hbond-pair descriptors 0.4127；stratum 0.4398；eps-only base 0.3392；no model's relative MAE improvement passes a bootstrap CI in either variant。

**必须重述的结论**：特征集优劣（L0b vs L0a）、模型优劣（Huber 在 L0a 还是 L0b）、鲁棒性四连击（LOFO / 去 formamide）、CI 排除集合、GATE-4 的 C4。

**未闭合**：B005 —— 仓库内没有可用的逐组分独立参照（design04 源表的 `mw1/mw2` 在 2788 行中有 1264 行（45%）与 `ik_a/ik_b` **互换**，不能充当参照），真正核对**原始论文写明的摩尔体积**属外部工作。**因此所有“单位修正后”数字是候选而非定稿。**
