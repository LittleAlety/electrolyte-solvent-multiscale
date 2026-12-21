# EA 科研图清单（由真实计算数据生成）

脚本：`scripts/uer_v1.1/ea_figures.py`；图片位于 `docs/figures/`。所有图仅使用已落盘的计算数据；数据不足的图按要求保持 NOT_ESTIMABLE，不伪造。

| 要求编号 | 主题 | 状态 | 文件 / 数据来源 |
|---|---|---|---|
| 1 | 两种电子接受中心示意与实际密度图 | **NOT_ESTIMABLE（尚未生成实际密度图）**：未做 SOMO/附着密度等值面与实空间格点输出（EA16 未完成）；已用自旋布居、片段电子数变化与 s/p 轨道自旋分解作为定量替代（图 extra） | 缺：SOMO/attachment density cube；已有替代：`EA_ATTACHMENT_DENSITY.csv`、`EA_ORBITAL_CHARACTER.csv` |
| 2 | 裸溶剂与络合物同定义 EA 对比 | 已生成（真实数据：r2SCAN-3c/SMD 电子能绝热 EA；裸溶剂另加高层级/混合基组对比；并标注还原目标身份不同） | `figures/EA_fig2_bare_vs_complex_EA.png`；`U11_EA_DEFINITION_AUDIT.json` |
| 3 | 电子定位随配位数变化 | 部分生成（仅 n=1 真实数据点：Mulliken 圆点/Loewdin 叉；n=2,3,4 明确标 NOT_ESTIMABLE，未做任何外推） | `figures/EA_fig3_localization_vs_coordination.png`；`U11_EA_R3_LI_ACCEPTANCE.json` |
| 4 | 方法与基组敏感性 | 已生成（4 溶剂 × r2SCAN-3c / wB97X-D4/def2-TZVP / def2-TZVPD 的垂直 EA 与 Loewdin Li 自旋分数；固定几何） | `figures/EA_fig4_method_basis_sensitivity.png`；`U11_EA_METHOD_SENSITIVITY.json` |
| 5 | 合法性筛选前后排序变化 | 已生成（裸溶剂 r2SCAN-3c/SMD 绝热 EA vs Li 络合物绝热 EA；标注严格筛选后 NO_VALID_SOLVENT_RANKING、极差压缩 89.9%、Spearman −1.0，探索性 4 分子） | `figures/EA_fig5_ranking_before_after_state_filter.png`；`U11_EA_RANKING_COMPRESSION.json` |
| 6 | 通道竞争与不可辨识区域 | **NOT_ESTIMABLE**：未获得任何溶剂中心还原态能量（EA15 B/C/E 未跑；EA21 NOT_IDENTIFIABLE），无法计算 ΔE_channel；`EA_CHANNEL_COMPETITION.csv` 保持 NOT_IDENTIFIABLE | 缺：E(solvent-centred) 与 E(Li-centred) 同方法几何环境成对能量 |
| 补充 | 自旋密度 vs 电子附着密度（EA16） | 已生成（r2SCAN-3c/SMD 与 wB97X-D4/def2-TZVP：Li 上 Mulliken 自旋分数、Mulliken/Loewdin 电荷变化给出的附着分数；两者均 ≈1，阈值 0.75 虚线） | `figures/EA_fig_extra_spin_vs_attachment.png`；`EA_ATTACHMENT_DENSITY.csv` |

说明：所有图由 `matplotlib` 直接从证据 JSON/CSV 读数绘制；图中文字/数值均为解析所得，没有手工填数或概念示意图冒充计算结果。图 1、6 因数据缺失保留 NOT_ESTIMABLE，待 EA15/EA16/EA21 完成后补图。

**Round 190 更新：** 图 3 已用真实数据重绘为双面板——左：垂直 EA vs CN（n=1: CN1=1.4874, CN2=1.3253；n=2: CN2=0.8056, CN3=0.8150, CN4=0.2968 eV）；右：Loewdin Li 自旋分数 vs CN（n=2 CN4 0.6623 落在 MIXED 区，而 Mulliken 1.1987 判 LI → 标注 UNRESOLVED）。每个 (n,CN) 仅一个候选构象，为探索性图，不代表系综/临界配位数曲线。图 1、图 6 仍 NOT_ESTIMABLE。

**Round 197 更新：** 图 3 加入 n=2 弛豫态真实数据点（虚线空心方块）：CN=3 绝热 EA 1.0202 eV、Li Loewdin 0.8679；CN=4 绝热 EA 0.6248 eV、Li Loewdin 0.8297（弛豫后仍 CN=4，自旋回到 LI_CENTERED 默认阈值，但附着分数 Loewdin 0.7152 仍 MIXED；注释保留垂直态 CN=4 的 UNRESOLVED）。图 3 现含 n=1（CN1/2）与 n=2（CN2/3/4）垂直态及 n=2 CN3/CN4 弛豫态真实点；均为每点单候选构象的探索性图，不代表系综或临界配位数曲线。
