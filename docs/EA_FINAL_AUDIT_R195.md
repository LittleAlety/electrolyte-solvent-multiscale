# EA12–EA24 电子接受中心/配位环境研究 —— 最终阶段证据审计与可恢复状态（Round 195 版本；200 轮为阶段审计节点，不是强制结题）

## 0. 范围与状态
- 目标：UER v1.1 内研究 EA12 电子接受中心竞争与还原边界（EA13–EA24）；不新建独立版本，不改写第一仓库；历史负结果保留。
- 当前状态：**目标保持 active，未标 complete；科学结论未宣称结题。** 200 轮仅作为阶段性证据冻结/审计节点。
- 所用计算：全部通过 WHU-HPC 现有桥（4 核/作业，r2SCAN-3c/SMD(乙腈) 为主；wB97X-D4/def2-TZVP 仅固定几何单点用于 n=2 CN=3/CN=4 敏感性）。无本地量化计算、无其他超算。
- 运行中作业：**job 5268157**（n=2 两个双齿 DME 还原自由基 r2SCAN-3c/SMD Opt AnFreq，4 核，01:30 限时；Round 195 时约 24 个几何循环，未出现 HURRAY，未到频率阶段，E=-625.107280710 Eh，未计入任何结论）。完成后需解析绝热 EA、实频/虚频、ZPE、最终优化几何 CN 与 Mulliken/Loewdin 定位，并视情况提交 STAB；若在阶段截止前未完成则如实记为运行中/未验收。

## 1. 核心科学链条（当前定量证据）
`配位环境（n_solvent、CN、构象 Γ） → 电荷态差异稳定化（B₊ vs B₀） → EA 数值与电子定位 → 排序适用边界`
- **EA 排序的适用边界：** 裸溶剂 r2SCAN-3c/SMD 绝热电子 EA 排序 AN 1.1131 > EC 0.9931 > DMC 0.8324 > DME 0.4350（极差 0.6781、sd 0.2956）在 Li 络合物中变为 DME 1.4903 > DMC 1.4785 > EC 1.4713 > AN 1.4220（极差 0.0683、sd 0.0301；极差压缩 89.9%、sd 压缩 89.8%、成对差压缩 90.3%、Spearman −1.0 完全反序）；严格筛选后 **NO_VALID_SOLVENT_RANKING**（无溶剂中心还原态通过全验收；Li 络合物为 Li 中心）。仅探索性 4 溶剂/单构象/电子能。
- **电子定位证据维度（EA16）：** ① 自旋布居（Mulliken + Loewdin）；② 片段电子附着/净电子数变化（ΔN_Li = q_Li(阳离子) − q_Li(自由基)，Mulliken + Loewdin；是电荷变化不是单电子概率）；③ 总自旋密度的原子 s/p/d 分解（Mulliken + Loewdin reduced orbital spin）；④ 几何匹配/坐标哈希、SCF/STAB/频率验收。**仍缺**：单 SOMO 等值面、同几何真实空间总电子密度差 Δρ(r) 格点及 ∫Δρ=1 检查、附着密度等值面、Hirshfeld/实空间分区、电子扩展指标（⟨r²⟩、IPR/参与率等）与 DIFFUSE 定量判定。
- **DME 配位环境数据（全部 r2SCAN-3c/SMD(乙腈)，电子能；一候选一构象）：**

| 体系 | n_solvent | 最终 CN | 垂直 EA (eV) | 绝热 EA (eV) | Li Loewdin 自旋（垂直） | 溶剂 Loewdin 自旋（垂直） | Li 附着分数 Loewdin（垂直） | 默认阈值定位 | 验收状态 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| 单齿 O1 | 1 | 1 | 1.4874 | 1.4903 | 0.9573 | 0.0427 | — | LI_CENTERED | 还原态 Opt AnFreq+STAB 通过 EA13 全门 |
| 双齿 gauche | 1 | 2 | 1.3253 | 1.3341 | 0.9354 | 0.0646 | — | LI_CENTERED | 还原态 Opt AnFreq+STAB 通过 EA13 全门 |
| 两个单齿 | 2 | 2 | 0.8056 | 未做 | 0.7563 | 0.2436 | 0.7669 | LI_CENTERED（勉强；阈值 0.80/0.90→MIXED） | 阳离子 Opt+自由基垂直 SP+垂直 STAB；PROVISIONAL_SP_ONLY |
| 双齿+单齿 | 2 | 3 | 0.8150 | 1.0202 | 0.7888 | 0.2112 | 0.7935 | LI_CENTERED（阈值敏感） | 阳离子 Opt + 还原自由基 Opt AnFreq（93 实频 0 虚频，最低 19.10 cm⁻¹）+ STAB（+0.03794）+ QC 全通过；垂直 STAB +0.05291 |
| 两个双齿 | 2 | 4 | 0.2968 | 未完成（5268157 运行中） | **0.6623** | **0.3377** | **0.6719** | **UNRESOLVED**（Mulliken 1.1987 LI vs Loewdin MIXED） | 阳离子 Opt（37 循环，Li–O 1.938/1.938/1.939/1.944 Å）+ 自由基垂直 SP + 垂直 STAB +0.02072；PROVISIONAL_SP_ONLY |

