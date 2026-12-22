# 更正记录 — n=1 CN=2 密度/SOMO 立方体的几何来源标错（2026-12-22，CFM30 审计发现）

状态：**已确认、已更正标签、已提交重算作业**。发现者：CFM30 独立审计（几何来源核查，`scripts/uer_v1.1/cfm30_geometry_provenance.py`，证据 `CFM30_GEOMETRY_PROVENANCE.json`）。零新增理论结论；这是完整性更正，不是新物理。

## 1. 发现

CFM04/05/06 第一批把 n=1 CN=2 双齿（DME）的自旋密度、SOMO 与 150³ 收敛立方体标为 **"cation geometry (vertical)"（垂直态）**。独立审计逐项比对作业实际使用的输入几何（对齐 RMSD）与 `%moinp`/`cp` 的 gbw 来源后发现：

| 作业 | 输入几何实际匹配 | RMSD (Å) | gbw 来源 |
|---|---|---:|---|
| cfm04_n1cn2_cation_dens | EA19 阳离子优化几何 | 0.0000 | ea19_dme_bidentate_cation_opt/job.gbw |
| **cfm04_n1cn2_radical_dens** | **EA19 弛豫自由基优化几何** | **0.0000** | **ea19_dme_bidentate_radical_opt/job.gbw** |
| **cfm05_conv_n1cn2_radical_d150** | **EA19 弛豫自由基优化几何** | **0.0000** | **ea19_dme_bidentate_radical_opt/job.gbw** |
| cfm05_conv_n1cn2_cation_d150 | EA19 阳离子优化几何 | 0.0000 | ea19_dme_bidentate_cation_opt/job.gbw |
| **cfm06_somo_n1cn2**（mo27） | —（orca_plot） | — | **ea19_dme_bidentate_radical_opt/job.gbw（弛豫）** |

对照：n=2 的 CN=4/CN=3 自由基 100³ 立方体与 CN=4 的 150³ 收敛立方体都严格匹配阳离子优化（垂直）几何（RMSD 0.0000 Å，gbw 来自 `*_radical_sp`）；CN=4 弛豫立方体匹配弛豫自由基几何（RMSD 0.0000 Å）。**n=2 的标注全部正确，n=1 的"垂直"标注错误。**

独立佐证：cfm04_n1cn2_radical_dens 的 `FINAL SINGLE POINT ENERGY = −316.302059903472 Eh`，等于 EA19 弛豫自由基 Opt 能量（−316.302059901093 Eh），而不等于 EA19 垂直 SP 能量（−316.301737614833 Eh）；其 Mulliken/Loewdin Li 自旋 0.9930/0.9391 等于 EA19 radical_opt（0.993042/0.939068），不等于垂直 SP 的 0.9913/0.9354。EA19 垂直 SP 的输入几何与阳离子优化几何逐原子一致（raw max diff 0.0000 Å）。弛豫几何与阳离子几何的对齐 RMSD 为 **0.0282 Å**（最大原子位移 0.0497 Å）——差别很小但确实不是同一几何。

## 2. 影响范围（哪些数字仍有效、哪些表述错了）

**仍然有效的数字（只是归属态应改为"n=1 弛豫还原态/绝热态"）**：
- 自旋密度指标：积分 0.99806、Voronoi Li 0.7686、rms 2.402 Å、≤2 Å 0.4566、>4 Å 0.0431（100³；150³ 的收敛性同样属于弛豫态）。这些是**弛豫的 n=1 CN=2 双齿自由基**的真实立方体积分。
- SOMO 指标：∫ψ² 0.99999、Voronoi Li 0.6983、rms 2.135 Å、≤2 Å 0.5277、>4 Å 0.0097、PR 307——是**弛豫自由基的 SOMO（mo27）**。
- 判定 LI_CENTERED_COMPACT 不变（用弛豫态布居 0.9930/0.9391 与弛豫态实空间指标 0.7686/0.4566/2.402 组合，仍全部通过阈值）。
- n=2 全部结论与数字不变。

**错在哪里**：
1. 上述 n=1 立方体被标为 "cation geometry (vertical)"；实为弛豫几何。受影响交付：`SPIN_DENSITY_INTEGRATION.csv`、`SPIN_DENSITY_GRID_MANIFEST.csv`、`FRAGMENT_DENSITY_CHANGE.csv`、`ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv`、`ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv`、`SOMO_SPATIAL_METRICS.csv`（该表无几何列，但行键 `n1_CN2_vertical` 名不副实）、`CN4_ELECTRON_STATE_VERDICT.md`、`CFM_STATUS_20261222_WAVE1.md`。为保持可追溯，**state_key `n1_CN2_vertical` 作为不透明标识符保留**，label/geometry 文本已更正。
2. 交叉验证表的 n=1 布居原先配的是 EA19 **垂直 SP** 值（0.9913/0.9354），与立方体的弛豫几何不匹配；已改为 EA19 radical_opt 值 **0.9930/0.9391**（独立复算 0.993042/0.939068）。
3. **n=1 Δρ 的错误比原先记录的更严重**：不仅阳离子/自由基默认盒原点差 0.034007 Bohr（100³ 与 150³ 均如此），而且两立方体是**不同几何**（阳离子在阳离子优化几何，自由基在弛豫自由基几何）。即使格点匹配，这也只是跨几何的电荷差，不是同几何 Δρ。`drho_status` 维持 **NOT_ESTIMABLE**（拒绝输出数值，此前 1.0235/1.336 继续作废）；现在记录两个独立原因。
4. 审计能量表原先把 cfm04 n=1 的阳离子/自由基能量差 1.3341 eV 列为"vertical EA"；实为**绝热 EA**。n=1 双齿的真正垂直 EA 由 EA19 垂直 SP 给出：**1.3253 eV**（复算精确）。CFM30 审计表已更正并同时列出两者。

