# CFM30 — CONFIRMATION 阶段关键问题中文回答（20 条 FAQ；截至 2026-12-22 23:59）

> **2026-12-24 更新**：用户已提供原始 CONFIRMATION Prompt 第十五部分的 20 问逐字权威版本；权威原文与基于真实证据的重新回答见 [CFM_ORIGINAL_20_QUESTIONS.md](CFM_ORIGINAL_20_QUESTIONS.md)（RCI08 = RECOVERED_VERBATIM）。本文件是按主题自拟的早期 FAQ，编号与原文不对应，不再作为验收依据，仅保留为历史主题索引。

> 说明：本文件按 CONFIRMATION 阶段的核心科学问题（电子密度/自旋定位、方法与基组、构型竞争、n=3 与 EC 对照、MD/mixture、L0–L4 信息价值、MPIST/可辨识性）逐条给出**中文回答与状态**，每条均指向已登记证据。所有"更高层级/液相占比/自由能"等外推均明确标注为未做或 NOT_ESTIMABLE。**MPIST 的统一理论：NOT_ESTABLISHED；整体结题：NOT_ACCEPTED。** 原始任务书若列有逐字 20 问，请以本文件按主题对应引用。

## 一、电子密度、自旋与定域

**Q1. 还原一个电子时，密度/自旋主要变化在哪里？n=1 与 n=2 有何不同？**
- **n=1 CN=2 双齿 DME**：紧凑、Li 中心。垂直态自旋 Voronoi Li **0.7576**、rms **2.411 Å**、≤2 Å **0.4532**、>4 Å 0.0441；弛豫态 0.7686 / 2.402 Å / 0.4566 / 0.0431。真垂直 Δρ：积分 0.998394（误差 −1.606e-3），Δρ 的 Voronoi Li 份额 0.7505、rms 2.511 Å（`CFM_N1_VERTICAL_REDO.json`）。判定 **LI_CENTERED_COMPACT**。
- **n=2 CN=2 两单齿 DME（弛豫极小）**：VorLi **0.6563**、rms **2.465 Å**、≤2 Å 0.4342、>4 Å 0.0502；Mulliken Li 1.0278 / Loewdin Li 0.9124 → LI_CENTERED_COMPACT（但比 n=1 明显更扩展）（`CFM03_CN2_RELAXED_DENSITY.json`）。
- **n=2 CN=3 垂直**：VorLi 0.299、rms 2.843 Å、≤2 Å 0.2971、>4 Å 0.1035 —— 中间、扩展。
- **n=2 CN=4 两双齿垂直**：VorLi **0.0207**、rms **3.636 Å**、≤2 Å **0.0639**、>4 Å **0.2852** —— **弥散**；而 CN=4 弛豫态变为 VorLi **0.3851**、rms **2.842 Å**、≤2 Å 0.2923、>4 Å 0.1023（Mulliken 1.088 / Loewdin 0.8297）——**弛豫把自旋从全分子弥散拉回到 Li 周围但仍扩展**。
- **更高层级（wB97X-D4/def2-TZVP/SMD，CFM08/CFM12）**：CN=4 两双齿松弛态 VorLi 0.5008、rms 2.660 Å、Loewdin 0.889；CN=3 双齿+单齿松弛态 VorLi 0.5429、rms 2.516 Å、Loewdin 0.890 → 两者 **LI_CENTERED_COMPACT**。
- 一句话：**n=1 紧凑 Li 中心；n=2 随配位数/还原后弛豫在"扩展/弥散"和"Li 中心但扩展"之间切换；不存在"电子完全离域到体相"或"纯 Li 1s"的简单二元。**

**Q2. Mulliken/Loewdin 自旋布居与实空间 Voronoi 结果相反时，以哪个为准？**
- 二者是**不同的物理量**：原子轨道布居（基组依赖、可 >1，如 CN=4 垂直 Mulliken Li **1.199**、Loewdin 0.662）与实空间积分（Voronoi Li **0.0207**、rms 3.636 Å）。**定域判定以实空间证据为主**（Voronoi Li 份额、rms、≤2 Å/>4 Å 份额），原子布居只作交叉核对（CFM07 多判据规则）。
- 独立复核（`CFM30_POPULATION_AUDIT.json`）：9 个态、8 个有报告值的 Mulliken/Loewdin 全部复现（最大偏差 4.5e-5 / 4.9e-5），说明数值无误，是**分区定义本身的差异**。
- 分区稳健性：CN=4 垂直态 Voronoi Li 0.021 vs 共价盆地 0.017、**87.5% 自旋在所有原子共价盆地之外** → 定量份额分区依赖，**定性排序（CN=4 垂直≪弛豫≈CN=3< n=1）稳健**。

