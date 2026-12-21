# EA_SCIENTIFIC_CONCLUSIONS — EA12 电子接受中心竞争与还原边界：当前科学结论、限制与未完成清单

更新：Round 176–178（新阶段 P0 完成 EA13、EA14；EA22 探索性压缩分析；EA23 预注册；其余 P1/P2 未完成）。基线提交 `7c33bce8`；全部历史证据与 Round 173 原文保留。**本文件不宣布科学结题，也不把探索性结果追认为独立验证。**

## 0. 一句话现状

在 r2SCAN-3c/SMD(乙腈) 下，四个 Li⁺–溶剂单齿络合物（n=1）接受一个电子后：
- 两种独立布居方案（Mulliken、Loewdin）与两种方法（优化前后）一致显示额外电子自旋/密度集中在 **Li** 上（Mulliken 0.991–0.999；Loewdin 0.957–0.986），形成近中性 Li(0)–溶剂加合物；
- 还原络合物经 Opt AnFreq（r2SCAN-3c/SMD）为 **0 虚频的局部极小值**，但仍为单齿 Li 结合，弛豫增益仅 +0.0019～+0.0029 eV；
- 但按 EA13 验收器：**未做波函数 STAB**（wavefunction_stable=False/NOT_ASSESSED）、只有单一构象/配位模式/方法/基组，因此 `target_state_eligible=False`，汇总只能是 `PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`（垂直 SP 子集）或频率通过但缺 STAB 的 PROVISIONAL 状态（弛豫子集）。**尚无任何电子态达到完整科学验收。**

## 1. 六个问题的当前回答（普通中文）

**（1）额外电子究竟去了哪里？**
在已计算的 n=1 单齿 Li⁺–AN/DME/EC/DMC、r2SCAN-3c/SMD 条件下，额外电子主要去了 **Li 上**：还原络合物（电荷 0、二重态）的 Mulliken 自旋 on Li 分别为 0.9988、0.9904、0.9962、0.9994；Loewdin 0.9864、0.9573、0.9808、0.9762；溶剂上自旋 ≤0.043。Li 的 Mulliken 电荷仅 −0.048～−0.065，说明是近中性的 Li(0)–溶剂加合物，而不是溶剂 π* 自由基阴离子。这一结论目前只有布居/自旋证据，**缺 SOMO 轨道组成、附着密度/密度差分、实空间分区与电子扩展指标（EA16 未做）**，也**缺 STAB（EA13 验收位未通过）**，故标记为 PROVISIONAL 而非已验收。

**（2）为什么去了那里？**
当前能给出的一致解释是：Li⁺ 提供了一个低能且局域的阳离子势阱；当溶剂为 AN（+1.113 eV）、EC（+0.993）、DMC（+0.832）、DME（+0.435）时，裸溶剂的 SMD 绝热 EA 都低于或远低于把 Li⁺ 还原成近中性 Li 所需的能量尺度，因此额外电子优先占据 Li 2s 型轨道，将 Li⁺ 还原为 Li(0) 加合物。定量的通道竞争 ΔE_channel = E(solvent-centered) − E(Li-centered) **尚不可得**：目前没有获得任何经同一方法/几何/电子数/溶剂化的溶剂中心还原态（EA15 多初猜与 EA21 通道竞争未做），因此这只是与现有观测一致的解释，不是已确定的能量学证明。

**（3）改变环境后还会在那里吗？**
已有证据明确显示环境会改变 EA 的大小与电子位置：
- 气相单体：r2SCAN-3c 与高层级气相垂直 EA 全为负（如高层级 AN −1.3615、DME −1.3815、EC −1.3190、DMC −1.5248 eV），紧凑价态阴离子不束缚；
- 气相显式微溶剂化：中性二聚体垂直 EA 全为负（−2.64～−2.86 eV）；阴离子弛豫后 (AN)₂ −1.064、AN–DME −1.139、 (DME)₂ −2.667 eV（后两者中含虚频鞍点），仍不束缚；
- SMD 连续介质：裸溶剂给出正 EA（r2SCAN-3c +0.435～+1.113 eV），但为溶剂诱导的方案值；
- Li⁺ 配位 n=1：EA 升至 +1.42～+1.49 eV，但电子落到 Li 上。
因此**不能假定电子总在 Li 上**：配位数增加（n=2–4）、螯合/不同二面角、抗衡阴离子/第二壳层、多 Li⁺、气相或显式溶剂环境都可能改变电子中心；这些条件**尚未计算（EA19/EA20 未做）**，所以"改变环境后是否仍以 Li 为中心"目前**不可识别/未检验**，需要后续计算回答。唯一能说的是：在 n=1 单齿、SMD(乙腈)、r2SCAN-3c 这一已测条件下是 Li 中心；离开这个条件没有结论。

**（4）在计算之前能否预测其位置？**
目前不能可靠预测。我们事先没有预注册"必为 Li 中心"；Round 173 之前的假设是溶剂 π* 阴离子，实际计算出现了相反的 Li 中心结果。原因包括：裸溶剂 EA 与 Li⁺ 配位后 EA 的相对大小、Li⁺/Li(0) 电对与溶剂 π* 的相对能级、溶剂对电子/空穴的稳定化都取决于环境，且电子态搜索可能漏掉其他解。现有数据只能支持经验性预期："当 Li⁺ 存在且低配位时，若溶剂本身 EA 远小于 Li⁺ 还原能标，则容易出现 Li 中心还原"——这是事后解释，**尚未经独立前向检验**（EA23 的 H-U11-21..25 已预注册为 NOT_TESTED，等待确认性检验）。在计算前可做的可靠预测至少需要 EA15 的多种初猜、EA17 的方法/基组敏感性、以及 EA21 的通道能量学。

**（5）什么时候原有 EA 排序已经失去物理意义？**
当四个"溶剂 EA"实际上对应不同的电子最终归宿（有的溶剂中心、有的 Li 中心、有的弥散/解离/不可辨识）时，排序就失去了"比较溶剂接受电子能力"的物理意义。当前探索性案例清楚展示了这种危险：
- 裸溶剂 r2SCAN-3c/SMD 绝热电子 EA 排序为 AN(+1.113) > EC(+0.993) > DMC(+0.832) > DME(+0.435)，极差 0.678 eV；
- Li⁺ 络合物绝热电子 EA 几乎全部压缩到 +1.42～+1.49 eV（极差 0.068 eV，压缩 ~90%，标准差压缩 ~90%，平均成对差压缩 ~90%），排序变为 DME > DMC > EC > AN，与裸溶剂排序 Spearman 相关 = −1.0（完全反序）；
- 若不做电子态检查，这些 Li 中心的 +1.42～+1.49 eV 会被误当成"溶剂电子受体"而错误放行，且会把排序反转为由 Li⁺/Li(0) 主导的序列。
- 严格按电子态筛选后：**NO_VALID_SOLVENT_RANKING**（没有任何溶剂中心还原态通过全部验收；气相 EA 为负；SMD 仅为方案值；DME 高层级 Hessian 有虚频；EC/DMC 缺高层级频率；Li 络合物是 Li 中心）。
因此：**一旦候选数据中包含非溶剂中心的电子态（Li 中心/弥散/解离），且未逐一验收，原有 EA 排序就失去物理意义。** 同理，当方法/基组/溶剂化定义的位移（基组 +0.14～+0.15 eV；SMD 位移 +2.2～+2.5 eV；方法改变 EC–DME 差从 0.002 到 0.56 eV）大于排序间隔时，排序也不可辨识（见 EA_UNCERTAINTY_BUDGET.csv）。这些压缩/反序数值目前是**探索性**（4 分子、单构象、仅电子能、STAB 未评估），不是已验证的定量定律。

**（6）最少需要什么计算才能发现排序失效？**
用本阶段已实际做过的最小集合即可发现"不能直接排序"：
1. **同一电子数/几何/方法下的自旋布居分析（Mulliken + Loewdin 两种）** 检查额外电子是否在目标溶剂上——这是最便宜的第一道筛查（我们的 R3 垂直 SP 即已暴露 Li 自定义：自旋 on Li ≈0.99）；但单靠它不足以验收（EA16 要求附着密度/轨道组成等第二类判据）。
2. **对还原态做 Opt + 频率（无虚频）**，确认所比较的是极小值（(AN)₂ 与 AN–DME 弛豫后发现 1.5–1.6 eV 的回补；Li 络合物弛豫增益仅 0.002–0.003 eV），并确认是否为解离/鞍点。
3. **对照裸溶剂与络合物在同一层级/同一溶剂模型/同一定义下的 EA**（避免我们曾犯的垂直 vs 绝热混减错误）——只需 4 个裸溶剂 × 4 个络合物的 r2SCAN-3c/SMD 单点/优化；我们的案例中仅此即可看到极差压缩 ~90% 与排序反转。
4. **至少一次电子态搜索（多初猜）或 STAB** 来检验 Li 中心解是否为唯一可得的低价解；若不做 STAB，就不能把"计算完成"当作"科学验收"。
5. 若要定量判断"何时失效"：还需要 EA17 的方法/基组敏感性与 EA21 的通道竞争能量；当前这些未完成，故只能给出上述定性/探索性结论，并明确 **NO_VALID_SOLVENT_RANKING**。

