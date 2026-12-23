# RCI01 / RCI02 / RCI03 — CONFIRMATION 阶段数值与记录勘误（2026-12-23）

本文件追加记录 RECOVERY & INTEGRATION 首轮的三项更正；不重新进行量化计算，所有数值由既有原始输出重算或从既有证据复核。

## RCI01 — CN=4 ZPE 校正 EA 符号更正

- **定义（本项目一贯）**：EA = E(cation) − E(radical)（正 = 电子附着有利）。加入零点能：
  `EA_ZPE = (E_cation + ZPE_cation) − (E_rad + ZPE_rad) = EA_elec + (ZPE_cation − ZPE_rad)`。
- **数据（wB97X-D4/def2-TZVP/SMD，CN=4 两双齿 DME 还原态）**：E_rad = −625.745371643794 Eh（5293824/5298796），E_cat = −625.723266651146 Eh（5301372；与阳离子 Opt 末能量 −625.723267824730 差 1.17e-6 Eh，不改变结论）；ZPE_rad = 0.29017932 Eh（5298796）；ZPE_cat = 0.29071485 Eh（5301372）。
- **计算**：EA_elec = 0.601507 eV → 0.6015 eV；ZPE_cat − ZPE_rad = 0.00053553 Eh = +0.014573 eV → +0.0146 eV；**EA_ZPE = 0.616080 eV → +0.6161 eV**。
- **错误**：CONFIRMATION 阶段把 ZPE 项写成 `ZPE_rad − ZPE_cat`（−0.0146 eV），报告为 +0.5869 eV。**正确值 +0.6161 eV**（差 +0.0292 eV）。
- **未变项**：H 基 EA = H_cat − H_rad = −625.41364637 − (−625.43615608) = +0.02250971 Eh = **+0.6125 eV**；G 基 EA = G_cat − G_rad = −625.47616386 − (−625.49966056) = +0.02349670 Eh = **+0.6394 eV**。排序（CN=4 vs CN=3 的电子能差 0.1423 eV）不受影响。
- **已更正的位置**：`CFM08_STAGE3_WB97X_RADICAL_OPT.json`（`zpe_corrected_ea`）、`CFM12_CN3_WB97X_RESULTS.json`（`derived`、`summary`、`corrigenda`）、`CFM08_STAGE3_WB97X_RADICAL_OPT_RESULT.md`、`CFM12_CN3_WB97X_RESULT.md`、`CFM12_13_14_20_STATUS.md`、`CFM30_20QUESTIONS_ANSWERS.md`、`CFM_CONFIRMATION_STAGE_SUMMARY.md`、`CFM27_COST_RISK_PARETO.md`、`scripts/uer_v1.1/cfm12_cn3_wb97x_analysis.py`、`scripts/uer_v1.1/cfm27_cost_risk_pareto.py`、`tests/unified/test_cfm12_cn3_wb97x.py`、`RESEARCH_STATE.json`。未发现任何科学图（PNG）单独编码该 ZPE 校正 EA；如后续图件引用该数，须用 +0.6161 eV。

## RCI02 — n=3 通道统一初态能量参考与表述边界

- 阳离子：CN=5（A，5285814）E = −933.886472524943 Eh；CN=6（B，5285815）E = −933.894139418503 Eh，**低 0.2086 eV**。
- 自由基：A 解离候选（逐出单齿 DME → [Li(DME)2]• CN=4 + 自由 DME）E = −933.903919854422 Eh（`CFM09_RADICAL_OPT_RESULTS.json` 自 job.out；campaign 旧值 −933.903919323742 Eh 差 5e-7 Eh）；B 保留 CN=6 候选 E = −933.887830715362 Eh。

| 初态参考 | 还原候选 | 电子 EA (eV) |
|---|---|---:|
| CN=5 阳离子 | A 解离候选（CN=4 + DME） | **+0.4748** |
| **CN=6 阳离子（最低电子能阳离子）** | **同一 A 解离候选** | **+0.2661**（用舍入值 0.4748−0.2086 得 +0.2662） |
| CN=6 阳离子 | B 保留 CN=6 候选 | **−0.1717** |
| CN=5 阳离子 | B 保留 CN=6 候选 | +0.0370 |

- A 比 B 低 0.4378 eV（自由基电子能，与初态参考无关）。
- **表述边界**：A 的解析 AnFreq 在 CPSCF 第 13 迭代崩溃（频率未验证）；A 的 STAB（Davidson error −5）数值失败（波函数稳定性未验证）；分离碎片/自由 DME 极限未计算。因此 A 只能称为"已找到的电子能最低的还原候选"，**不能称为已确定的首选反应路径**。统一参考（CN=6）下 A 通道 +0.2661 eV vs B 通道 −0.1717 eV。
- 已写入 `CFM09_DME3_CAMPAIGN.json`、`CFM09_RADICAL_OPT_RESULTS.json` 的 `channel_energy_references` 字段，并更新 `CFM09_CFM10_FIRST_RESULTS.md`（§3.11）、`CFM30_20QUESTIONS_ANSWERS.md` Q12/Q14/Q15、`CFM_CONFIRMATION_STAGE_SUMMARY.md`、`CFM27_COST_RISK_PARETO.md` 及 CFM27 脚本。

## RCI03 — Δρ 可估性冲突核查

详见 `RCI03_DRHO_ESTIMABILITY_AUDIT.json` / `.md`（脚本 `rci03_drho_reconciliation.py`）。要点：

1. 旧 FAQ/阶段总结把 `n=2 CN=3 的 Δρ`、`n=2 CN=4 的 Δρ` 列为 NOT_ESTIMABLE（无同几何阳离子 cube）是**错误**的：manifest 与 CFM30 独立审计显示
   - `n2_CN3_vertical` Δρ 积分 **0.99965**（100³）；
   - `n2_CN4_vertical` **0.99974**（100³）、**0.999544**（150³）、wB97X/TZVP **0.999574**（120³）；
   - `n2_CN4_relaxed` **0.99962**（100³）；
   - `n1_CN2_vertical_true` **0.998394**（100³）。
   - 合计：manifest 有 4 行合法（3 个 n=2 r2SCAN + n=1 真垂直）；审计的"5 个合法 n=2 Δρ"是**格点/层级变体口径**（加 150³ 与 wB97X 120³），加上 n=1 真垂直共 6 个合法积分。两套计数不矛盾，只是样本单位不同（态 vs 态×格点）。
2. 真正 NOT_ESTIMABLE / 未算：`n2_CN2_relaxed`（无同几何阳离子 cube）；`n2_CN4_vertical` TZVPD（缺阳离子 cube）；EC2 trans/cis 松弛自由基与 CFM09 A 解离自由基（有自旋密度 cube、无同几何阳离子 cube）；CFM09 B 保留 CN=6（无自旋密度 cube）；旧 n=1 错配对（阳离子几何 cube vs 松弛自由基 cube，跨几何且原点差 0.034007 Bohr，已由真垂直对取代）；`n2_CN3_relaxed` r2SCAN 密度/Δρ **未计算**（没有 cube）。
3. **CFM26 表抄写错误**：`n=2 CN=3 bidentate+monodentate relaxed` 行的 `voronoi_li=0.3851`、`rms_A=2.842` 与 CN=4 relaxed 行完全相同，但没有 r2SCAN CN=3 relaxed 密度 cube；已将该两字段置空并在 `note_rci03` 说明（wB97X CN=3 relaxed 密度另有 VorLi 0.5429、rms 2.516 Å）。CFM26 判定不变：ACCEPT 5 / ESCALATE 7 / ABSTAIN 1。