- **wB97X-D4/def2-TZVP 固定 r2SCAN 几何单点（SMD(乙腈)，仅电子能；PROVISIONAL_FIXED_GEOMETRY_SP_ONLY；QC 全通过）：**
  - n=2 CN=3：垂直 EA **+0.7435 eV**（相对 r2SCAN 位移 −0.0715 eV）；Li 自旋 Mulliken 1.1260 / Loewdin 0.8063（溶剂 0.1937）；附着分数 Li Mulliken 1.1417 / Loewdin 0.8055；默认 0.75/0.80 LI_CENTERED，0.90 阈值敏感。
  - n=2 CN=4：垂直 EA **−0.0428 eV**（相对 r2SCAN 位移 −0.3396 eV；比同层级 CN=3 低 0.7863 eV）；Li 自旋 Mulliken 1.1935 / **Loewdin 0.5186**（溶剂 **0.4814**）；附着分数 Li Mulliken 1.2450 / Loewdin 0.5269（溶剂 0.4731）；Mulliken LI vs Loewdin MIXED → **UNRESOLVED**（0.60–0.90 全部阈值均冲突）。固定几何下垂直附加电子在电子能上已略不利（未计 ZPE/弛豫/热自由能；未在 wB97X 层级重优化，不能直接外推绝热 EA 为负）。
- **逐级结合电子能循环（相对同一双齿 n=1 C1；固定阳离子几何、还原态为对应阳离子几何垂直 SP；B₀ 直接由原始总能量复算，闭合误差 ≈0）：**

| n=2 候选（CN） | B₊ (eV) | B₀ (eV) | EA₂−EA₁ (eV) | B₊−B₀ (eV) |
|---|---:|---:|---:|---:|
| 两个单齿（CN=2） | −0.0785 | +0.4413 | −0.5198 | −0.5198 |
| 双齿+单齿（CN=3） | −0.6734 | −0.1630 | −0.5103 | −0.5103 |
| 两个双齿（CN=4） | −1.2140 | −0.1855 | −1.0285 | −1.0285 |

（次要参考：CN=3 vs 单齿 O1 n=1：B₊=−1.2566、B₀=−0.5841、EA₂−EA₁=−0.6724 eV，同样闭合。CN=2 与 CN=3 的 EA 接近是数值巧合，B₊/B₀ 完全不同；CN=4 低 EA 直接来源是第二 DME 对阳离子超强稳定化 −1.2140 eV 而垂直还原态仅 −0.1855 eV。）