## 2. 本轮新增的事实证据（汇总）

- **EA13 动态验收器修复**：`scripts/uer_v1.1/ea_state_acceptance.py` + 重写 `ea_r3_li.py`；输出 `U11_EA_R3_LI_ACCEPTANCE.json` 与 `EA_STATE_ACCEPTANCE.csv`；13 项反事实测试全过（`tests/unified/test_ea_state_acceptance.py`），10 种反事实均不会错误输出统一 Li 中心结论。Round 173 原文保留，撤回 `delta_vs_bare_eV` 的"配位增益"解释（追加勘误见 EA_COUNTEREXAMPLES.md）。
- **EA14 定义统一**：`EA_DEFINITION_AUDIT.md` / `U11_EA_DEFINITION_AUDIT.json`；四种定义分列并显式标 MISSING；同定义绝热电子 EA 差（络合物−裸溶剂）+0.309/+1.055/+0.478/+0.646 eV，但两者还原目标身份不同，只作数值描述；非平衡溶剂化 NOT_COMPUTED；ZPE/热修正/自由能大部 MISSING。
- **EA22 探索性压缩分析**：`EA_RANKING_COMPRESSION.csv` / `U11_EA_RANKING_COMPRESSION.json`：裸溶剂 r2SCAN-3c/SMD 绝热电子 EA 极差 0.6781 eV、标准差 0.2956；Li 络合物绝热 EA 极差 0.0683 eV、标准差 0.0301；极差压缩 0.899、标准差压缩 0.898、平均成对差压缩 0.903；排序 Spearman = −1.0；严格筛选后 NO_VALID_SOLVENT_RANKING。
- **R3 补充气相 Li(0) 结合能**（Round 176–177 提交并在本阶段归档）：在 SMD 优化还原络合物几何上做 r2SCAN-3c 气相单点，D_e = E(Li)+E(溶剂片段)−E(加合物) = +0.4507 (AN)、+0.5004 (DME)、+0.5842 (EC)、+0.5809 eV (DMC)（仅电子能、无 BSSE/ZPE、几何未气相重优化）→ Li(0)–溶剂加合物在气相也结合约 0.45–0.58 eV。`U11_EA_R3_GAS_BINDING.json`。
- **EA23 预注册**：新增 H-U11-21..25（对应 H-A..H-E），状态 NOT_TESTED，详见 `EA_PREREGISTERED_HYPOTHESES.csv`；不覆盖已有 19 条假说（现共 24 条）。
- **EA13 重审结果**：四个垂直记录 `target_state_eligible=False`、`scientific_verdict=LI_CENTERED_NO_FREQUENCY_VERIFICATION`；汇总 `PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`。几何匹配最大位移 1e-8 Å，哈希一致；裸溶剂参考基线 sha256 冻结于 `U11_EA_BARE_REFERENCE_FREEZE.json`。

## 3. 明确未完成/不可辨识清单（可恢复状态）

| 交付/任务 | 当前状态 | 缺什么 |
|---|---|---|
| EA15 多初猜电子态搜索（A–E） | 未运行；`EA_MULTIGUESS_RESULTS.csv` 仅 NOT_RUN 模板 | ORCA 版本实际支持的关键词核实；4 溶剂 × 5 初猜的固定几何 SP/稳定性计算 |
| EA16 电子空间定位 | 仅完成 Mulliken/Loewdin 两种布居判据与阈值敏感性（`EA_LOCALIZATION_ANALYSIS.csv`）；SOMO/附着密度/密度差分/片段电子数变化/扩展指标 NOT_YET_COMPUTED | 轨道/密度输出、格点/实空间分区、第二类独立判据 |
| EA17 方法与基组敏感性（Li 络合物） | `EA_METHOD_SENSITIVITY.csv` 仅历史裸溶剂数据；Li 络合物固定几何 wB97X-D4/TZVP、TZVPD 等 NOT_RUN | EC/DME 优先，再 AN/DMC；wB97X-D4/TZVP、TZVPD 固定几何垂直 EA 与定位；必要时增广基组 |
| EA18 中性自由基弛豫 | r2SCAN-3c/SMD Opt AnFreq 已完成 4 个还原络合物并解析（`EA_RELAXATION_PATHWAYS.csv`、`U11_EA_R3_LI_RADOPT.json`）；但 **STAB 未做**，无键连接变化分析（仅 Li–X 距离）、无溶剂分解检查、无更高层级 | STAB、键图变化检查、其他层级优化/频率 |
| EA19 DME 配位构象（单齿 O1/O2、双齿、二面角） | 仅单齿 O1 一个 pose；其余 NOT_RUN | 构象生成、阳离子优化、还原态搜索 |
| EA20 配位数边界 n=1..4（EC/DME 优先） | 仅 n=1 单齿 4 溶剂；n=2..4 NOT_RUN（`EA_COORDINATION_BOUNDARY.csv`） | n=2–4 多候选构型优化、EA、定位、通道能量 |
| EA21 通道竞争能量 | NOT_IDENTIFIABLE（`EA_CHANNEL_COMPETITION.csv`）：未获得任何溶剂中心还原态 | EA15 溶剂中心解/约束态、同方法几何环境比较、不确定度预算 |
| EA24 历史高层级补证 | 未在本阶段新增：DME −115.27 cm⁻¹ 虚频位移正/负方向重优化 + NumFreq 未做（`U11_EA_DME_NUMFREQ.json` 已有负结果：NumFreq 参考解一阶鞍点、能量比 Opt 终解高 0.0322 eV、其 Hessian 属于该亚稳 SCF 解；低能量 Opt 解 Hessian 未知）；EC/DMC 高层级 STAB 已有（+0.1718/+0.1699），EC/DMC 高层级频率未做；EC–DME 排序误差预算仍只有已有敏感性数据 | 位移重优化与 NumFreq、EC/DMC 频率核验、完整误差预算；与 L0–L4/混合物/Q3–Q5 并行未受影响但本阶段未推进 |
| 科研图 1–6 | **未生成**：图 2、3、5 可从现有真实数据（裸/络合物同定义 EA、定位-配位数仅 n=1 点、筛选前后排序）绘制；图 1 需要电子密度/附着密度（EA16 未做）；图 4 需 Li 络合物方法/基组数据（EA17 未跑）；图 6 需通道竞争数据（EA21 NOT_IDENTIFIABLE）→ 按规则保留 NOT_ESTIMABLE | 真实数据补齐后由脚本生成 |

## 4. 资源与状态

- 本轮零新增 HPC 计算（EA13/EA14/EA22/EA23 审计与定义统一为纯数据复算）；上一轮末尾 9 个气相 Li(0) 结合能 SP 作业（4 核，累计 +0.33 core-h 待写入台账更新）已完成；HPC 队列为空。
- 原始 Round 173–175 证据文件全部保留；新增验收/定义/压缩/结合能证据为追加文件，未覆盖历史。
- 目标保持 active，不标 complete；若轮次不足，按上表恢复 EA15→EA17→EA18(STAB)→EA19/EA20→EA21 的未完成工作。

---

## Round 179 更新（EA18 STAB 完成；EA13 重审升级；EA15 第一步两初猜）

1. **弛豫后还原络合物的 STAB 已完成（r2SCAN-3c/SMD(乙腈)，在各自 r2SCAN-3c/SMD Opt 极小几何上，电荷 0、二重态），4/4 稳定：**
   - 乙腈 job 5261467：最低稳定性本征值 **+1.248×10⁻²**，stable，`<S**2>` 0.750054，E −140.224499084430 Eh，正常终止（35 s）。
   - DME job 5261468：**+1.803×10⁻²**，stable，`<S**2>` 0.750132，E −316.286367724200 Eh，正常终止（41 s）。
   - EC job 5261469：**+1.559×10⁻²**，stable，`<S**2>` 0.750079，E −349.868190818765 Eh，正常终止（35 s）。
   - DMC job 5261470：**+2.427×10⁻²**，stable，`<S**2>` 0.750109，E −351.060311390451 Eh，正常终止（41 s）。
   这些能量与对应 Opt 终能量相差 <2×10⁻⁷ Eh（同一解）。
