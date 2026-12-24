# UER v1.1 — CONFIRMATION 原始科学问题（权威逐字版）与基于真实证据的重新回答

**来源**：UER v1.1 — CONFIRMATION 原始执行 Prompt，第十五部分：最终科学问题（由用户在 2026-12-24 提供逐字权威版本）。
**RCI08 状态**：**RECOVERED_VERBATIM**（原始 20 问逐字文本已恢复；此前工作区的 `CFM30_20QUESTIONS_ANSWERS.md` 是按主题自拟版，不再作为验收依据）。
**证据基准**：截至 2026-12-24 的 `RESEARCH_STATE`、`08_evidence/07_分子间相互作用/` 已登记证据与 `docs/` 审计文档。仅使用工作区真实证据；未做的计算/缺失的数据明确标注 `尚未验证` / `当前证据不足` / `不可辨识`。
**总体裁定（不变）**：CONFIRMATION 执行 CONDITIONALLY_ACCEPTED；DME 垂直弥散—弛豫集中 CONDITIONALLY_SUPPORTED；EC 配体中心还原态为重要新证据、待高层级确认；多尺度信息独立增益 NOT_ESTABLISHED；MPIST NOT_IDENTIFIABLE；overall scientific closeout NOT_ACCEPTED。

> 说明：每条按「直接回答 / 定量科学证据 / 数据与证据 ID / 竞争解释 / 适用域 / 尚未解决的问题 / 最终科学判定」七项组织。证据 ID 均指 `08_evidence/07_分子间相互作用/` 下的已登记 JSON 或 `docs/` 下的审计文档；`RESEARCH_STATE.json` 指仓库 `registry/status/RESEARCH_STATE.json`（与 `00_project_management/releases/RESEARCH_STATE.json` 逐字节一致）。

---

## Q1

> 1. CN=4 电子附着后，真实电子密度变化发生在哪里？

- **直接回答**：不在 Li 的 1s 型局域点，也不在某个单一溶剂分子上。r2SCAN-3c/SMD 下 CN=4（两双齿 DME）**垂直态**的真实自旋/Δρ 分布是**整分子弥散**的：Li 周围 2 Å 内只有 6.4%，4 Å 以外占 28.5%，rms 半径 3.64 Å，Voronoi Li 分区仅 2.07%。**几何弛豫后**分布明显向 Li 收缩（2 Å 内 29.2%、4 Å 外 10.2%、Voronoi Li 38.5%、rms 2.84 Å），但仍有多数密度在 Li 的 Voronoi 盆地之外，属于"Li 中心但扩展"的紧凑化，而不是回到 Li 原子定域。
- **定量科学证据**：
  - 实空间自旋密度（r2SCAN-3c/SMD，cube）：垂直 VorLi **0.0207**、rms **3.636 Å**、≤2 Å **0.0639**、>4 Å **0.2852**；弛豫 VorLi **0.3851**、rms **2.842 Å**、≤2 Å **0.2923**、>4 Å **0.1023**。
  - 同几何 Δρ 积分：n=2 CN=4 垂直 **0.999744**、弛豫 **0.999621**（误差 ≤4×10⁻⁴，满足 1% 门槛）；自旋积分 0.9997。100³ vs 150³ 格点收敛：自旋积分 0.99966→0.99953、VorLi 0.0207→0.0208、rms 3.636→3.636 Å。
  - 原子布居（垂直/弛豫）：Mulliken Li 自旋 **1.1987 / 1.0880**；Loewdin Li 自旋 **0.6623 / 0.8297**；Hirshfeld Li 自旋 **0.2736 / 0.6274**；NDO 主导附着轨道 Li Löwdin 权重 **0.6647 / 0.8302**；附着密度 Li Löwdin **0.6749 / 0.8536**。
  - 单 SOMO（仅作交叉核对）：垂直 Li 0.0402、rms 3.466 Å；弛豫 Li 0.0391、rms 3.371 Å——即使弛豫后 SOMO 仍离域（β 自旋极化所致），说明单 SOMO 不能作为定域判据。
  - 更高层级（CFM08）：wB97X-D4/def2-TZVP 垂直态 VorLi **0.042**、rms 3.375 Å；wB97X 重优化弛豫态 VorLi **0.5008**、rms 2.660 Å、Loewdin 0.8886。**"垂直弥散"在更高层级仍成立；弛豫后更紧凑也仍在更高层级成立。**
- **数据与证据 ID**：`CFM04`（自旋密度 cube 与解析）、`CFM05`（同几何 Δρ 合法性）、`CFM_SPIN_DENSITY_CONVERGENCE.json`、`ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv`、`CFM_RELAXED_RADICAL_DENSITIES.json`、`CFM08_STAGE3_WB97X_RADICAL_OPT.json`、`CFM08_METHOD_BASIS_MATRIX.json`、`RCI03_DRHO_ESTIMABILITY_AUDIT.json`、`RCI15_HIRSHFELD_PARTITION.json`、`RCI15_NDO_ANALYSIS.json`、`CFM30_POPULATION_AUDIT.json`（独立复算 Mulliken/Loewdin，最大偏差 4.5e-5 / 4.9e-5）。
- **竞争解释**：
  1. "Li 1s 型定域"（Mulliken Li 自旋 >1 支持）——被实空间自旋密度（VorLi 0.0207）、Hirshfeld（0.2736）、NDO（Li Löwdin 0.6647，且其余 ~1/3 在配体）共同**否定**；Mulliken >1 是带符号 AO 布居在弥散密度上的分区表现，不是 1s 定域证据。
  2. "定域在某一溶剂分子上"（SOLVENT_CENTERED）——**否定**：没有单一溶剂分子上的局域极大；垂直态为多分子共享的弥散分布。分类应为 DIFFUSE（垂直）/ LI_CENTERED_EXTENDED（弛豫）。
  3. "几何弛豫只是小扰动"——**否定**：弛豫后 VorLi 0.021→0.385、rms 3.64→2.84 Å，定量指标变化近一个量级。
- **适用域**：r2SCAN-3c/SMD(乙腈) 单一构象的 [Li(DME)2] 还原态（电荷 0、多重度 2）；垂直 = 阳离子几何；弛豫 = 还原态优化几何；wB97X 结果仅在 CFM08 已做态。不含液相构象权重、自由能、温度效应与核量子效应。
- **尚未解决的问题**：其他态（n=1、n=2 CN=2/CN=3、EC2、n=3）的 Hirshfeld/NDO 与实空间 Δρ 未做；wB97X 层级缺少垂直态与更多态的实空间密度；未做隐式/显式溶剂中密度重排的自由能面。
- **最终科学判定**：**CN=4 垂直态电子密度变化在实空间是弥散分布（非 Li 定域、非单溶剂定域）；弛豫使其向 Li 区域显著收缩但仍扩展。该结论由 cube 实空间积分、Hirshfeld 与 NDO 多判据一致支持；分区依赖（Mulliken 1.20 / Loewdin 0.66 / Hirshfeld 0.27 / Voronoi 0.02）本身是弥散态的标志，必须并列报告。**

---

## Q2

> 2. 自旋密度与片段净电子数变化为什么给出不同判定？

- **直接回答**：因为它们是**两个不同的物理量**：(a) 自旋密度 = ρ_α − ρ_β（积分为 1），包含**自旋极化**（配体上可以有负 β 自旋）；(b) 片段净电子数变化 = 阳离子→自由基的**总电荷变化** ΔN_Li = q_Li(cat) − q_Li(rad)（积分也为 1），是总电子密度增加量在该片段的投影。在 CN=4 弛豫态二者给出不同标签：自旋 Löwdin Li = **0.830**（0.75/0.80 阈值下 → LI_CENTERED），而附着（净电子数变化）Löwdin Li = **0.715**（<0.75 → MIXED）。差异来自：部分附着电子以成对/极化形式分布在配体上，而净自旋主要由 Li 上的未配对电子贡献；再加上 AO 分区（Mulliken/Loewdin）与实空间分区（Voronoi/Hirshfeld）的基组/定义依赖，以及阈值（0.75/0.80/0.90）的选择。两者都不是数值错误，也不是同一物理量的重复测量。
- **定量科学证据**：
  - 垂直态：自旋 Löwdin Li **0.6623**；附着 Löwdin Li **0.672**（几乎一致，均 MIXED）；Mulliken 自旋 1.1987 vs 附着 1.1921；实空间 VorLi 自旋 0.0207。
  - 弛豫态：自旋 Löwdin Li **0.8297**；附着 Löwdin Li **0.7152**（差 **0.115**）；Mulliken 自旋 1.0880 vs 附着 1.004–1.011 量级；实空间 VorLi 自旋 0.3851。
  - 其他态（EA16）：r2SCAN 垂直/弛豫络合物 Mulliken 附着 ΔN_Li 1.004–1.014、Loewdin 0.953–0.989；wB97X/TZVP Mulliken 0.979–0.988、Loewdin 0.961–0.982；TZVPD 下 Mulliken 1.039–1.224、Loewdin 0.831–0.957（DME 0.831、EC 0.850、DMC 0.841、AN 0.957），阈值敏感（0.90 时 EC/DME/DMC → MIXED）。
  - 自旋密度上有可积的负自旋区域：CN=4 垂直约 **−0.0198 e** 负自旋（反向自旋极化），说明 α−β 与"总电子增加"必然不等价。
  - CFM30 独立复算：9 个态 Mulliken/Loewdin 全部复现（最大偏差 4.5e-5 / 4.9e-5）→ 差异不是算术或抄写错误。
- **数据与证据 ID**：`U11_EA_ATTACHMENT_DENSITY.json`、`EA_ATTACHMENT_DENSITY.csv`、`EA_LOCALIZATION_ANALYSIS.csv`、`CFM30_POPULATION_AUDIT.json`、`RCI15_HIRSHFELD_PARTITION.json`、`RCI15_NDO_ANALYSIS.json`、`CFM04`/`CFM05` 自旋与 Δρ 证据。
- **竞争解释**：
  1. "其中一个是错的"——**不支持**：独立复算数值一致；差异是定义差异（自旋 vs 总电子数；AO 投影 vs 实空间）。
  2. "只是 Mulliken 病态"——**部分成立但不足以解释全部**：Loewdin 也出现 0.830 vs 0.715 的差异；Mulliken 的 >1 确实有分区放大效应。
  3. "阈值选择导致标签翻转"——**部分是**：0.75/0.80/0.90 三阈值下若干态在 LI_CENTERED/MIXED 间移动（CFM26 判定表将阈值敏感列为 ESCALATE 条件之一）。