## 2. 六个问题的当前回答（Round 195）
1. **EA 下降是否能够通过逐级结合能差解释？** 能，对三个 n=2 候选相对双齿 n=1 均在数值上精确闭合：`EA₂−EA₁ = B₊−B₀ = −0.5198（CN=2）/−0.5103（CN=3）/−1.0285（CN=4）eV`。但三者来源不同：CN=2 是阳离子几乎不结合（−0.0785）而垂直还原态明显失稳（B₀=+0.4413）；CN=3 是阳离子较强结合（−0.6734）、还原态中等结合（−0.1630）；CN=4 是阳离子超强差异稳定化（B₊=−1.2140，B₀=−0.1855）。该循环是固定阳离子几何电子能的代数恒等式自洽，不是独立实验验证，也不是弛豫结合自由能（无 ZPE/热/熵/BSSE/构象系综）。
2. **n 与 CN 的影响是否已经可以区分？** 只能部分区分。固定 n=2：CN 2→3 影响很小（垂直 EA +0.0094 eV；Li Loewdin 0.7563→0.7888；溶剂 0.2436→0.2112），但 CN 3→4 影响巨大（r2SCAN EA −0.5182 eV；Li Loewdin 0.7888→0.6623；溶剂 0.2112→0.3377；wB97X 下 EA 0.7435→−0.0428 eV、Li Loewdin 0.8063→0.5186、溶剂 0.1937→0.4814）。固定 CN=2 改变 n：n=1 双齿（CN=2）EA 1.3253、Li Loewdin 0.9354、溶剂 0.0646 → n=2 两个单齿（CN=2）EA 0.8056、Li Loewdin 0.7563、溶剂 0.2436（EA −0.5197 eV，仍显著）。因此 n 与 CN 都可以在特定对照中显示独立效应，且效应非单调；但全二维矩阵未补齐（n=1 无 CN>2；n=2 CN=2/3/4 各仅一个候选构象；n=3/4 未做；CN 与 n 在部分点共变），**不能给出全局分离的 n/CN 定量贡献或临界 CN**。
3. **溶剂参与度变化是否对分区方法稳健？** 方向性稳健、幅度不稳健。n=2 三个候选的 Loewdin 溶剂自旋 0.2112–0.3377（wB97X CN=4 达 0.4814）均远高于 n=1 的 0.0427–0.0646；Loewdin 附着分数（电荷变化法）同样升至溶剂约 0.20–0.47，与自旋方向一致。但 Mulliken 在 n=2 三个垂直态给出 Li 自旋 1.124–1.199（>1 的带符号分区值）与负的溶剂值，Mulliken 与 Loewdin 在 CN=4 默认阈值下冲突（UNRESOLVED），且 s/p 分解也高度分区/方法敏感。故“CN=4 时溶剂参与显著上升”在 Loewdin 与电荷变化两类证据上方向一致，但精确份额/定位类别依赖分区方案；不能把约 20.65% 或 48% 说成“额外电子位于溶剂上的概率”。
4. **是否实际观察到电子接受中心转换？** 尚未认证。观察到的是**前兆/边界信号**：n=2 CN=4 在 r2SCAN 垂直态 Loewdin Li 0.6623/溶剂 0.3377、wB97X 固定几何下 Loewdin Li 0.5186/溶剂 0.4814（几乎等分）、Li 附着分数 Loewdin 0.6719/0.5269，垂直 EA 0.2968 eV（wB97X 下 −0.0428 eV），默认阈值分类 UNRESOLVED（Mulliken 始终判 LI）。尚无任一条件下获得默认阈值下稳健的 MIXED/SOLVENT_CENTERED 且通过全验收的溶剂中心还原态；CN=3 弛豫后 Loewdin Li 仍 0.8679（溶剂 0.1321）；EA15 B/C/E 初猜与真实溶剂中心态未获得；ΔE_channel NOT_IDENTIFIABLE。因此只能说 CN=4/n=2 出现电子密度向溶剂大幅转移、电子接受不再能描述为纯 Li 中心的强信号，**未完成中心转换的独立认证**。
5. **是否存在可认证的临界配位数？** 不存在（**NOT_IDENTIFIABLE**）。现有仅 n=1 CN1/2（DME）与 n=2 CN2/3/4（DME，各一个候选构象），CN=4 还原态 Opt AnFreq 仍在运行；n=3（三个双齿 CN=6 候选有液相模拟文献动机但未算）、n=4 未做；无构象系综/玻尔兹曼/自由能；CN=4 的突变尚未在弛豫几何/更高层级/密度差分中确认。可报告的只是候选区内 n=2 CN 2→3 平缓、3→4 出现不连续（r2SCAN 与 wB97X 固定几何均见），不能声称“临界配位数=4”。
6. **当前结论的最小适用域是什么？** 主结论限于 r2SCAN-3c/SMD(乙腈)、电子能、各 (n,CN) 单一优化构象（CN=3 含 Opt AnFreq+STAB）；wB97X-D4/def2-TZVP 结论仅限 n=2 CN=3/CN=4 在冻结 r2SCAN 阳离子几何上的垂直单点（未重优化/频率/STAB/ZPE；CN=4 EA 负值不可外推为绝热）；n=1 四溶剂（AN、DME、EC、DMC）为单齿，DME 另有双齿一构象；n=2 仅 DME 三个候选（CN=2/3/4）；无 n≥3、EC n≥2、AN/DMC n≥2；无抗衡阴离子、第二溶剂壳、显式动力学、温度/自由能/熵/ZPE（除已注明者）、BSSE、构象系综、独立实验验证或新电子结构方法交叉验证。排序结论：裸溶剂 EA 排序迁移到 Li 络合物后完全反序（探索性，4 分子），严格筛选后无有效溶剂中心排序（NO_VALID_SOLVENT_RANKING）。