2. **EA13 验收升级：** `ea_r3_li.py` 已把"弛豫还原络合物 + STAB"与"垂直 SP"两组分别送进同一动态验收器。结果（`U11_EA_R3_LI_ACCEPTANCE.json`、`docs/EA_STATE_ACCEPTANCE.csv` 第二组行）：
   - **弛豫组**：job_terminated=True、scf_converged=True、geometry_converged=True、frequency_verified=True（0 虚频）、wavefunction_stable=True（STAB stable）、spin_purity=True、population_available=True、electron_localization=LI_CENTERED（Mulliken 0.991–0.999；Loewdin 0.958–0.986，阈值 0.60/0.70/0.75/0.80/0.90 下均一致）、target_state_eligible=True → 逐记录 `LI_CENTERED_ACCEPTED`；汇总 **`UNIFIED_LI_CENTERED_ACCEPTED`**（范围严格限定：r2SCAN-3c/SMD(乙腈)、n=1 单齿单构象、电子能、该套验收位；不含 EA16 更高阶定位/EA17 方法基组/EA19–EA20 构象与配位数检验）。
   - **垂直 SP 组**：仍为 `PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`（SP 本身无频率验证，且未对垂直几何单独做 STAB；垂直组只作参考，不单独宣称已验收）。
3. **EA15 多初猜第一步（`U11_EA_MULTIGUESS.json`、`docs/EA_MULTIGUESS_RESULTS.csv`）：**
   - A 默认初猜（PModel）与 D-变体（`! MOREAD` 读取收敛的闭壳层阳离子 `job.gbw`，额外电子初始放在阳离子 LUMO，即偏溶剂的轨道）在固定阳离子几何上均收敛，且四个溶剂都收敛到**同一电子解**：能量差 |ΔE| ≤1×10⁻⁷ Eh（AN 9×10⁻¹⁰、DME 2×10⁻⁹、EC −1×10⁻⁷、DMC −6×10⁻⁹ Eh），Mulliken 自旋 on Li 0.996–0.999，Loewdin 0.957–0.986，均为 LI_CENTERED。两初猜吸引域相同。
   - **未找到溶剂中心解**（当前仅试了 A 与 D-变体；B="Li 原子+中性溶剂片段"、C="Li⁺+溶剂阴离子片段"、E=约束电子态 **NOT_RUN**，因此只标记 NOT_LOCATED，不解释为该态不存在）。ORCA 版本经 job.out 确认是 **7.0.0 RELEASE**；已核实远程 `~/project/soft/orca7` 存在 `orca_mergefrag` 工具，但尚未使用/验证其接口，B/C 仍未运行。STAB 未在固定几何垂直态上跑。

---

## Round 180 更新（EA17 固定几何方法与基组敏感性；EA16 轨道 s/p 自旋分解）

1. **EA17（EC、DME 固定 r2SCAN-3c/SMD 阳离子几何，全部 SMD(乙腈)，仅电子能）**：详表 `EA_METHOD_SENSITIVITY.md` / `EA_METHOD_SENSITIVITY_EA17.csv` / `U11_EA_METHOD_SENSITIVITY.json`。
   - EC：垂直 EA r2SCAN-3c 1.4693 → wB97X-D4/def2-TZVP **1.5947** → wB97X-D4/def2-TZVPD **1.6088 eV**；方法位移 +0.125 eV，基组位移 +0.014 eV。电子定位：TZVP 下 LI_CENTERED（Li Mulliken/Loewdin 均 0.987，溶剂 0.013）；TZVPD 下默认阈值仍 LI_CENTERED，但 Li Mulliken 1.1127 (>1)、Loewdin 0.8546、溶剂 Mulliken −0.1127、Loewdin +0.1454，阈值 0.90 时 Loewdin→MIXED → 标记为阈值敏感的 LI_CENTERED，含弥散/布居划分警示。
   - DME：垂直 EA r2SCAN-3c 1.4874 → TZVP **1.5874** → TZVPD **1.6053 eV**；方法位移 +0.100 eV，基组位移 +0.018 eV。TZVP 下 LI_CENTERED（Li M/L 0.9874/0.9669，溶剂 0.0126/0.0331）；TZVPD 下 Li M 1.2336、Loewdin 0.8361、溶剂 M −0.2336/Loewdin +0.1639，阈值 0.90 时 Loewdin→MIXED → 阈值敏感的 LI_CENTERED，含弥散警示。
   - **科学判断：** 方法/基组改变使 EA 上升约 0.10–0.14 eV，但**未改变电子定位的定性结论**——在 EC、DME 两体系中额外电子仍主要位于 Li；仅有 TZVPD 的 Mulliken 自旋 >1 / 负溶剂自旋提示自旋密度尾部更弥散、布居划分对基组敏感，尚不能断言为 DIFFUSE（需 EA16 密度差分/实空间扩展指标）。所有 EA17 记录是固定几何 SP，未做 STAB/频率，故为 PROVISIONAL 证据。
2. **EA16 补充判据（轨道角动量分解）**：`U11_EA_ORBITAL_CHARACTER.json` / `EA_ORBITAL_CHARACTER.csv`。由 ORCA Mulliken reduced orbital spin 表解析：r2SCAN 弛豫态 Li 自旋的 s 成分 0.769–0.810、p 0.186–0.234（s 占 Li 自旋 0.770–0.813），溶剂总自旋 0.0002–0.0088；wB97X-D4/TZVP EC Li s 0.733、p 0.254（s 占 0.743），DME Li s 0.695、p 0.293（s 占 0.704）；TZVPD EC Li s 0.862、p 0.251（s 占 0.775），DME Li s 0.965、p 0.269（s 占 0.782）。即自旋密度具有 Li 的 s/p 混合原子轨道特征（约 70–81% s、19–29% p），仍以 Li 为中心；这是总自旋密度的角动量分解，不是单 SOMO 等值面，也不是附着密度。
3. **未完成：** EA15 的 B/C/E 初猜、轨道组成/密度差分与 DIFFUSE 判定、EA17 的 AN/DMC 扩展与关键体系重优化、EA19 DME 构象、EA20 配位数边界、EA21 通道竞争、EA24 历史高层级补证、六图生成均仍待做（详见上节清单）。

---

## Round 181 更新（EA17 四溶剂全部完成：AN、DMC 固定几何 TZVP/TZVPD）

- 补完乙腈、DMC 在冻结 r2SCAN-3c/SMD 阳离子几何上的 wB97X-D4/def2-TZVP 与 wB97X-D4/def2-TZVPD 阳离子/自由基 SP（8 个作业 5261706–5261717，全部 SCF 收敛+正常终止），EA17 第一阶段四溶剂 × 三方法/基组共 12 条真实记录齐全（`EA_METHOD_SENSITIVITY.csv`、`EA_METHOD_SENSITIVITY.md`、`U11_EA_METHOD_SENSITIVITY.json`）：
  - 乙腈垂直 EA：r2SCAN-3c 1.4201 → TZVP **1.5504** → TZVPD **1.5640 eV**（Li M/L：TZVP 0.9953/0.9877；TZVPD 1.0482/0.9616；默认阈值 LI_CENTERED，阈值不敏感）。
  - DMC 垂直 EA：r2SCAN-3c 1.4760 → TZVP **1.5834** → TZVPD **1.6004 eV**（Li M/L：TZVP 0.9940/0.9792；TZVPD 1.2097/0.8465；TZVPD 阈值敏感，0.90 时 Loewdin→MIXED）。
  - 方法位移（r2SCAN→wB97X-D4/TZVP）：乙腈 +0.1303、DME +0.1000、EC +0.1254、DMC +0.1074 eV；基组位移（TZVP→TZVPD）：+0.0136/+0.0179/+0.0141/+0.0170 eV。四种溶剂一致：**方法/基组使垂直 EA 升高约 0.09–0.15 eV，但默认阈值下全部仍为 LI_CENTERED，未观察到电子中心转向溶剂**。
  - TZVPD 在四溶剂上均出现 Mulliken 自旋 on Li >1（1.0482–1.2336）、溶剂 Mulliken 自旋为负（−0.0482～−0.2336），Loewdin Li 分数 0.8361–0.9616；DME/EC/DMC 阈值 0.90 时 Loewdin→MIXED（乙腈 Loewdin 0.9616 仍 LI，不敏感）。这是弥散基组下 Mulliken 划分的伪影/极化尾信号，表明**仅靠布居阈值无法在强 Li 中心与弥散尾之间作最终区分**，需 EA16 密度差分/实空间电子扩展指标；目前标记为阈值敏感的 LI_CENTERED（含弥散警示），不宣称 DIFFUSE。
  - 轨道 s/p 分解（`EA_ORBITAL_CHARACTER.csv`）补充了乙腈/DMC：TZVP 下乙腈 Li s 0.7173/p 0.2780（s 占 0.7207、溶剂 +0.0046），DMC Li s 0.7198/p 0.2742（s 占 0.7242、溶剂 +0.0060）；TZVPD 下乙腈 Li s 0.7624/p 0.2858（溶剂 −0.0482），DMC Li s 0.9439/p 0.2659（溶剂 −0.2097）。四种溶剂均 Li s/p 混合（约 70–81% s）。
  - 限制：全部 EA17 为固定几何 SP，无 STAB/频率/ZPE/热修正，是 PROVISIONAL 方法敏感性证据；关键体系在 wB97X-D4/TZVP 或 TZVPD 下重优化与频率/STAB 未做；增广基组（ma-def2-TZVP）Li 络合物未做；其它未完成项见上。