**Q3. "CN=4 垂直态弥散"是 r2SCAN 伪影吗？在更高层级还成立吗？**
- **不是伪影**，且在 wB97X/TZVP 下完成闭环：`CFM08_STAGE3_WB97X_RADICAL_OPT.json` / `CFM_RELAXED_RADICAL_DENSITIES.json` —— wB97X 松弛 CN=4 自由基实空间 VorLi **0.5008**、rms **2.660 Å**、Loewdin 0.8886（垂直 wB97X VorLi 0.042、rms 3.375 Å），解析 AnFreq **93 模式、0 虚频**（最低实频 36.17 cm⁻¹，ZPE 0.29017932 Eh，H −625.43615608、G −625.49966056 Eh）→ **频率验证极小**；电子绝热 EA +0.6015 eV。`CFM08_METHOD_BASIS_MATRIX.json`：wB97X-D4/def2-TZVP 固定 r2SCAN 几何 VorLi **0.040**、rms **3.384 Å**、≤2 Å 0.1004、>4 Å 0.2047；在 wB97X 自己重优化的阳离子几何上 VorLi **0.042**、rms 3.375 Å（差异来自几何，只有 0.062 Å 最大位移）；def2-TZVPD 下更弥散（VorLi 0.0018、rms 4.474 Å、>4 Å 0.6222）。弥散定性三个层级一致。**但注意**：wB97X 垂直态的 Loewdin Li 只有 **0.542**（r2SCAN 0.662），且 wB97X 弛豫后变紧凑 Li 中心（见 Q11/Q14）。

**Q4. 为什么 def2-TZVPD 下垂直 EA 符号反转？能说"更高层级使 EA 为负"吗？**
- r2SCAN-3c/SMD 垂直 EA **+0.2968 eV** → wB97X-D4/def2-TZVP **−0.0429 eV**（wB97X 重优化几何 −0.0408 eV）→ wB97X-D4/def2-TZVPD **+0.8821 eV**。**不能**说"更高层级使 EA 转负"——那只是 TZVP 基组的结果；**TZVPD（更弥散基组）又转正**，归因于弥散基组对弥散阴离子的稳定化而非几何。**且垂直 ≠ 绝热**：wB97X/TZVP 自由基几何重优化后 CN=4 保留、绝热 EA **+0.6015 eV**（与 r2SCAN 的 +0.6248 eV 接近），并已获解析 AnFreq 频率验证（93 模式、0 虚频）与实空间自旋密度（LI_CENTERED_COMPACT）支持。**TZVPD 态由于 STAB 数值发散（Davidson 本征值 ~−3e25、残差 1e36）为 ABSTAIN（不能宣称稳定或不稳定）；TZVPD 缺阳离子 cube，Δρ NOT_ESTIMABLE**（`CFM08_HIGH_LEVEL_EA_QC.json`）。

**Q5. n=2 CN=2 弛豫态是鞍点还是真极小？**
- **真极小**。标准 NumFreq（5281710）在松格点下给出 2 条极软虚频（−43.90、−30.86 cm⁻¹），曾被记为 NOT_ACCEPTED_SADDLE_POINT；**紧格点 NumFreq（5285862，VeryTightSCF TightSCF SlowConv DefGrid3，同一几何，192 位移，04:05:31，16.3678 core-h）给出 0 虚频**，最低实频 **15.06**、27.07、52.52、60.78、67.20 cm⁻¹；ZPE **0.28311154 Eh**，H −624.78816945 Eh，G −624.85506173 Eh。→ **撤销鞍点判定**；该态通过 EA13 频率门，绝热电子 EA **+1.3221 eV** 现在建立在已验证极小上。沿旧"虚频"±0.35 位移的 4 次重优化全部回到同一驻点，与此一致。**边界**：最低实频仅 15.06 cm⁻¹，该方向很平；不排除软模式分隔的邻近更低极小。ZPE 校正 EA NOT_ESTIMABLE（缺阳离子频率）。`CFM03_TIGHT_NUMFREQ_ADJUDICATION.json`。

**Q6. n=1 的密度/SOMO 数值是否可靠？**
- 数值本身**对"弛豫的 n=1 CN=2 双齿自由基"有效**（自旋 VorLi 0.7686、rms 2.402 Å、≤2 Å 0.4566、>4 Å 0.0431；SOMO Li 0.6983、rms 2.135 Å、≤2 Å 0.5277、>4 Å 0.0097、PR 307.0）。但**首次把它们标为"垂直（cation geometry）"是错误的**：这些 cube 来自弛豫自由基 gbw（`ea19_dme_bidentate_radical_opt`）与弛豫几何。已改标签/布居（垂直/弛豫交叉验证表用 radical_opt 的 0.9930/0.9391），并补做**真垂直**重算（5286294/5286295）：真垂直自旋 VorLi **0.7576**、rms 2.411 Å、≤2 Å 0.4532、>4 Å 0.0441；SOMO Li 0.6835、rms 2.140 Å、PR 307.4 → 两者同样紧凑，定性排序不变。详见 `CFM_CORRIGENDUM_N1_GEOMETRY_20261222.md`。

