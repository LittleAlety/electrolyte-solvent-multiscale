# ELECTROLYTE_FORCE_FIELD_COMPATIBILITY — 电解液力场家族兼容性、恢复状态与验证协议（RCI16，2026-12-24）

> 本文件是 RCI16「主动文献恢复」阶段的兼容性与验证协议审计。配套文件：
> - 参数登记表：`08_evidence/07_分子间相互作用/ELECTROLYTE_FORCE_FIELD_REGISTRY.csv`
> - 出处/许可/恢复范围：`08_evidence/07_分子间相互作用/ELECTROLYTE_FORCE_FIELD_PROVENANCE.json`
> - 实验验证对照：`08_evidence/07_分子间相互作用/ELECTROLYTE_EXPERIMENTAL_VALIDATION.csv`
>
> **总状态**：文献检索与零新增生产计算的参数/兼容性审计已执行；**尚未**得到一套在本工作区中完整到可直接复现（含全部 bonded 项）的文献力场。**不把不同力场的离子与溶剂参数任意拼接**；未从原文取得的数值一律标 `NOT_RECOVERED`，不做推测填充。

## 1. 五篇指定文献的恢复结果

| source_id | 文献 | 获取情况 | 恢复到的内容 | 仍缺 |
|---|---|---|---|---|
| `TRA-2023` | Luo Z. et al., *Extension of the TraPPE Force Field for Battery Electrolyte Solvents*, J. Phys. Chem. B 2023, 127, 2224–2236. DOI [10.1021/acs.jpcb.2c06993](https://doi.org/10.1021/acs.jpcb.2c06993), PMC10026065，开放获取 | 正文 HTML 已取；SI Table S1 通过检索片段核实；**2026-12-24 后经 GitHub REST API 取回作者仓库 `SB8/trappe-electrolyte`（commit `0be1f6a1891e`）全部 23 个文件**（forcefield/ffbonded_TraPPE.itp、ffnonbonded_TraPPE.itp、forcefield.itp；itp/ 10 个；mdp/ 2 个；pdb/ 8 个），逐文件 SHA256 见 `ELECTROLYTE_FF_FILES/trappe-2023/MANIFEST.json`；发布方 SI PDF 本身仍未解析 | **LiPF6 的 Li⁺/P/F 的 σ、ε、电荷**（OPLS-AA 盐参数，原文明确与 TraPPE 扩展溶剂配套使用）；**EC、PC、DMC、DEC、DME 的 UA 位点 σ、ε、电荷**（Table 1，DME 的 C3/C4 行由检索片段补齐）；模拟协议（见 §4） | SI/GitHub 中的 `ffbonded.itp`、`itp/`、`ffnonbonded.itp`（键/角/二面角数值、组合规则显式声明）；Table 2 逐项数值（仅得摘要 ~15% 平均绝对误差） |
> **TRA-2023 仓库恢复补充（2026-12-24）**：GitHub 仓库 `SB8/trappe-electrolyte`（commit `0be1f6a1891e`，GitHub API 未声明 license）的 23 个文件已下载到 `08_evidence/07_分子间相互作用/ELECTROLYTE_FF_FILES/trappe-2023/` 并逐文件记录 SHA256。**键/角/二面角数值全部取得**（`forcefield/ffbonded_TraPPE.itp`：18 bond、23 angle、23 dihedral 条目，已解析为 `ELECTROLYTE_FORCE_FIELD_BONDED_PARAMETERS.csv`）；`forcefield.itp` 明确 **[defaults] nbfunc 1, comb-rule 2（Lorentz–Berthelot）, gen-pairs yes, fudgeLJ 0.0, fudgeQQ 0.5**；`ffnonbonded_TraPPE.itp` 含质量与各 atom type 的 σ/ε。仓库还提供 **85% 电荷缩放离子变体** `itp/Li_85pc_q.itp`（Li⁺ +0.850）与 `itp/PF6_85pc_q.itp`（P +1.1390、F −0.3315），与未缩放 `Li.itp`（+1.000）/`PF6.itp`（P +1.34、F −0.39）并存；**论文图对应哪一种变体未在恢复正文中说明，同一体系不得混用**。`mdp/` 给出 4 ns 平衡（Berendsen）与 12 ns 取数（Parrinello–Rahman）、2 fs、PME、1.4 nm、DispCorr EnerPres、all-bonds LINCS；**mdp 默认 ref-t=298 K，须按研究覆盖（纯 PC/DMC/DME 303 K、纯 EC 313 K、含盐 298 K）**。

| `OPLS-TM-2024` | Tripathi P., Milner S.T., *Efficient simulations of mobility matrices for electrolytes by applying forces*, Chem. Sci. 2024, 15, 16176–16185. DOI [10.1039/d4sc03325f](https://doi.org/10.1039/d4sc03325f), PMC11409910，开放获取 | 正文 HTML 已取（含 Table 1、Table 2、Table 3） | **OPLS-AA（经作者针对 LiPF6/DMC 调参）的非键参数**：Li⁺、P、F 的 σ/ε/q；DMC 的 Ox、Cx、Os、C、H 的 σ/ε/q；**特殊交叉对** Li–Ox、Li–P、Li–Os、F–H、F–Cx；**背景介电常数 ε=2**（全部电荷被屏蔽，作者称约 0.71 缩放）；协议（0.75 M、8 nm 立方、4 ns NVT + 10 ns NPT + 500 ns NVT、300 K、聚类判据 Li–P 首谷 0.4 nm）；Table 2 电导/迁移数与 Table 3 自扩散对照 | **EC 的 LJ/电荷**（原文说取自 Kumar et al. 的 EC 参数并依结构相似移用于 DMC；该 EC 表未在恢复到的正文中出现）；OPLS-AA 键合项；混合规则显式声明 |
| `OPLS-HAN-2019` | Han S., *Structure and dynamics in the lithium solvation shell of nonaqueous electrolytes*, Sci. Rep. 2019, 9, 5555. DOI [10.1038/s41598-019-42050-y](https://doi.org/10.1038/s41598-019-42050-y), PMC6447571，开放获取 | 正文 HTML 已取（Methods、结构/动力学结果） | 方法学：LAMMPS；溶剂用 OPLS/AA（原文引 refs 15,48）；**Lorentz–Berthelot 组合规则**；LJ 截断 10 Å；PPPM；NVT；1 M LiPF6 / EC:DMC（χ_EC 10%–60%）、300 K。结果：Li–O_c 首峰 2.06 Å（EC）/2.09 Å（DMC）；第一溶剂壳配位总数 5.1→5.6；EC/DMC 停留时间数十 ps（与 2D-IR 定性一致）；PF6⁻ 数 ns | **无任何数值型 LJ/电荷参数表**（原文未列，仅引 refs 15,48，本 pass 未追回）→ 不能据此单独复现 |
| `LEH-2025` | Lehnert L. et al., *Combining Molecular Dynamics and Experimental Methods for the Parametrization of Binary Carbonate-Based Electrolytes*, J. Electrochem. Soc. 2025, 172, 050523. DOI [10.1149/1945-7111/add381](https://doi.org/10.1149/1945-7111/add381)（另 arXiv:2512.13225），开放获取 | 正文首页/摘要/理论段已取；PDF 与 SI 未能解析 | 方法框架：**不可极化 OPLS + 经优化的常数离子电荷缩放因子**；体系 LiPF6 / EC:EMC（3:7 wt）、EC:DMC:PC（27:63:10 vol）、EC:EMC:MP（2:6:2 vol）；c=0.1–3.0 M、T=−20…20 °C；电导、浓差电池、eNMR、Green–Kubo Onsager 系数；高浓度 3.0 M 时电导被高估（检索片段） | **电荷缩放因子具体数值、全部 LJ/电荷/键合参数表、逐项验证数值** 未提取 → 仅「已识别」 |
| `FAT-2024` | Fattebert J.-L., Alzate-Vargas L., *Communication—First-Principles Simulations of LiPF6 Decomposition in Ethylene Carbonate-Based Electrolytes*, J. Electrochem. Soc. 2024, 171, 080505. DOI [10.1149/1945-7111/ad69ca](https://doi.org/10.1149/1945-7111/ad69ca)，开放获取 CC BY 4.0 | 正文已取（摘要、理论段） | **不是经典力场参数来源**：FPMD（PBE/ONCV 赝势/MGmol）研究 LiPF6→LiF+PF5 分解势垒；经典 MD 预处理用 LAMMPS + OPLS（系数引自其 ref [5]）；条件 13 EC + 1 LiPF6（约 1 M）、初始密度 1.26 g/cm³、NPT 1 ns @ 400 K + 2 ns NVT。结论：更高的连续介电常数与**显式溶剂**都降低势垒 | 经典参数值（不适用）；势垒具体数值未提取 |

> 检索工具限制说明：本环境 `web_fetch` 对 PDF（IOP、arXiv、SI）返回「unsupported content type / preparing to download」，GitHub 页面连接被重置（ECONNRESET）；因此只得到了 HTML 正文与搜索引擎索引片段能覆盖的部分。未恢复的内容已逐项列入 provenance 的 `not_recovered`，未做任何数值猜测。

## 2. 参数完整性与可复现性分级

| source_id | 非键（σ, ε, q） | 特殊交叉对 | 键/角/二面角 | 组合规则 | 1–4 缩放 | 长程静电 | 电荷缩放 | 综合状态 |
|---|---|---|---|---|---|---|---|---|
| `TRA-2023` | **完整**（LiPF6 + EC/PC/DMC/DEC/DME） | 未列特殊交叉对（repo 亦无特殊对条目 → 按组合规则） | **完整**：18 bond、23 angle、23 dihedral（ffbonded_TraPPE.itp；分子连接见 itp/） | **comb-rule 2 = Lorentz–Berthelot**（forcefield.itp `[defaults]`） | **fudgeLJ 0.0、fudgeQQ 0.5**（1–4 LJ 排除、1–4 库仑 ×0.5） | PME/Ewald（mdp: coulombtype PME；LJ 1.4 nm + EnerPres） | 未缩放（Li.itp/PF6.itp）或作者提供的 85% 离子变体（Li_85pc_q.itp/PF6_85pc_q.itp）；**不可混用** | **完整可复现（全部 GROMACS 文件已取回并记录 SHA256）**；许可需按出版方/作者条款 |
| `OPLS-TM-2024` | **LiPF6 + DMC 完整**；EC 缺 | **有**（5 对，已登记） | 仅标准 OPLS-AA 约定，无数值 | 未声明（OPLS-AA 惯例为几何平均，须核对） | 未从正文取得（OPLS-AA 惯例 0.5，须核对） | PPPM（GROMACS 单位） | **背景介电 ε=2**（全部电荷约 0.71 倍屏蔽） | **LiPF6/DMC 非键完整，EC/键合缺 → 不能直接复现** |
| `OPLS-HAN-2019` | **缺失**（未列表） | 无 | 无 | **Lorentz–Berthelot（已取得）** | 未取得 | PPPM | 未取得 | **仅方法/结果 → 不可复现** |
| `LEH-2025` | 未提取 | 未提取 | 未提取 | 未提取 | 未提取 | 未提取 | 常数离子缩放因子（数值未提取） | **已识别 → 不可复现** |
| `FAT-2024` | 不适用 | — | — | — | — | PPPM | — | **非参数来源** |
| OpenFF-2.1.0 + NAGL（工作区） | 有（通用 SAGE 参数） | 无 | OpenFF/Interchange | OpenFF 默认 | OpenFF 默认 | PME | 固定电荷（NAGL） | **探索性对照；未经验证，不得追认** |

**零新增生产计算的核查**（已执行，见 provenance 的 `consistency_checks`）：
- 电荷求和：TRA-2023 的 LiPF6 总电荷 0（Li⁺ +1.00、P +1.34、F −0.39×6 → 阴离子 −1.00）；EC/PC/DMC/DEC/DME 各位点按多重度求和均为 0；OPLS-TM-2024 的 LiPF6 总电荷 0（阴离子 −1.00）、DMC 总电荷 0 → `all_charge_sums_neutral = true`。
- 这只是**电荷中性算术**校验；没有做能量/力的数值验证，也没有拟合/调整任何参数。

## 3. 兼容性规则（禁止任意拼接）

1. **同一 `source_id` 内自洽使用**：`TRA-2023` 的 LiPF6 盐参数与 TRA-2023 的 EC/PC/DMC/DEC/DME 参数是原文实际配套使用的一套（原文明确：LiPF6 的 LJ/电荷取自 OPLS-AA 并同时被 Canongia Lopes & Padua 离子液体力场使用；溶剂为 TraPPE 扩展 + 优化电荷）。不得把 `TRA-2023` 的盐与 `OPLS-TM-2024` 的 DMC 或 `OPLS-HAN-2019` 的溶剂混用。
2. **`OPLS-TM-2024` 的电荷处于 ε=2 的背景屏蔽下**（作者称约 0.71 倍）。不能把它的 Li/P/F 或 DMC 电荷与未屏蔽的 TRA-2023 电荷混用，也不能再叠加另一套电荷缩放。
3. **`TRA-2023` 的溶剂是联合原子（UA）模型**：H 并入 CH₂/CH₃ 位点、H 电荷为 0；不得与全原子 OPLS-AA 的显式 H 参数混用，也不得把 UA 位点的 σ/ε 当作原子参数重新分配。
4. **DME 在 TRA-2023 中是含醚氧的 TraPPE 模型**；OpenFF 的 DME 与之无关。
5. **`TRA-2023` 与 `OPLS-TM-2024` 的 Li⁺ σ/ε 截然不同**（0.2126 nm/0.0765 kJ/mol vs 0.14424 nm/0.43154 kJ/mol）：说明 Li⁺ 参数高度依赖配套的阴离子/溶剂参数化，绝不能跨家族借换。
6. **组合规则**：`OPLS-HAN-2019` 明确 Lorentz–Berthelot；**`TRA-2023` 现由作者仓库 `forcefield.itp` 确认 comb-rule 2 = Lorentz–Berthelot（gen-pairs yes）**；`OPLS-TM-2024` 在已恢复正文中未声明，使用前仍须核对。不得用默认值猜测后宣称复现。
7. **1–4 相互作用**：`TRA-2023` 明确 1–4 库仑 ×0.5、1–4 LJ 排除（仓库 `[defaults]`：fudgeLJ 0.0、fudgeQQ 0.5）；其他家族未从正文取得，使用时必须按各自原始文件核对。
   **离子电荷变体（TRA-2023 仓库）**：同时提供未缩放 `Li.itp`/`PF6.itp` 与 85% 缩放 `Li_85pc_q.itp`/`PF6_85pc_q.itp`（Li +0.850；P +1.1390、F −0.3315）。电荷中性自检对两者均通过；**同一模拟只能选一套变体，且不能与其它力场的电荷混用**。
8. **长程静电**：TRA-2023 = Ewald（LJ 截断 1.4 nm + `DispCorr=EnerPres`）；OPLS-TM-2024 = PPPM；OPLS-HAN-2019 = PPPM（LJ 截断 10 Å）；不同截断/长程方案会改变密度、ε、扩散与电导，验证时必须匹配原文。
9. **极化处理**：TRA-2023、OPLS-TM-2024、OPLS-HAN-2019、LEH-2025 均为不可极化模型；OPLS-TM-2024 以背景 ε=2 近似电子极化；LEH-2025 用常数离子电荷缩放。不得把它们称为「极化力场」。
10. **特殊交叉对**：`OPLS-TM-2024` 有 5 个偏离混合规则的 Li–Ox/Li–P/Li–Os/F–H/F–Cx 对，必须原样保留；其他家族在已恢复正文中未列特殊对。
11. **EC 的相态**：纯 EC 熔点约 36–37 °C。TRA-2023 纯 EC 模拟在 **313 K**（高于熔点）进行；298 K 只用于**含盐体系**。不得默认 298.15 K 纯 EC 为稳定液相；用 298 K 纯 EC「复现密度」时须先确认相态/过冷协议。
12. **许可/使用范围**：TRA-2023 为 ACS AuthorChoice/PMC 开放获取；OPLS-TM-2024 为 PMC 开放获取；OPLS-HAN-2019 为 Sci Rep 开放获取；add381 为 IOP 开放获取；ad69ca 明确 CC BY 4.0。恢复到的抓取未逐字捕获每个许可文本，再分发前须核对出版方页面；本工作区只在内部研究中引用/登记，不重分发原文或 SI 文件。

## 4. 原文模拟协议（用于复现）

- **TRA-2023**：GROMACS 2019.3（单精度）；TraPPE UA；所有键长用 LINCS 约束；LJ 截断 1.4 nm + EnerPres 尾校正；1–4 库仑 ×0.5、1–4 LJ 排除；Ewald。立方盒 ~8 nm；能量最小化 + NPT 4 ns（Berendsen，τ=1 ps，压缩率 5×10⁻⁵ bar⁻¹）平衡 + NPT 12 ns（Parrinello–Rahman）取数；v-rescale 恒温 τ=0.1 ps；P=1 bar；纯 PC/DMC/DME **303 K**，纯 EC **313 K**（高于熔点）；含盐 1 M LiPF6、**298 K**；每体系 5 个独立速度种子。电荷：B3LYP-D3/aug-cc-pVTZ（NWChem）ESP 拟合，r_p=0.08 nm，UA 中 H 电荷 0。
- **OPLS-TM-2024**：GROMACS；OPLS-AA 调参 + 背景介电常数 ε=2；0.75 M LiPF6 / DMC 或 DMC:EC 等质量；8 nm 立方；最小化 + 4 ns NVT + 10 ns NPT + 500 ns NVT（300 K）；簇判据：Li⁺–PF6⁻ 的 **Li⁺–P RDF 第一极小 R=0.4 nm**；力大小 0.25 kT/Å/粒子（线性响应）；6 个重复 × 120 ns 做方法学比较。
- **OPLS-HAN-2019**：LAMMPS；OPLS/AA 溶剂；PPPM；LJ 10 Å；Lorentz–Berthelot；NVT；1 M LiPF6、EC:DMC χ_EC 10%–60%、300 K；第一溶剂壳定义：碳环 O_c 半径 0.3 nm、PF6⁻ 的 P 原子半径 0.45 nm。
- **LEH-2025 / FAT-2024**：见 provenance；LEH-2025 的 MD 细节未从正文全部取得；FAT-2024 的经典 MD 只是 FPMD 预处理（400 K、1 ns NPT + 2 ns NVT），不是力场验证协议。

## 5. 验证协议（五步）执行状态

| 步骤 | 内容 | 状态 | 说明 |
|---|---|---|---|
| 1 | 零新增生产计算：参数完整性与兼容性审计 | **DONE（本轮）** | 三份 CSV/JSON + 本文件；TRA-2023 非键完整、bonded 缺；OPLS-TM-2024 LiPF6+DMC 非键完整、EC/bonded 缺；OPLS-HAN-2019 无数值；LEH-2025 未提取；ad69ca 非参数来源 |
| 2 | 小体系：能量、力、单位、组合规则与电荷验证 | **DONE（数值，2026-12-24）** | 电荷中性算术校验通过；组合规则/1–4 缩放由 `forcefield.itp` 确认（comb-rule 2 Lorentz–Berthelot，fudgeLJ 0.0、fudgeQQ 0.5）。`gmx dump` 验证 tpr：七种原子类型 c6 = 4εσ⁶、c12 = 4εσ¹²；角参数 125.0/630.947、115.0/519.650、110.2/605.843、PF6 90.0/1165.0；RB 二面角系数与文件一致；LJ14 c6=c12=0（fudgeLJ 0）；键为 all-bonds 约束 0.1200/0.1344/0.1410 nm。独立实现（LB 组合 + 库仑）复现 DMC–DMC、Li⁺–DMC、Li⁺–PF6⁻ 团簇的相互作用能差，与 GROMACS 相差 ≤ 0.0005 kJ/mol（≤ 0.010%）。**未做**：与实验/原文能量对照、独立重算力、其他溶剂/离子的团簇。证据 `RCI16_FF_NUMERICAL_VERIFICATION.json` |
| 3 | 复现原文纯液体/混合溶剂密度 | **PARTIAL（2026-12-24：单一纯液体 4 ns NPT 已收敛，仍非完整复现）** | 纯 DMC 216 分子、单 seed：200 ps C-rescale smoke test 后追加 **4 ns Parrinello–Rahman NPT**（job 5353182，303 K，tau-p 2.0 ps，compressibility 4.5e-5），密度 0–4000 ps 均值 **1062.15 kg/m³**（Err.Est. 0.47，RMSD 11.09，漂移 +2.28；500 ps 块均值 1059.0–1063.7；1000–4000 ps 1062.93 ± 0.28 SE），温度 303.11 ± 0.09 K、压力 1.19 bar。与实验 DMC 液体密度（298.15 K：1063.10–1063.33 kg/m³；Pereiro 等 JCED 2004, 49, 1392；Troncoso 等 JCED 2004, 49, 923）考虑 +5 K 偏移后相差约 0.1–0.6%。**但**：单 seed、单一纯液体、无混合物/含盐、无参考能量/力对照、未复现原文 4 ns Berendsen + 12 ns Parrinello–Rahman × 5 seeds 协议 → 不构成完整复现或验证。**2026-12-24 追加作者原协议（job 5356381）**：216 UA DMC，EM 41 步后直接用作者 `mdp_NPT_eq`（4 ns Berendsen，298 K）+ `mdp_NPT_data`（12 ns Parrinello–Rahman，298 K）原文件，生产密度 **1068.55 kg/m³**（漂移 +0.77；2–12 ns 1068.58 ± 0.09），与实验 1063.10–1063.33 kg/m³（298.15 K）相差 +0.50%；DMC 自扩散 1.95e-09 m²/s。仍为单 seed、单一纯溶剂 → 步骤 3 仍 PARTIAL。**2026-12-25 追加混合溶剂含盐体系（job 5362129）**：1 M LiPF6 in EC:DMC（质量比 1:1，1416 原子）用作者原 mdp（4 ns + 12 ns，298 K）→ 密度 **1308.24 kg/m³（+0.63% vs 1.30 g/mL）**；仍单 seed、单一组成。**2026-12-25 第二种纯溶剂 EC @313 K（job 5374360）**：216 UA EC，作者原 mdp（4 ns + 12 ns，313 K），密度 **1322.03 kg/m³**（漂移 −0.77；+0.2% vs 1.32 g/cm³），D(EC) 6.4e-10 m²/s（α 0.98）→ 已复现 2/5 纯溶剂（DMC +0.50%、EC +0.20%）。**2026-12-25 第三种纯溶剂 PC @303 K（job 5379544）**：216 UA PC，作者原 mdp（4+12 ns，303 K，4 ranks）→ 密度 **1212.69 kg/m³**（漂移 +0.51；约 +1.1% vs ~1.20 g/cm³），D(PC) 5.2e-10 m²/s（α 0.97）→ 已复现 **3/5 纯溶剂**。**2026-12-26 第四种纯溶剂 DME @303 K（job 5383144）**：216 UA DME，作者原 mdp（4+12 ns，303 K，4 ranks）→ 密度 **834.96 kg/m³**（漂移 −0.28；约 **−2.9%** vs ~0.860 g/cm³），D(DME) 4.8e-09 m²/s（α 1.07；约比 PFG-NMR 298 K 的 3.2e-9 快 1.5 倍）→ 已跑 **4/5 纯溶剂**，DME 偏差明显（过稀、过快）。**2026-12-26 第五种纯溶剂 DEC @303 K（job 5383139）**：216 UA DEC，作者原 mdp（4+12 ns，303 K，4 ranks）→ 密度 **967.09 kg/m³**（漂移 −0.12；约 **+0.2–0.3%** vs ~0.965 g/cm³），D(DEC) 2.3e-09 m²/s（α 1.03）→ **5/5 纯溶剂全部跑完**：DMC +0.50%、EC +0.20%、PC ~+1.1%、DEC ~+0.2%，DME −2.9% 偏差；**2026-12-26 纯 DME 第二 seed（job 5388959，gen-seed 20261233）**：密度 834.853（seed 1 834.96），D(DME) 4.308e-09 m²/s（seed 1 4.782e-9）→ 两 seed 密度仅差 0.01% → **DME 偏差是模型性质**（~−2.9% 密度、D 快 ~1.4 倍），非 seed 伪影；**2026-12-26 纯溶剂第二 seed（PC/DEC/DMC 作者协议：jobs 5390562/5390573/5390575）**：密度 1212.82/967.22/1068.62 kg/m³，seed 间密度差 0.01–0.03%、D 差 0.3–11% → **四种良好溶剂（DMC、PC、DEC、EC）可复现，DME 为唯一离群**；五种中四种已有两 seed，仅 EC 单 seed；无混合溶剂 |
| 4 | 复现原文含盐体系配位结构与密度 | **PARTIAL（2026-12-24：1 M LiPF6/DMC pilot 跑通）** | 216 DMC + 18 LiPF6（1.0 M，1440 原子）用作者 `mdp_NPT_eq`（4 ns Berendsen，298 K）+ `mdp_NPT_data`（4 ns Parrinello–Rahman，298 K）：EM 178 步收敛，生产密度 **1176.69 kg/m³**（Err.Est. 0.95，漂移 −4.61），与商品 1.0 M LiPF6/DMC 1.18 g/mL（25 °C，Sigma-Aldrich 746754）相差约 0.3%；Li–O(DMC) CN 3.63、Li–F(PF6) CN 2.05（0.30 nm）→ 强接触离子对。**但**：单 seed、单一浓度、18 对离子、4 ns、CN 依赖截断、无输运性质（扩散/电导）、未跑 85% 电荷变体、未与原文计算值或谱学数据对照 → 仅 pilot，不构成验证 | **2026-12-25 混合溶剂（job 5362129/5366197）**：1 M LiPF6 in EC:DMC 1:1 质量，密度 1308.24 kg/m³（+0.63%）；Li–O(EC) CN 3.1、Li–O(DMC) CN 2.57（总 ~5.7，EC 略优先）、Li–F CN 仅 0.21 → 溶剂分离为主；与文献「EC 优先溶剂化、总配位 5–6」一致 → 步骤 4 由 PARTIAL 进一步支撑（仍无输运/谱学定量对照） |
| 5 | 实际资源允许时：扩散与电导验证 | **已尝试、未复现（2026-12-25，负结果）** | 4 ns 首试（job 5358231）+ **20 ns 生产（job 5358292，9.7022 core-h）**：密度 1178.95 kg/m³（漂移 +1.55）；DMC 自扩散 6.63e-10 m²/s（α = 1.01，扩散区）；**Li⁺/PF6⁻ 亚扩散**（α = 0.57 / 0.63），表观 D 1.69e-11 / 1.90e-11 m²/s，Nernst–Einstein 电导 1.29–1.54 mS/cm。与库内 1 M LiPF6/DMC-EC 300 K 实验 D（2.52e-10 / 3.86e-10 m²/s）相比低 10–25 倍，电导比 1 M LiPF6/DMC（~10 mS/cm）低数倍 → **离子输运未复现**（模型过强缔合/无可极化性，和或初态聚集体未松弛）。密度仍良好；需更长轨迹与更好平衡流程。**2026-12-25 混合溶剂（job 5362129）**：EC:DMC 中离子近扩散（α 0.88/0.92），D(Li⁺) 5.32e-11、D(PF6⁻) 1.01e-10 m²/s，σ_NE 6.32 mS/cm（仍比实验 1 M LiPF6/DMC-EC 的 2.52e-10/3.86e-10 低约 4 倍、比 0.75 M 电导 12.08 mS/cm 低约 2 倍）→ 输运仍未定量。**块误差（job 5366411）**：混合体系 D(Li⁺) 5.56e-11 ± 1.11e-11 m²/s（20% 块间离散），与实验差 4–5 倍远大于统计误差 → 缺口系统性；块 D 随时间下降 → 所报值为上界。**Li–F 配位随时间（job 5366532）**：纯 DMC CN 1.91→1.9（稳定 → 模型性质）；混合 CN 0.34→0.15（松弛 → 输运未收敛）。**延长至 24 ns（job 5366858）**：D(Li⁺) 4.37e-11、D(PF6⁻) 9.24e-11 m²/s（α 0.93/0.96），仍低 5.8/4.2 倍，σ_NE 5.58 mS/cm → 缺口系统性，非收敛问题。**85% 离子电荷变体（job 5369308，2026-12-25）**：同一 1 M LiPF6/DMC 用作者 `Li_85pc_q`/`PF6_85pc_q` → D(Li⁺) 2.97e-10（α 1.02）、D(PF6⁻) 2.24e-10，Li–F CN 1.35，密度 1165.48（−1.1%）→ **与实验 2.52e-10 仅差 1.18 倍：满电荷的输运缺口是电荷设置所致，作者缩放可复现**（单 seed；NE 电导 18.5 mS/cm 为上界）。**85% 电荷用于 EC:DMC（job 5370201）**：D(Li⁺) 1.47e-10（α 0.98）、D(PF6⁻) 1.83e-10，比满电荷快 3.4/2.0 倍、与实验差 1.72/2.11 倍，密度 1289.58（−0.8%），σ_NE 13.4 mS/cm → 混合体系也基本闭合（残余约 2 倍） |

**独立验证的界定**（写入 `ELECTROLYTE_EXPERIMENTAL_VALIDATION.csv` 的 `used_in_parameter_fit` / `independent_validation` 列）：
- TRA-2023：电荷拟合使用了扩散系数/介电常数（用于选 r_p），因此扩散/ε 对比**不是完全独立**；密度/黏度/表面张力对照更独立；SI 中具体逐项数值未取回。
- OPLS-TM-2024：渗透压数据被**直接用于调参**（Li–O_x LJ 与电荷），渗透压对照**不是独立验证**；电导（refs 51,52）与自扩散（ref 54）对照是独立实验比较（但仍需匹配浓度/温度）。
- OPLS-HAN-2019：恢复到的正文没有给出定量实验对照，只有停留时间与 2D-IR 的定性一致性。
- LEH-2025：常数离子电荷缩放因子以电导实验校准 → 电导不能作为独立验证；eNMR 迁移数对照是部分的独立比较（具体数值未提取）。
- FAT-2024：非经典力场验证。

## 6. CIP / SSIP / AGG 统计规范（写入后续含盐 MD 分析协议）

- **禁止**用 Li–F 原子配位数替代离子对分类（旧探索性试点 RCI16_SALT_MD_PILOT.json 的 Li–F 配位数 4.94 只是最短程接触的原子计数，不是 CIP/SSIP/AGG 标签；该试点仍保持 `EXPLORATORY ONLY`）。
- **按独立阴离子身份**分类：对每个 Li⁺，统计与其处于第一配位壳的**不同阴离子（PF6⁻ 按分子身份，不是按 F 原子）**数目；需要显式阴离子身份与归属（每个 F/P 属于哪个 PF6⁻）。
- **预先定义的距离规则**：例如（待预注册，不在此处拍板数值）以 Li⁺–P（或 Li⁺–阴离子质心，或 Li⁺–最近两个 F 的联合条件）定义 Li⁺–阴离子接触判据；距离阈值须从相应力场的 Li–阴离子 RDF 首谷确定，并全程固定、不得数据驱动调参。OPLS-TM-2024 原文的 Li–P 第一极小 R=0.4 nm 可作为其**自身**的参考；TRA-2023 的盐配位尚未恢复阈值，需由该力场的 Li–P RDF 决定。
- **分类**：CIP = 1 个接触阴离子且无溶剂隔开（按预定义）；SSIP = 阴离子不直接接触 Li⁺（被至少一个溶剂分子隔开）；AGG = ≥2 个阴离子/多个离子形成的聚集体。需同时报告各态比例及不确定度（多种子/块平均）。
- 阈值、RDF 首谷来源、阴离子身份归属规则须在 MD 运行前写入预注册协议，而不是事后选择。

## 7. 结论与下一步

- **本轮完成**：五篇指定来源的主动恢复（3 篇开放正文取到方法/结果；1 篇取到非键参数表；1 篇为 FPMD 非参数来源）；**TraPPE-2023 作者 GitHub 仓库 23 个文件全部取回并记录 SHA256 → 获得第一套完整可复现的文献力场（非键 + 键合 + itp + mdp + pdb；组合规则 comb-rule 2 Lorentz–Berthelot；fudgeLJ 0.0、fudgeQQ 0.5；含 100% 与 85% 离子电荷两套变体）**；生成 4 个主交付文件 + `ELECTROLYTE_FORCE_FIELD_BONDED_PARAMETERS.csv`（64 行）+ `ELECTROLYTE_FF_FILES/trappe-2023/`（23 文件 + MANIFEST）；电荷中性自检（含 85% 变体）通过；明确禁止拼接规则与 EC 相态/CIP-SSIP-AGG 规范。
- **2026-12-24 GROMACS smoke test（已完成，仅为 smoke test）**：GROMACS 2025.4 `gmx_mpi`（4 MPI ranks）成功读入作者仓库完整拓扑并跑通 EM + 200 ps NPT（216 UA DMC，303 K）；详见步骤 2/3 与 `RCI16_TRAPPE_GROMACS_SMOKE_TEST.json`。结论：**引擎/拓扑可运行、能量有限；密度未收敛（全段 1021.75 kg/m³，漂移 +214.81；后段 ~1062–1066 kg/m³），不是力场验证**。- **仍未完成（子任务级 BLOCKED_INPUT，不阻塞其他研究路线）**：TRA-2023 仅缺 SI 中逐项 Table 2 数值与“哪张图用哪套离子电荷变体”的说明（力场文件本身已完整）；OPLS-TM-2024 的 EC 参数与 bonded；OPLS-HAN-2019 的数值参数（经 refs 15,48）；LEH-2025 的电荷缩放因子与参数表；步骤 2 仍缺与参考实现的能量/力数值对照；步骤 3–5 的 MD 复现/验证（原文协议 4 ns 平衡 + 12 ns 取数 × 5 seeds、纯液体/混合溶剂/含盐密度、配位、扩散电导）未完成。
- 工作区现有 OpenFF 2.1.0 + NAGL 盐 MD 试点保留为**探索性对照**，不追认为已验证模型。

## 8. 输运综合对照（RCI16，2026-12-25，无新算；证据 `RCI16_TRANSPORT_SYNTHESIS.json`）

| 体系 | 电荷集 | 生产长度 | D(Li⁺) / m²s⁻¹ | D(PF6⁻) / m²s⁻¹ | t+（NE） | σ_NE / mS cm⁻¹ | 实验对照 |
|---|---|---|---|---|---|---|---|
| 1 M LiPF6 / DMC | 100% | 20 ns | 1.69e-11 | 1.90e-11 | 0.47 | 1.291 | 低 15–20 倍 |
| 1 M LiPF6 / DMC | **85%** | 8 ns | 2.97e-10 | 2.24e-10 | 0.57 | 18.54 | D(Li) 差 1.18 倍；t+ 偏高 |
| 1 M LiPF6 / EC:DMC 1:1 | 100% | 24 ns | 4.37e-11 | 9.24e-11 | 0.321 | 5.576 | 低 4–6 倍 |
| 1 M LiPF6 / EC:DMC 1:1 | **85%** | 8 ns | 1.47e-10 | 1.83e-10 | 0.446 | 13.39 | D 差 1.7–2.1 倍；t+ 与 0.49 一致 |

实验（库内 `ELECTROLYTE_EXPERIMENTAL_VALIDATION.csv`，引自 OPLS-TM-2024）：D(Li⁺) 2.52e-10、D(PF6⁻) 3.86e-10 m²/s（1 M LiPF6/DMC-EC，300 K）；σ 5.16 mS/cm（0.75 M DMC）/ 12.08（0.75 M DMC:EC）；t+ 0.41±0.03（DMC）/ 0.49（DMC:EC）。

**第三 seed 与三 seed 统计（2026-12-25，job 5374364，6.0 core-h）**：D(Li⁺) 1.25e-10、D(PF6⁻) 3.29e-10 m²/s，密度 1289.17，t⁺ 0.276；三 seed 均值 D(Li⁺) 1.58e-10 ± 4.0e-11（25%，实验的 1.59 倍）、D(PF6⁻) 2.35e-10（35%）、σ_NE 15.9 ± 2.5 mS/cm、t⁺ 0.412 ± 0.122（实验 0.49）→ 离子输运复现到约 1.6–1.7 倍内，seed 离散 25–35%。

**85% 纯 DMC 第三 seed（2026-12-26，job 5391551，5.3878 core-h，gen-seed 20261237）**：密度 1166.66；D(Li⁺) 1.01e-10 m²/s（α 0.66，2–8 ns 亚扩散）、D(PF6⁻) 2.42e-10、D(DMC) 8.03e-10；σ_NE 12.18 mS/cm；t⁺ 0.295。**三 seed 均值**：D(Li⁺) 2.50e-10 ± 1.32e-10（53%，约 0.99× 实验）、D(PF6⁻) 2.13e-10（17%）、σ_NE 16.4 ± 3.7 mS/cm（22%）、t⁺ 0.512 ± 0.194（38%；实验 0.41）、密度 1166.58。→ 两 seed 时 σ_NE 的稳定是巧合；seed 间离散大（D(Li⁺) ~53%），PF6⁻ 平均偏慢 ~1.8 倍；仅 NE 量。

**纯 DMC 85% 第二 seed（2026-12-25，job 5375468，6.5622 core-h）**：D(Li⁺) 3.53e-10、D(PF6⁻) 1.73e-10 m²/s，t⁺ 0.670；两 seed 均值 D(Li⁺) 3.25e-10 ± 3.9e-11（12%，实验的 1.29 倍内）、D(PF6⁻) 1.99e-10（1.94 倍偏低）、σ_NE 18.57 ± 0.05 mS/cm、t⁺ 0.620 ± 0.071（实验 0.41，偏高）→ Li⁺ 扩散与 σ_NE 可复现，PF6⁻ 约慢 2 倍、t⁺ 偏高。

**第二 seed 复现性（2026-12-25，job 5371242）**：85% 电荷 EC:DMC 独立速度 seed 给出 D(Li⁺) 2.03e-10 m²/s（seed1 1.47e-10，离散 32%）、D(PF6⁻) 1.92e-10（5%）、密度 1288.97、t⁺ 0.513；两 seed 平均 D(Li⁺) 1.75e-10（实验的 1.44 倍）、平均 t⁺ 0.480（实验 0.49）→ 结果可复现。

**结论**：密度与溶剂化结构在两种电荷集下都复现；离子输运只在作者 **85% 缩放电荷**下复现（纯 DMC 1.2 倍、混合 1.7–2.1 倍，NE t+ 0.45 与实验一致）；满电荷过束缚 4–25 倍。残余问题：单 seed、无 Green–Kubo 电导与真实迁移数、85% 运行仅 8 ns、混合体系残余约 2 倍。