---

## Round 182–183 更新（EA16 电子附着密度 vs 自旋密度；真实数据科研图 2/3/4/5 + 补充图）

1. **EA16 第二类独立判据——片段电子附着密度（电荷变化法）**：`ea_attachment_density.py` → `U11_EA_ATTACHMENT_DENSITY.json`、`EA_ATTACHMENT_DENSITY.csv`。定义 ΔN_Li = q_Li(阳离子 +1) − q_Li(还原自由基 0)（同一几何；Mulliken 与 Loewdin 两种电荷方案分别积分），ΔN_solvent = 1 − ΔN_Li；这是电子密度变化（附着密度）而非自旋密度。
   - r2SCAN-3c/SMD 垂直 SP：Mulliken ΔN_Li 1.006–1.014，Loewdin 0.960–0.989（乙腈 1.014/0.989、DME 1.006/0.960、EC 1.008/0.982、DMC 1.014/0.978）；弛豫络合物：Mulliken 1.004–1.011、Loewdin 0.953–0.984。
   - wB97X-D4/def2-TZVP：Mulliken ΔN_Li 0.979–0.988，Loewdin 0.961–0.982；wB97X-D4/def2-TZVPD：Mulliken 1.039–1.224（>1 的划分伪影，同自旋），Loewdin 0.831–0.957（DME 0.831、EC 0.850、DMC 0.841、AN 0.957）。
   - 全部 16 条记录：附着密度默认阈值（0.75，Mulliken+Loewdin）判定均为 **LI_CENTERED**，且与自旋密度判定默认标签一致（spin_vs_attachment_same_default_label=True）；TZVPD 下 EC/DME/DMC 的附着密度阈值敏感（0.90 时 Loewdin→MIXED），乙腈不敏感。即**电子数变化（附着）与自旋密度两种独立判据都指向 Li 获得约 0.95–1.01 个电子**；Mulliken 略 >1 与溶剂 Mulliken 小负值是划分伪影。仍需真正的密度差分格点/等值面与实空间分区（尚未做），但“仅靠单个 Mulliken 电荷”已被排除：现在有自旋（Mulliken+Loewdin）、附着（Mulliken+Loewdin 电荷变化）、轨道角动量 s/p 分解三类证据。
2. **真实数据科研图**（`ea_figures.py` → `docs/figures/`，说明见 `EA_FIGURES.md`）：
   - 图 2（裸溶剂 vs Li 络合物同定义 EA）`EA_fig2_bare_vs_complex_EA.png`：数据来自 `U11_EA_DEFINITION_AUDIT.json`（r2SCAN-3c/SMD 绝热电子能；裸溶剂另加高层级/混合基组柱；注明还原目标不同）。
   - 图 3（电子定位随配位数变化）`EA_fig3_localization_vs_coordination.png`：仅 n=1 真实点（Mulliken 圆点/Loewdin 叉），n=2,3,4 明确标 NOT_ESTIMABLE，无外推。
   - 图 4（方法与基组敏感性）`EA_fig4_method_basis_sensitivity.png`：4 溶剂 × r2SCAN-3c / wB97X-D4/def2-TZVP / def2-TZVPD 的垂直 EA 与 Loewdin Li 自旋分数（固定 r2SCAN 几何）。
   - 图 5（合法性筛选前后排序）`EA_fig5_ranking_before_after_state_filter.png`：裸溶剂 r2SCAN-3c/SMD 绝热 EA vs Li 络合物绝热 EA，标注严格筛选后 NO_VALID_SOLVENT_RANKING、极差压缩 89.9%、Spearman −1.0（探索性 4 分子）。
   - 补充图（自旋密度 vs 电子附着密度）`EA_fig_extra_spin_vs_attachment.png`：r2SCAN-3c/SMD 与 wB97X-D4/def2-TZVP 的 Li 自旋分数、Mulliken/Loewdin 附着分数。
   - **图 1（两种电子接受中心实际密度图）与图 6（通道竞争与不可辨识区域）保持 NOT_ESTIMABLE**：分别缺 SOMO/附着密度等值面/实空间格点数据（EA16 未完成）以及溶剂中心还原态能量（EA15 B/C/E 未跑、EA21 NOT_IDENTIFIABLE）；未用示意图冒充计算结果。
3. 未完成清单不变：EA15 B/C/E、EA16 SOMO/密度差分/实空间分区/电子扩展、EA17 关键体系重优化、EA19 DME 构象、EA20 n=2–4、EA21 通道竞争、EA24 历史高层级补证。

---

## Round 186 更新（EA19 第一组：DME 双齿螯合 vs 单齿 O1）

- 新构建 gauche DME 双齿螯合 Li⁺–(DME) 起始构象并完成 r2SCAN-3c/SMD(乙腈) 全链：阳离子 Opt（job 5265337，33 循环，13:25）→ 还原自由基垂直 SP（5265561，36 s）→ 还原自由基 Opt AnFreq（5265618，7 循环收敛+频率，9:19）→ STAB（5265941，43 s）；全部正常终止。证据 `U11_EA19_DME_BIDENTATE.json`、`docs/EA19_DME_CONFORMERS.md`。
- 双齿阳离子：Li–O 1.913/1.917 Å（CN=2，2 个 O 在 2.3 Å 内；Li–C 2.714 Å），E = -316.253032218 Eh，比单齿 O1 阳离子（E = -316.231601291 Eh）**低 0.5832 eV**（更稳定）。
- 但双齿络合物 EA 反而更低：垂直 EA **+1.3253 eV**（单齿 +1.4874），绝热 EA **+1.3341 eV**（单齿 +1.4903），差 −0.1621/−0.1562 eV；弛豫增益 +0.0088 eV（单齿 +0.0029）。→ 更稳定的 Li⁺ 配位不等于更高 EA；EA 由各态的相对稳定化决定。
- **电子中心未转移：** 双齿还原络合物仍 LI_CENTERED（Opt 几何 Mulliken/Loewdin spin on Li = 0.9930/0.9391；溶剂 0.0070/0.0609；垂直 SP 0.9913/0.9354；`<S**2>` 0.750127/0.750130），45 个振动 0 虚频（最低 75.15 cm⁻¹），STAB stable（最低本征值 +3.792e-02），满足 EA13 全门条件（范围：r2SCAN-3c/SMD、电子能、单构象）。Loewdin Li 分数从单齿 0.958 降至 0.939（溶剂 Loewdin 自旋 0.061），仍为 LI_CENTERED 且不阈值敏感（阈值最高 0.90 仍 LI），但提示双齿下溶剂参与的弥散/共价尾略增，未到 MIXED 阈值。
- **EA19 仍为 partial：** 只算了单齿 O1 和一个双齿 gauche 构象（C2–C3 旋转 180°）；单齿 O2、其他骨架二面角/螯合构象、构象自由能与玻尔兹曼权重、更高层级再优化与频率均未做。EA20 的 n=2–4 仍未做；不预设临界配位数。

---

## Round 187 更新（EA20 第一个 n=2 候选：[Li(DME)2]+，CN=3）