**Q7. n=1 的同几何 Δρ 现在能估计吗？**
- **能**（真垂直波函数）：`CFM_N1_VERTICAL_REDO.json` 中，新垂直自由基 cube（5286294，100³）与既有阳离子 cube（`cfm04_n1cn2_cation_dens`，同为阳离子优化几何）**格点完全一致**（原点差 0.0 Bohr）→ ∫Δρ = **0.998394**（误差 −1.606e-3，约 −0.16%）；正电子 +1.03859、负电子 −0.04020；Δρ 的 Voronoi Li 份额 **0.7505**、≤2 Å 0.42694、>4 Å 0.06287、rms 2.511 Å。**旧的那一对（阳离子几何 cube vs 弛豫自由基 cube）仍拒绝**（跨几何且原点差 0.034007 Bohr）；此前 1.0235/1.336 作废。n=2 的 5 个合法同格点 Δρ 积分 0.999744、0.999652、0.999621、0.999544、0.999574（误差 −2.6e-4 ~ −4.6e-4）。`ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv`。

**Q8. 单 SOMO 能否作为电子定域的充分判据？**
- **不能**。四态 SOMO：n=1 紧凑（Li 0.6983、rms 2.135 Å）；n=2 CN=3 垂直（Li 0.0431、rms 3.857 Å、PR 239.9）、CN=4 垂直（Li 0.0402、rms 3.466 Å、PR 382.5）离域；**CN=4 弛豫态净自旋紧凑（VorLi 0.3851、Loewdin 0.8297）但 SOMO 仍离域（Li 0.0391、rms 3.371 Å、PR 347.8）** → 源于 β 自旋极化；UHF ⟨S²⟩≈0.75 下 SOMO 不是唯一描述。真垂直 n=1 SOMO 也紧凑（0.6835、2.140 Å、PR 307.4）：与自旋同向，但这是弱自旋污染下的一致，不改变"单 SOMO 非充分"的结论。`SOMO_SPATIAL_METRICS.csv`。

**Q9. 多判据判定规则是什么？13 态的判定结果？**
- 规则（预注册，`cfm26_state_decision_table.py`）：**ABSTAIN**＝STAB 数值失败／几何未验证极小（有虚频）／方法-基组使关键量符号反转；**ESCALATE**＝原子自旋 vs 附着 vs 实空间不一致，或实空间扩展（rms ≥3.2 Å 或 ≤2 Å <0.2），或阈值敏感（0.75/0.80/0.90 标签改变）；**ACCEPT**＝STAB 稳定、0 虚频（弛豫态）、Loewdin Li 自旋 ≥0.75、附着 Loewdin Li ≥0.75、实空间紧凑（rms<3.2 Å、≤2 Å>0.2）、非阈值敏感。
- 结果（**含 CFM03 更正后**）：**13 态 → ACCEPT 5 / ESCALATE 7 / ABSTAIN 1**。`ELECTRON_STATE_DECISION_TABLE.csv`、`MPIST_SUFFICIENCY_DECISIONS.csv`、`CFM26_STATE_DECISION_TABLE.json`。
- 补充（未并入 13 态表，CFM08/CFM12 的 wB97X/TZVP 松弛态）：CN=4 与 CN=3 两双齿/双齿+单齿还原自由基在 wB97X-D4/def2-TZVP/SMD 下均为**频率验证极小**（各 93 模式、0 虚频；最低实频 36.17 / 13.46 cm⁻¹）、实空间 **LI_CENTERED_COMPACT**（VorLi 0.501 / 0.543，rms 2.660 / 2.516 Å，Loewdin 0.889 / 0.890），电子绝热 EA +0.6015 / +0.9494 eV（CN=4 的 ZPE 校正 EA +0.6161 eV）。按"非阈值敏感"门，CN=3/CN=4 的 Loewdin 与附着值仍在 0.75/0.80/0.90 间移动 → 表中 wB97X/TZVP 行**不自动改写**；这两条是"垂直弥散→弛豫后紧凑 Li 中心"与"CN=4 仍最低（+0.1423 eV）"的高层级独立证据。