- **适用域**：r2SCAN-3c/SMD 与 wB97X-D4 层级、n=1 与 n=2 DME 络合物（及四个单齿溶剂对照）；单一构象；不含动力学与溶剂电子的重整化。
- **尚未解决的问题**：缺少同时给出"自旋布居 + 附着密度 + 实空间 Δρ"三套指标的更完整态集合（n=2 CN=2、CN=3 弛豫、EC2、n=3）；缺少对负自旋区域的分区无关积分；尚无对阈值敏感性的预注册统一规则。
- **最终科学判定**：**自旋密度与片段净电子数变化判定不同，源于二者测量的是不同物理量（未配对自旋 vs 总电子增加）并叠加分区/阈值依赖；两套结果都真实且必须并列报告。以单一判据（尤其 Mulliken 自旋 >1）宣称"Li 定域"不成立。**

---

## Q3

> 3. 这种差异属于电子重排还是电子接受中心改变？

- **直接回答**：**现有证据不足以认证"电子接受中心改变"（尚未验证 / NOT_ESTABLISHED）。** 观测到的是**几何弛豫驱动的电子重排**：同一个 CN=4 络合物从阳离子几何（垂直态）到还原态弛豫几何，密度/自旋向 Li 区域连续收缩（VorLi 0.0207→0.3851，rms 3.636→2.842 Å，Loewdin 自旋 0.662→0.830，附着 Löwdin 0.672→0.715），但没有出现两个不同"接受中心"之间的交叉点、跃迁或双稳态证据。唯一的"中心差异"出现在 **EC2 的 cis 与 trans 两个不同构型**之间（cis 派生 Li 中心、trans 派生配体中心，能量差 0.3710 eV），那是不同构型/不同极小，不是同一体系内的动力学转换。
- **定量科学证据**：
  - DME n=2 定位随构型/弛豫的连续变化：CN=2 弛豫 VorLi **0.6563**、rms 2.465 Å；CN=3 垂直 VorLi **0.299**、rms 2.843 Å；CN=4 垂直 VorLi **0.0207**、rms 3.636 Å；CN=4 弛豫 VorLi **0.3851**、rms 2.842 Å。
  - 能量与 EA：r2SCAN 绝热 EA CN=2 **+1.3221**、CN=3 **+1.0202**、CN=4 **+0.6248 eV**；wB97X-D4/def2-TZVP/SMD CN=4 绝热 **+0.6015**（ZPE 校正 **+0.6161 eV**）、CN=3 绝热电子 **+0.9488**（ZPE 校正 **+0.9789 eV**）。EA 随配位增加单调下降，无跳变。
  - EC2（r2SCAN-3c/SMD）：cis 派生自由基 VorLi **0.8018**、rms 2.485 Å、Loewdin Li 0.9463（LI_CENTERED_COMPACT），EA +1.2866 eV；trans 派生自由基 VorLi **0.0142**、rms 3.290 Å、Loewdin Li 0.0329、Mulliken 0.0315（NOT_LI_CENTERED，配体中心），EA +1.6845 eV；trans 比 cis 低 **0.3710 eV**。这是构型依赖的中心差异，不是动态转换。
  - RCI13（EC2 trans 配体中心弛豫态）：r2SCAN STAB 最低稳定性本征值 **+7.611e-02**（波函数稳定）；wB97X-D4/def2-TZVP/SMD 从 r2SCAN 几何重优化到 **不同几何**（Li–O 1.891/1.898/2.052 Å，CN=3；r2SCAN 为 1.735/1.881 Å，CN=2），弛豫 **−0.1725 eV**，E=−692.844282211021 Eh；首次 AnFreq 57 模式、1 条虚频 −8.31 cm⁻¹，沿该模式位移 0.15 Å 重优化后第二次 AnFreq **0 虚频**（最低实频 12.59 cm⁻¹，E=−692.844278556 Eh，ZPE 0.15266344 Eh）→ wB97X 极小由频率确认。**wB97X 层级的自旋密度（2026-12-24 补算，job 5351141）已确认：在 wB97X 弛豫极小几何上，自旋积分 1.0008、Voronoi Li 0.0140、rms 2.788 Å、≤2 Å 0.137、>4 Å 0.030；Mulliken Li 自旋 0.0471、Loewdin Li 自旋 0.0407 → NOT_LI_CENTERED（配体中心）在 wB97X 层级保持**（`RCI13_EC2_WB97X_DENSITY.json`）。
- **数据与证据 ID**：`CFM04`/`CFM05`、`CFM_RELAXED_RADICAL_DENSITIES.json`、`CFM10_RELAXED_DENSITY.json`、`CFM11`（构型竞争）、`CFM26_STATE_DECISION_TABLE.json`、`RCI13_EC2_LIGAND_STAB.json`、`RCI13_EC2_HIGHER_LEVEL.json`、`RCI14_CN3_CATION_FREQ.json`、`RESEARCH_STATE.json` 的 `scientific_status.electron_accepting_center_switch = NOT_ESTABLISHED`。
- **竞争解释**：
  1. "同一接受中心内的电子重排（几何弛豫）"——**与 DME 数据一致**：定位指标连续变化、无交叉、无跃迁证据。
  2. "真的发生接受中心改变（Li ↔ 配体）"——**未被认证**：只有 EC2 cis/trans 两个构型的差异，且 trans 的配体中心身份在 r2SCAN 与 wB97X 两个层级都由实空间自旋密度证明（wB97X job 5351141：VorLi 0.0140、rms 2.788 Å、Mulliken/Loewdin Li 0.0471/0.0407）。
  3. "两种解释都只是分区伪影"——**部分**：垂直态所有分区都显示非 Li 定域（Voronoi 0.02、Hirshfeld 0.27、NDO 0.66 且配体仍有 ~1/3），故弥散性对分区稳健；但中心切换的认证需要动力学/双稳态证据，目前没有。
- **适用域**：r2SCAN-3c/SMD(乙腈) 单构象电子结构；wB97X-D4/def2-TZVP/SMD 为 EC2 trans 自由基 Opt+AnFreq+实空间自旋密度（job 5351141，120³）；不含温度、溶剂动力学、自由能。
- **尚未解决的问题**：wB97X/def2-TZVP 下 EC2 cis 自由基的自旋密度（trans 已完成，见 RCI13_EC2_WB97X_DENSITY.json）；EC2 的 wB97X 阳离子参考（绝热 EA 需要）；DME 体系的 wB97X 垂直态/弛豫态 NDO 与 Δρ；是否存在同一势能面上两个中心极小的交换路径与自由能垒。
- **最终科学判定**：**尚无认证的"电子接受中心转换"。已观测到的差异属于几何弛豫驱动的电子重排（连续、可逆性未测）；EC2 cis/trans 显示构型依赖的中心差异，wB97X 层级的自旋密度（job 5351141）已确认 EC2 trans 自由基为配体中心（VorLi 0.0140、Loewdin Li 0.0407）。判定：尚未验证 / NOT_ESTABLISHED。**

---

## Q4

> 4. 增广基组是否改变电子态身份？

- **直接回答**：**是——至少在 CN=4 垂直态的稳定性/空间扩展上，增广基组（def2-TZVPD）显著改变了结果：垂直 EA 由 wB97X-D4/def2-TZVP 的 −0.0429 eV 变为 +0.8821 eV，且密度显著更弥散（VorLi 0.040→0.0018、rms 3.384→4.474 Å、>4 Å 份额 0.2047→0.6222）。** 但 TZVPD 的 STAB 计算数值发散（Davidson 本征值 ~−3×10²⁵、残差 1×10³⁶），因此该态被标为 **ABSTAIN**——不能宣称它是稳定新态，也不能说"更高层级使 EA 为负"。当前能确定的是：**CN=4 垂直态的负 EA 不是基组收敛的电子态身份，而是 TZVP 特异、基组依赖的边界现象。**
- **定量科学证据**：
  - 垂直 EA（固定 r2SCAN 阳离子几何，SMD 乙腈）：r2SCAN-3c/SMD **+0.2968 eV**；wB97X-D4/def2-TZVP **−0.0429 eV**（wB97X 重优化阳离子几何 −0.0408 eV）；wB97X-D4/def2-TZVPD **+0.8821 eV**。
  - 实空间指标：wB97X/TZVP 垂直 VorLi **0.040**、rms **3.384 Å**、≤2 Å 0.1004、>4 Å 0.2047；TZVPD 垂直 VorLi **0.0018**、rms **4.474 Å**、>4 Å **0.6222** → 增广基组使弥散态更弥散。
  - TZVPD STAB：数值发散（Davidson 本征值 ~−3×10²⁵、残差 ~1×10³⁶）→ **ABSTAIN**；TZVPD 缺阳离子 cube → Δρ **NOT_ESTIMABLE**。
  - 绝对/绝热 EA（对照）：wB97X/TZVP 自由基重优化后绝热 EA **+0.6015 eV**（ZPE 校正 **+0.6161**，H 基 0.6125，G 基 0.6394），93 模式 0 虚频（最低实频 36.17 cm⁻¹）；r2SCAN 绝热 +0.6248 eV。→ 绝热 EA 在两种基组/方法下均为正且接近，不出现"负 EA 边界"。
- **数据与证据 ID**：`CFM08_METHOD_BASIS_MATRIX.json`、`CFM08_HIGH_LEVEL_EA_QC.json`、`CFM08_STAGE3_WB97X_RADICAL_OPT.json`、`CFM08_CN4` 频率/密度证据、`CFM12_CN3_WB97X_RESULTS.json`、`CFM29`（反例：更高层级非单调更好）、`CN4_ELECTRON_STATE_VERDICT.md`、`EA_METHOD_SENSITIVITY.md`。
- **竞争解释**：
  1. "增广基组更物理，弥散阴离子需要弥散函数，故 EA 转正并更弥散"——**得到 +0.88 eV 与更弥散密度的支持**；但 STAB 数值失败意味着不能认证为稳定本征态。
  2. "TZVPD 的 +0.88 eV 是基组不完备/BSSE 伪影"——**不能排除**；缺 STAB 收敛、缺更大弥散基组与 CBS 外推、缺频率验证。
  3. "增广基组改变了态身份"——**定量上成立（指标与符号翻转）**，但"新态是否真实存在"仍为**尚未验证**。
- **适用域**：CN=4 两双齿 DME 垂直态、固定 r2SCAN 阳离子几何、wB97X-D4 + SMD(乙腈)；TZVP 与 TZVPD 两种基组；自由基绝热态为 wB97X/TZVP 自身重优化几何。
- **尚未解决的问题**：TZVPD 的稳定 SCF/STAB 复核（换算法或初猜）、TZVPD 阴离子频率与弛豫几何、TZVPD 阳离子 cube 与 Δρ、更大弥散基组/CCSD(T) 对照、其他态（CN=3、EC2、n=1）的 TZVPD 检查。
- **最终科学判定**：**增广基组改变了 CN=4 垂直态的垂直 EA 符号与空间扩展（态的可观测性质对基组敏感），"TZVP 负 EA"不能作为方法收敛结论；TZVPD 态因 STAB 数值失败为 ABSTAIN，其真实电子态身份尚未验证。绝热 EA 两层均约 +0.6 eV，未显示边界翻转。**