- 构建并完成首个 n=2 候选：双齿第一 DME + 单齿第二 DME 的 `[Li(DME)2]+`（起始构象经绕 Li–O 轴旋转扫描，最小片段间距 3.115 Å）。r2SCAN-3c/SMD(乙腈)：阳离子 Opt（job 5265998，33 循环收敛，27:51，E = **-625.064485203109 Eh**，正常终止）收玫到 **3 个短 Li–O 接触 1.900/1.928/1.934 Å（CN=3）**；还原自由基垂直 SP（job 5266748，1:34，E = **-625.094435663124 Eh**，`<S**2>` 0.750354，正常终止）。
- **垂直 EA = +0.8150 eV**（单齿 n=1 1.4874；双齿 n=1 1.3253）——进一步降低约 0.51 eV；第二 DME 对阳离子的近似电子结合能 −0.6734 eV（固定各优化几何差，无 BSSE/ZPE）。
- **定位出现弥散/混合信号但仍未跨默认阈值：** Mulliken Li 自旋 1.1533（>1 划分伪影），Loewdin Li 自旋 **0.7888**、溶剂 Loewdin 自旋 **0.2112**（n=1 双齿为 0.9354 / 0.0646）；默认阈值 0.75 仍 LI_CENTERED，但阈值 0.80/0.90 时 Loewdin 变为 MIXED（Mulliken 仍 LI）→ **阈值敏感的 LI_CENTERED**；附着分数 Li Mulliken 1.2036、Loewdin 0.7935（溶剂 Loewdin 0.2065），与自旋一致显示约 21% 电子密度分配到溶剂（n=1 仅约 1–6%）。n=2 仅垂直 SP（无 Opt/频率/STAB）→ **PROVISIONAL**。
- **解读：** 随 DME 配位环境增加（n=1→n=2，且 CN 1/2→3），EA 明显下降、溶剂自旋/附着份额上升，与 H-U11-22 方向一致；但只一个 n=2 候选且 n 与 CN 同时改变、n=2 其他候选与 n≥3 全未做，**临界配位数当前 NOT_IDENTIFIABLE**，不能声称已发生 Li→溶剂转换，也不能声称始终纯 Li 中心。
- EA20 仍 partial：EC n=1–4 全未做，DME n=2 其他候选/n=3/n=4 未做，AN/DMC 未做；n=2 自由基需 Opt AnFreq + STAB。

---

## Round 188 审计更正与 EA20 逐级结合能循环

- **更正 1（循环数）：** `[Li(DME)2]+` 阳离子 Opt 实际为 **36 个几何循环**（由 `ea20_li_dme2_cation_opt/job.out` 重新统计 `GEOMETRY OPTIMIZATION CYCLE` 得 36；前文误写 33，系循环编号从 0 开始或提前读取所致）。更新后的 `ea20_li_dme2.py` 从输出动态读取并输出 `cation_opt_cycles=36`；`EA20_COORDINATION_BOUNDARY.md` 与 `U11_EA20_LI_DME2.json` 已同步。
- **更正 2（EC n=1 覆盖范围）：** 之前文档称“EC n=1–4 全未做”不准确：**EC n=1 已存在**（单齿羰基 O，Li–O 1.850 Å，CN=1；垂直 EA +1.4693 eV、绝热 +1.4713 eV；弛豫 Opt AnFreq+STAB 通过 EA13 全门）。EC n=2–4 仍未做。`EA_COORDINATION_BOUNDARY.csv` 与 `EA20_COORDINATION_BOUNDARY.md` 已按真实覆盖范围修正。
- **更正 3（CSV 模式与逐构象登记）：** `EA_COORDINATION_BOUNDARY.csv` 升级为 v2.0：`n_Li` 更名为 **`n_solvent`**（旧列名含义易误解为 Li 原子数；v1 保留在 git 历史中）；每个候选构象独立一行：EC n=1 单齿、DME n=1 单齿 O1、DME n=1 双齿 gauche、DME n=2 双齿+单齿（CN=3）、AN/DMC n=1 单齿，以及 EC n=2–4、DME n=2 CN=2/CN=4 候选、DME n=3–4 等 NOT_RUN 行。所有 CN 由最终优化几何（Li–O ≤2.3 Å）确定。
- **更正 4（去除硬编码）：** `ea20_li_dme2.py` 已改为从冻结证据动态读取 n=1 参考（单齿 `U11_EA_R3_LI.json`、双齿 `U11_EA19_DME_BIDENTATE.json`、中性 DME `U11_EA_UNIFIED_R2SCAN3C.json`）；状态字符串由实际 QC 动态生成（不再写死“收敛”描述）；新增 QC：原子数相等、阳离子 Mulliken 总电荷 +1、自由基总电荷 0、总自旋守恒、`<S**2>` 二重态、输入方法/电荷多重度核对、阳离子终几何 vs 自由基 SP 输入几何的坐标哈希与最大位移（实测 hash 相同、max displacement 0.0 Å，`all_qc_pass=true`）。
- **逐级结合电子能循环（`EA20_BINDING_CYCLE.md`、`U11_EA20_DME_BINDING_CYCLE.json`、`ea20_binding_cycle.py`）：** 直接由原始总能量复算（B_zero 非代数反推）：
  - 以双齿 n=1 为 C1：`B_plus = E(C2+)−E(C1+)−E(M) = −0.6734 eV`（精确 −0.673387）；`B_zero = E(C2^0)−E(C1^0)−E(M) = −0.1630 eV`（−0.163040）；`EA2−EA1 = −0.5103 eV`；`B_plus−B_zero = −0.5103 eV`；闭合误差 0.0 eV。→ 第二个 DME 对阳离子态的稳定化比当前垂直还原态强约 0.510 eV，完全解释 EA 从 1.3253 降至 0.8150 eV。
  - 以单齿 O1 n=1 为 C1（次要参考）：`B_plus = −1.2566 eV`，`B_zero = −0.5841 eV`，`EA2−EA1 = −0.6724 eV`，闭合误差 0.0。
  - 该循环是固定阳离子几何的**电子能循环**，非弛豫结合自由能；无 ZPE/热/熵/BSSE/构象系综/玻尔兹曼，且只针对一个 n=2 候选；n 与 CN 同时改变，不能当作 CN 分辨效应。
- **自旋布居表述修正：** 不再把 Mulliken 自旋 >1 简单称为“数值伪影”或概率；它是带符号密度分区值，可含真实反向自旋极化及基组/分区影响，不截断不归一化。当前 n=2 CN=3 的约 20.65% 溶剂贡献应表述为 **Loewdin 片段净电子数变化（电荷变化法）**，不是“额外电子有 20.65% 概率位于溶剂”。

---

## Round 189 更新（DME n=2：CN=3 还原态弛豫+STAB；CN=2 对照出现；固定 n 下 CN 2 vs 3 影响小）

- **n=2 CN=3（双齿+单齿）还原自由基 Opt AnFreq + STAB 完成**：job 5266820（20 循环几何收敛，52:45，E=-625.101977039783 Eh，`<S**2>` 0.750238，**93 振动 0 虚频**，最低 19.10 cm⁻¹，ZPE 0.28435218 Eh）；STAB job 5267987（最低本征值 +3.794e-02，stable，能量一致）。**绝热 EA = +1.0202 eV**（垂直 0.8150，弛豫增益 +0.2052 eV）。弛豫几何 Li–O 1.996/2.002/2.009 Å（仍 CN=3）。弛豫后 Li 自旋 Mulliken 1.0752 / **Loewdin 0.8679**（溶剂 Loewdin 0.1321）；附着分数 Li Mulliken 1.1099 / Loewdin 0.7978（溶剂 Loewdin 0.2022）→ 弛豫使部分溶剂分配密度回流 Li，但溶剂 Loewdin 份额仍高于 n=1（约 0.043–0.065）。通过 EA13 全门（仅限 r2SCAN-3c/SMD、电子能、单一候选；垂直 SP 仍 PROVISIONAL）。
- **n=2 CN=2 对照（两个单齿 DME）完成阳离子 Opt + 还原自由基垂直 SP**：阳离子 job 5267647（12 循环，9:10，E=-625.042624139084 Eh，最终几何 Li–O 1.872/1.874 Å，**CN=2**）；自由基 SP job 5267924（E=-625.072227820057 Eh，S2 0.750533）→ **垂直 EA=+0.8056 eV**，Li 自旋 Mulliken 1.1242/Loewdin 0.7563（溶剂 Loewdin 0.2436），附着分数 Li M 1.1675/L 0.7669（溶剂 L 0.2331）；默认阈值 0.75 仅勉强 LI_CENTERED（0.7563），阈值 0.80/0.90 → Loewdin MIXED。PROVISIONAL_SP_ONLY_QC_PASS。
- **科学判断更新：** 固定 n=2 时 CN 2→3 仅使垂直 EA +0.0094 eV、Li Loewdin 自旋 +0.0325，溶剂份额 0.2436→0.2112；而 n=1→n=2 使 EA 下降 0.51–0.68 eV、溶剂自旋份额增加约 0.17–0.20。→ 当前两个 n=2 对照表明**第二 DME 分子（n_solvent）造成的差异稳定化/电子密度重分配主导了 EA 下降和溶剂参与上升，CN 2→3 的效应很小**；CN=4（两个双齿）对照仍在算，须待其完成才能更严格区分 CN 与 n；**尚无充分证据认证临界配位数（NOT_IDENTIFIABLE）**；也**未观察到电子中心从 Li 向溶剂的完全转换**（两种判据仍以 Li 为主，n=2 CN=2 为边界阈值敏感态）。