**Q10. 哪些态达到 ACCEPT？**
- **4 个 n=1 单齿弛豫态**（乙腈、DME、EC、DMC；EA13 全部通过）；**n=2 CN=2 两单齿弛豫态**（紧格点频率验证极小；Loewdin Li 0.9124、VorLi 0.6563、rms 2.465 Å、STAB stable）。其余 7 个 ESCALATE（CN=3/CN=4 的垂直与弛豫态、CN=2 垂直、wB97X/TZVP 的 CN=3/CN=4 垂直）；ABSTAIN 1（wB97X-D4/def2-TZVPD 的 CN=4 垂直：STAB 数值发散 + EA 符号基组依赖）。**无任何 n=2 弥散态被 ACCEPT。**

## 二、构型竞争、协同与 n=3 / EC 对照

**Q11. 还原如何改变构型竞争？垂直排序与绝热排序一致吗？**
- 不一致（CFM11，电子能、单构象）：**垂直 EA** CN=2 0.8056 ≈ CN=3 0.8150 ≫ CN=4 0.2968 eV；**绝热 EA** CN=2 **1.3221** > CN=3 **1.0202** > CN=4 **0.6248** eV（CN=2 为已验证极小的电子能值，非 ZPE 校正）。阳离子相对能 CN=4 0 / CN=3 +0.5406 / CN=2 +1.1355 eV；还原态相对能 E⁰=E⁺−EA_绝热：CN=4 0 / CN=3 **+0.1452** / CN=2 **+0.4382** eV → **还原使 CN=4 的优势从 0.54/1.14 eV 缩到 0.15/0.44 eV，但 CN=4 仍最低**。**不能**据此推断液相占比（缺: 构象系综、ZPE/热校正、自由能、配位交换动力学）。
- **更高层级（wB97X-D4/def2-TZVP/SMD，CFM12）**：CN=3 还原态频率验证极小（93 模式、0 虚频，最低实频 13.46 cm⁻¹ 较软），实空间 LI_CENTERED_COMPACT（VorLi 0.543、rms 2.516 Å、Loewdin 0.890），电子绝热 EA **+0.9494 eV**；CN=4 绝热 EA +0.6015 eV，ZPE 校正 +0.6161 eV。**CN=4 松弛自由基仍比 CN=3 低 0.1423 eV**（r2SCAN 0.1452 eV）→ 两个层级同排序、同量级的 0.14 eV 小差距（电子能；未含 ZPE/系综/自由能）。
- **EC2 的反转（CFM10）**：阳离子 cis（O–Li–O 144.6°，E=−692.206408 Eh）比 trans（179.5°，−692.205416 Eh）低 0.0270 eV；但**弛豫后 trans 派生自由基低 0.3710 eV**。→ 用阳离子或垂直 EA 排序构型在 EC2 上会得到错误结论。

**Q12. n=3 [Li(DME)3]+ 的配位数与还原产物？**
- 阳离子两个极小：**A CN=5**（2 双齿+1 单齿 DME；Li–O 2.021/2.090/2.067/2.034 + 2.051；第三 DME 另一 O 4.495 Å；E=−933.886472525 Eh，27 循环）；**B CN=6**（3 双齿；六个 O 2.122–2.150 Å；E=−933.894139419 Eh，17 循环，比 A 低 **0.2086 eV**）。
- 自由基垂直 SP（冻结几何）：**EA 均为负**——A −0.0216 eV、B −0.1959 eV；Loewdin Li 自旋仅 **0.517（A）/ 0.481（B）**（非 Li 主导），Mulliken Li 1.60/1.83 病态（`CFM09_DME3_CAMPAIGN.json`）。
- 弛豫：**A 逐出单齿 DME** → **[Li(DME)2]•（CN=4，两双齿，Li–O 2.055–2.097 Å）+ 自由 DME（O 距 Li 5.03/5.72 Å）**；E=−933.903919 Eh；**电子绝热（解离式）EA +0.4748 eV**；其松弛几何实空间自旋密度 VorLi 0.3736、rms 2.867 Å、Loewdin 0.8293 → LI_CENTERED_COMPACT，**与已频率验证的 n=2 CN=4 松弛自由基几乎一致**（`CFM_RELAXED_RADICAL_DENSITIES.json`）。**A 的解析 AnFreq 在 CPSCF 第 13 迭代崩溃（SCF RESPONSE segfault），49 原子结构频率未验证**。
- **B 保留 CN=6（三双齿全保留，Li–O 2.109–2.134 Å）**；解析 AnFreq 正常完成：**141 个振动模式、0 虚频**、最低实频 19.29 cm⁻¹、ZPE 0.42248521 Eh → **频率验证极小**；但电子绝热 EA 仍为 **−0.1717 eV**（不利）。
- **A 派生比 B 派生低 0.4378 eV（电子能）→ A 解离候选是已找到的电子能最低的还原候选**（不是结合的 n=3 还原态）。**RCI02 统一初态参考**：相对 CN=5 阳离子 A 解离 EA +0.4748 eV；相对最低电子能阳离子 CN=6 为 **+0.2661 eV**；CN=6 → B 保留 CN=6 为 −0.1717 eV（CN=5 → B 为 +0.0370 eV）。**但 A 的频率未验证（AnFreq 崩溃）、STAB 数值失败、分离碎片极限未计算 → 不能称为已确定的首选反应路径**。ZPE 校正 EA NOT_ESTIMABLE。

