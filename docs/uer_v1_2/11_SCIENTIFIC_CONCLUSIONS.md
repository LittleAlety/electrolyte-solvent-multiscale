# UER v1.2 — BOUNDARY：11 SCIENTIFIC CONCLUSIONS（中期，Round 10/120）

生成时间：2026-12-26；所有数值可在 `outputs/uer_v1_2/` 与 `docs/uer_v1_2/10_FIRST_BATCH_FINDINGS.md` 复核；**零新增量化算力**（v1.2 迄今 0.0 core-h 新计算；仅网络结构查询与外部数据抓取）。

> 总体裁定（不变）：**overall scientific closeout = NOT_ACCEPTED；MPIST = NOT_IDENTIFIABLE；multiscale independent gain = NOT_ESTABLISHED；unified theory = NOT_ESTABLISHED**。GATE-0 = PARTIAL，GATE-1..9 = NOT_TESTED。以下均为中途判断，不是结题。

## 1. 对 Q1–Q5 的中期回答

**Q1（单分子信息的充分性）** — *部分证据，既非确认也非否定。*
- 证据等级：E1（单体系/小样本内部复现），n=4 个 Li⁺–溶剂络合物的垂直 EA 对齐（B01–B04）：r2SCAN-3c 相对 wB97X-D4/def2-TZVP 的 EA MAE 0.1158 eV、最大 0.1303 eV；Pearson r=0.9089 但 **Spearman 0.40 / Kendall τ 0.333**；常数偏移把 MAE 降到 0.0121 eV 却不改变排序。
- 弥散增广（TZVP→TZVPD）只改变 EA +0.0157 eV，但 Li Löwdin 自旋 MAE 0.1055（3/4 体系下降 ~0.13）。
- 结论：**排序充分性 ≠ 绝对值充分性；相关高 ≠ 排序可用；布居的基组收敛与否与能量不联动。** 尚不能说哪类性质/家族/容差下单分子信息足够（B05–B08 未做）。

**Q2（环境/配位/构象/电子态）** — *机制证据在累积，但只有 E1。*
- C02 四点循环闭合（<1e-9 eV）于 wB97X：EC2 trans EA_vert +1.01933 / EA_ad +1.76003 / λ0 0.74071 / λ+ 2.16869 eV；EC2 cis +1.05219 / +1.32373 / 0.27154 / 0.00301；DME CN=4 **EA_vert −0.04079（不束缚）** / EA_ad +0.60152 / **λ0 0.64231** / λ+ 0.30249；DME CN=3 +0.73523 / +0.94884 / 0.21361 / 0.12138。→ DME CN=4 的表观正绝热 EA 几乎全部来自中性重组能。
- C01/C03：19 个 NDO 态对；6 个有实空间证据。分区层级 Mulliken > Löwdin ≈ NDO > Hirshfeld > Voronoi 在全部 6 个态一致；NDO Li Löwdin 权重（AO 空间）与 Voronoi 实空间分数不能互换。
- C04：trans EC2 自由基的 Li 配位数**方法依赖**（wB97X：1.890/1.898/2.053 Å → CN=3；r2SCAN：第三接触 3.343 Å → CN=2；trans 阳离子 CN=2；cis 自由基/阳离子 CN=2）。配体中心的 trans 自由基伴随一个 EC 的 C=O 拉长到 1.278 Å、环 C–O 不对称 1.408/1.478 Å；cis 自由基对称。
- 结论：**"弛豫使 Li 定域增强"不是普适规律**（DME CN=4/CN=3 增强；EC2-trans 崩塌 0.8342→0.0366 (r2SCAN) / 0.9465→0.0459 (wB97X)；cis 保持 Li 中心）。无 cis↔trans 路径/势垒；cis 阳离子无频率验证极小；无 CST/避免交叉证据。

**Q3（液相宏观性质与多体信息）** — *只有基线与覆盖审计，没有多体数据。*
- D01/D02：124 对、5190 点主表；重算 `dev_mean` 与 RCI04 逐对一致（max|diff| 5e-7；min 0.006774/median 0.808311/max 17.604289/mean 1.5431）。119 有目标对 MAD 中位数：Looyenga 0.6122 < Lichtenecker 0.7640 < 摩尔线性 0.8083。带符号均值近零是构造性质，不可单独作主终点。
- D03：候选池 P1（高非理想性、无 L1、≥10 点）= 34 对；L1 至 30/50 对需 +21/+41 对（情景 31.5/63/126 与 61.5/123/246 core-h，仅规划）；34 个图分量下 ICC 0.1 时 30/40/50 对 n_eff = 24.4/32.5/40.6。
- G01：实际抓到并解析 2 个 NIST ThermoML 文件；**`10.1021/je9002515`（NMA+DMA）相对 design06 是新 DOI**：130 介电常数行 + 130 电导率行，303.15–393.15 K；90 个内点摩尔分数线性偏差 **全部为负，均值 −14.8971，范围 −33.2302 至 −3.447**。`10.1016/j.jct.2011.07.021` 已在 design06 中（非独立），但解析的 eps_meas 与 design06 逐点一致（48/48、54/54，最大差 0.0）→ 解析器交叉校验通过。
- 结论：多体（L2/L3）共同覆盖仅 2 对 → **多尺度独立增益仍 NOT_ESTABLISHED**；NMA+DMA 是强氢键酰胺，不能直接外推为碳酸酯/醚电解液溶剂的验证。