---

## Round 190 更新（关键转向：n=2 CN=4 对照完成，EA 降至 0.2968 eV，定位变为 UNRESOLVED）

- **n=2 两个双齿 DME（最终 CN=4）**：阳离子 Opt job 5267662（37 循环，30:50，E=**-625.084353241266 Eh**，最终 Li–O 1.938/1.938/1.939/1.944 Å，**CN=4**，两个 DME 均双齿）；还原自由基垂直 SP job 5268150（1:27，E=**-625.095261855094 Eh**，S2 0.750286）→ **垂直 EA=+0.2968 eV**，比 n=2 CN=3（0.8150）低 **0.5182 eV**、比 n=2 CN=2（0.8056）低 **0.5088 eV**。
- **定位冲突：** Li Mulliken 自旋 1.1987（>1 带符号分区值），**Loewdin 0.6623**（溶剂 Loewdin 0.3377）；附着分数 Li Mulliken 1.2590、**Loewdin 0.6719**（溶剂 Loewdin 0.3281）。默认阈值 0.75 下 Mulliken 判 LI_CENTERED、Loewdin 判 MIXED → **method conflict → electron_localization=UNRESOLVED**；阈值 0.80/0.90 同样冲突。不可宣称仍为纯 Li 中心，也不能直接宣称已转为 MIXED/溶剂中心——只能说两套布居方案已不一致，存在明显的溶剂参与/离域信号；需 CN=4 还原态 Opt AnFreq+STAB（job 5268157 运行中）、密度差分/实空间分区与多初猜确认。
- **对上一轮判断的修正：** 仅 CN=2 vs CN=3（固定 n=2）时 EA 差 0.0094 eV、定位几乎不变；但加入 CN=4 后，固定 n=2 下 CN 3→4 使 EA 下降 0.5182 eV、Li Loewdin 分数 0.789→0.662、溶剂 Loewdin 自旋 0.211→0.338、定位从 LI_CENTERED 变为 UNRESOLVED。→ **不是 n_solvent 单独主导；配位数/配位几何在 CN=4 区域影响很大；效应非单调，且 CN 与 n 在现样本中高度共变（n=1 仅 CN1/2；CN4 仅 n=2 一个候选）**。临界配位数仍 NOT_IDENTIFIABLE；每个 (n,CN) 仅一个候选构象，无构象系综/自由能/更高层级验证。
- 状态：CN=4 对照目前为 PROVISIONAL_SP_ONLY_QC_PASS（仅阳离子 Opt + 自由基垂直 SP）；自由基 Opt AnFreq job 5268157 运行中。三个固定 n=2 对照（CN2 0.8056、CN3 0.8150、CN4 0.2968 eV；Li Loewdin 0.7563、0.7888、0.6623；溶剂 Loewdin 0.2436、0.2112、0.3377）已写入 `EA20_COORDINATION_BOUNDARY.md` 表 E 与 `EA_COORDINATION_BOUNDARY.csv`。

---

## Round 191 更新（垂直态 STAB 补齐：n=2 CN=2/3/4 波函数均稳定；CN=4 定位冲突非 SCF 不稳定）

- 对三个 n=2 候选在其阳离子最终几何上的还原自由基垂直 SP 做 STAB：CN=2（job 5268236，最低本征值 **+1.891e-02** stable）、CN=3（job 5268235，**+5.291e-02** stable）、CN=4（job 5268237，**+2.072e-02** stable）；均正常终止，STAB 能量与垂直 SP 一致（<1e-4 Eh）。→ 三个垂直还原态波函数均稳定；CN=4 的 Mulliken LI_CENTERED vs Loewdin MIXED 冲突（UNRESOLVED）不是 SCF/波函数不稳定所致，而是分区依赖的电子空间分布信号；尚需真实空间密度差分/实空间分区确认。
- 证据 JSON 更新：`U11_EA20_LI_DME2.json`、`U11_EA20_LI_DME2_CONTROLS.json`（新增 `radical_vertical_sp_stab` 与 QC 项）。CN=4 自由基 Opt AnFreq（job 5268157）截至 00:29 运行中（约 5 循环，E 已从 -625.095261855 降至 -625.096694215 Eh）。
- 成本：三 STAB +0.419 core-h，累计 277.63 core-h（208 条）。其余科学判断与 Round 190 相同：固定 n=2 下 CN 2→3 影响小、CN 3→4 使 EA 下降 0.5182 eV 且定位变为 UNRESOLVED；n 与 CN 都重要、非单调，临界配位数 NOT_IDENTIFIABLE。

---

## Round 192 更新（方法/基组敏感性：CN=3 Li 中心稳健；CN=4 在 wB97X-D4/def2-TZVP 下垂直 EA 转为 −0.0428 eV，Loewdin Li 自旋 0.5186 / 溶剂 0.4814，冲突仍在全部阈值）

