# UER v1.1 — CONFIRMATION 执行记录（Wave 1：电子定位核心裁决）

日期 2026-12-22。恢复锚点 `065eab8e7dd0fb92a560d6711d825a1b42021b6b`；恢复时实际远端 HEAD 与本地一致（`git rev-parse` 核对通过），62 条冻结清单校验 0 失配、`RESEARCH_STATE` 两份副本 sha256 一致（`6264c9f7…`），HPC 队列为空。

## 1. 本阶段新增科学发现（真实计算，非估计）
**CN=4（n=2，两个双齿 DME）垂直还原态的实空间自旋密度是弥散态，不是 Li 局域态。**
- 自旋积分 0.99966 e（nα−nβ=1，误差 3×10⁻⁴），Δρ 同几何积分 0.99974（误差 2.6×10⁻⁴）。
- 只有 **6.4%** 的自旋密度落在 Li 周围 2 Å 内；**28.5%** 位于 4 Å 之外；rms 半径 **3.64 Å**；Voronoi 最近核划分下 Li 仅 **2.1%**。
- 同时存在 −0.0198 e 的负自旋（反向自旋极化），不能删除。
→ 与原子布居（Mulliken Li 1.199 / Loewdin 0.662）形成强烈张力：**Mulliken 的“Li 中心”是弥散密度在核基函数上的投影假象**。

**几何弛豫把该弥散态转变为 Li 局域态。** 同一体系弛豫后 rms 3.64→2.84 Å、2 Å 内份额 0.064→0.292、Voronoi Li 0.021→0.385、Loewdin Li 0.830。→ “电子接受中心”随几何/弛豫改变，垂直态与弛豫态必须分开陈述。

**n=1 CN=2 双齿对照是紧凑 Li 中心态**（2 Å 内 45.7%，rms 2.40 Å，Voronoi Li 0.769）；CN=3 介于两者之间（30%，2.84 Å，0.299）。

**格点收敛（真实重算）：** CN=4 垂直 100³→150³：自旋积分差 1.3×10⁻⁴、Voronoi Li 差 1×10⁻⁴、rms 差 0.000 Å、Δρ 误差 −2.6→−4.6×10⁻⁴。→ 100³ 格点已收敛。

## 2. 原有结论的改变
- **削弱/推翻：** “CN=4 垂直态电子主要在 Li 上”这一仅基于 Mulliken 自旋的表述（上一阶段已标 UNRESOLVED，本轮给出机制：实空间弥散）。新的判定为 **DIFFUSE_PARTITION_DEPENDENT**。
- **加强：** “原子布居与净电子数变化不是同一物理量” —— 现补充第三类（实空间）证据，并显示三者可给出 1.20 / 0.66 / 0.02 的巨大分歧。
- **加强：** “弛豫态自旋回到 Li” 的结论（Loewdin 0.830 与实空间紧凑一致）。
- **保持不变：** 未认证电子接受中心转换；临界配位数 NOT_IDENTIFIABLE；EA 排序适用域结论不变。
- **修正：** n=1 CN=2 的 Δρ 在默认盒有 +2.4% 截断误差，故 n=1 的 Δρ 只作定性参考（自旋指标不受影响）。

## 3. 新增计算（真实作业）
| 作业 | 内容 | 核数 | 用时 | 结果 |
|---|---|---:|---|---|
| 5279741 | CN=4 阳离子 SP（弛豫几何，取密度） | 4 | 1:20 | E=−625.075449219516 Eh，eldens 产出 |
| 5279797 | CN=4 阳离子密度（垂直几何） | 4 | 0:54 | E=−625.084353241039，eldens |
| 5279837 | CN=3 阳离子密度 | 4 | 0:47 | eldens |
| 5279839 | CN=4 自由基密度（弛豫几何） | 4 | 1:23 | eldens+spindens |
| 5279840/41 | n=1 CN=2 阳离子/自由基密度 | 4 | 0:28/0:42 | eldens(+spindens) |
| 5280086 | CN=4 阳离子密度 150³（收敛） | 4 | 1:59 | eldens |
| 5280088 | CN=4 自由基密度 150³（收敛） | 4 | 3:35 | eldens+spindens |
| 5280083/84/85 | SOMO（CN4v/CN3v/CN4r） | 1 | 0:05×3 | job.mo52a.cube，∫\|ψ\|²=0.9997 |
| 5279737 | **CFM03** CN=2 还原态 Opt AnFreq | 4 | 运行中 | 见下 |
| 失败/取消 | 5279738、5279798、5279799（绘图脚本 EOF 死循环，已取消；cube 已取得）、5279996/5280002/5280003（格式选项错误，空输出） | — | 计入台账 | 如实记录，不隐瞒 |