**Q13. 电化学还原时，EC 溶剂获得的电子落在 Li 还是配体？**
- **取决于构型，且热力学最稳的还原极小不是 Li 中心**（CFM10，r2SCAN-3c/SMD）：两个 CN=2 阳离子（cis/trans）的垂直 EA 分别 +1.0651 / +0.9394 eV（均正）、垂直 STAB 均稳定（+1.204e-2 / +9.143e-3）；两个自由基 Opt+AnFreq 均为 **频率验证极小**（57 模式、0 虚频）。但实空间密度（`CFM10_RELAXED_DENSITY.json`）：
  - **trans 派生（低能 0.3710 eV）**：Voronoi Li **0.0142**、rms **3.290 Å**、≤2 Å 0.135、>4 Å 0.129；Mulliken Li 0.0315、Loewdin Li **0.0329** → **NOT_LI_CENTERED（自旋几乎全在碳酸酯配体上）**；电子绝热 EA +1.6845 eV。
  - **cis 派生**：Voronoi Li **0.8018**、rms **2.485 Å**；Loewdin Li **0.9463**、Mulliken Li 1.0120 → **LI_CENTERED_COMPACT**；电子绝热 EA +1.2866 eV；但比 trans 派生高 **0.3710 eV**。
- **结论（暂定边界）**：r2SCAN-3c/SMD 下 [Li(EC)2] 热力学最稳的还原极小是**配体（碳酸酯）中心自由基**；Li 中心态存在但**亚稳态**。**垂直波函数上的 Loewdin Li 0.836/0.906 具有误导性**——与 n=2 DME（垂直弥散→弛豫后 Li 中心紧凑）恰好相反的极化方向。不据此推断液相占比/寿命/动力学；ZPE 校正 EA NOT_ESTIMABLE（阳离子缺频率）。

**Q14. 垂直 EA 与绝热 EA 差多少？为什么重要？**
- n=2 DME：CN=4 垂直 +0.2968 → 绝热 +0.6248（弛豫增益 +0.3280 eV）；CN=3 +0.8150 → +1.0202；CN=2 +0.8056 → +1.3221。**EC2 trans** +0.9394 → +1.6845（增益 +0.7451）；**cis** +1.0651 → +1.2866（+0.2215）。**n=3 DME**：A −0.0216 → +0.4748（相对 CN=5；相对 CN=6 为 +0.2661；为解离式，产物不同）；B −0.1959 → −0.1717（相对 CN=6；相对 CN=5 为 +0.0370；增益仅 +0.0242）。
- **垂直 EA 给出错误排序甚至在 wB97X/TZVP 上给出错误符号**（垂直 −0.0408 vs 绝热 +0.6015）。一切"EA 是正/负"的结论必须注明是垂直还是绝热、什么几何、是否解离通道。**ZPE 校正 EA**：r2SCAN 层级全部 NOT_ESTIMABLE（阳离子无频率）；**wB97X-D4/def2-TZVP/SMD 层级已对 CN=4 两双齿 DME 还原态得到 +0.6161 eV**（电子 0.6015 + ΔZPE +0.0146 eV；H 基 0.6125、G 基 0.6394；CN=4 阳离子 AnFreq 5301372 与自由基 AnFreq 5298796），其余态仍缺阳离子频率。

**Q15. 电子亲和能随溶剂分子数 n 如何变化？**
- DME（r2SCAN-3c/SMD，电子能）：n=1 双齿 垂直 +1.3253 / 绝热 +1.3341 eV；n=2 垂直 +0.2968 ~ +0.8150、绝热 +0.6248 ~ +1.3221（CN=2 两单齿 +1.3221、CN=3 +1.0202、CN=4 +0.6248）；**n=3 垂直为负（−0.0216 / −0.1959）**；n=3 绝热：相对 CN=6 阳离子，B 保留 CN=6 仍负（−0.1717），A 逐出 DME 后 +0.2661（相对 CN=5 为 +0.4748；解离式）。→ 垂直 EA 随 n 增大而下降并在 n=3 越过零点；但 n=3 的"有利"还原要以解离一个 DME 为代价，且 A 的频率/STAB/碎片极限未验证。
- EC2 的电子结合更强（+1.68/+1.29 eV 电子绝热），与碳酸酯的受体性质一致；**这些是单构象电子能，不是自由能。**