**Q4（物理信息进入 ML 后的独立增益）** — *本阶段最实质的量化进展；结论对拆分与超参高度敏感。*
- E03 逐位复现 RCI10（mean MAE 1.3651；ridge_a1 R² 0.3064/MAE 1.2707；elasticnet 0.3079/1.2624）。
- graph5 折、固定超参：线性/稀疏最佳（L0b ElasticNet R² 0.4890/MAE 1.1597；L0a Huber MAE 1.0559）；核/树/样条弱（R² ≤ 0.16，除 poly2 0.41）。**单位修正后**：L0b ElasticNet 0.4553/1.1522、L0a Huber R² 0.3914、Huber MAE 1.0672。
- LOSO（73 溶剂）：排序反转——SVR/L0a R² 0.6981/MAE 0.8248、GP/L0a 0.6751，优于线性 L0a（ridge 0.5129）。
- **嵌套分组 CV（内层按 MAE 选超参）**：ridge 选 α=10–100 → L0b ridge R² 0.2951、elasticnet 0.3184（先验固定时的 0.4793/0.4890 消失）；**Huber 保持最佳（L0a 0.3212/1.0548；L0b 0.4775/1.0651）**。**单位修正后**：L0b Huber 0.4010/1.1405，L0a Huber 0.3920/1.0646 → 最佳嵌套模型变为 L0a Huber。
- **折重抽（20 次，34 分量分组 5 折）**：elasticnet > mean baseline 20/20；SVR > ridge 0/20；线性 R² SD ≈ 0.07–0.10。→ graph5 型排序稳定；LOSO 反转是拆分类型效应。
- **聚类 bootstrap（34 分量，B=2000）**：除 Huber/L0a R² 外所有 R² CI 跨 0；**全部 ΔMAE vs 均值基线的 95% CI 含 0**（如 Huber/L0a −0.3092 [−1.0397, 0.4101]）。→ 点估计改善真实，但 34 簇不足以与抽样波动区分。
- E07：补全 73/73 溶剂（17 个 PubChem SMILES）后全 119 对重跑——**覆盖偏差被证实**（同一 L0b ridge_a1 全 119 对 R² 0.4793 vs 86 对子集 0.0023）；结构-only 表示在 graph5 下最佳 R² 0.1677（RDKit-desc ExtraTrees）、LOSO 最佳 0.5359（Morgan Ridge α=10），均低于 L0b 参照（graph5 0.4890，LOSO 0.6380）。
- 结论：**L0 误差不是"L1 缺失的 49%"**（旧解释已纠正）；L1 独立增益只能在新共同面板上检验（当前 n=9，功效 0.12–0.26）。H1206/H1209 得到直接证据支持其"条件性/模型依赖"的一面。

**Q5（决策与最小信息）** — *只有理论资产复核与规划数字。*
- F01：DESIGN08 40 个文件全部存在、逐个 sha256；THEORY_CHECKS 16/16 pass。F02 独立 numpy 复核：sup x(1−x)|x−1/2| = 1/(12√3) = 0.0481125224（x*=(3−√3)/6），见证 h_±=±10(x−1/2) 斜率 ±10、仅中点相同（端点相反 −5/+5），包络半宽 L/(12√3)=0.48112522（记录 1001 点网格 0.48112431，差 9.1e-7）。这是经典几何，不是新定理。
- F03：`SAME_OBS_DIFFERENT_DECISIONS.csv` 的 AMBIGUOUS 行用命中带 [7.365299, 9.557299] 无法单行重推（两极端见证均在带外）→ 审计 flag，待读 design08 决策定义。
- 结论：**风险—覆盖率可行性、最小充分集合、成本临界比尚无经校准的定量答案**；GATE-6/GATE-7 未测。决策建议仍只能是：补算/补测/拒绝推荐不能由当前证据自动认证。

## 2. 12 条假说的中期状态（全部仍为 PROPOSED，未完成预注册主检验）