---

## Q5

> 5. 更高层级方法是否保持 CN=4 的 EA 边界现象？

- **直接回答**：**不保持。**"边界现象"（垂直 EA 近零/转负）只在 **wB97X-D4/def2-TZVP 的垂直（冻结 r2SCAN 几何）** 计算中出现（−0.0429 eV）；在 **更高层级 wB97X-D4/def2-TZVP 的绝热（自由基重优化）** 中 EA 为 **+0.6015 eV**（ZPE 校正 **+0.6161 eV**），与 r2SCAN 绝热 **+0.6248 eV** 一致且为正；改用更弥散基组 TZVPD 后垂直 EA 也转为 **+0.8821 eV**。因此"更高层级保持负 EA 边界"**结果不支持**；它是垂直/冻结几何/TZVP 基组特定的现象，而不是更高层级的方法收敛结论。
- **定量科学证据**：
  - r2SCAN-3c/SMD：垂直 CN=4 +0.2968 eV → 绝热 +0.6248 eV（弛豫增益 +0.3280 eV）。
  - wB97X-D4/def2-TZVP/SMD：垂直 −0.0429 eV（固定 r2SCAN 几何）→ 绝热 +0.6015 eV（自由基 93 模式 0 虚频，最低实频 36.17 cm⁻¹；ZPE_rad 0.29017932 Eh；阳离子 AnFreq 5301372 亦 93 模式 0 虚频；EA_ZPE **+0.6161 eV** = 0.6015 + (0.29071485 − 0.29017932)×27.2114；H 基 +0.6125、G 基 +0.6394 eV）。
  - wB97X-D4/def2-TZVP/SMD：TZVPD 垂直 +0.8821 eV（STAB 数值失败 → ABSTAIN）。
  - 背景对照：CN=3 在 wB97X 下 EA_ZPE 更新为 **+0.9789 eV**（电子绝热 +0.9488 eV），CN=4 仍比 CN=3 低约 0.14 eV（单构象电子能）。
- **数据与证据 ID**：`CFM08_STAGE3_WB97X_RADICAL_OPT.json`、`CFM08_METHOD_BASIS_MATRIX.json`、`CFM08_HIGH_LEVEL_EA_QC.json`、`CFM12_CN3_WB97X_RESULTS.json`、`RCI01_RCI03_CORRIGENDUM.md`、`RCI14_CN3_CATION_FREQ.json`、`CN4_ELECTRON_STATE_VERDICT.md`。
- **竞争解释**：
  1. "方法升高使 EA 转负（更高层级更可靠）"——**结果不支持**：转负只出现在 TZVP 垂直计算，绝热与 TZVPD 都为正。
  2. "基组比方法更关键"——**与数据一致**：同一 wB97X 方法下 TZVP→TZVPD 符号翻转；r2SCAN 与 wB97X 绝热 EA 接近（0.6248 vs 0.6015）。
  3. "边界现象是真实的弥散阴离子临界态"——**尚未验证**：TZVPD STAB 数值失败，且无更高层级（CCSD(T)/CBS）确认。
- **适用域**：CN=4 两双齿 DME、SMD(乙腈)、单构象；wB97X-D4/def2-TZVP 与 TZVPD 数据；绝热态只对 TZVP 做了频率/热化学；ZPE/热校正仅 wB97X 层级（r2SCAN ZPE 校正 EA 不可估，缺阳离子频率）。
- **尚未解决的问题**：TZVP/TZVPD 垂直 EA 的 STAB 收敛复核；更高层级（CCSD(T)、CBS）与显式溶剂/系综平均下的 EA；CN=3 阳离子参考的 wB97X 值已更新（+0.9789 eV），但 EC2 的 wB97X 阳离子参考仍缺。
- **最终科学判定**：**更高层级不保持 CN=4 的负 EA 边界；绝热 EA 在 r2SCAN 与 wB97X 均约 +0.6 eV，垂直边界现象是基组依赖的，不能作为方法收敛结论。**

---

## Q6

> 6. 还原前后不同配位构型的竞争是否发生改变？

- **直接回答**：**会改变，但只在单构象电子能层面。** r2SCAN-3c/SMD 下 [Li(DME)n] 阳离子的相对电子能：CN=4 0 / CN=3 +0.5406 / CN=2 +1.1355 eV；还原（绝热 EA：CN=2 +1.3221、CN=3 +1.0202、CN=4 +0.6248 eV）后还原态相对能 E⁰=E⁺−EA：CN=4 0 / CN=3 +0.1452 / CN=2 +0.4382 eV → **CN=4 仍最低，但优势从 0.54/1.14 eV 缩小到 0.15/0.44 eV**。wB97X-D4/def2-TZVP/SMD 给出同排序：CN=4 自由基比 CN=3 低 **0.1423 eV**（r2SCAN 为 0.1452 eV）；统一 298.15 K 热化学（既有 AnFreq，RRHO+SMD）：ΔH=+0.1298、**ΔG=+0.0958 eV**（CN=4 仍更低），阳离子 ΔE=+0.4896、ΔG=+0.4434 eV；**EA_G：CN=4 0.6394、CN=3 0.9871 eV**（差 +0.3477；EA 排序 CN=3>CN=4 在 E/ZPE/H/G 一致）。n=3 体系更明显：阳离子 CN=6（B）比 CN=5（A）低 **0.2086 eV**；还原后 A 解离逐出一个 DME 生成 CN=4 两双齿 + 自由 DME（解离式 EA +0.4748 eV vs CN=5 参考；+0.2661 eV vs CN=6 参考），B 保留 CN=6 的 EA 为 **−0.1717 eV** → A 派生比 B 派生低 **0.4378 eV（电子能）**。EC2 中排序反转：阳离子 cis 比 trans 低 0.0270 eV，但还原后 trans 派生自由基比 cis 低 **0.3710 eV**。
- **定量科学证据**：见上；补充：wB97X CN=4 EA_ZPE +0.6161 eV（93 模式 0 虚频）；wB97X CN=3 EA_ZPE +0.9789 eV（freq2 0 虚频，最低实频 15.04 cm⁻¹）；n=3 A 的解析 AnFreq 在 CPSCF 第 13 迭代崩溃、STAB 数值失败、分离碎片极限未算；B 的 AnFreq 141 模式 0 虚频（最低实频 19.29 cm⁻¹，ZPE 0.42248521 Eh），EA −0.1717 eV。
- **数据与证据 ID**：`CFM11`（构型竞争）、`CFM09_DME3_CAMPAIGN.json`、`CFM09_RADICAL_OPT_RESULTS.json`、`CFM10_EC2_CAMPAIGN.json`、`CFM10_RADICAL_OPT_RESULTS.json`、`CFM12_CN3_WB97X_RESULTS.json`、`RCI01_RCI03_CORRIGENDUM.md`（统一 n=3 初态参考）、`RCI02`、`RCI14_CN3_CATION_FREQ.json`、`CFM26_STATE_DECISION_TABLE.json`。
- **竞争解释**：
  1. "还原不改变相对构型排序"——**仅部分成立**：CN=4 仍最低，但能量间隔缩小约 3.7 倍；n=3 中阳离子最低 CN=6 与还原最低 A 派生（CN=4 解离产物）不是同一配位，EC2 排序反转。
  2. "排序改变意味着液相中构型分布改变"——**尚未验证**：缺少构象系综、ZPE/热校正、自由能、溶剂化动力学；现有仅为单构象电子能。
  3. "A 解离候选是首选还原路径"——**不成立（证据不足）**：A 的频率未验证（数值崩溃）、STAB 数值失败、碎片极限未算；只能称为"已找到的电子能最低候选"。
- **适用域**：r2SCAN-3c/SMD 与 wB97X-D4/def2-TZVP/SMD（乙腈连续介质）单构象电子能；DME n=1–3 与 EC2；不含温度/熵/液相构象权重。
- **尚未解决的问题**：各构型的 ZPE/热校正与自由能（r2SCAN 阳离子频率多缺）；n=3 A 的频率/STAB/碎片极限；液相显式溶剂中的配位分布与交换动力学；EC2 wB97X 阳离子参考。
- **最终科学判定**：**还原改变了配位构型竞争：CN=4 仍是电子能最低但优势大幅缩小；wB97X 298.15 K 统一热化学给出 CN=4 还原态 ΔG 低 0.0958 eV（CN=3 更高）、EA_G CN=4 0.6394 vs CN=3 0.9871 eV，排序在 E/H/G 一致；n=3 出现解离通道（A→CN=4+DME）与保留 CN=6 的竞争，A 派生低 0.4378 eV 但未频率/STAB/碎片验证；EC2 排序反转。结论限于单构象电子能/热化学，不能外推为液相构型占比或自由能排序。**

---

## Q7

> 7. 现有人工团簇是否具有液相结构代表性？

- **直接回答**：**尚未验证（当前证据不足）。** 现有团簇是在孤立分子模型（r2SCAN-3c/SMD 或 wB97X-D4/def2-TZVP/SMD 连续介质）中优化得到的单一构象（CN=2–6 的各种候选），从未与显式溶剂液相中的 Li–O 配位分布、溶剂交换统计或自由能面做过对比。工作区里的纯液体 MD 只覆盖中性溶剂（且介电常数未收敛，RCI17/CFM15）；含盐 MD 只有用未验证通用参数的探索性试点（RCI16），其 Li–O 配位数不能作为液相代表性证据。因此不能声称 CN=4 等人工团簇代表了液相结构。
- **定量科学证据**：
  - 团簇层面：r2SCAN 下 DME n=2 的 CN=2/CN=3/CN=4 各只有一个候选构象；还原态相对电子能差 CN=4 0 / CN=3 +0.1452 / CN=2 +0.4382 eV；EA（绝热）CN=2 +1.3221 / CN=3 +1.0202 / CN=4 +0.6248 eV。
  - 液相层面：没有经实验验证的离子力场；探索性 LiPF6/EC 试点（100 EC + 6 Li⁺ + 6 PF6⁻，298.15 K，4 个种子 40–120 ps，假密度 1.25 g/cm³）给出 Li–O 配位数 2.26±0.19（0.15–0.30 nm 积分窗），但该参数未验证、轨迹短、无 NPT、无收敛检查 → **EXPLORATORY ONLY**。
  - 纯液体 MD：DMSO 5-seed 600 ps ε 44.49±10.82（未收敛）；新的 5-seed 100 ps ε 32.284±8.9011（未收敛，RCI17）→ 即使无盐液相，采样也未收敛，无法用作团簇代表性基准。