## 3. 证据与交付物索引
- 证据目录：`E:\Claude Code\electrolyte-solvent-workspace\08_evidence\07_分子间相互作用\`（不在 git）；注册表：`05_code/electrolyte-solvent-multiscale/registry/ASSET_REGISTRY.csv`（Round 195 时 **218 资产、201 WP 关联**；由 `scripts/uer_v1.1/register_v11_assets.py` 刷新 sha256；U11 证据均登记）。
- 关键 EA20 证据 JSON：`U11_EA20_LI_DME2.json`（CN=3 主候选，含阳离子 Opt/自由基 SP/垂直 STAB/Opt AnFreq/STAB/QC）、`U11_EA20_LI_DME2_CONTROLS.json`（CN=2 两个单齿、CN=4 两个双齿，含垂直 STAB/QC）、`U11_EA20_DME_BINDING_CYCLE.json`（三个 n=2 循环+次要参考）、`U11_EA20_WB97X_SENSITIVITY.json`（CN=3/CN=4 wB97X-D4/def2-TZVP 固定几何单点）、`U11_EA19_DME_BIDENTATE.json`、`U11_EA_ORBITAL_CHARACTER.json`、`U11_EA_ATTACHMENT_DENSITY.json`、`U11_EA_R3_LI_ACCEPTANCE.json`、`U11_EA_UNIFIED_R2SCAN3C.json`、`U11_EXP18_COST_LEDGER.json`。
- 关键脚本：`scripts/uer_v1.1/` 下 `ea_state_acceptance.py`、`ea_r3_li.py`、`ea_attachment_density.py`、`ea_orbital_character.py`、`ea19_dme_bidentate.py`、`ea20_li_dme2.py`、`ea20_li_dme2_controls.py`、`ea20_binding_cycle.py`、`ea20_wb97x_sensitivity.py`、`ea_figures.py`、`register_v11_assets.py` 及反事实测试 `tests/unified/test_ea_state_acceptance.py`（13 项）。
- 关键文档：`EA20_COORDINATION_BOUNDARY.md`、`EA20_BINDING_CYCLE.md`、`EA20_WB97X_SENSITIVITY.md`、`EA19_DME_CONFORMERS.md`、`EA_COORDINATION_BOUNDARY.csv`（v2.0，24 列含 `n_solvent`、逐构象独立行、wB97X 敏感性列）、`EA_ATTACHMENT_DENSITY.csv`、`EA_ORBITAL_CHARACTER.csv`、`EA_STATE_ACCEPTANCE.csv`、`EA_DEFINITION_AUDIT.md`、`EA_MULTIGUESS_RESULTS.csv`、`EA_METHOD_SENSITIVITY.md/csv`、`EA_RELAXATION_PATHWAYS.csv`、`EA_RANKING_COMPRESSION.csv`、`EA_UNCERTAINTY_BUDGET.csv`、`EA_COUNTEREXAMPLES.md`、`EA_PREREGISTERED_HYPOTHESES.csv`、`EA_SCIENTIFIC_CONCLUSIONS.md`、`EA_FIGURES.md`、`UER_V1_1_PROGRESS_REPORT.md`。
- 科研图（`docs/figures/`）：图 2 `EA_fig2_bare_vs_complex_EA.png`；图 3 `EA_fig3_localization_vs_coordination.png`（真实数据：n=1 CN1/2 与 n=2 CN2/3/4 五点，探索性，每点单候选）；图 4 `EA_fig4_method_basis_sensitivity.png`；图 5 `EA_fig5_ranking_before_after_state_filter.png`；补充图 `EA_fig_extra_spin_vs_attachment.png`。**图 1（实际密度/等值面）与图 6（通道竞争/不可辨识区域）保持 NOT_ESTIMABLE**（缺 SOMO/Δρ(r) 格点与真实溶剂中心态能量，未用示意图冒充计算结果）。
- 完成/状态（截至 Round 195）：EA13 动态验收器 + 13 项反事实测试（166 passed 总计）；EA14 定义统一；EA15 已跑 A/D 两初猜均收敛同一 Li 中心解，B/C/E NOT_RUN，溶剂中心解 NOT_LOCATED（不等于不存在）；EA16 已有自旋、附着（电荷变化）、s/p 轨道分解三类判据；EA17 四溶剂固定几何方法/基组 12 条 PROVISIONAL；EA18 四还原络合物真极小+STAB stable，气相 Li(0)–溶剂结合能；EA19 单齿 O1 vs 双齿 gauche 一构象；EA20 n=2 CN=2/3/4 三个候选；EA22 探索性排序压缩；EA23 预注册 H-U11-21..25；EA24 仍部分（DME −115.27 cm⁻¹ 虚频位移重优化+NumFreq 未做；EC/DMC 高层级频率核验、EC–DME 完整误差预算未做）。

## 4. 缺失证据 / 可恢复下一步（按优先级）
1. **job 5268157（CN=4 两个双齿还原自由基 Opt AnFreq）**：完成/到时限后获取 `job.out`、`job.xyz`；解析绝热 EA、实频/虚频、ZPE、最终优化几何 Li–O 接触与 CN（可能改变）、Mulliken/Loewdin 自旋/附着定位与阈值；若收敛且稳定再提交该弛豫几何 STAB；若未收敛如实记录。尚未计入成本台账。
2. **CN=2 两个单齿对照**：自由基 Opt AnFreq + STAB；边界阈值（Loewdin Li 0.7563）需更高层级/弥散基组/密度差分确认。
3. **高层级/基组与密度分析**：wB97X-D4/def2-TZVP（及 def2-TZVPD/ma-def2-TZVP）对 n=2 CN=3/CN=4 几何重优化、频率、STAB；单 SOMO 等值面/组成；同几何总电子密度差 Δρ(r) 格点（检查 ∫Δρ=1）、附着密度等值面；Hirshfeld/其他实空间分区；电子扩展指标（⟨r²⟩、IPR/参与率等）与 DIFFUSE 阈值；这些是把 CN=4 的 UNRESOLVED 提升为认证 MIXED/溶剂中心或 Li 中心所必需。
4. **EA15 B/C/E 初猜与真实溶剂中心态**：验证 orca_mergefrag 接口/ORCA 7 支持；B（Li 原子+中性溶剂片段）、C（Li⁺+溶剂阴离子片段）、E（约束电子态，需显式记录约束不得等同无约束稳定态）；若仍未找到溶剂中心解，ΔE_channel 继续 NOT_IDENTIFIABLE，不因多次收敛同一解而宣布其他态不存在。
5. **更大团簇/完整矩阵**：n=3（含三个双齿 CN=6 候选）、n=4；EC n=2–4、AN/DMC n≥2；n=2 其他配位模式（CN 混合、不同二面角/螯合环构象）与构象系综/玻尔兹曼/自由能；EA19 其余 DME 构象（单齿 O2、其他骨架二面角）；EA17 关键体系重优化；EA24 历史高层级 DME −115.27 cm⁻¹ 虚频位移重优化 + NumFreq，EC/DMC 高层级频率核验，EC–DME 完整误差预算。
6. **EA21 通道竞争与排序边界**：EA21 仍 NOT_IDENTIFIABLE（无真实溶剂中心还原态成对能量）；EA22 严格筛选 NO_VALID_SOLVENT_RANKING（探索性 4 分子，未追认独立验证）。
7. **最后审计**：Round 199–200 复核 `register_v11_assets.py`、测试、成本台账（补记 5268157 若完成）、Git 推送与远端一致性；如资源/轮次不足，冻结当前证据并明确列出缺失项，不降低验收门槛、不把探索性/单点/运行中结果追认为独立验证，不强制宣布科学结题。

---

## Round 196 补记（最终状态更新；取代上文“运行中”条目）
- **job 5268157（CN=4 两个双齿还原自由基 Opt AnFreq）已于 2026-12-22 01:34 正常完成**（35 循环 HURRAY，1:09:26，93 实频 0 虚频，最低 45.37 cm⁻¹，ZPE 0.28456837 Eh，E=-625.107312639943 Eh，S2 0.750250）；**STAB job 5269333**（弛豫几何，2:06，最低本征值 **+4.510e-02 stable**，能量一致）完成；QC 全通过（含阳离子终几何 vs 自由基 Opt 输入几何 hash 相同/max disp 0.0 Å）。→ 状态 **ACCEPTED_UNDER_EA13_GATES_FOR_RELAXED_REDUCED_COMPLEX_AND_QC_PASS**（限 r2SCAN-3c/SMD、电子能、单一构象；垂直 SP 仍为独立 PROVISIONAL 记录）。
- **CN=4 弛豫结果：** 弛豫几何 Li–O 2.051/2.060/2.097/2.102 Å → **仍 CN=4**（阳离子 1.938–1.944 Å 拉长 0.11–0.16 Å，未解离）；**绝热 EA +0.6248 eV**（垂直 0.2968；弛豫增益 +0.3280 eV）。Li 自旋 M 1.0880 / **L 0.8297**（溶剂 L 0.1703）→ 默认 0.75/0.80 **LI_CENTERED**，仅 0.90 Loewdin→MIXED；相比垂直态（L 0.6623/溶剂 0.3377，UNRESOLVED）弛豫使自旋回流 Li 为主。**但附着分数（片段电荷变化）Li M 1.1921 / L 0.7152（溶剂 L 0.2848）→ 按 0.75 阈值仍 MIXED → 自旋判据（LI）与附着/净电子数变化判据（MIXED）在弛豫 CN=4 态仍不一致**；CN=4 仍保留明显溶剂电子重排/离域记忆，不能称为纯 Li 中心；仍无稳健 MIXED/SOLVENT_CENTERED 且通过全门的认证，也未出现中心完全转移。
- **六问相应更新：** ② 固定 n=2 CN=3→4 绝热 EA 差 **−0.3954 eV**（垂直 −0.5182 eV），仍显著但小于垂直差；③ 分区/判据敏感更强：同一弛豫几何下自旋 LI vs 附着 MIXED；④ 未认证中心转换（CN=4 垂直态 UNRESOLVED 前兆；弛豫后自旋回到 Li 主导但附着仍混合）；⑤ 临界配位数仍 **NOT_IDENTIFIABLE**（CN=4 仅一候选构象、仍四配位；n=3/n=4 未做；无系综/自由能）；①③⑥ 其余同 Round 195。
- **运行中作业：无**（HPC 队列为空）。**成本台账：284.37 core-h，214 条作业记录**（5268157 4.629 + 5269333 0.140 已补记）。注册表 218 资产/201 WP 关联；pytest 166 passed。最终 Git 提交/推送与远端一致性见 `UER_V1_1_PROGRESS_REPORT.md` Round 197–200 与 `git log/status`。

---

## Round 198 最终一致性与可恢复状态核验（阶段冻结）
- **Git：** 分支 `research/uer-v1.0`，本地 HEAD 与远端 `origin/research/uer-v1.0` 均为 **`6e683d84d170bfbc13373bf307b5c77305942cc7`**，`git status -sb` 显示同步无 ahead/behind、无未提交改动。近期提交链：`d67127f0`（Round 194 轨道分解）→ `f167c54b`（Round 195 审计）→ `fea02fae`（Round 196 CN=4 完成）→ `6e683d84`（Round 197 图 3 更新）。
- **注册表：** `registry/ASSET_REGISTRY.csv` **218 资产**；`registry/WP_ASSET_LINKS.csv` **201 WP 关联**；`register_v11_assets.py` 本轮刷新 139 已存在资产（0 new）、无报错；`pytest tests/unified` **166 passed**。
- **成本台账：** `U11_EXP18_COST_LEDGER.json` 总 **284.37 core-h，214 条作业记录**；已完成所有提交作业（含 CN=4 还原态 Opt AnFreq 5268157 4.629 core-h 与 STAB 5269333 0.140 core-h）；**HPC 队列为空，无运行中/待处理作业**。
- **证据文件：** `U11_EA20_LI_DME2.json`（CN=3 主候选含 Opt/AnFreq/STAB/垂直 STAB/QC，10,964 B）、`U11_EA20_LI_DME2_CONTROLS.json`（CN=2 与 CN=4 对照，CN=4 含 radical Opt/AnFreq/STAB/绝热 EA/弛豫定位/QC，16,661 B）、`U11_EA20_DME_BINDING_CYCLE.json`（3 个 n=2 循环+次要参考，3,784 B）、`U11_EA20_WB97X_SENSITIVITY.json`（CN=3/CN=4 固定几何 wB97X-D4/def2-TZVP，6,332 B）、`U11_EA19_DME_BIDENTATE.json`（4,539 B）、`U11_EA_ORBITAL_CHARACTER.json`（44 条状态，43,090 B）、`U11_EA_ATTACHMENT_DENSITY.json`（20,204 B）等均已落盘；`docs/` 下 19 个 `EA_*` 文件、`docs/figures/` 5 张 PNG 科研图（图 2、3、4、5 与自旋-vs-附着补充图；图 1、图 6 按规则 NOT_ESTIMABLE）。
- **最终科学状态（不变）：** ① EA 下降由逐级结合能差精确解释（相对双齿 n=1：CN=2 −0.5198、CN=3 −0.5103、CN=4 −1.0285 eV；CN=4 低 EA 直接来源为阳离子超强差异稳定化 B₊=−1.2140 eV 而 B₀=−0.1855 eV；固定几何电子能循环、非结合自由能）。② n 与 CN 部分区分：固定 n=2 时 CN 2→3 影响很小（仅垂直可比：EA 0.8056→0.8150，+0.0094 eV；Li Loewdin 0.7563→0.7888；CN=2 对照未做绝热，不能比较绝热），CN 3→4 影响大（垂直 −0.5182 eV、绝热 −0.3954 eV；wB97X 固定几何垂直 0.7435→−0.0428 eV）；固定 CN=2 n=1→2 垂直 EA −0.5197 eV、Loewdin Li 0.9354→0.7563；全矩阵未补齐、不能给全局分离或临界 CN。③ 溶剂参与上升方向在 Loewdin 自旋与附着分数间一致，但幅度/分类强烈依赖分区与判据：CN=4 垂直态 UNRESOLVED；弛豫后自旋回到 LI_CENTERED（Loewdin 0.8297，溶剂 0.1703），但附着分数 Loewdin Li 0.7152（溶剂 0.2848）仍 MIXED。④ **未认证电子中心转换**：CN=4/n=2 是边界/前兆信号（wB97X 固定几何垂直 Loewdin Li 0.5186/溶剂 0.4814、垂直 EA −0.0428 eV；r2SCAN 弛豫后自旋回到 Li 为主 0.8297、绝热 EA +0.6248 eV），但无稳健 MIXED/SOLVENT_CENTERED 且通过全门的状态；EA15 B/C/E 未获得真实溶剂中心态，ΔE_channel NOT_IDENTIFIABLE。⑤ **临界配位数 NOT_IDENTIFIABLE**（仅 n=1 CN1/2、n=2 CN2/3/4 各一候选构象；CN=4 仍四配位；n=3/n=4 未做；无系综/自由能）。⑥ **最小适用域**同 Round 195/196：r2SCAN-3c/SMD 电子能单构象（CN=3、CN=4 含指定还原态 Opt AnFreq+STAB）；wB97X-D4/def2-TZVP 仅 n=2 CN=3/CN=4 冻结 r2SCAN 阳离子几何垂直单点（未重优化/频率/STAB/ZPE，CN=4 负 EA 不外推为绝热）；无 n≥3、EC n≥2、AN/DMC n≥2、抗衡阴离子、第二壳层、热/熵/自由能/BSSE/系综/独立实验验证；EA22 严格筛选 NO_VALID_SOLVENT_RANKING（探索性 4 分子，未追认独立验证）。
- **恢复入口：** 工作区 `E:\Claude Code\electrolyte-solvent-workspace`；证据 `08_evidence\07_分子间相互作用\`（不在 git，需本地保留）；运行结果 `07_runs\06_分子间相互作用\u11_interaction_energies\results\orca_jobs\`；脚本/文档/注册表/测试在 `05_code\electrolyte-solvent-multiscale\`（branch `research/uer-v1.0`，HEAD `6e683d84`，与远端同步）。恢复后优先：重跑 `pytest tests/unified -q -p no:cacheprovider` 与 `register_v11_assets.py` 核对；HPC 桥 `hpc jobs` 确认队列；如需继续计算，下一优先级为 CN=2 两个单齿对照自由基 Opt AnFreq+STAB、wB97X-D4/def2-TZVP（及 TZVPD/增广基组）对 n=2 CN=3/CN=4 的几何重优化/频率/STAB、以及 Δρ(r) 格点（∫Δρ=1）/Hirshfeld/单 SOMO/电子扩展指标以裁决 CN=4 定位张力；更远为 n=3（含 CN=6 候选）/n=4、EC n=2–4、AN/DMC n≥2、EA15 B/C/E 与 EA21/EA24。
- **停止规则声明：** 以 200 轮为阶段审计/冻结节点，不宣布整个 UER v1.1 目标完成（goal 保持 active，未标 complete）；不降低验收门槛，不把探索性/固定几何单点/单候选构象结果追认为独立验证或系综结论。

---

## Round 199 冻结记录（最终）
- **可审计清单：** `docs/EA_EVIDENCE_MANIFEST_SHA256.csv`（60 条数据记录：15 证据 JSON、23 个 EA* 文档、5 张 PNG 图、14 个 EA 脚本、2 个注册表 CSV、1 个反事实测试；含字节数与 sha256；清单自身 sha256 前 16 位 `72a433ac9f3a215e`）。
- **Git：** branch `research/uer-v1.0`，本地 HEAD 与远端 `origin/research/uer-v1.0` 均为 **`60a9bbbb4e16f1712eda56838fdf47c871275f06`**；`git status -sb` 无 ahead/behind、无未提交改动（此前 `a5f27dd2..60a9bbbb` 已推送）。提交链：`d67127f0 → f167c54b → fea02fae → 6e683d84 → 34d29038 → a5f27dd2 → 60a9bbbb`。
- **注册表/测试/成本/HPC：** 218 资产、201 WP 关联；`pytest tests/unified -q -p no:cacheprovider` 166 passed；台账 284.37 core-h / 214 条作业记录；HPC 队列为空、无运行中作业。
- **阶段冻结声明：** 本阶段在 200 轮节点冻结现有真实计算证据与负结果/缺失清单；**目标保持 active，不标 complete，不宣称 UER v1.1 总体或五条优先研究方向全部完成，不强制科学结题**。所有探索性/固定几何单点/单候选构象结果不被追认为独立验证或系综结论；未完成项见本文件“缺失证据 / 可恢复下一步”与 Round 195–198 各节。恢复时先核对上述 HEAD、清单 sha256、注册表与 pytest，再通过 WHU-HPC 桥继续。

---

## Round 200 / 200 最终阶段审计节点记录
- **目标状态：** `goal-0ea2f7eb-e284-4d10-be1b-d006ceeffad2` 保持 **active**（revision 44；roundsStarted=200，maxGoalRounds=200）；**未标 complete、未标 blocked**。理由：五条优先研究方向与 EA12–EA24 交付仍有明确缺失（CN=2 对照还原态验收、wB97X/TZVPD 层级重优化+频率+STAB、Δρ(r) 格点/Hirshfeld/单 SOMO/电子扩展指标、n=3/n=4/EC n=2–4、EA15 B/C/E、EA21 ΔE_channel、EA24 频率补证、图 1/6 等）；200 轮为阶段审计/冻结节点，不降低验收门槛、不把探索性结果追认为独立验证、不强制结题。
- **最终核验（Round 200）：** `git status -sb` 显示 `## research/uer-v1.0...origin/research/uer-v1.0`（同步、无未提交更改）；本地 HEAD 与 `origin/research/uer-v1.0` 均为 `05055dd2720484f2b096688faa1d48d8c4f37e1a`（在下一次提交后以实际 HEAD 为准）；`registry/ASSET_REGISTRY.csv` 218 资产、`registry/WP_ASSET_LINKS.csv` 201 WP 关联；`pytest tests/unified -q -p no:cacheprovider` 166 passed；`U11_EXP18_COST_LEDGER.json` 284.37 core-h / 214 条作业记录；WHU-HPC 队列为空、无运行中作业。
- **交付物清单：** 19 个 `docs/EA_*` 文档/表（含 `EA_FINAL_AUDIT_R195.md`、`EA20_COORDINATION_BOUNDARY.md`、`EA20_BINDING_CYCLE.md`、`EA20_WB97X_SENSITIVITY.md`、`EA19_DME_CONFORMERS.md`、`EA_SCIENTIFIC_CONCLUSIONS.md`、`EA_FIGURES.md`、`EA_EVIDENCE_MANIFEST_SHA256.csv` 等）；5 张真实数据 PNG 科研图（图 2、3、4、5 + 自旋-vs-附着补充图；图 1、6 NOT_ESTIMABLE）；关键证据 JSON 15 个已在 SHA256 清单登记（清单 60 条记录）；脚本 14 个（含动态验收器、EA16/EA19/EA20 分析器与反事实测试）。全部历史负结果/更正保留在文档与 Git 历史，不覆盖原始证据。
- **最终科学陈述（与 Round 195–199 一致）：** ① EA 下降由逐级结合能差精确解释（相对双齿 n=1：CN=2 −0.5198 eV、CN=3 −0.5103 eV、CN=4 −1.0285 eV；B₊/B₀ 见正文；固定阳离子几何电子能循环、非结合自由能）；② n 与 CN 部分区分（固定 n=2 仅垂直可比 CN 2→3 +0.0094 eV；CN 3→4 垂直 −0.5182 eV、绝热 −0.3954 eV；固定 CN=2 n=1→2 垂直 −0.5197 eV；全矩阵未补齐）；③ 溶剂参与方向在 Loewdin 自旋与附着分数间一致但幅度/判据敏感（CN=4 垂直态 UNRESOLVED；弛豫后自旋回到 LI_CENTERED Loewdin 0.8297/溶剂 0.1703，但附着 Loewdin Li 0.7152/溶剂 0.2848 仍 MIXED）；④ 未认证电子中心转换；⑤ 临界配位数 NOT_IDENTIFIABLE；⑥ 最小适用域为 r2SCAN-3c/SMD(乙腈) 电子能单构象（CN=3、CN=4 含指定还原态 Opt AnFreq+STAB）+ wB97X-D4/def2-TZVP 仅 n=2 CN=3/CN=4 冻结 r2SCAN 阳离子几何垂直单点；EA22 严格筛选 NO_VALID_SOLVENT_RANKING（探索性 4 分子）。
- **恢复：** 重新进入本工作区/分支后，先核对 `git rev-parse HEAD origin/research/uer-v1.0`、`EA_EVIDENCE_MANIFEST_SHA256.csv`、`register_v11_assets.py` 与 `pytest tests/unified -q -p no:cacheprovider`；HPC 队列为空可直接继续。下一优先级：CN=2 对照自由基 Opt AnFreq+STAB → wB97X/TZVPD 重优化与频率/STAB → Δρ(r) 格点/∫Δρ=1/Hirshfeld/单 SOMO/电子扩展指标 → n=3（含 CN=6 候选）/n=4、EC n=2–4 → EA15 B/C/E 与 EA21/EA24。若后续开启新会话，建议保持同一 branch/证据目录，不新建独立版本、不改写第一仓库。