| 假说 | 现有证据方向 | 状态 |
|---|---|---|
| H1201 单分子代理充分性 | B01–B04 给出"排序不充分、绝对值相关高"的反例；但仅 n=4、仅 EA | PROPOSED（未完成预注册检验） |
| H1202 差分响应失效 | 弥散基组对布居 vs 能量影响分离；响应可迁移性数据不足 | PROPOSED |
| H1203 构象依赖电子中心 | EC2 trans vs cis、DME 系列、跨方法/跨分区一致 | PROPOSED（支持性证据强，未预注册检验） |
| H1204 弛豫诱导重新分配 | C02 λ0 分解、DME vs EC2 方向相反；无路径/无根追踪 | PROPOSED |
| H1205 单分子适用域 | 仅有 E03/E13 的拆分依赖，无分组外推预警 | PROPOSED |
| H1206 二体独立增益 | 无新 L1 面板；n=9 EXPLORATORY 且功效不足 | PROPOSED |
| H1207 多体必要性 | L2 覆盖 4/124 对，无三体数据 | PROPOSED |
| H1208 集体关联与介电 | RCI17 NOT_CONVERGED；无新 MD | PROPOSED |
| H1209 信息增益模型依赖 | E04–E06/E13：排序随拆分与超参选择反转 | PROPOSED（有直接支持证据） |
| H1210 物理 vs 一次测量成本 | D03 情景数字；无真实价格 | PROPOSED |
| H1211 事前风险识别 | 未做 F06/F07 | PROPOSED |
| H1212 统一充分性理论 | 未做 G04；DEMO 级边界量而已 | PROPOSED |

## 3. 明确不能声称的事项

- 不能把任何 EXPLORATORY 结果（n=9 L1 增益、graph5 R²、结构表示比较）当作确认性证据；不能声称某个模型/层级"最优"；不能把 Nernst–Einstein 估算等同于真实电导；不能把有限基组正 EA 当作物理束缚；不能把合成的 DESIGN08 见证当作真实溶剂对；不能把 2 个外部 ThermoML 文件当作已完成 G02 外部验证（1 个已在 design06 中，另 1 个未许可核查/未冻结）。
- 不能改变旧验收门，也不能将探索性结果升级为确认性结果；**overall NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE 保持**。

## 4. Round 20 中期更新（Round 10 之后 10 轮的增量，均为探索性）

- **E10 分组泛化**：留一图分量（34 折）L0b 线性模型仍稳健（ridge R² 0.5030、EN 0.5080、huber 0.4917）；但留一主家族（7 折）塌缩（ridge −6.4422、EN −5.5840、huber −1.5761）、留一层 −8.63/−3.00/−4.62；去掉含 formamide 的 4 对后 L0b ridge R² 0.4793→0.1768、EN 0.4890→0.1795；去掉最大残差分量（8 对）后 0.1631/0.0718。L0a 模型与 SVR 退化较小 → **L0b 高 R² 依赖少数高偏差对，不满足 GATE-4 的"去掉关键单一组分不得决定性反转"**。**单位修正后**：L0a 的 LOFO 失败转为正（ridge −0.0128→+0.1065），L0b 的 LOFO 崩溃更严重（ridge −1.7113→−2.0586），且 L0b 去 formamide 优势 0.0996→0.0282（跌破 10%）→ C4 对 L0b 在修正后仍失败。
- **A07 预注册已冻结**（9 个规则文件哈希；假说仍全 PROPOSED；此前所有分析为探索性）。
- **E13 嵌套 CV/折重抽**：内层 MAE 选超参抹掉 L0b ridge/EN 的 ~0.49 优势（→0.2951/0.3184），仅 huber 保持 L0b R² 0.4775；20 次分组重抽 elasticnet>均值基线 20/20、SVR>ridge 0/20 → graph5 型排序稳定，LOSO 反转是拆分类型效应。
- **E13 最差家族/层**：最差家族 sulfone（n=2，MAE 3.80–8.77）、最差层 water（n=3，3.76–5.41）；amide 主家族 5 对上均值基线 MAE 0.2032 优于所有拟合模型（EN 1.6777）→ 平均改善掩盖家族级失败。
- **E07 结构表示**：补全 17 个 PubChem SMILES → 73/73 溶剂、119/119 对；覆盖偏差被证实（L0b ridge_a1 回到 0.4793）；结构-only 最佳 graph5 R² 0.1677、LOSO 0.5359，仍低于 L0b（0.4890/0.6380）。
- **E08 分块消融 + 对照**：经典描述符（0.4726）、氢键对描述符（0.4127）、stratum（0.4398）真实高于 20 次置换 p95；GFN2（0.2707 vs p95 0.3121）与 ORCA（0.3276 vs p95 0.3412）与同维噪声/置换不可区分；**缺失指示对照 R² 0.4412 ≈ stratum** → 缺失模式本身有信息；GFN2 完整仅 9/119 对、ORCA 27/119 → 电子描述符真实价值在当前覆盖下无法干净检验。
- **E14 Q4 产物**：137 行模型登记表、1666 行 OOF 预测（与 E02/E04 逐位一致）、57 行块消融、70 行模型×信息交互（排名反转）、60 行分组泛化、12 行成本—精度前沿（实际点全为 0 新 core-h；D03 情景 31.5/63/126 core-h 只是规划上限、精度未知）、50 行学习曲线（L0a 早饱和；L0b 需 ~57+ 训练对；~19 对时 L0b huber R² −1.4272）。
- **F02/F03**：R(0.5)=1.202813060811328=L/(12√3)（差 3.9e−13，argmin m=0.5）；排序 LP demo 极值与见证自洽；**F03 AMBIGUOUS flag 已解决为记录一致**（上一轮 flag 为误报）。
- **G01→G02 准备**：NMA+DMA 外部集冻结（130 行；端点差 0.0；DOI 新但 DMA 组分已在 design06；RK K=2 A0 −128.19→−42.92、RMSE 均值 0.3521 vs 零偏差基线 14.8971；许可未清、非盲测、缺摩尔体积 → BLOCKER B004）。