- **数据与证据 ID**：`CFM11`/`CFM12` 构型能量、`CFM10_EC2_CAMPAIGN.json`、`RCI16_LI_SALT_FF_AUDIT.json`、`RCI16_SALT_MD_PILOT.json`、`CFM15_PURE_MD_CONVERGENCE.json`、`RCI17_MD_MULTISEED.json`、`RCI18_RECOVERY_INTEGRATION_AUDIT.json`。
- **竞争解释**：
  1. "连续介质中优化的配位络合物已能代表第一溶剂化层"——**尚未验证**：缺少与显式溶剂 RDF/配位数的统计对照，也没有温度/熵校正；且 n=3 出现解离，说明配位数对模型与构型很敏感。
  2. "液相配位被热涨落抹平，不需要团簇代表性"——**同样未验证**：无可靠显式溶剂轨迹。
  3. "探索性 MD 试点显示 Li–O CN≈2.3"——**不能采信为证据**：力场参数未验证、轨迹短、无 NPT、RDF 最小镜像、积分窗依赖。
- **适用域**：人工团簇仅适用于"孤立络合物单构象电子结构/热化学"问题；不适用于液相配位分布、电导、溶剂化壳层寿命等。
- **尚未解决的问题**：需要经文献验证的离子力场（当前 RCI16 正在恢复）与足够长的 NPT/NVT 显式溶剂 MD，统计 Li–O RDF/配位数分布与团簇 CN 的比较；团簇的构象系综/自由能与液相配位分布的桥接；有限温度下的溶剂交换。
- **最终科学判定**：**现有团簇不具有已被证明的液相结构代表性（尚未验证 / 当前证据不足）；在获得验证力场下的显式溶剂配位统计之前，不能把团簇 CN/EA 结论外推到液相。**

---

## Q8

> 8. DME 中的现象是否可以迁移至 EC？

- **直接回答**：**不能直接迁移；EC 给出不同且部分相反的结果。** r2SCAN-3c/SMD 下 [Li(EC)2] 的两个构型：**trans 派生还原态**（能量最低，比 cis 派生低 0.3710 eV）是**配体（碳酸酯）中心**自由基（Voronoi Li **0.0142**、rms 3.290 Å、≤2 Å 0.135、>4 Å 0.129、Mulliken Li 0.0315、Loewdin Li **0.0329** → NOT_LI_CENTERED），绝热 EA **+1.6845 eV**；**cis 派生**是 Li 中心紧凑（VorLi **0.8018**、rms 2.485 Å、Loewdin Li 0.9463、Mulliken 1.0120），EA +1.2866 eV。这与 DME n=2 CN=4 的"垂直弥散 → 弛豫向 Li 集中（VorLi 0.3851，wB97X 0.5008）"方向相反。更高层级：RCI13 对 trans 配体中心自由基完成了 wB97X-D4/def2-TZVP/SMD Opt+AnFreq（见 Q3/Q9 数值）→ wB97X 极小频率验证；**2026-12-24 补算 wB97X 自旋密度（job 5351141）**：在 wB97X 极小几何上 Voronoi Li 0.0140、rms 2.788 Å、≤2 Å 0.137、>4 Å 0.030、积分 1.0008；Mulliken Li 自旋 0.0471、Loewdin Li 自旋 0.0407 → **配体中心在 wB97X 层级保持**。仍**无 wB97X EC2 阳离子参考**，不能给出 wB97X 绝热 EA。
- **定量科学证据**：见上；补充：EC2 两个阳离子（cis/trans）垂直 EA 均正（+1.0651/+0.9394 eV）、垂直 STAB 均稳定（+1.204e-2/+9.143e-3）；两个自由基 r2SCAN Opt+AnFreq 均为频率验证极小（57 模式、0 虚频）；trans 派生 r2SCAN STAB 最低本征值 +7.611e-02（稳定）；wB97X trans 自由基：从 r2SCAN 几何出发重优化到 Li CN=3 的不同极小（E=−692.844278556 Eh，r2SCAN 几何处 wB97X 单点弛豫 −0.1725 eV），freq2 57 模式 0 虚频（最低实频 12.59 cm⁻¹，ZPE 0.15266344 Eh，H −692.67761366，G −692.73272114）。wB97X 极小与 r2SCAN 松弛几何不同（Li CN 2→3）→ 几何本身对方法敏感。
- **数据与证据 ID**：`CFM10_EC2_CAMPAIGN.json`、`CFM10_RELAXED_DENSITY.json`、`CFM10_RADICAL_OPT_RESULTS.json`、`CFM10_EC2_CAMPAIGN.json`、`RCI13_EC2_LIGAND_STAB.json`、`RCI13_EC2_HIGHER_LEVEL.json`、`RCI14_CN3_CATION_FREQ.json`、`CFM08_STAGE3_WB97X_RADICAL_OPT.json`、`CFM12_CN3_WB97X_RESULTS.json`。
- **竞争解释**：
  1. "DME 的垂直弥散—弛豫 Li 集中是普遍规律"——**与 EC2 trans 矛盾**：EC2 trans 弛豫后是配体中心。
  2. "EC2 trans 是配体中心是因为 Li 中心态亚稳"——**可能是**：cis 派生 Li 中心态存在但高 0.3710 eV（r2SCAN 电子能）；但需要自由能与动力学确认。
  3. "EC2 配体中心是 r2SCAN 伪影"——**已被 wB97X 自旋密度否定**：在 wB97X 极小几何上 Voronoi Li 0.0140、rms 2.788 Å、Mulliken/Loewdin Li 0.0471/0.0407，配体中心保持（RCI13_EC2_WB97X_DENSITY.json）。
- **适用域**：r2SCAN-3c/SMD(乙腈) 单构象 [Li(EC)2]（cis/trans）；wB97X-D4/def2-TZVP/SMD 仅 trans 自由基 Opt+AnFreq；不含液相构象、EC 的相态/温度、自由能与 ZPE（r2SCAN 阳离子频率缺）。
- **尚未解决的问题**：wB97X EC2 阳离子参考（Opt+AnFreq）以给出高层级绝热 EA；wB97X 层级 cis 自由基的密度与 cis 极小；wB97X Hirshfeld/NDO；温度/熵/液相占比。（wB97X 层级 trans 自由基的实空间自旋密度已完成，见 RCI13_EC2_WB97X_DENSITY.json。）
- **最终科学判定**：**DME 的现象不能直接迁移到 EC。EC2 trans 派生还原态在 r2SCAN-3c/SMD 下是配体中心（低能 0.3710 eV），与 DME 方向相反；wB97X 频率验证了 trans 自由基极小，且 wB97X 实空间自旋密度（job 5351141：VorLi 0.0140、rms 2.788 Å、≤2 Å 0.137、>4 Å 0.030、积分 1.0008；Mulliken/Loewdin Li 0.0471/0.0407）确认配体中心在 wB97X 层级保持；仍不给出 wB97X EA（缺 wB97X 阳离子参考）。**

---

## Q9

> 9. 是否存在可认证的电子接受中心转换？

- **直接回答**：**不存在已认证的电子接受中心转换（NOT_ESTABLISHED / 尚未验证）。** 现有证据只支持：(a) 同一 DME CN=4 络合物在几何弛豫时，自旋/密度从垂直弥散态向 Li 周围收缩（连续变化，无交叉/双稳态）；(b) DME CN=2→CN=4 的定位随配位连续变化；(c) EC2 的 cis 与 trans 两个不同构型分别呈 Li 中心与配体中心，但那是两个不同构型/极小，不是同一体系内的动态转换；(d) 没有观察到同一势能面上两个"接受中心"极小之间的跃迁或势垒数据。因此"可认证的转换"尚无证据。
- **定量科学证据**：DME n=2：垂直 CN=4 VorLi 0.0207 / rms 3.636 Å / Loewdin 0.662 → 弛豫 VorLi 0.3851 / rms 2.842 / Loewdin 0.830；CN=2 弛豫 VorLi 0.6563 / rms 2.465；wB97X：垂直 VorLi 0.042 / rms 3.375 → 弛豫 VorLi 0.5008 / rms 2.660。EC2：cis VorLi 0.8018（Li 中心）vs trans VorLi 0.0142（配体中心），能量差 0.3710 eV（trans 更低）。RCI13：EC2 trans 配体中心 r2SCAN STAB 稳定（+7.611e-02），wB97X 极小频率验证（57 模式 0 虚频），且 wB97X 自旋密度（job 5351141）确认 Voronoi Li 0.0140、rms 2.788 Å、Mulliken Li 0.0471、Loewdin Li 0.0407（NOT_LI_CENTERED，配体中心在 wB97X 保持）。状态表：`electron_accepting_center_switch = NOT_ESTABLISHED`；EA13 判定 13 态 ACCEPT 5 / ESCALATE 7 / ABSTAIN 1。
- **数据与证据 ID**：`CFM04`/`CFM05`/`CFM06`、`CFM10_RELAXED_DENSITY.json`、`CFM26_STATE_DECISION_TABLE.json`、`RCI13_EC2_LIGAND_STAB.json`、`RCI13_EC2_HIGHER_LEVEL.json`、`RCI15_HIRSHFELD_PARTITION.json`、`RCI15_NDO_ANALYSIS.json`、`RESEARCH_STATE.json`（`scientific_status.electron_accepting_center_switch`）。
- **竞争解释**：
  1. "弛豫把弥散态变成 Li 局域态 = 中心转换"——**不充分**：这只是同一络合物的几何弛豫响应，缺少双稳态/跃迁/势垒证据。
  2. "EC2 trans 与 cis 是同一体系的两个中心态，故存在转换"——**未认证**：cis/trans 是不同构型（O–Li–O 角度等），且 trans 配体中心在 r2SCAN 与 wB97X 两个层级都有密度证据（wB97X job 5351141）；cis 的 wB97X 密度未算。
  3. "没有中心转换，只有连续重排"——**与现有数据最一致**，但不能排除在未采样构型/高层级上存在交叉。
- **适用域**：r2SCAN-3c/SMD 与 wB97X-D4/def2-TZVP/SMD 单构象电子结构；n=1–3 DME 与 EC2；不含动力学/温度/自由能。
- **尚未解决的问题**：wB97X 层级 EC2 cis 的密度与定位（trans 已完成，job 5351141：配体中心保持）；是否存在两个中心极小的交换路径/自由能垒；液相中溶剂交换能否诱导中心切换；更高层级与更大构型空间的采样。
- **最终科学判定**：**尚无认证的电子接受中心转换；只观测到态依赖/构型依赖的定位差异与几何弛豫驱动的连续重排。判定：NOT_ESTABLISHED（尚未验证）。**