## 3. 已做的更正

- 生成器 `scripts/uer_v1.1/cfm_localization_report.py`：n=1 行 geometry 改为"reduced-optimized geometry (relaxed); first-pass label 'cation geometry (vertical)' was WRONG (corrigendum 2026-12-22)"，label 改为"relaxed radical [key retained]"，POP 改用 radical_opt 值 0.9930/0.9391 并注明来源；重跑生成器刷新全部 CSV/证据 JSON/图（判定不变）。
- `cfm30_independent_audit.py`：n=1 能量行拆为绝热（1.3341）与垂直（1.3253）两行；n=1 cube 行改名并注明首次标签错误；caveats 记录本更正；重跑（11 个 EA 态、偏差仍 0.0000 eV）。
- `CFM30_POPULATION_AUDIT.json`：8 个有报告值的态全部复现（最大偏差 Mulliken 4.5e-5、Loewdin 4.9e-5）；n=1 垂直=EA19 radical_sp，n=1 弛豫=EA19 radical_opt=cfm04 密度作业复算；另首次给出 CN=2 鞍点态的布居 Mulliken 1.0278 / Loewdin 0.9124（此前未列）。
- `RESEARCH_STATE.json`（两份同步）`corrigenda` 追加本条。
- 本文件 `CFM_CORRIGENDUM_N1_GEOMETRY_20261222.md`；`CN4_ELECTRON_STATE_VERDICT.md` 与 `CFM_STATUS_20261222_WAVE1.md` 末尾追加更正说明（不改写原记录）。

## 4. 重算作业（已提交，用于给出真正的 n=1 垂直态数值）

| 作业 | 内容 | 状态 |
|---|---|---|
| **5286294** `cfm04_n1cn2_radical_vert_dens` | SP MOREAD 自 `ea19_dme_bidentate_radical_sp/job.gbw`（阳离子优化几何、垂直自由基 gbw），r2SCAN-3c/SMD，`%plots 100³ ElDens+SpinDens`，电荷 0 多重度 2，4 核，20 min 上限 | 已提交（排队/运行） |
| **5286295** `cfm06_somo_n1cn2_vert` | orca_plot 从 `ea19_dme_bidentate_radical_sp/job.gbw` 取 MO 27，150³，1 核 | 已提交（排队/运行） |

完成后：用与 CFM30 相同的独立 cube 解析器计算真垂直 n=1 的自旋指标与 SOMO 指标，与弛豫值（0.7686/2.402/0.4566/0.0431；SOMO 0.6983/2.135/0.5277/0.0097/307）比较；预期差异小（几何 RMSD 0.028 Å），但以实算为准，不预设。若真垂直 n=1 也紧凑，则"n=1 紧凑、n≥2 弥散"的定性排序不受影响；若出现差别，将如实更新 CFM26 判定表（n=1 四态 ACCEPT 所依据的 EA13 门用的是各自垂直/弛豫数据，需逐项核对标签）。**在同几何 Δρ 方面，n=1 仍将 NOT_ESTIMABLE**（缺同格点同几何的阳离子/自由基对；本轮不尝试用插值或跨格点相减）。

## 4.1 回填结果（17:15，两作业已完成）

5286294（00:00:42×4 核=0.0467 core-h）与 5286295（00:00:04×1 核=0.0011 core-h）COMPLETED；真垂直 n=1 结果见 `CFM_N1_VERTICAL_REDO.json` 与 `CFM30_INDEPENDENT_AUDIT.md` §10.1。要点：真垂直 n=1 与弛豫 n=1 同样紧凑（自旋 VorLi 0.7576 vs 0.7686、rms 2.411 vs 2.402 Å；SOMO VorLi 0.6835 vs 0.6983、rms 2.140 vs 2.135 Å）→ "n=1 紧凑、n≥2 弥散"排序不变。**新垂直自由基 cube 与既有阳离子 cube 同格点同几何 → n=1 Δρ 现可估：∫Δρ=0.998394（误差 −1.606e-3），Δρ 的 Voronoi Li 份额 0.7505、≤2 Å 0.4269、>4 Å 0.0629、rms 2.511 Å**；旧弛豫 cube 与阳离子 cube 那一对仍拒绝（跨几何+跨格点）。CSV 新增 `n1_CN2_vertical_true` 行，旧键 `n1_CN2_vertical` 保留为弛豫态。故 §2 第 3 条"n=1 Δρ 维持 NOT_ESTIMABLE"应读作：**首次那对 cube 仍不可估；正确的垂直波函数重算后可估**。

## 5. 教训（写入流程）

- 每个 cube 产出作业必须记录并核对：输入几何来源、gbw 来源、与参考几何的对齐 RMSD；已固化为 `cfm30_geometry_provenance.py` 与测试，今后新增密度作业须过同一检查。
- "垂直 SP"的 gbw 与"弛豫 Opt"的 gbw 不得混用；MOREAD 源文件必须与目标态一致。
- 能量差本身不能区分垂直/绝热：cfm04 n=1 的 1.3341 eV 与 EA19 绝热值一致这一事实本可在首轮发现标签错误；审计已加入"EA 值对应的是垂直还是绝热"的显式字段核对。