**Round 20 结论不变**：overall NOT_ACCEPTED；MPIST NOT_IDENTIFIABLE；多尺度独立增益 NOT_ESTABLISHED；GATE-0 PARTIAL，GATE-1..9 NOT_TESTED；12 条假说全 PROPOSED；v1.2 新增 0.0 core-h；v1.1 冻结证据 242 文件哈希未变。

## 5. Round 24 更新（Round 20 之后 4 轮的增量，均为探索性）

- **G02 回顾性 eps-only 外部评估**（round 21）：NMA+DMA 缺 V → 仅 eps-only Ridge(α=1)[eps_a, eps_b] 可应用（graph5 OOF R² 0.3392）；10 个温度上预测 13.3371→6.3153、观测 mean|dev| 24.5170→7.8951；MAE 5.5126、RMSE 6.2903、偏差 −5.5126、跨 T R² −0.432；零偏差基线 14.8971、训练均值基线 13.354、神谕常数 4.4666 → 简化模型只捕捉方向、全程低估、劣于神谕常数；非盲、非确认；L0a/L0b 未评估（B004）；G02 → PARTIAL。
- **E13 失败率/覆盖率/成本 + 冻结 GATE-4 阈值的探索性判定**（round 22）：**0/14 模型通过 GATE-4**——C1 效应量 12/14；C2 保守合取 0/14（两套聚类 bootstrap 分歧：E13 绝对 ΔMAE CI 全含 0，本轮相对改善 CI 对 L0a huber 等不含 0）；C3 组分外推仅 L0a SVR；C4 单一组分移除仅 L0a huber、L0b huber、L0b SVR；逐对失败率 29.41–44.54%（最佳 L0b SVR 29.41%、胜率 70.59%）；覆盖率 |err|≤1.0 从 55.46% 到最高 78.99%（L0b ET）；成本 0.0 新 core-h。
- **E13 配对差异**（round 23）：30 个比较仅 2 个 ΔMAE 的 95% CI 不含 0（L0a huber 优于 ridge +0.2147 [0.1162,0.3171]、优于 EN +0.2065 [0.1124,0.3055]），0/30 个 ΔRMSE 显著，L0b 无任何显著配对差异；huber 逐对胜率仅 30.25%/26.05%（靠尾部大误差对取胜）→ E13 → DONE。
- **文档**：`14_FINAL_REPORT.md`（Round 24 草案）与 `12_NOVELTY_ASSESSMENT.md`（草案）。

**Round 24 结论不变**：overall NOT_ACCEPTED；MPIST NOT_IDENTIFIABLE；多尺度独立增益 NOT_ESTABLISHED；GATE-0 PARTIAL，GATE-1..9 NOT_TESTED；12 条假说全 PROPOSED；v1.2 新增 0.0 core-h；v1.1 冻结证据 242 文件哈希未变；WP：Round 26 更新为 DONE 25 / PARTIAL 10 / IN_PROGRESS 0 / NOT_STARTED 45（首批 DONE 20 / PARTIAL 6 / IN_PROGRESS 0）；E01 统一模型接口闭合（区间未校准、弃权未对照 GATE-6）；A04/A05 闭合（A04 v2 555 节点/685 边、A05 v2 16 项 11 PASS/4 RISK/1 N/A，三个 OPEN 项解决）。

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