---

## Q10

> 10. 是否存在足够证据建立临界配位数？

- **直接回答**：**否（NOT_IDENTIFIABLE / 当前证据不足）。** 现有数据只有 n=1（CN=1/2）与 n=2（CN=2/3/4，DME）等离散构型的少数候选，每个 CN 只有一个或少数几个构象；没有连续的 CN 序列、没有配位交换的自由能/熵权重、没有液相统计。EA 确实随 CN 增加而下降（r2SCAN 绝热：CN=2 +1.3221、CN=3 +1.0202、CN=4 +0.6248 eV；wB97X ZPE 校正：CN=4 +0.6161、CN=3 +0.9789 eV；wB97X G 基：CN=4 0.6394、CN=3 0.9871 eV，且 CN=4 还原态 G 比 CN=3 低 0.0958 eV），但这是连续下降趋势，不是阈值/临界点。n=3 还原时 A 解离（CN 从 5 的阳离子变为 CN=4 + 自由 DME），说明 CN 在还原过程中不守恒，更不支持简单临界配位数的概念。
- **定量科学证据**：见上；补充：阳离子相对电子能 CN=4 0 / CN=3 +0.5406 / CN=2 +1.1355 eV；还原态相对电子能 CN=4 0 / CN=3 +0.1452 / CN=2 +0.4382 eV；n=3：阳离子 CN=6（B）比 CN=5（A）低 0.2086 eV；A 解离式 EA +0.4748（vs CN=5）/+0.2661（vs CN=6）；B 保留 CN=6 EA −0.1717 eV；A 频率未验证、STAB 数值失败、碎片极限未算。
- **数据与证据 ID**：`CFM11`、`CFM09_DME3_CAMPAIGN.json`、`CFM09_RADICAL_OPT_RESULTS.json`、`CFM12_CN3_WB97X_RESULTS.json`、`RCI01_RCI03_CORRIGENDUM.md`、`RCI02`、`RCI14_CN3_CATION_FREQ.json`、`EA20_COORDINATION_BOUNDARY.md`、`EA_FINAL_AUDIT_R195.md`（"临界配位数 NOT_IDENTIFIABLE"）。
- **竞争解释**：
  1. "EA 随 CN 单调下降，存在一个使 EA 变负的临界 CN"——**数据不足以判定**：垂直 EA 在 n=3 才转负（−0.0216/−0.1959 eV），但绝热 EA 仍为正（解离式 +0.2661/+0.4748；保留 CN=6 −0.1717），且无连续 CN。
  2. "存在临界配位数但需液相/自由能确认"——**可能是**，但当前无数据。
  3. "不存在简单临界配位数，EA 由逐级结合能差连续决定"——**与现有趋势一致**（EA 下降可分解为阳离子/自由基结合能差异），但仍是假设。
- **适用域**：r2SCAN-3c/SMD 与 wB97X-D4/def2-TZVP/SMD 单构象电子能，DME n=1–3、CN=2–6 的已搜索候选；不含液相、温度、自由能。
- **尚未解决的问题**：更多 CN 的构象（尤其 CN=3 弛豫、CN=5/6 的进一步候选）；配位交换的自由能面与熵；液相配位分布；n=3 A 通道的频率/STAB/碎片极限。
- **最终科学判定**：**没有足够证据建立临界配位数（NOT_IDENTIFIABLE）。只能报告 EA 随配位数单调下降的趋势（CN=2→3→4）与约 0.14–0.44 eV 的小能量差；不能宣称阈值或临界点。**

---

## Q11

> 11. 代表性纯液体介电常数能否实现收敛？

- **直接回答**：**不能——在当前运行长度与采样下，代表性纯液体（DMSO）的介电常数未收敛（NOT_CONVERGED）。** 既有 5 个 600 ps 种子：ε 范围 **32.52–60.59**，均值 **44.49**、sd **10.82**（CV 24.3%），g 均值 2.696、sd 0.724；1200 ps 的 seed6 给出 ε 57.97，仍不说明收敛。本轮新增 5 个独立速度种子（216 分子 DMSO，30 ps 平衡 + 100 ps 生产，每 seed 500 采样，本地 CPU）：ε = **32.284 ± 8.9011**（范围 21.5452–43.5955，CV 27.6%），Kirkwood g = **3.428 ± 1.2365**（范围 1.8991–5.0662，CV 36.1%）。**种子间离散主导误差预算**：ε 的 between-seed sd 8.90 是运行内 8 块平均 SE 0.8572 的 **10.4 倍**；g 的 sd 1.24 是块平均 SE 0.7207 的 1.7 倍（逐 seed 块 SE 0.41–1.21，本身大且不稳定）。因此单次运行的块 SE 不是 ε 的有效不确定度，不能宣称收敛，也不能给出"所需运行长度"。
- **定量科学证据**：见上；其他溶剂（既有单一 600 ps 或 150–600 ps）：乙腈 ε 26.24（300 ps）→22.97（600 ps）非单调；甲醇 14.81（实验约 32.7）、甲酰胺 46.52（约 109）、乙醇 9.51、DMSO 49.46、DMF 21.92、乙二醇 15.28（600 ps 单次）→ 固定电荷力场系统性偏低（−40% 到 −61%，DMSO +5.9% 例外）。新 100 ps 系综均值低于历史 600 ps 均值但 sd 8.9，二者重叠，长度不匹配（30 vs 50 ps 平衡），仅描述性对比。
- **数据与证据 ID**：`RCI17_MD_MULTISEED.json`（新 5-seed）、`CFM15_PURE_MD_CONVERGENCE.json`（既有 600/1200 ps）、`CFM16_FORCEFIELD_ERROR_DECOMPOSITION.json`、`RCI17_MD_INCIDENT_RECORD.md`（甲醇历史文件重建，`PARTIALLY_RECONSTRUCTED`）。
- **竞争解释**：
  1. "只要跑得更长就会收敛"——**未验证**：100 ps→600 ps 的均值差（32.3 vs 44.5）与 sd 同量级；1200 ps seed6 仍高（57.97）；没有收敛长度证据。
  2. "固定电荷力场本身的模型偏差导致不收敛/偏离实验"——**同时存在**：CFM16 显示偏差不可唯一归因（μ vs g 不可分），且采样离散与偏差同量级。
  3. "单次运行块 SE 够用"——**否定**：between-seed sd / block SE = 10.4（ε）、1.7（g）。
- **适用域**：DMSO 216 分子、openff-2.1.0 + NAGL 固定电荷、PME、2 fs Langevin、298.15 K；新 5-seed 每个 30+100 ps（本地 CPU，OpenMM），历史 600 ps 每 seed 30000 采样；不含极化与盐。
- **尚未解决的问题**：更长、更多 seeds 与更好采样算符（如 Ewald 表面项/平均极化率/多时间步）的收敛测试；极化力场；其他溶剂的多种子；从 ε(0) 到 ε(ω) 的频率依赖。
- **最终科学判定**：**NOT_CONVERGED。现有及新增数据都不足以宣称任何代表性纯液体的收敛介电常数；DMSO 新 5-seed 100 ps ε = 32.284 ± 8.9011、g = 3.428 ± 1.2365，种子间离散主导。**

---

## Q12

> 12. 固定电荷模型的主要误差来源是什么？

- **直接回答**：**不可辨识（NOT_IDENTIFIABLE）——不能把主要误差唯一归因于单一来源。** CFM16 的单因子分解显示：在 600 ps 固定电荷 MD 与实验的偏差中，单分子偶极（μ）误差与取向关联（g_K）误差**各自单独就能闭合全部偏差**；同时采样/运行长度离散与这些偏差同量级（DMSO 5-seed 600 ps ε 32.5–60.6；短→600 ps 变化 −16% 到 +112%）。本轮 RCI17 进一步定量：100 ps 新 5-seed 的种子间 ε sd 8.90 是运行内块 SE 的 10.4 倍，g sd 1.24 是块 SE 的 1.7 倍 → 采样离散是误差预算的主导项之一。因此"主要误差来源"只能列为一组共同作用、当前不可分离的项：采样/运行长度不足、固定电荷不可极化、NAGL/OpenFF 电荷与 LJ 参数偏差、Kirkwood 点偶极近似（ε∞=1）与力场对真实液体的偏差。
- **定量科学证据**：
  - CFM16：600 ps 相对实验偏差：DMSO +5.9%、DMF −40.3%、乙腈 −36.0%、甲醇 −54.7%、乙醇 −60.9%、乙二醇 −58.7%、甲酰胺 −57.5%。
  - 单因子需求：g_needed/g_MD = DMSO 0.94、DMF 1.69、乙腈 1.58、甲醇 2.25、乙醇 2.65、乙二醇 2.47、甲酰胺 2.37；μ_needed/μ_MD = 0.97、1.30、1.26、1.50、1.63、1.57、1.54。→ 每个因子单独都能闭合偏差 → 不可识别。
  - 采样：短→600 ps 的 ε 变化：DMSO −16%、DMF +34%、乙腈 −12%、甲醇 −3%、乙醇 +110%、乙二醇 +112%、甲酰胺 −2%；DMSO 5-seed 600 ps ε 32.52–60.59、g 1.901–3.805。
  - RCI17：100 ps 5-seed DMSO ε 32.284±8.9011、g 3.428±1.2365；between-seed ε sd 8.90 vs 块平均 SE 0.857（10.4×）。
  - 模型限制：固定电荷、ɛ∞=1、点偶极 Kirkwood 比例关系、无极化、无盐、298.15 K。
- **数据与证据 ID**：`CFM16_FORCEFIELD_ERROR_DECOMPOSITION.json`、`CFM15_PURE_MD_CONVERGENCE.json`、`RCI17_MD_MULTISEED.json`、`CFM20`/`CFM10`（BR02 外部检验：L0 端点模型低估 dev_mean 4.38–5.66 vs 11.569）。
- **竞争解释**：
  1. "主要是电荷/力场参数（μ）偏差"——**与数据相容但不可证实**：μ_needed/μ_MD 1.0–2.65 可闭合；但 g 也可。
  2. "主要是取向关联（g）偏差"——**同样与数据相容**：g_needed/g_MD 0.94–2.65。
  3. "主要是采样不足"——**部分成立**：种子间离散与偏差同量级（DMSO sd 10.8 vs 偏差 5.9%；短→长变化可达 ±100%）。
  4. "是数值/记账错误"——**否定**：CFM30 独立审计复现。