- 在冻结 r2SCAN-3c/SMD 阳离子几何上完成 n=2 CN=3 与 CN=4 的 **wB97X-D4/def2-TZVP** 阳离子/自由基单点（SMD(乙腈)，仅电子能，未重优化/频率/STAB，PROVISIONAL_FIXED_GEOMETRY_SP_ONLY；4 作业均收敛正常终止，QC 全通过；jobs 5268325/5268333 [CN=3]，5268320/5268323 [CN=4]）。
- **CN=3：** wB97X-D4/TZVP 垂直 EA **+0.7435 eV**（r2SCAN 0.8150，位移 −0.0715）；Li 自旋 Mulliken 1.1260 / **Loewdin 0.8063**（溶剂 0.1937）；附着分数 Li Mulliken 1.1417/Loewdin 0.8055；默认阈值 0.75/0.80 仍 LI_CENTERED，0.90 时 Loewdin→MIXED。→ Li 中心结论对方法/基组方向稳健；定量 EA 未完全收敛（方法位移 −0.07 eV）。
- **CN=4：** wB97X-D4/TZVP 垂直 EA **−0.0428 eV**（r2SCAN 0.2968，位移 −0.3396；比同层级 CN=3 低 0.7863 eV）——固定 r2SCAN 阳离子几何下，该层级垂直附加电子电子能略不利（未计 ZPE/弛豫/热自由能，未在 wB97X 层级重优化；不能直接外推绝热 EA 为负）。Li 自旋 Mulliken 1.1935（>1 带符号分区值）/**Loewdin 0.5186**（溶剂 **0.4814**）；附着分数 Li Mulliken 1.2450/Loewdin 0.5269（溶剂 0.4731）；默认阈值下 Mulliken LI_CENTERED vs Loewdin MIXED 冲突，**0.60–0.90 全部阈值均 UNRESOLVED**。→ CN=4 的低 EA/电子空间重分配不是 r2SCAN-3c 特有；在更大基组杂化泛函下 Loewdin 自旋与附着密度在 Li 与溶剂间近乎等分（52/48），强烈提示电子接受中心不再是纯 Li；但仍不能宣称已完成向 MIXED/溶剂中心的转换认证（Mulliken 冲突、缺 Δρ(r) 格点/Hirshfeld、多初猜与更高层级弛豫/STAB）。
- **方法位移：** CN=3 −0.0715 eV vs CN=4 −0.3396 eV → CN=4 对泛函/基组更敏感；未做 TZVPD/增广基组、wB97X 层级几何重优化与频率/STAB。新增 `EA20_WB97X_SENSITIVITY.md`、`U11_EA20_WB97X_SENSITIVITY.json`、`ea20_wb97x_sensitivity.py`；CSV 加入 wB97X 列。CN=4 r2SCAN 还原态 Opt AnFreq job 5268157 仍运行（00:47 约 19 循环，E≈-625.107056 Eh）。

---

## Round 193 更新（逐级结合电子能循环扩展到三个 n=2 对照：EA 下降均被 B₊−B₀ 精确解释，但稳定化来源不同）

- 将 `ea20_binding_cycle.py` 扩展到 n=2 的 CN=2（两个单齿）、CN=3（双齿+单齿）、CN=4（两个双齿）三个对照，均以同一双齿 n=1 为 C1 参考、固定阳离子几何、还原态为对应阳离子几何上的垂直 SP；B₊、B₀ 均直接由原始总能量复算，恒等式闭合误差 ≤2.2×10⁻¹⁶ eV。所有参考能量从冻结证据动态读取（无硬编码）。证据 `U11_EA20_DME_BINDING_CYCLE.json`、文档 `EA20_BINDING_CYCLE.md`。

| n=2 候选（CN） | B₊ = E(C2⁺)−E(C1⁺)−E(M) (eV) | B₀ = E(C2⁰)−E(C1⁰)−E(M) (eV) | EA₂−EA₁ (eV) | B₊−B₀ (eV) | 闭合 |
|---|---:|---:|---:|---:|---|
| 两个单齿（CN=2） | **−0.0785** | **+0.4413** | −0.5198 | −0.5198 | 0 |
| 双齿+单齿（CN=3） | **−0.6734** | **−0.1630** | −0.5103 | −0.5103 | 0 |
| 两个双齿（CN=4） | **−1.2140** | **−0.1855** | −1.0285 | −1.0285 | ≤2.2e-16 |
| （次要参考）CN=3 vs 单齿 O1 n=1 | −1.2566 | −0.5841 | −0.6724 | −0.6724 | 0 |

- **回答“EA 下降是否可通过逐级结合能差解释”：** 是，对三个 n=2 候选都精确闭合（代数恒等式的数值自洽，不是独立实验验证）。但物理来源不同：
  - **CN=2：** 第二 DME 对阳离子仅稳定化 0.0785 eV，对垂直还原态反而是失稳 +0.4413 eV（B₀>0，即 C2⁰ 相对 C1⁰+M 能量更高）→ 净 EA 下降 0.5198 eV。
  - **CN=3：** 第二 DME 对阳离子稳定化 0.6734 eV、对垂直还原态稳定化 0.1630 eV，差异 0.5103 eV → EA 下降 0.5103 eV。
  - **CN=4：** 第二 DME 对阳离子稳定化极强 **1.2140 eV**，对垂直还原态仅稳定化 0.1855 eV，差异 **1.0285 eV** → EA 从 1.3253 骤降至 0.2968 eV。
- 因此 CN=2 与 CN=3 的 EA 接近（0.8056 vs 0.8150）纯属数值巧合，其 B₊/B₀ 能量学完全不同（CN=2 是阳离子几乎不结合、还原态明显失稳；CN=3 是阳离子结合较强、还原态中等结合）。CN=4 低 EA 的直接原因是**阳离子的超强差异稳定化（B₊ 最负、B₀ 仅−0.186 eV）**，不是还原态特别不稳定。该分解为“配位环境 → 电荷态差异稳定化 → EA/电子定位”的第二环提供定量证据。
- 限制：固定阳离子几何电子能循环，非弛豫结合自由能；无 ZPE/热/熵/BSSE/构象系综/玻尔兹曼；每个 CN 一个候选构象；CN=2/CN=4 仅阳离子 Opt + 自由基垂直 SP（及垂直态 STAB）；CN=4 还原态 r2SCAN Opt AnFreq（job 5268157）截至 00:50 仍运行（约 22 循环，未收敛、未到频率阶段）。

---

## Round 194 更新（EA16 轨道角动量分解扩展到 n=2 DME 状态：总自旋密度的 s/p/d 片段分解；分区敏感，尤其 CN=4 —— 零新增计算）

- 扩展 `ea_orbital_character.py` 解析 n=2 DME 的 r2SCAN/wB97X 状态，输出更新至 `U11_EA_ORBITAL_CHARACTER.json`、`EA_ORBITAL_CHARACTER.csv`（现含 44 条状态记录）。这是**总自旋密度的原子 s/p/d 分解**（Mulliken/Loewdin reduced orbital spin populations），不是单 SOMO 等值面，也不是附着密度格点；所有值来自 ORCA `job.out` 原始解析。

| 状态（r2SCAN-3c/SMD 除注明外） | 方案 | Li s | Li p | Li 总自旋 | Li s 占 Li 总自旋 | 溶剂 s / p / d |
|---|---|---:|---:|---:|---:|---|
| n=1 单齿 O1（垂直，参照） | Mulliken / Loewdin | — | — | 0.9913 / 0.9573 | 旧解析：Li s 为主 | 溶剂 0.0087 / 0.0427 |
| n=2 CN=2 两个单齿（垂直） | Mulliken | 0.9665 | 0.1577 | 1.1242 | 0.8597 | −0.2072 / +0.0831 / −0.00005 |
| | Loewdin | 0.6261 | 0.1303 | 0.7563 | 0.8278 | 0.0716 / 0.1428 / 0.0293 |
| n=2 CN=3 双齿+单齿（垂直） | Mulliken | 0.8606 | 0.2927 | 1.1533 | 0.7462 | −0.1951 / +0.0481 / −0.0062 |
| | Loewdin | 0.5377 | 0.2511 | 0.7888 | 0.6817 | 0.0633 / 0.1177 / 0.0302 |
| n=2 CN=3 双齿+单齿（弛豫 Opt） | Mulliken | 0.7016 | 0.3737 | 1.0752 | 0.6525 | −0.1093 / +0.0409 / −0.0069 |
| | Loewdin | 0.5291 | 0.3388 | 0.8679 | 0.6096 | 0.0335 / 0.0805 / 0.0181 |
| **n=2 CN=4 两个双齿（垂直）** | Mulliken | **1.1895** | **0.0091** | 1.1987 | **0.9924** | −0.3507 / +0.1414 / +0.0107 |
| | Loewdin | **0.6605** | **0.0018** | 0.6623 | **0.9973** | **0.1238 / 0.1792 / 0.0347** |
| n=2 CN=3 wB97X-D4/def2-TZVP（垂直，固定几何） | Mulliken | 0.6478 | 0.4782 | 1.1260 | 0.5753 | −0.0813 / −0.0500 / +0.0051 |
| | Loewdin | 0.3961 | 0.4102 | 0.8063 | 0.4912 | 0.0883 / 0.0908 / 0.0137 |
| **n=2 CN=4 wB97X-D4/def2-TZVP（垂直，固定几何）** | Mulliken | 0.8055 | 0.3880 | 1.1935 | 0.6749 | −0.0939 / −0.1086 / +0.0088 |
| | Loewdin | 0.3565 | 0.1621 | 0.5186 | 0.6874 | **0.2659 / 0.1869 / 0.0272** |

- **观察：**
  - Li 总自旋的 s/p 分解高度依赖分区方案：CN=4 r2SCAN 下 Mulliken 给 Li 几乎纯 s（s 占 Li 自旋 99.2%，p 0.0091），Loewdin 也给 s 占 99.7% 但 Li 总量仅 0.662（Mulliken 总量 1.199）——总量差异（这正是定位判定冲突的来源）远大于 s/p 内部比例差异。
  - 溶剂自旋在 Loewdin 下由 CN=2/CN=3 的以 p 为主（s < p：0.0716/0.1428；0.0633/0.1177）转为 CN=4 的 **s 与 p 都显著且 s > p**（0.1238/0.1792/0.0347，s+p+d 合计 0.3377），提示 CN=4 的溶剂自旋含有明显的 s 型（弥散/孤对）成分，而不只是 O 的 p 孤对；这与“更大基组/杂化泛函下溶剂份额进一步升至约 0.48”一致，但也不能排除弥散基组/分区造成的分配。
  - wB97X-D4/def2-TZVP 下 CN=3 与 CN=4 的 Loewdin Li s 比例分别降至 0.491 与 0.687（Li p 贡献升至 0.410 与 0.162），说明方法/基组改变会显著改变 Li s/p 混合描述；在未见单 SOMO/密度差分格点前不能把 s/p 分解过度解释为键性质。
  - 结论：轨道角动量分解提供了自旋/附着之外的**第三类但同样受分区影响的证据**——CN=4 的异常分配到溶剂在 Mulliken/Loewdin 总量上体现为 Li 占比下降（0.662 Loewdin）、溶剂 s/p/d 成分上升；但不构成对“电子中心转换”的独立认证（仍需 Δρ(r) 格点/Hirshfeld/多初猜/更高层级弛豫）。
- CN=4 还原自由基 r2SCAN Opt AnFreq（job 5268157）截至 00:51 仍运行（23 循环，未收敛；E=-625.107262278 Eh）；本轮无新增成本。

---

## Round 195 更新（阶段审计与六问更新；证据详见 `EA_FINAL_AUDIT_R195.md`）

- **六问简答（Round 195）：** ① EA 下降可由逐级结合能差精确解释（相对双齿 n=1：CN=2 −0.5198、CN=3 −0.5103、CN=4 −1.0285 eV，均为 B₊−B₀；CN=4 直接来源是阳离子超强稳定化 B₊=−1.2140 eV 而 B₀ 仅 −0.1855 eV；为固定几何电子能循环非结合自由能）。② n 与 CN 只能部分区分：固定 n=2 时 CN 2→3 影响很小（+0.0094 eV），但 CN 3→4 影响很大（r2SCAN EA −0.5182 eV；wB97X EA 0.7435→−0.0428 eV、Loewdin Li 0.8063→0.5186）；固定 CN=2 时 n=1→2 亦使 EA 下降 0.5197 eV、Loewdin Li 0.9354→0.7563；全二维矩阵未补齐、CN 与 n 部分共变，不能给全局分离或临界 CN。③ 溶剂参与上升的方向在 Loewdin 自旋与电荷变化附着分数间一致（n=2 垂直 Loewdin 溶剂 0.2112–0.3377，wB97X CN=4 0.4814，vs n=1 0.0427–0.0646），但幅度与分类强烈依赖分区：Mulliken 给 Li>1 与负溶剂值，CN=4 默认阈值即冲突 UNRESOLVED；s/p 分解也分区/方法敏感。④ **尚未认证电子中心转换**：CN=4 n=2 出现边界/前兆信号（wB97X 固定几何 Loewdin Li 0.5186/溶剂 0.4814 近乎等分、垂直 EA −0.0428 eV；r2SCAN 垂直 Li 0.6623/溶剂 0.3377、EA 0.2968 eV），但默认阈值分类为 UNRESOLVED（Mulliken 始终 LI），无稳健 MIXED/SOLVENT_CENTERED 且通过全验收的状态；EA15 B/C/E 未获得真实溶剂中心态，ΔE_channel NOT_IDENTIFIABLE。⑤ **无可认证临界配位数（NOT_IDENTIFIABLE）**：仅 n=1 CN1/2、n=2 CN2/3/4（各一候选构象），CN=4 还原态 Opt AnFreq 运行中；不能声称临界 CN=4。⑥ **最小适用域**：r2SCAN-3c/SMD(乙腈)、电子能、单构象（CN=3 含 Opt AnFreq+STAB；wB97X-D4/def2-TZVP 仅 n=2 CN=3/CN=4 冻结 r2SCAN 几何垂直单点，未重优化/频率/STAB/ZPE，CN=4 负 EA 不外推为绝热）；n=1 四溶剂单齿 + DME 双齿一构象；n=2 仅 DME 三候选；无 n≥3、EC n≥2、AN/DMC n≥2；无抗衡阴离子/第二壳层/温度熵自由能/BSSE/系综/独立实验验证。完整证据索引、缺失清单与可恢复状态见 `EA_FINAL_AUDIT_R195.md`。
- 运行中：job 5268157（CN=4 还原自由基 Opt AnFreq，Round 195 时约 24 循环，E=-625.107280710 Eh，未收敛/未到频率）；**未计入任何结论**。目标保持 active，未标 complete；200 轮为阶段审计节点，非强制结题。

---

## Round 196 更新（CN=4 两个双齿还原自由基 Opt AnFreq+STAB 完成：绝热 EA 0.6248 eV；弛豫后自旋回到 Li 为主 Loewdin 0.8297，但附着 Loewdin 0.7152 仍 MIXED —— 判据张力保留）

- **CN=4 n=2 还原络合物完成全链：** 阳离子 Opt（job 5267662，37 循环，E=-625.084353241266 Eh，最终 CN=4，Li–O 1.938/1.938/1.939/1.944 Å）；还原自由基 Opt AnFreq（job 5268157，35 循环 HURRAY，1:09:26，正常终止，E=-625.107312639943 Eh，`<S**2>` 0.750250，**93 实频 0 虚频**，最低 45.37 cm⁻¹，ZPE 0.28456837 Eh）；弛豫 STAB（job 5269333，2:06，最低本征值 **+4.510e-02 stable**，能量一致，QC/几何哈希全通过）→ **ACCEPTED_UNDER_EA13_GATES_FOR_RELAXED_REDUCED_COMPLEX_AND_QC_PASS**（范围限 r2SCAN-3c/SMD、电子能、该单一构象）。
- **能量：** 垂直 EA 0.2968 eV；**绝热 EA +0.6248 eV**；弛豫增益 +0.3280 eV。弛豫几何 Li–O 2.051/2.060/2.097/2.102 Å（仍 **CN=4**，比阳离子长 0.11–0.16 Å，未降为三配位）。
- **定位：** 弛豫后 Li 自旋 Mulliken 1.0880、**Loewdin 0.8297**（溶剂 Loewdin 0.1703）→ 默认 0.75/0.80 两方案均 **LI_CENTERED**，仅 0.90 时 Loewdin→MIXED；相比垂直态 Loewdin Li 0.6623/溶剂 0.3377（UNRESOLVED），**弛豫使自旋密度回流到 Li 为主**。但附着密度（片段电荷变化）Li Mulliken 1.1921、**Loewdin 0.7152**（溶剂 Loewdin 0.2848）——按 0.75 阈值附着判据仍为 MIXED → **弛豫态下自旋判据（LI）与附着/净电子数变化判据（MIXED）不一致**，说明 CN=4 仍保留明显溶剂电子重排/离域记忆（约 17% 自旋 / 28% 净电子数变化 Loewdin 份额），不能称为纯 Li 中心。
- **对六问的更新：** ③ 分区/判据敏感进一步确认——即使同一弛豫几何，自旋与附着两种判据在 CN=4 给出不同分类；④ 未认证中心转换，CN=4 垂直态为边界 UNRESOLVED，弛豫后自旋回到 Li 主导（0.830）但附着仍混合，需 Δρ(r) 格点/Hirshfeld/多初猜确认；② 固定 n=2 CN=3→4 绝热 EA 差 −0.3954 eV（垂直 −0.5182 eV），仍显著但小于垂直差；⑤ 临界配位数仍 NOT_IDENTIFIABLE（CN=4 已确认仍四配位但仅一构象，n=3/n=4 未做，无系综/自由能）；⑥ 最小适用域不变，新增 CN=4 弛豫电子能数据（r2SCAN-3c/SMD）与 93 实频/STAB。
- 新增/更新：`U11_EA20_LI_DME2_CONTROLS.json`（B 含 radical Opt/STAB/绝热 EA/弛豫定位/QC）、`EA20_COORDINATION_BOUNDARY.md`（Round 196）、`EA_COORDINATION_BOUNDARY.csv`（CN=4 行完整更新）、`ea20_li_dme2_controls.py`（解析 radical Opt/频率/STAB/弛豫 CN 与定位；修正几何匹配对照为阳离子终几何 vs 自由基 Opt 输入几何，hash 相同/max disp 0.0 Å）；成本 +4.769 core-h → 累计 284.37 core-h（214 条）。

**Round 196 对六问的最终补充：** ② 加入 CN=4 弛豫后：固定 n=2 CN=3→4 绝热 EA 1.0202→0.6248 eV（−0.3954 eV），垂直差 −0.5182 eV；③ 同一 CN=4 弛豫几何自旋判据 Loewdin 0.8297→LI_CENTERED 而附着分数 Loewdin 0.7152→MIXED，判据/分区敏感进一步确认；④ CN=4 垂直态 UNRESOLVED 的强混合信号在弛豫后自旋回到 Li 为主（0.830），但附着仍混合（溶剂 L 0.285），未认证中心转换；⑤ CN=4 仍四配位，但仅一候选构象，n=3/n=4 未做，临界配位数仍 NOT_IDENTIFIABLE。其余结论与适用域同 Round 195 审计。