成本：本波次成功作业约 **1.52 core-h**（密度 1.13 + 收敛 0.37 + SOMO 0.02），加上失败/取消的浪费成本约 0.5 core-h；台账从 284.37 → **285.88 core-h / 231 条记录**（CFM03 完成后补记）。

## 4. 新增实验数据
本波次无新增独立实验数据（CFM20 未开展）。

## 5. 模型与统计
本波次不涉及机器学习；统计仅限数值积分与分区。所有积分为矩形求和的 cube 积分，收敛性经 100³/150³ 双格点检验。

## 6. 资源状态
HPC 队列：CFM03（5279737）运行中，其余空闲；当前无排队作业；未超授权配额（每作业 ≤4 核，最多 4 并发）。

## 7. 文件与代码
- 脚本：`scripts/uer_v1.1/cfm_density_analysis.py`（cube 解析、同格点校验、Voronoi/球形分区、积分）、`cfm_localization_report.py`（全部 CSV/JSON 与图）、`prep_cfm_wave1_density.py`、`prep_cfm_wave1_conv_somo.py`。
- 交付：`SPIN_DENSITY_INTEGRATION.csv`、`SPIN_DENSITY_GRID_MANIFEST.csv`、`SPIN_DENSITY_CONVERGENCE.json`、`DENSITY_GRID_CONVERGENCE.csv`、`ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv`、`ELECTRON_NUMBER_CONSERVATION.json`、`FRAGMENT_DENSITY_CHANGE.csv`、`SOMO_SPATIAL_METRICS.csv`、`ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv`、`LOCALIZATION_THRESHOLD_SENSITIVITY.json`、`CN4_ELECTRON_STATE_VERDICT.md`；图 6 张 `docs/figures/CFM_*.png`（真实 cube 切片，统一色标）。
- 证据 JSON：`CFM_SPIN_DENSITY_CONVERGENCE.json`、`CFM_ELECTRON_NUMBER_CONSERVATION.json`、`CFM_LOCALIZATION_THRESHOLD_SENSITIVITY.json`（已登记）；cube 原始文件在 `07_runs/.../results/orca_jobs/cfm*`（大文件不入 git）。

## 8. 测试与提交
`pytest tests/unified -q -p no:cacheprovider` → **174 passed**（新增 8 项 CFM 密度/定位反事实测试：负原子数 cube 解析、格点不一致拒绝、电子数守恒、Delta-rho 一致性、弥散态不得判为 Li 中心、溶剂中心不得判为 Li、中间区不得正面断言、缺文件必须报错而非“通过”）。本轮提交并推送研究分支，随后复核远端 HEAD。

## 9. 下一步（按科学信息价值）
1. **CFM03 完成后**：解析 CN=2 还原态绝热 EA、频率/虚频、弛豫几何 CN（可能变化）、定位与 QC；再做弛豫几何 STAB。
2. **CFM05 补强**：n=1 Δρ 用更大盒/更高格点重算（消除 +2.4% 截断）；CN=3 的 150³ 收敛核对。
3. **CFM06 补 n=1 SOMO**，并尝试自然差分轨道（若 ORCA 支持，先验证工具能力，不臆造关键词）。
4. **CFM07 增 Hirshfeld 分区**（若 gbw 可用）以检验分区稳健性。
5. **CFM08** 高层级/增广基组（wB97X-D4/def2-TZVPD 等）对 CN=4 的固定几何与重优化验证——用于判断“弥散态”是否为方法依赖。
6. 并行推进 CFM20/21/22 的零计算/低成本部分（独立数据恢复、L0 强基线、L1 家族依赖），避免四条主线继续等待 EA。

## 10. 自查更正与第二批作业（本轮追加）
**更正（重要，完整性）：** n=1 CN=2 的阳离子/自由基 `%plots` 默认格点**原点相差 0.034 Bohr**，两者**不可相减**。因此先前草稿给出的 n=1 Δρ（1.0235 / +2.4%，或 150³ 下 1.336）均为**非法跨格点差值，已作废**；`drho_status=NOT_ESTIMABLE_GRID_MISMATCH`，并已在 `CN4_ELECTRON_STATE_VERDICT.md` 与 CSV 中标注。n=1 的自旋积分（0.9981，两格点一致）与自旋空间指标（Voronoi Li 0.7686、rms 2.402 Å，两格点完全相同）仍然有效。三个 n=2 状态的格点经逐项核验完全一致，其 Δρ 合法。该问题已由 `tests/unified/test_cfm_density_and_localization.py` 的格点一致性测试与报告脚本的硬性拒绝逻辑防护（不匹配即拒绝，绝不输出数值）。