- **适用域**：7 种中性纯溶剂、openff-2.1.0 + NAGL 固定电荷、PME、298.15 K；既有 600 ps 单次/5-seed 与 RCI17 100 ps 5-seed；不含盐与极化。
- **尚未解决的问题**：需要能分别测定 μ 与 g 的独立实验/高阶模拟（极化力场、第一性原理 MD）以及收敛的采样；需要更长、多种子、块平均收敛分析；固定电荷与极化模型对照。
- **最终科学判定**：**NOT_IDENTIFIABLE。固定电荷模型偏差不能归因于单一来源：单分子偶极、取向关联、采样离散三者同量级且互相替代；RCI17 证明 at 100 ps 种子间离散主导。只能说固定电荷/采样/参数共同构成误差。**

---

## Q13

> 13. 二元混合物的 AA/AB/BB 贡献如何改变？

- **直接回答**：工作区现有 **6 个 80 ps NVT 二元混合物 MD 的偶极涨落方差分解**（CFM17，描述性、无误差棒）显示：**AB 交叉项份额随组成显著变化**——DMSO–水在 x_DMSO = 0.25/0.5/0.75 时 AB 份额 **0.371 → 0.273 → 0.038**（单调下降）；DMF–甲酰胺（x=0.5）0.269、乙醇–甲酰胺 0.158、乙二醇–甲酰胺 0.351。**AA 交叉项可正可负**：DMF–甲酰胺 −0.065、DMSO–水 x=0.25 −0.006、x=0.5 **+0.058**、x=0.75 +0.080、乙醇–甲酰胺 +0.044、乙二醇–甲酰胺 +0.060；**BB 交叉项在所列为正贡献**（0.081–0.321）。代数闭合自检全部通过（最大相对误差 1.79×10⁻¹⁶）。但这些都是 80 ps 短时、固定电荷、未收敛且无统计误差棒的结果 → **只能作为定性/描述性观察，不能当作收敛的定量物理结论或 L3 预测价值证据。**
- **定量科学证据**：以下为各组分占总 M² 的份额：

| 体系 | x_A | self_A | self_B | cross_AA | cross_BB | cross_AB | corr(M_A,M_B) | ε_same_run |
|---|---|---|---|---|---|---|---|---|
| DMF–甲酰胺 | 0.50 | 0.368 | 0.346 | −0.065 | 0.081 | 0.269 | 0.374 | 14.552 |
| DMSO–水 | 0.25 | 0.183 | 0.131 | −0.006 | 0.321 | 0.371 | 0.655 | 22.987 |
| DMSO–水 | 0.50 | 0.400 | 0.096 | +0.058 | 0.173 | 0.273 | 0.388 | 14.052 |
| DMSO–水 | 0.75 | 0.728 | 0.058 | +0.080 | 0.096 | 0.038 | 0.053 | 19.829 |
| 乙醇–甲酰胺 | 0.50 | 0.122 | 0.524 | +0.044 | 0.151 | 0.158 | 0.235 | 14.073 |
| 乙二醇–甲酰胺 | 0.50 | 0.129 | 0.308 | +0.060 | 0.152 | 0.351 | 0.595 | 15.379 |

  （既有 `CFM30_20QUESTIONS_ANSWERS.md` 旧文中"AA 交叉项可为负（DMSO–水 x=0.5 −0.065）"有误：证据 `CFM17_MIXTURE_FLUCTUATION.json` 的该行 crossAA = +0.058；−0.065 属 DMF–甲酰胺。本表以证据 JSON 为准。）
- **数据与证据 ID**：`CFM17_MIXTURE_FLUCTUATION.json`、`U11_S23_*.json`（6 个源运行摘要，位于 `07_runs/07_液相MD/u11_mixture/`）、`CFM16`（混合/纯液体背景）。
- **竞争解释**：
  1. "AB 集体项物理上重要，应纳入 L3"——**定性上得到支持**：AB 份额可达 0.371；但 80 ps、无误差棒，不能推出预测增益。
  2. "AA/BB 交叉项可忽略"——**否定**：DMSO–水 x=0.25 的 BB 交叉项 0.321 远大于 self_B 0.131？注意 self_B 0.131 为负？不，self fractions 0.183 与 0.131 正，BB 0.321 比 self 项还大。不忽略。
  3. "这些分解已收敛"——**没有证据**：源 JSON 自注 "not converged; descriptive only"。
- **适用域**：6 个中性二元混合物、80 ps NVT、固定电荷 openff-2.1.0 + NAGL、298.15 K；不含盐；ε_same_run 只是同一短运行的估计，不是收敛值。
- **尚未解决的问题**：更长多种子 MD、块平均误差棒与收敛检查；更多组成/体系；与实测 ε、V^E 对照；这些分解对 L3 特征预测价值的真实贡献（当前 NOT_ESTIMABLE，见 Q18）。
- **最终科学判定**：**描述性上：AB 交叉项份额随组成显著变化（DMSO–水 0.371→0.273→0.038），AA 交叉项可正可负（−0.065 到 +0.080），BB 交叉项为正；代数闭合精确。但因 80 ps 未收敛、无误差棒，定量结论当前证据不足，不能据此声称 L3 预测价值。**

---

## Q14

> 14. 二体交换能的增益是否仍依赖甲酰胺？

- **直接回答**：**是——仍依赖甲酰胺（更准确地说，依赖共享溶剂结构）。** 在恢复的 n=9 L1 表上，LOO R² 从 L0 的 0.2107 升到 L0+|ΔE_ex| 的 0.6959，ΔR² +0.4852（2000 置换 p=0.0075），复现历史 H-U11-01；但 9 对共享 7 个溶剂、形成 2 个连通分量（dmso+water 孤立），不满足可交换性；leave-one-solvent-out ΔR² +0.4048（L0 0.4049→0.8097）；**逐溶剂剔除的 LOO 重算显示：删去甲酰胺后 ΔR² 变为 −0.192（L0 R² 0.1292→L0+L1 −0.0628），即"含甲酰胺的增益"消失并转为负；** 其他被删溶剂的 ΔR² 为 +0.378（dmso）到 +0.8635（ethanolamine）；bootstrap 95% CI [−0.126, 0.901] 含 0。→ **EXPLORATORY_POSITIVE_ON_LOO_ONLY / NOT_SOURCE_INDEPENDENT**。
- **定量科学证据**：见上；另：删 dmf ΔR² +0.7554、dmso +0.378、ethanol +0.5608、ethanolamine +0.8635、ethylene_glycol +0.4253、formamide −0.192、water +?（证据 JSON 中 water 项未完整读出；不引用未读值）。
- **数据与证据 ID**：`RCI06_RCI11_N9_L1_RECOVERY.json`、`docs/RCI06_N9_L1_TABLE.csv`、`U11_C10_SYNERGY_VS_NONIDEALITY.csv`（7 个溶剂、9 个 verified_minimum 对，排除 ethanol+formamide saddle）、`RCI12_COVERAGE_MATRIX.json`。
- **竞争解释**：
  1. "ΔE_ex 有真实物理信息"——**探索性支持**：LOO R² +0.4852、LOSO +0.4048；但共享溶剂与甲酰胺依赖未被排除。
  2. "增益来自小样本/共享溶剂/甲酰胺的特殊作用"——**与 drop-formamide −0.192 及 bootstrap CI 含 0 一致**；不能排除。
  3. "历史 0.4852 是计算/数据错误"——**否定**：已从冻结 CSV 恢复并复现（p=0.0075）。
- **适用域**：9 个 DME 二元对（7 种溶剂）、design06 子集、L0 特征 = ε 端点、(L1 = |ΔE_ex|) 单一特征、LOO/置换检验；非独立外部验证。
- **尚未解决的问题**：来源独立（不同实验室/不同溶剂家族/不同标签来源）的外部验证；更多对（当前仅 9 对，共同覆盖不足）；甲酰胺依赖的物理/统计原因；更稳健的混合效应/分层模型。
- **最终科学判定**：**是，二体交换能的 LOO 增益仍依赖甲酰胺（去甲酰胺 ΔR² −0.192）；整体结果为探索性、非来源独立确认（EXPLORATORY_POSITIVE_ON_LOO_ONLY / NOT_SOURCE_INDEPENDENT）。**

---

## Q15

> 15. 三体非加和响应是否具有独立预测价值？

- **直接回答**：**当前证据不足以判定（NOT_ESTIMABLE）。** 在 design06 混合物面板（124 对）中，L2 三体 E3 特征的覆盖仅 **4/124（3.2%）**；L1∩L2∩L3∩L4 的共同样本仅 **2 对**（dmf+formamide、ethylene_glycol+formamide）；纯液体面板 A 的 L2 覆盖为 **0/100**。因此无法在共同样本上估计三体非加和响应对预测的增量价值；只能确认三体相互作用能本身在既有小体系计算中存在（不是"无数据"），但"独立预测价值"未被估计。CFM23–25 的旧 NOT_ESTIMABLE 仅对纯液体面板有效；对混合物面板因共同样本太小仍为 NOT_ESTIMABLE。
- **定量科学证据**：覆盖矩阵：design06 L0 124/124、L1 9/124、L2 4/124、L3 两端点 6/124、L4 124/124；共同 2 对。纯液体 100：L0 100/100、L1 0、L2 0、L3 6/100、L4 0。
- **数据与证据 ID**：`RCI12_COVERAGE_MATRIX.json`（及 `.csv`）、`CFM23_25_INFO_VALUE_STATUS.json`、`RCI10_MIXTURE_L0_BASELINE.json`、`RCI06_RCI11_N9_L1_RECOVERY.json`。
- **竞争解释**：
  1. "三体项物理上存在 ⇒ 有预测价值"——**不成立**：存在性不等于预测增量；样本不足。
  2. "覆盖不足 ⇒ 无价值"——**也不成立**：NOT_ESTIMABLE 不等于 NOT_VALUABLE。
  3. "三体项可被二体项/纯组分描述符替代"——**未检验**（无共同样本）。
- **适用域**：design06 二元混合物 124 对与纯液体 100 体系面板；L2 = 三体 E3（|ΔE_ex| 之外的 4 个对），不是逐体系特征。
- **尚未解决的问题**：需要更多同时具有 L1/L2/L3/L4 的混合物对（当前 2 对）；独立测试集上的消融实验；三体项的来源（三聚体几何/能量）与混合偏差的因果联系。
- **最终科学判定**：**NOT_ESTIMABLE——三体非加和响应是否具有独立预测价值，当前共同样本仅 2 对、L2 覆盖 4/124，证据不足，不能判定为有或没有价值。**

---

## Q16

> 16. 液相信息能否修复纯组分信息造成的预测失败？