## 三、液体、混合物与信息价值

**Q16. 纯液体 MD 的介电常数收敛吗？**
- **NOT_CONVERGED**（CFM15，既有 600 ps/1200 ps 运行汇总）：DMSO 5 个 seeds ε 32.52–60.59，均值 **44.49**、sd **10.82**，而 run 内 block SE 仅 0.17–0.81 → 种子间离散远大于统计误差；seed6 1200 ps ε 57.97 仍不能说明收敛。其他：乙腈 150/300/600 ps ε 18.7/26.24/22.97 非单调；甲醇 600 ps 14.81（实验 ~32.7）、甲酰胺 46.52（~109）、乙醇 9.51、DMSO 49.46、DMF 21.92、乙二醇 15.28 → **固定电荷力场 ε 系统性偏低**；不能规定收敛所需长度。既有 L3 特征的不确定性大。`CFM15_PURE_MD_CONVERGENCE.json`。

**Q17. 混合物偶极涨落的交叉项重要吗？**
- **随组成显著变化**（CFM17，既有 6 个 80 ps 混合物 MD 汇总，描述性、无误差棒）：AB 交叉项对总涨落的份额：DMSO–水 x=0.25 为 **0.371**（总相关 0.655，ε 22.99）→ x=0.5 0.273（0.388，14.05）→ x=0.75 **0.038**（0.053，19.83）；DMF–甲酰胺 0.269、乙醇–甲酰胺 0.158、乙二醇–甲酰胺 0.351；AA 交叉项可为负（DMSO–水 x=0.5 −0.065；DMF–甲酰胺 −0.065）。代数闭合（self+cross=total）相对误差 ≤1.8e-16。→ 集体项物理上不可忽略，但**不能**据此估计 L3 预测价值。`CFM17_MIXTURE_FLUCTUATION.json`。

**Q18. 仅用分子结构描述符（L0）能预测纯液体介电常数吗？**
- **注意（RCI07/RCI09）**：以下只针对**纯液体 100 体系面板 A**（目标 log10 ε_mean），不是二元混合物基线（混合物 L0 见 Q19/RCI10）。且原"leave-one-DOI-out"是 dominant-DOI 分组：43/100 分子有 >1 DOI，43 个测试分子仍可通过非主导 DOI 与训练集共享来源；完整 molecule–DOI 图有 7 个分量，leave-one-component-out 重算：Ridge R² −2.9718、ExtraTrees +0.1941、RF +0.1429、ElasticNet −0.6177、HGB +0.0046（RCI09）。
- **在化学家族/来源内插值可以，跨家族迁移不足**（CFM21，冻结 100 体系面板，目标 log10 ε_mean，无任何介电泄漏；特征仅 RDKit 描述符 + H-bond 块；L0b/L0c 标 NOT_ESTIMABLE）。随查 5 折 R² 0.31–0.50 看似不错，但**留一家族（19 族）/留一 DOI（37 源）**下：均值基线 −0.076/−0.050；Ridge **−1.745 / −2.643**；ElasticNet −0.152/−0.489；RandomForest +0.243/+0.298；**ExtraTrees +0.329 / +0.347（MAE 0.231 log10）**；HGB +0.198/+0.222。最差家族 R² 强负（−1.8 至 −15）。→ 线性 L0 崩溃；树集成保持正 R² 但 MAE≈0.23 log10 仅约 1.7 倍因子、且对部分家族根本不足。**不把随机折 R²≈0.5 当作 L0 真实能力**；也不把"L0 天花板"当作所有单分子信息的界限。`CFM21_L0_BENCHMARK.json`。

