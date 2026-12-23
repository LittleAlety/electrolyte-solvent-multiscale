# RCI03 — Δρ 可估与不可估记录冲突审计（2026-12-23，零新算）

证据：`RCI03_DRHO_ESTIMABILITY_AUDIT.json`、`RCI03_DRHO_ESTIMABILITY_AUDIT.csv`（脚本 `rci03_drho_reconciliation.py`）。来源：`ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv`、`CFM30_INDEPENDENT_AUDIT.json`（delta_rho_audit）、`CFM_N1_VERTICAL_REDO.json`（delta_rho_attempt）、`CFM26_STATE_DECISION_TABLE.json`。

## 1. 可估（ESTIMABLE_SAME_GRID）

| 态 | 几何/格点 | ∫Δρ | 来源 |
|---|---|---:|---|
| n2_CN3_vertical | 阳离子几何，100³ | 0.99965（审计 0.999652） | manifest + audit |
| n2_CN4_vertical | 阳离子几何，100³ | 0.99974（审计 0.999744） | manifest + audit |
| n2_CN4_vertical | 阳离子几何，150³ | 0.999544 | audit |
| n2_CN4_vertical | wB97X/TZVP，120³ | 0.999574 | audit / CFM08 |
| n2_CN4_relaxed | 松弛极小几何，100³ | 0.99962（审计 0.999621） | manifest + audit |
| n1_CN2_vertical_true | 阳离子几何（真垂直，5286294），100³ | 0.998394 | CFM_N1_VERTICAL_REDO |

- 计数口径：manifest 行 = 4 个合法（3 个 n=2 r2SCAN + 1 个 n=1 真垂直）；CFM30 审计的"5 个合法 n=2 Δρ"按态×格点/层级计（含 150³ 与 wB97X 120³），加上 n=1 真垂直共 6 个合法积分。**不是矛盾**。

## 2. 不可估 / 未算

| 态 | 状态 | 原因 |
|---|---|---|
| n2_CN2_relaxed | NOT_ESTIMABLE | 无同几何阳离子 cube（松弛极小阳离子为不同几何） |
| n2_CN4_vertical TZVPD | NOT_ESTIMABLE | TZVPD SP 未生成 %plots，无阳离子 cube |
| EC2 trans/cis 松弛自由基 | NOT_ESTIMABLE | 有自旋密度 cube（5293167/5293168），无同几何阳离子 cube |
| CFM09 A 解离自由基 | NOT_ESTIMABLE | 有自旋密度 cube（5298168），无同几何阳离子 cube |
| CFM09 B 保留 CN=6 | 未算 | 无自旋密度 cube |
| n2_CN3_relaxed (r2SCAN) | 未算 | 无密度 cube（wB97X 版本另有 cube） |
| 旧 n1 对（阳离子几何 vs 松弛自由基） | 拒绝 | 跨几何且原点差 0.034007 Bohr；已由真垂直对取代 |

## 3. 发现的冲突与更正

1. `CFM30_20QUESTIONS_ANSWERS.md` Q20（旧）把"n=2 CN=3 弛豫态实空间密度与 Δρ"列为 NOT_ESTIMABLE：把垂直/弛豫混为一谈；且漏了 n2_CN3_vertical 的合法 Δρ。已更正。
2. `CFM_CONFIRMATION_STAGE_SUMMARY.md`（旧）把"n=2 CN=3 的 Δρ"和"n=2 CN=4 的 Δρ"列为 NOT_ESTIMABLE：与 manifest/CFM30 审计直接冲突，已更正。
3. `CFM26` 表 `n=2 CN=3 bidentate+monodentate relaxed` 的 VorLi 0.3851 / rms 2.842 是从 CN=4 relaxed 抄写；无 r2SCAN CN=3 relaxed cube。已置空并注记；判定仍是 ESCALATE（阈值敏感），ACCEPT 5 / ESCALATE 7 / ABSTAIN 1 不变。
4. **Δρ 可估范围的重要物理结论**：n2_CN4_relaxed 与 n2_CN4_vertical 的 Δρ 均可估（同格点，分别 0.99962 / 0.99974），且 Δρ VorLi 份额 0.3788（弛豫）vs 0.0195（垂直）——弛豫使电子密度差从远离 Li 转到 Li 周围；这与自旋密度 VorLi 0.3851 vs 0.0207 一致。n2_CN3_vertical Δρ 也是合法的（0.99965，VorLi 0.2920）。
