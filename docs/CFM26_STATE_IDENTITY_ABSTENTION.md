# CFM26 / CFM28 / CFM29 — 电子态身份判定、弃权与充分性（基于真实确认阶段证据的决策表）

脚本 `cfm26_state_decision_table.py` → `docs/ELECTRON_STATE_DECISION_TABLE.csv`、`docs/MPIST_SUFFICIENCY_DECISIONS.csv`、`08_evidence/.../CFM26_STATE_DECISION_TABLE.json`。所有数值来自已冻结证据 JSON（EA13、EA20、CFM04–08、CFM03），未新造数据。

## 判定规则（先于本轮固定）
- **ABSTAIN**：STAB 数值失败；或几何未通过频率门（非真极小）；或方法/基组使关键量反转（垂直 EA 符号）。
- **ESCALATE**：原子自旋 vs 实空间 vs 附着判据不一致；或实空间弥散（rms ≥3.2 Å / 2 Å 内 <20%）；或标签在 0.75/0.80/0.90 阈值间敏感。
- **ACCEPT**：STAB stable、0 虚频（弛豫态）、Loewdin Li 自旋 ≥0.75 且附着 Loewdin Li ≥0.75、实空间紧凑（rms<3.2 Å）且不阈值敏感。

## 结果：13 个真实电子态 → ACCEPT 4 / ESCALATE 7 / ABSTAIN 2

| 状态 | 判定 | 关键依据 |
|---|---|---|
| n=1 AN / DME / EC / DMC 单齿弛豫态（4 个） | **ACCEPT** | EA13 全门通过、STAB stable、0 虚频、Loewdin Li 0.95–0.99、非阈值敏感（DME 的实空间：VorLi 0.769、rms 2.40 Å 紧凑；其余三溶剂实空间未算） |
| n=2 CN=3 双齿+单齿 垂直 | **ESCALATE** | Loewdin 0.789、附着 0.794 但阈值敏感（0.80/0.90 → MIXED）；实空间 extended（VorLi 0.299、rms 2.84 Å） |
| n=2 CN=3 双齿+单齿 弛豫 | **ESCALATE** | Loewdin 0.868、附着 0.798；仅 0.90 阈值敏感；实空间 extended（rms 2.84 Å） |
| n=2 CN=4 两双齿 垂直 | **ESCALATE** | Loewdin 0.662 / 附着 0.672 <0.75；实空间 diffuse（VorLi 0.021、rms 3.64 Å）；Mulliken 1.199 与其余冲突 |
| n=2 CN=4 两双齿 弛豫 | **ESCALATE** | 自旋 Loewdin 0.830（LI）但附着 Loewdin 0.715（MIXED）；实空间 extended（rms 2.84 Å）；阈值敏感 |
| n=2 CN=2 两单齿 垂直 | **ESCALATE** | Loewdin 0.756 勉强过 0.75、阈值敏感；实空间未算 |
| n=2 CN=2 两单齿 弛豫（Opt+NumFreq） | **ABSTAIN** | NumFreq 2 虚频（−43.90、−30.86 cm⁻¹）；位移重优化回到同一驻点 → 非验证极小 |
| n=2 CN=3 垂直 wB97X-D4/def2-TZVP | **ESCALATE** | 实空间 VorLi 0.329、rms 2.73 Å；阈值敏感（0.90）；固定几何 SP |
| n=2 CN=4 垂直 wB97X-D4/def2-TZVP | **ESCALATE** | Loewdin 0.519 / 附着 0.527 <0.75；实空间 diffuse（VorLi 0.040、rms 3.38 Å） |
| n=2 CN=4 垂直 wB97X-D4/def2-TZVPD | **ABSTAIN** | STAB 数值发散；垂直 EA 符号反转（−0.043 → +0.882 eV） |

## 含义（CFM26/28/29）
1. **ACCEPT 只在 n=1 单齿弛豫态成立**（4 个溶剂）；所有 n=2 态至少有一项判据冲突 → 需要升级（ESCALATE）或弃权（ABSTAIN）。**没有任何 n=2 态被 ACCEPT 为“确认的 Li 中心紧凑态”**。
2. **ABSTAIN 的两种原因都真实出现**：几何非极小（CN=2 极软虚频）与方法/数值病态（TZVPD 弥散态）。
3. **CFM28 任务 A（电解液溶剂还原稳定性与电子态身份）**：当前没有信息集合被认证为“充分”可覆盖 n=2 态——L0/L1 级别的信息不足以区分 CN=2/3/4 与弥散态；需要实空间密度 + 频率/STAB + 更高层级基组。**S* 未被认证（NOT_IDENTIFIABLE）**。
4. **CFM29 反例（真实出现）**：
   - 更高层级（wB97X/TZVP）未改善预测反而给出近零/负垂直 EA，而弥散基组 TZVPD 又翻转为 +0.882 eV → “更高层级一定更好”不成立；
   - 更精确能量（鞍点）对应非极小几何 → 能量更负 ≠ 合法电子态；
   - Mulliken 1.199 判 Li 中心而实空间 0.021 → 单一物理量可给出相反结论；
   - CFM15 中 600 ps 的 ε 可偶然接近实验（seed5 44.7、seed6 58.0）而其它种子 32.5 → 数值接近不等于收敛。
5. **CFM27 成本-风险**：本阶段真实成本（core-h）与判定对应：n=1 四溶剂弛豫+STAB 总成本远低于 n=2 系列，但 n=2 恰是电子定位争议所在 → 仅以精度/成本单一维度推荐会遗漏 ESCALATE/ABSTAIN 风险。
6. 与 L0 基准（CFM21）的联系：树集成在分组外 R² 0.33–0.35、线性模型崩溃、最差家族强负 → L0 信息在跨家族任务上不足，与任务 A 的 NOT_IDENTIFIABLE 结论一致；共同理论结构目前为 **NOT_ESTABLISHED**，只能表述为“任务依赖的信息充分性/弃权需求”。

## 后续（CFM03 紧格点复核）
已提交 `cfm03_cn2_numfreq_tight`（job 5285504）：同几何、`TightSCF VeryTightSCF DefGrid3 NumFreq`，检验两条极软虚频是否为数值噪声；结果待收。