**Q19. L1/L2/L3/L4 的增量信息价值能估计吗？**
- **对纯液体 100 体系面板 A：仍为 NOT_ESTIMABLE**；**对恢复的 design06 二元混合物面板 B：L1–L4 覆盖与共同样本已重新核算（RCI06/RCI11/RCI12，见下）**。增量价值 `V_k = L(M_{k−1}) − L(M_k)` 要求相同测试样本、相同划分、相同协议。
  - **面板 A（纯液体 100）**：L0 100/100；L1 0；L2 0（三体特征是二元对簇模型，不是逐体系特征）；L3 6/100（DMSO、DMF、乙醇、乙二醇、甲酰胺、甲醇；乙腈不在）且 MD **NOT_CONVERGED**；L4 0（无混合物实测目标）。→ V_L1–V_L4 均 NOT_ESTIMABLE（CFM23–25 旧结论仅此范围有效）。
  - **面板 B（design06 二元混合物 124 对；RCI04 恢复）**：L0 124/124；L1（|DE_ex|）**9/124**；L2（三体 E3）**4/124**；L3（两端点均在 7 个 MD 纯溶剂中）**6/124**；L4（混合物组成实测目标本身）124/124。**L1∩L2∩L3∩L4 共同样本仅 2 对**（dmf+formamide、ethylene_glycol+formamide）→ 对 L1/L2/L3 的增量价值**仍 NOT_ESTIMABLE**，但原因是**共同样本太小**，不是"没有混合物数据"。
  - **历史 n=9 L1 表已恢复**（RCI06）：`U11_C10_SYNERGY_VS_NONIDEALITY.csv` 的 9 个 verified_minimum 对，|DE_ex| 对 dev_mean；LOO R² L0 0.2107 → L0+L1 0.6959，ΔR² **+0.4852**（2000 置换 p=0.0075）可复现。但 9 对共享 7 个溶剂（2 个连通分量），leave-one-solvent-out：L0 0.4049 → L0+L1 0.8097（ΔR² +0.4048）；删单溶剂 LOO ΔR² 范围 **−0.192（删甲酰胺）~ +0.8635（删乙醇胺）**，bootstrap 95% CI [−0.126, 0.901] 含 0 → **探索性、非来源独立确认（EXPLORATORY_POSITIVE_ON_LOO_ONLY）**。
  - **混合物 L0 基线（RCI10）**：design06 119 个有目标的对，pre-registered 5 图分量 fold：L0a 端点（eps_a, eps_b, V_a, V_b）Ridge R² 0.3064 / MAE 1.2707，ElasticNet 0.3079/1.2624，RF 0.0076，ExtraTrees 0.0208；L0b 加纯组分描述符 Ridge 0.4793/1.1707，ElasticNet 0.4890/1.1597，RF −0.0541，ExtraTrees −0.0067；BR02 外部（eps 端点模型）预测 dev_mean 4.38/5.66/5.40 vs 观测 11.569（低估 −5.9~−7.2）→ L0 端点模型对强非理想体系失败。
- **工作区旧结论的更正**：CFM21 的 100 纯液体基准不是混合物基准；CFM22 的"n=9 标签不存在"作废；CFM23–25 的 NOT_ESTIMABLE 只对纯液体面板有效；CFM19/20 的"V^E/独立数据不可得"被 BR02 已登记资产推翻（RCI05）。详见 RCI07/RCI10/RCI11/RCI12。`RCI12_COVERAGE_MATRIX.json`、`RCI06_RCI11_N9_L1_RECOVERY.json`、`RCI10_MIXTURE_L0_BASELINE.json`、`RCI07_PANEL_SEPARATION.md`。

## 四、理论状态与可辨识性