- **直接回答**：**尚未证明；只有探索性正面信号，且无法在外部失败案例上检验。** 纯组分信息（L0：端点 ε、V 与扩展的纯组分描述符）在 design06 混合物 119 对上的交叉验证 R² 仅为 0.31–0.49（Ridge/ElasticNet L0a 0.3064/0.3079；L0b 0.4793/0.4890；RF/ET/HGB 更差或接近 0/负），并且在独立外部体系 **BR02（丙醇–甲酰胺，强非理想）上严重失败**：观测 dev_mean **11.5693**，L0a 端点模型预测仅 **4.3821（Ridge）/ 5.6616（RF）/ 5.3971（ET）**，低估 **−5.9 到 −7.2**。液相信息（L1 二体交换能 |ΔE_ex| 等）只在 design06 的 **9 对**上可得：LOO R² 0.2107→0.6959（ΔR² +0.4852，p=0.0075），但依赖甲酰胺（去甲酰胺 ΔR² −0.192）、bootstrap CI 含 0、非来源独立；L2 覆盖 4/124、L3 两端点覆盖 6/124，共同样本仅 2 对。BR02 本身没有 L1/L2 特征（仅 formamide 端在 7 个 MD 纯溶剂集中），所以"液相信息能否修复 BR02 预测失败"**无法检验**。
- **定量科学证据**：见上；另：L0b vs L0a：Ridge 0.3064→0.4793、ElasticNet 0.3079→0.4890 有提升；RF 0.0076→−0.0541、ET 0.0208→−0.0067 变差；HGB 0.0995→0.1640 略升。
- **数据与证据 ID**：`RCI10_MIXTURE_L0_BASELINE.json`、`RCI10_L0_PAIR_METRICS.csv`、`RCI12_COVERAGE_MATRIX.json`、`RCI06_RCI11_N9_L1_RECOVERY.json`、`RCI05_BR02_RECOVERY.json`、`CFM21_L0_BENCHMARK.json`、`RCI09_SOURCE_GROUPING_AUDIT.json`。
- **竞争解释**：
  1. "液相信息（L1）确实能修复纯组分信息的不足"——**只有探索性正面信号**（n=9 LOO +0.4852），未在独立外部体系（BR02）或更多混合物对上验证；bootstrap CI 含 0。
  2. "纯组分信息已经足够，失败只是模型选择问题"——**BR02 外部检验否定**：Ridge/RF/ET 三种模型都低估 −5.9 到 −7.2，且 design06 5 折 R² 上限约 0.49。
  3. "液相信息本身不可得"——**部分否定**：design06 中 L1 9 对、L2 4 对、L3 6 对有覆盖；问题是覆盖小、共同样本 2 对，不是完全缺失。
- **适用域**：design06 二元混合物 119 对（L0，5 个 pair–DOI 图分量 fold）；BR02 外部单体系（33 ε 点、11 V^E 点、293.15–303.15 K）；L1 表 9 对；L0 = 端点 ε/V 与纯组分描述符；不含温度依赖/组成曲线形状信息。
- **尚未解决的问题**：在 BR02 或其他独立强非理想体系上获取 L1/L2/L3 特征并做外部检验；来源独立的验证集；更多混合物对；组成依赖项（L1 之外）与纯组分性质的交互；温度作用。
- **最终科学判定**：**尚未验证 / 证据不足：液相信息能否修复纯组分信息造成的预测失败，目前只有 9 对上的探索性 LOO 增益（依赖甲酰胺、CI 含 0、非来源独立），BR02 外部失败案例上无法检验。不能宣称已修复。**

---

## Q17

> 17. 是否存在获得新物理信息却降低预测性能的情况？

- **直接回答**：**是，存在。**
  1. **L1（|ΔE_ex|）在删甲酰胺的 LOO 中降低预测性能**：全 9 对 ΔR² +0.4852，但去掉甲酰胺后 ΔR² 变为 **−0.192**（L0 R² 0.1292 → L0+L1 −0.0628）。也就是说在那种样本构成下，引入二体交换能这一物理信息反而使 LOO 预测变差。
  2. **L0b 加入纯组分扩展描述符后，非线性模型变差**：RF R² 0.0076→**−0.0541**，ExtraTrees 0.0208→**−0.0067**（尽管 Ridge 0.3064→0.4793、ElasticNet 0.3079→0.4890 改善）。同一新增信息对不同模型/任务可升可降。
  3. **来源分组更严格后线性模型崩溃**（信息没变、评估更严）：纯液体面板 leave-one-DOI-component-out：Ridge R² **−2.9718**、ElasticNet **−0.6177**（随机 5 折约 0.3–0.5；ExtraTrees +0.1941、RF +0.1429、HGB +0.0046）；leave-one-family Ridge −1.745、ET 0.329。→ 随机折的"良好性能"部分来自来源泄漏，按真实分组评估时下降。
  4. **方法与基组层级的"更多"不保证更好**（CFM29 反例）：wB97X/TZVP 垂直 EA −0.043 eV（负）vs r2SCAN +0.297、TZVPD +0.882；更高层级并未单调改善定性结论。
- **定量科学证据**：见上；bootstrap 95% CI [−0.126, 0.901] 含 0（RCI11）；LOO drop-one-solvent 范围 −0.192（formamide）到 +0.8635（ethanolamine）。
- **数据与证据 ID**：`RCI06_RCI11_N9_L1_RECOVERY.json`、`RCI10_MIXTURE_L0_BASELINE.json`、`RCI09_SOURCE_GROUPING_AUDIT.json`、`CFM21_L0_BENCHMARK.json`、`CFM08_METHOD_BASIS_MATRIX.json`、`CFM29`（反例）、`RCI18_RECOVERY_INTEGRATION_AUDIT.json`。
- **竞争解释**：
  1. "新增信息总能提升预测"——**否定**：上述 1–3 是反例。
  2. "降低只发生在小样本/分组变化时，不代表物理信息无用"——**部分成立**：性能变化依赖样本构成、模型与评估方案；不能简化为"信息无用/有用"。
  3. "是过拟合/泄漏"——**对 L0b RF/ET 降级不适用**：是同一 CV 协议下加特征后变差；对纯液体随机折是来源泄漏导致高估。
- **适用域**：n=9 L1 表、design06 119 对、纯液体 100 体系面板；LOO/CV 评估；单构象电子能层级。
- **尚未解决的问题**：为什么新增特征会降低某些模型性能（方差/共线性/样本量）；在独立外部集上是否同样；如何预注册模型选择以避免"挑最好的"。
- **最终科学判定**：**是。新增物理信息（L1、L0b 扩展描述符）在特定样本/模型下降低预测性能（ΔR² −0.192；RF/ET 转负）；更严格分组下线性模型 R² 大幅下降。增量信息价值必须逐任务、逐模型、按来源独立评估，不能默认正增益。**

---

## Q18

> 18. 对不同任务，最低充分信息集合是什么？

- **直接回答**：**尚未建立（NOT_ESTABLISHED）——当前证据无法确定任何一类任务的最低充分信息集合。** 覆盖矩阵显示：纯液体面板（100 体系）：L0 100/100、L1 0、L2 0、L3 6/100、L4 0；design06 混合物面板（124 对）：L0 124/124、L1 9/124（7.3%）、L2 4/124（3.2%）、L3 两端点 6/124（4.8%）、L4 124/124；L1∩L2∩L3∩L4 共同样本仅 **2 对**。因此无法做同一样本上的嵌套消融来判定"最低充分"。已有的任务级证据只给出下界/否定性结论：(a) 纯液体 ε 预测：L0 在跨家族/跨来源时失败（leave-one-component Ridge −2.9718；leave-one-family Ridge −1.745），而 L3/MD 未收敛（RCI17）→ L0 不足、L3 不可用，最低充分集合未建立；(b) 混合物 dev_mean：L0 基线 R² 0.31–0.49 且外部 BR02 失败；L1 在 9 对上有探索性增益但依赖甲酰胺；L2/L3 覆盖 ≤4.8% → 无任一任务的充分集合被认证。
- **定量科学证据**：见上覆盖数与 R²；另：CFM26 判定表 13 态 ACCEPT 5 / ESCALATE 7 / ABSTAIN 1（电子态身份任务的"信息充分性"也未被认证）；`MPIST_SUFFICIENCY_DECISIONS.csv`。
- **数据与证据 ID**：`RCI12_COVERAGE_MATRIX.json`、`RCI12_COVERAGE_MATRIX.csv`、`RCI10_MIXTURE_L0_BASELINE.json`、`RCI06_RCI11_N9_L1_RECOVERY.json`、`RCI09_SOURCE_GROUPING_AUDIT.json`、`CFM21_L0_BENCHMARK.json`、`CFM26_STATE_DECISION_TABLE.json`、`CFM23_25_INFO_VALUE_STATUS.json`。
- **竞争解释**：
  1. "L0 已足够（纯组分信息）"——**否定**：BR02 失败（预测 4.38–5.66 vs 观测 11.569）；跨家族线性崩溃。
  2. "L0+L1 足够"——**未验证**：仅 9 对、依赖甲酰胺、CI 含 0。
  3. "需要 L1+L2+L3+L4 全部"——**未验证**：共同样本 2 对，无法估计增量。
- **适用域**：纯液体 100 体系面板 A 与 design06 124 对混合物面板 B（以及 BR02 外部单体系）；L0–L4 定义见 CFM_CONFIRMATION_STAGE_SUMMARY；任务限定为纯液体 ε 预测与混合物 dev_mean 预测，以及电子态身份判定。
- **尚未解决的问题**：更大覆盖的共同样本（尤其 L1/L2/L3 同时可得的混合物对）；预注册的嵌套特征消融与外部验证；L3 的 MD 收敛（RCI17 表明采样不足）；低层级特征信息的最优组合与模型类。
- **最终科学判定**：**NOT_ESTABLISHED：无法为任何任务指定最低充分信息集合；覆盖率 ≤7.3% 且共同样本仅 2 对；只能给出否定性结论（L0 不足、L3 未收敛、L1 探索性）。**

---

## Q19

> 19. MPIST 是否具有跨任务、跨体系的真实预测或决策价值？