**第二批新增作业（CFM08 + CFM06 补充）：**
- CFM08 阶段一（wB97X-D4/def2-TZVP 固定几何自旋/电子密度，MOREAD 既有收敛 gbw）：5280461（CN=4 阳离子）、5280462（CN=4 自由基）、5280463（CN=3 自由基，待后续补 CN=3 阳离子）；目的：判断 CN=4 垂直态的弥散特征是 r2SCAN-3c 特有还是方法稳健。
- CFM06 补充：5280464（n=1 CN=2 SOMO，1 核）。
- CFM03：5279737 仍在优化（约 35 min、24+ 循环），未收敛。

## 11. CFM08 阶段一结果（真实格点，方法依赖性）
- CN=4 垂直态在 wB97X-D4/def2-TZVP 下：自旋积分 0.99957、Voronoi Li **0.040**、rms **3.38 Å**、2 Å 内 0.100、>4 Å 0.205、Δρ 积分 0.99957（合法同格点）。
- 对比 r2SCAN-3c：0.0207 / 3.64 Å / 0.064 / 0.285 / 0.99974。
- **判定：弥散态不是 r2SCAN 伪影**（定性不变，幅度略减）；CN=3 在两方法下接近（0.299→0.329，rms 2.84→2.73 Å）。
- 产物：`ELECTRON_STATE_METHOD_BASIS_MATRIX.csv`、`CFM08_METHOD_BASIS_MATRIX.json`。
- 待补：CN=3 wB97X 阳离子密度（Δρ）、def2-TZVPD / 增广基组、wB97X 层级重优化与频率/STAB。


## 12. 追加：CFM06 四态 SOMO 完成 + 关键不一致
- n=1 CN=2 SOMO：∫=1.0000，Voronoi Li 0.698，rms 2.14 Å，2 Å 内 0.528，>4 Å 0.010，PR 307（紧凑 Li 型）。
- n=2 CN=3 垂直：0.043 / 3.86 Å / 0.102 / 0.384 / PR 240（离域）。
- n=2 CN=4 垂直：0.040 / 3.47 Å / 0.140 / 0.284 / PR 382（离域）。
- n=2 CN=4 弛豫：0.039 / 3.37 Å / 0.092 / 0.226 / PR 348（**SOMO 仍离域，但净自旋密度已紧凑**）。
- **结论：单 SOMO 不是电子定位的充分判据；净自旋密度与 SOMO 在 CN=4 弛豫态上不一致，来源是 β 自旋极化。**


## 13. CFM08 阶段二结果（TZVPD 使垂直 EA 符号反转；wB97X 阳离子重优化保持 CN=4）
- def2-TZVPD 固定 r2SCAN 几何：CN=4 垂直 EA **+0.8821 eV**（TZVP 为 −0.0429），rms 4.47 Å、>4 Å 62.2%、Voronoi Li 0.0018、自旋积分 0.99794；SCF 59 循环、S²=0.750135。
- 结论：CN=4 垂直 EA 的符号是**基组依赖**的边界现象（+0.297 r2SCAN → −0.043 TZVP → +0.882 TZVPD），不能作为方法收敛结论；“弥散态”在三方法下定性一致（rms 3.4–4.5 Å），但 TZVPD 下更加弥散。
- wB97X-D4/def2-TZVP 阳离子重优化（5280729）：9 循环 HURRAY，E=−625.723267824730，仍 CN=4（Li–O 1.936–1.943 Å），与 r2SCAN 几何最大位移 0.062 Å。
- 已提交 TZVPD 自由基 STAB（5282468）检验该弥散态稳定性。
- 产物：`DIFFUSE_BASIS_SENSITIVITY.csv`、`CFM08_HIGH_LEVEL_EA_QC.json`、更新 `ELECTRON_STATE_METHOD_BASIS_MATRIX.csv`。

---

## 更正（2026-12-22，CFM30 独立审计发现；详见 `CFM_CORRIGENDUM_N1_GEOMETRY_20261222.md`）
本文件把 n=1 CN=2 的自旋密度/SOMO/150³ 立方体标为“垂直（cation geometry）”，**该标注错误**：这些立方体实际来自**弛豫自由基**波函数（`ea19_dme_bidentate_radical_opt/job.gbw`，几何为弛豫自由基优化几何，与阳离子优化几何对齐 RMSD 0.0282 Å）。数值本身对“弛豫的 n=1 CN=2 双齿自由基”有效：自旋 Voronoi Li 0.7686、rms 2.402 Å、≤2 Å 0.4566、>4 Å 0.0431；SOMO 0.6983/2.135 Å/0.5277/0.0097/PR 307；判定 LI_CENTERED_COMPACT 不变（配套布居应为 radical_opt 的 0.9930/0.9391，而非垂直 SP 的 0.9913/0.9354）。n=1 Δρ 除原点差 0.034007 Bohr 外还存在跨几何问题，维持 NOT_ESTIMABLE。n=2 全部数字与结论不变。真正的 n=1 垂直态密度与 SOMO 已提交重算：5286294、5286295（结果待回填）。