**Q20. 现在能宣称 MPIST 或统一理论成立吗？还有哪些未定？**
- **不能。** MPIST 任务 A（电解质溶剂还原稳定性与状态身份）：**NOT_IDENTIFIABLE**——没有任何信息集合被认证为充分（13 态中 7 ESCALATE + 1 ABSTAIN；n=2 态缺 Li 中心的实空间+频率联合认证）；任务 B（二元混合非理想性）同样不可由当前信息集认证（L0 跨家族不足、L1–L4 增量价值不可估）。**统一理论：NOT_ESTABLISHED。整体结题：NOT_ACCEPTED。**
- **NOT_ESTIMABLE 清单**：r2SCAN 层级的 ZPE 校正 EA（缺阳离子频率；wB97X/TZVP 的 CN=4 已得 +0.6161 eV）；CN=3/EC2/n=3 的 ZPE 校正 EA；**Δρ（RCI03 核对后的准确清单）**——可估：n1 真垂直（0.998394）、n2 CN=3 垂直（0.99965）、n2 CN=4 垂直（0.99974）、n2 CN=4 弛豫（0.99962），以及格点/层级变体 150³ CN=4 垂直（0.999544）、wB97X/TZVP 120³ CN=4 垂直（0.999574）→ 共 5 个合法 n=2 积分 + 1 个 n=1 真垂直积分；**不可估/未算**：n2 CN=2 弛豫（无同几何阳离子 cube）、TZVPD CN=4 垂直（无阳离子 cube）、EC2 trans/cis 弛豫与 CFM09 A 解离自由基（有自旋 cube 但无同几何阳离子 cube）、CFM09 B 保留 CN=6（无自旋密度 cube）、旧 n1 错配对（跨几何且原点差 0.034007 Bohr，已由真垂直对取代）、n2 CN=3 弛豫 r2SCAN 实空间密度（未算 cube；CFM26 表中 0.3851/2.842 是从 CN=4 行误抄，已置空并注明，判定仍 ESCALATE）；L1 ΔR²（见 RCI04–RCI12 恢复进展）；L2/L3/L4 增量价值（对纯液体面板的旧结论；混合物面板见 RCI10–12）；超额摩尔体积 V^E（**RCI05 更正：BR02 已登记资产 U11_BR02_PROPANOL_FORMAMIDE_DERIVED.csv 含 V^E 转录/计算值，此前"数值被剥离"的说法不适用于 BR02；仅 ThermoML 归档记录为元数据-only**）；独立实验介电数据（BR02 数据已登记存在，见 RCI05）。
- **数值失败（不是物理结论）**：CFM09 A 的 STAB 与 AnFreq 数值失败（Davidson error −5；SCF RESPONSE segfault）；TZVPD STAB 数值发散（ABSTAIN）；这些必须标注为方法限制，**不能**当作"不稳定/无价值"的证据。
- **反例（CFM29）**：更高层级非单调更好（TZVP 垂直 EA 负、TZVPD 正）；更负能量对应鞍点（旧 CN=2 误判——后由紧格点频率翻案，提醒"频率门必须数值稳健"）；Mulliken 与实空间相反；单种子 ε 接近实验 ≠ 收敛；垂直 EA 排序 ≠ 绝热排序。
- **CONFIRMATION 阶段更正 6 条**（`RESEARCH_STATE.corrigenda`）：n=1 Δρ 作废→真垂直 0.998394；CN=4 垂直 EA 符号只限 TZVP；n=2 CN=2 鞍点→真极小；n=1 立方体垂直/弛豫标错；CN=2 密度 5292168 跑错几何（只用 5292367）；sacct 误报 COMPLETED 的两次数值失败（5288052、5288516）。**RECOVERY 阶段新增更正**：RCI01 ZPE 校正 EA 符号（+0.5869→+0.6161 eV）；RCI02 n=3 统一初态参考（+0.4748 vs CN=5 / +0.2661 vs CN=6）；RCI03 Δρ 可估性清单 + CFM26 CN=3 relaxed 抄写值清除；RCI05 CFM19/20（BR02 V^E 与独立 ε 可估）；RCI06 CFM22（n=9 表已恢复，探索性）；RCI07/RCI09 CFM21 作用域与 dominant-DOI 泄漏；RCI10/RCI12 混合物基线/覆盖。
- **CFM27 成本–风险 Pareto**（真实 sacct 台账 379.59 core-h / 278 条；CFM 阶段 95.23 core-h / 64 作业 = 25.1%；失败/取消浪费 3.9268 core-h = 4.1%）：序数覆盖的非支配阶梯 P0–P4；覆盖计数为分析者指派的序数（非概率、不含成功概率）；单一战役不能测 EVOI。
- **CFM30 独立审计**：第二套独立实现复现 11 个 EA 态（偏差 0.0000 eV）、2 组相对能、CFM03 NumFreq 频率/热化学、6 个 STAB、13 个 cube（最大偏差：积分 4e-6、VorLi 4.9e-5、rms 0.0005 Å）、5 个同格点 Δρ（4e-6 内）；9 态原子布居复现（4.5e-5/4.9e-5）；并**发现** n=1 立方体标错与 PR 定义澄清（PR = 1/∫ρ²dV，ρ=ψ²）。独立复现只证明算术/解析可复现，不验证 DFT 近似。

## 附：主要证据文件索引

`CFM03_TIGHT_NUMFREQ_ADJUDICATION.json`、`CFM03_CN2_RELAXED_DENSITY.json`、`CFM_N1_VERTICAL_REDO.json`、`CFM08_METHOD_BASIS_MATRIX.json`、`CFM08_HIGH_LEVEL_EA_QC.json`、`CFM08_STAGE3_WB97X_RADICAL_OPT.json`、`CFM09_DME3_CAMPAIGN.json`、`CFM09_RADICAL_OPT_RESULTS.json`、`CFM10_EC2_CAMPAIGN.json`、`CFM10_RADICAL_OPT_RESULTS.json`、`CFM10_RELAXED_DENSITY.json`、`CFM_RELAXED_RADICAL_DENSITIES.json`、`CFM15_PURE_MD_CONVERGENCE.json`、`CFM17_MIXTURE_FLUCTUATION.json`、`CFM21_L0_BENCHMARK.json`、`CFM22_L1_PAIR_FEATURES.json`、`CFM23_25_INFO_VALUE_STATUS.json`、`CFM26_STATE_DECISION_TABLE.json`、`CFM27_COST_RISK_PARETO.json`、`CFM30_INDEPENDENT_AUDIT.json`、`CFM30_POPULATION_AUDIT.json`、`CFM30_GEOMETRY_PROVENANCE.json`；汇总见 `CFM_CONFIRMATION_STAGE_SUMMARY.md`。