- **直接回答**：**不可辨识/未建立（NOT_IDENTIFIABLE / NOT_ESTABLISHED）。** MPIST 的两个任务都没有被认证：(A) 电解质溶剂还原稳定性与电子态身份：13 态判定 ACCEPT 5 / ESCALATE 7 / ABSTAIN 1；没有任何 n=2 弥散态被 ACCEPT；信息充分性规则（EA13 多判据）在 7 个态上被 ESCALATE（阈值敏感/自旋 vs 附着 vs 实空间不一致）；(B) 二元混合物非理想性：L0 跨家族/跨来源失败（Ridge −2.97 到 ExtraTrees +0.33），L1–L4 增量价值不可估（共同样本 2 对），BR02 外部失败。没有任何信息集合被证明在跨任务、跨体系上具有真实预测或决策价值；统一理论 NOT_ESTABLISHED；整体结题 NOT_ACCEPTED。
- **定量科学证据**：13 态：ACCEPT 5 / ESCALATE 7 / ABSTAIN 1；纯液体 LOCO：Ridge −2.9718、ElasticNet −0.6177、RF +0.1429、ET +0.1941、HGB +0.0046、mean −0.0571；design06 L0a Ridge R² 0.3064、L0b Ridge 0.4793；BR02 外部预测 4.38–5.66 vs 11.569；L1 LOO ΔR² +0.4852（p=0.0075）但去甲酰胺 −0.192、CI [−0.126, 0.901]。
- **数据与证据 ID**：`CFM26_STATE_DECISION_TABLE.json`、`RCI18_RECOVERY_INTEGRATION_AUDIT.json`、`RCI09_SOURCE_GROUPING_AUDIT.json`、`RCI10_MIXTURE_L0_BASELINE.json`、`RCI06_RCI11_N9_L1_RECOVERY.json`、`RCI12_COVERAGE_MATRIX.json`、`RESEARCH_STATE.json` 的 `scientific_status`/`recovery_integration.verdict`。
- **竞争解释**：
  1. "MPIST 框架在个别任务上已有正信号，因此有决策价值"——**不成立**：正信号是探索性的、来源不独立、在外部体系失败；决策价值需跨任务外部验证。
  2. "MPIST 只是尚未完成，不应判为无价值"——**判定是 NOT_IDENTIFIABLE（不可辨识）而非"无价值"**：现有信息不足以认证其价值，也不能否定其潜在价值。
  3. "存在其他统一框架可替代"——**未检验**；不属于本阶段证据。
- **适用域**：当前工作区涉及的两类任务（电子态身份/还原稳定性；二元混合物非理想性）、现有面板（纯液体 100、design06 124 对、BR02 外部、少量团簇态）；不含尚未做的新数据。
- **尚未解决的问题**：MPIST 的跨任务统一表述与预注册决策规则；独立外部验证；满足充分性的信息集合（见 Q18）；更多态与更多混合物对的覆盖；可辨识性理论分析。
- **最终科学判定**：**NOT_IDENTIFIABLE / NOT_ESTABLISHED：MPIST 目前没有被证明具有跨任务、跨体系的真实预测或决策价值；统一理论 NOT_ESTABLISHED；整体结题 NOT_ACCEPTED。**

---

## Q20

> 20. 哪些核心科学问题目前仍然不可辨识？

- **直接回答**：当前仍然**不可辨识或尚未验证**的核心问题（按状态分组）：

**A. 不可辨识 / NOT_IDENTIFIABLE（现有数据不足以区分关键竞争解释）**
1. **临界配位数**：只有离散 CN 的少数构象、无自由能/系综权重、n=3 出现解离 → NOT_IDENTIFIABLE（Q10）。
2. **固定电荷模型的主要误差来源**：单分子偶极 μ、取向关联 g_K、采样离散三者同量级且可互相替代 → NOT_IDENTIFIABLE（Q12、CFM16/RCI17）。
3. **MPIST 的跨任务预测/决策价值**：两个任务均未被认证，信息充分性规则未建立 → NOT_IDENTIFIABLE / NOT_ESTABLISHED（Q19）。

**B. 尚未验证 / NOT_ESTABLISHED（缺少关键计算或外部数据）**
4. **电子接受中心转换**：仅有几何弛豫驱动的连续重排与 EC2 cis/trans 构型差异；无动态转换/双稳态证据 → NOT_ESTABLISHED（Q3、Q9）。
5. **人工团簇的液相结构代表性**：没有验证力场下的显式溶剂配位分布对照；RCI16 探索性试点不可用 → 尚未验证（Q7）。
6. **DME 现象向 EC 的迁移**：EC2 trans 在 r2SCAN 下为配体中心（与 DME 相反）；wB97X 频率验证了极小，且 wB97X 自旋密度（job 5351141）确认配体中心保持（VorLi 0.0140、Loewdin Li 0.0407）；无 wB97X 阳离子参考 → 不可迁移 / wB97X 绝热 EA NOT_ESTIMABLE（Q8）。
7. **CN=4 增广基组下的电子态身份**：TZVPD STAB 数值发散（ABSTAIN）、缺阳离子 cube → 尚未验证（Q4）。
8. **液相信息能否修复纯组分预测失败**：仅 9 对 LOO 探索性增益（依赖甲酰胺、CI 含 0）；BR02 外部失败无法检验液相对应特征 → 尚未验证（Q16）。
9. **不同任务的最低充分信息集合**：覆盖率 ≤7.3%、共同样本 2 对 → NOT_ESTABLISHED（Q18）。
10. **EC2 的 wB97X 绝热 EA**：自旋密度定位已在 wB97X 完成（job 5351141：配体中心保持，VorLi 0.0140、Loewdin Li 0.0407）；但缺 wB97X 阳离子参考 → wB97X 绝热 EA NOT_ESTIMABLE / 尚未验证（RCI13）。
11. **其他态的 NDO/Hirshfeld/实空间 Δρ**（n=1、n=2 CN=2、CN=3 弛豫、EC2、n=3）：仅 CN=4 两态完成 → 尚未验证（RCI15）。
12. **经文献验证的 Li⁺/阴离子力场**：工作区只有未验证的通用 OpenFF SAGE 参数；RCI16 的文献恢复与验证协议正在启动 → 当前 BLOCKED_INPUT（子任务级；不阻塞其他研究路线）。

**C. 当前证据不足 / NOT_ESTIMABLE（统计上无法估计）**
13. **三体非加和响应的独立预测价值**：L2 覆盖 4/124、共同样本 2 对 → NOT_ESTIMABLE（Q15）。
14. **L2/L3/L4 的增量信息价值**：共同样本 2 对 → NOT_ESTIMABLE（Q18、RCI12）。
15. **Q13 的 AA/AB/BB 结论的收敛定量形式**：只有 80 ps、无误差棒的描述性分解 → 定量结论当前证据不足。

- **定量科学证据**：上述各项的定量依据分别为——13 态 ACCEPT 5/ESCALATE 7/ABSTAIN 1；覆盖矩阵 L1 9/124、L2 4/124、L3 6/124、L4 124/124、共同样本 2 对；DMSO 新 5-seed 100 ps ε 32.284±8.9011、g 3.428±1.2365（600 ps 5-seed ε 44.49±10.82）；CFM16 单因子 μ/g 需求比 0.94–2.65 且采样变化 −16%~+112%；CFM26 阈值敏感/分区冲突；EC2 trans r2SCAN VorLi 0.0142/rms 3.290 Å/Loewdin 0.0329 vs wB97X 极小频率验证（57 模式 0 虚频，E −692.844278556 Eh）但无 wB97X 密度；TZVPD 垂直 EA +0.8821 eV 且 STAB 数值发散；RCI11 drop-formamide ΔR² −0.192；RCI16 审计：Li⁺/卤素参数存在但无验证、探索性试点 Li–O CN 2.26±0.19（仅探索性）。
- **数据与证据 ID**：`RCI18_RECOVERY_INTEGRATION_AUDIT.json`、`RCI12_COVERAGE_MATRIX.json`、`RCI17_MD_MULTISEED.json`、`CFM16_FORCEFIELD_ERROR_DECOMPOSITION.json`、`CFM26_STATE_DECISION_TABLE.json`、`CFM15_PURE_MD_CONVERGENCE.json`、`RCI13_EC2_HIGHER_LEVEL.json`、`RCI15_NDO_ANALYSIS.json`、`RCI16_LI_SALT_FF_AUDIT.json`、`RCI16_SALT_MD_PILOT.json`、`RESEARCH_STATE.json`。
- **竞争解释**：对"不可辨识"的边界存在两类误读——(a) 把 NOT_IDENTIFIABLE 当作"已被否定/无价值"；(b) 把"尚未验证"当作"很快能验证/已有正信号"。两者都不成立：不可辨识表示现有数据无法区分竞争解释；尚未验证表示关键证据尚未产生。本清单不做外推。
- **适用域**：截至 2026-12-24 的已登记证据（RCI01–RCI18、CFM01–CFM30）；不含尚未执行的 RCI16 文献参数验证、更高的理论层级或新实验。
- **尚未解决的问题**：即上列 1–15 本身；它们需要新数据/新计算/外部文献参数，不能靠重新表述现有证据解决。
- **最终科学判定**：**当前仍不可辨识/尚未验证的核心问题为：临界配位数、固定电荷误差归因、MPIST 价值（不可辨识）；电子接受中心转换、团簇液相代表性、DME→EC 迁移、CN=4 增广基组态身份、液相信息修复预测、最低充分信息集合、EC2 高层级 EA/密度、其他态 NDO、验证离子力场（尚未验证）；三体/L2–L4 增量价值与 Q13 定量结论（不可估/证据不足）。总体：NOT_ACCEPTED；MPIST NOT_IDENTIFIABLE。**

---

## 附：本次 RCI08 恢复的证据清单

- 逐字问题来源：用户 2026-12-24 提供的 UER v1.1 — CONFIRMATION 原始执行 Prompt 第十五部分（本文件逐字引用）。
- 主要证据：`08_evidence/07_分子间相互作用/` 下 `RCI03`、`RCI05`、`RCI06_RCI11_N9_L1_RECOVERY.json`、`RCI09_SOURCE_GROUPING_AUDIT.json`、`RCI10_MIXTURE_L0_BASELINE.json`、`RCI12_COVERAGE_MATRIX.json`、`RCI13_EC2_LIGAND_STAB.json`、`RCI13_EC2_HIGHER_LEVEL.json`、`RCI14_CN3_CATION_FREQ.json`、`RCI15_HIRSHFELD_PARTITION.json`、`RCI15_NDO_ANALYSIS.json`、`RCI16_LI_SALT_FF_AUDIT.json`、`RCI16_SALT_MD_PILOT.json`、`RCI17_MD_MULTISEED.json`、`RCI18_RECOVERY_INTEGRATION_AUDIT.json`、`CFM04`–`CFM30` 各证据 JSON；`docs/CFM_CONFIRMATION_STAGE_SUMMARY.md`、`docs/CN4_ELECTRON_STATE_VERDICT.md`、`docs/EA_SCIENTIFIC_CONCLUSIONS.md`、`docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md`。
- 说明：本文件仅回答科学问题；不重复罗列 RCI 工作包清单。所有"尚未验证/不可辨识/当前证据不足"均按用户要求保留，不用模糊积极结论替代。