---

## Post-200 冻结维护（2026-12-22，用户验收后；零新增计算）
用户已接受第 200 轮阶段性冻结，但**不将整个项目判定为科学结题**；验收基于可读取证据与远端文档，未独立重跑全部 214 项作业/166 项测试。本轮仅修复两项仓库一致性问题并记录下一阶段状态（不启动新计算、不新建版本）：

- **修复 4.1（SHA256 冻结清单滞后）：** 原 `EA_EVIDENCE_MANIFEST_SHA256.csv` 生成于 Round 198，之后 Round 199/200 对 `EA_FINAL_AUDIT_R195.md` 等的追加使大小/哈希过期（用户核验：清单记录 23,498 B，当前文件 28,377 B）。现已在**所有报告编辑完成后重新生成** `EA_EVIDENCE_MANIFEST_SHA256.csv`（新增 `state` 类别并纳入同步后的 `RESEARCH_STATE.json` 两份副本），并在 `docs/FREEZE_RELEASE_RECORD_20261222.md` 中把**发布提交**与**清单 sha256/记录数**及核验结果关联（发布记录置于清单之外以避免递归哈希）。
- **修复 4.2（全局研究状态滞后）：** `registry/status/RESEARCH_STATE.json` 与同步副本 `00_project_management/releases/RESEARCH_STATE.json` 已更新（两份内容一致）：`head`=`869a4189cdca501e441874fb8e2d732cc11f94c4`（第 200 轮审计 HEAD；清单/状态维护提交在其后并由发布记录关联）、`last_sync`=2026-12-22、`tests.unified`=166（unified 166 passed；contract 26 为历史元数据未在本轮重跑）、`assets.registered`=218、`assets.wp_links`=201、`ledger.total_core_hours`=284.37、`ledger.job_records`=214、`hpc_queue`=empty；`wp_register` 按 `docs/WORK_PACKAGE_REGISTER_v1.1.csv` 实际统计同步为 v1_1 done 8 / partial 56 / in_progress 0 / pending 0 / blocked 0；`independent_experimental_data.status`=`ONE_NEW_SYSTEM_OBTAINED`（按第 200 轮验收摘要：已获得一个新体系独立实验数据；不等于 EA 电子态或 Q1–Q5 的完整独立验证，L1–L3 增益确认与更多独立介电数据仍开放）；并新增 `stage_acceptance_2026_12_22`、`scientific_status_round200`、`ea_stage_200_key_metrics`、`next_phase` 等字段。
- **用户验收状态（记录于 RESEARCH_STATE）：** 200轮执行阶段 FINISHED；EA专项探索阶段 CONDITIONALLY_ACCEPTED；EA科学确认阶段 OPEN；UER v1.1整体研究 ACTIVE；下一阶段执行 READY_FOR_CONFIRMATION；统一理论 NOT_ESTABLISHED；整体科学结题 NOT_ACCEPTED。EA 检查项：阶段冻结与恢复 CONDITIONAL_PASS；动态验收器 CONDITIONAL_PASS；逐级结合能循环 PASS_ALGEBRAIC；DME 配位环境响应 CONDITIONAL_SUPPORT；电子接受中心转换 NOT_ESTABLISHED；临界配位数 NOT_IDENTIFIABLE；溶剂还原稳定性排序 NO_VALID_SOLVENT_RANKING。
- **下一阶段（记录，不在此执行）：** `UER v1.1 — CONFIRMATION`（同版本确认阶段，不另建版本），30 项 CFM01–CFM30 已登记于状态文件 `next_phase.work_packages`；资源再平衡建议 Q1 15% / Q2 20% / Q3 25% / Q4 25% / Q5 15%（仅为建议非授权/已花预算）；优先 CFM04–CFM07（CN=4 实空间自旋密度、同几何密度差分并与跨几何电荷变化严格区分、SOMO 空间分布、实空间电子定位交叉验证）先于大量新增团簇计算；恢复第二仓库宏观物性与机器学习主线；不以机械追求轮数为推进标准。
- **用户新洞察（记录）：** 三个 n=2 构型同组成、同参考下阳离子相对电子能 CN=4 0、CN=3 +0.5406 eV、CN=2 +1.1355 eV（在当前计算协议与已搜索构型内，不代表真实液相构象占比/热力学权重）；两已得弛豫还原态中 CN=4 相对 CN=3 的电子能优势由 +0.5406 缩小至 **0.1452 eV**（即 E(CN4^0,relaxed)−E(CN3^0,relaxed) = −0.5406 − (0.6248−1.0202) = −0.1452 eV）；说明还原/弛豫可显著改变配位构型间能量竞争，比寻找固定临界配位数更值得下一阶段研究（已写入 `ea_stage_200_key_metrics`）。不据此推断液相占比。
