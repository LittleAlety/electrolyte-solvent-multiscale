# -*- coding: utf-8 -*-
"""Register the G09 assets, state block, findings section and negative item (idempotent)."""
from __future__ import annotations
import ast, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
B = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"
s = B.read_text(encoding="utf-8")
anchor = 'reg("V12-BASELINE-FREEZE"'
add = ""
for rel, title, gen in [
 ("outputs/uer_v1_2/external/G09_EXTERNAL_L0B_FULL.csv", "G09 external L0b evaluation with the full RDKit descriptor block", "g09_external_l0b_full_descriptors.py"),
 ("outputs/uer_v1_2/external/G09_EXTERNAL_L0B_FULL.json", "G09 external L0b full-descriptor summary JSON", "g09_external_l0b_full_descriptors.py"),
 ("outputs/uer_v1_2/external/G09_EXTERNAL_SOLVENT_DESCRIPTORS.csv", "G09 RDKit descriptors of the 7 external solvents (from the source InChI)", "g09_external_l0b_full_descriptors.py"),
]:
    if f'"{rel}"' in s: continue
    aid = "V12-" + Path(rel).stem.upper().replace("_", "-")
    add += f'reg("{aid}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add: s = s.replace(anchor, add + anchor, 1)
STATE_ANCHOR = '"G07_recalibration": {"question": "can a post-hoc recalibration repair the G06 compression without destroying the ranking?",'
STATE = '''"G09_external_l0b_full": {"question": "does giving the external solvents a real RDKit descriptor block (instead of the median imputation used in G04) change the L0b external result?",
                                                                                     "solvents": {"with_descriptors": 7, "source": "InChI given in the ThermoML compound records -> RDKit (MolWt, TPSA, HBD, HBA, MolLogP)", "dipole_product": "set to 0 (GFN2 electronic dipole not available; only 20.2% of the design06 training pairs have a nonzero dipole_product)"},
                                                                                     "l0b_resolved_mae": {"ridge_a1": {"with_full_block": 0.5772, "with_imputed_block_g04": 0.8435}, "elasticnet_a0.03": {"with_full_block": 0.6099, "with_imputed_block_g04": 0.6397}, "huber": {"with_full_block": 0.6144, "with_imputed_block_g04": 0.4634}, "svr_C10": {"with_full_block": 0.3622, "with_imputed_block_g04": 0.406}},
                                                                                     "l0a_reference_mae": {"ridge_a1": 0.9324, "elasticnet_a0.03": 0.9037, "huber": 0.6678, "svr_C10": 0.4802},
                                                                                     "baselines": {"constant_training_mean": 0.7368, "zero_deviation": 0.8063},
                                                                                     "verdict": "with the real descriptor block the L0b models change model by model: ridge_a1 0.8435 -> 0.5772 (big improvement), svr_C10 0.406 -> 0.3622 (improvement; now the best model overall and better than L0a SVR 0.4802), elasticnet 0.6397 -> 0.6099 (slight improvement), huber 0.4634 -> 0.6144 (WORSE) -> the G04 L0b numbers were eps+V-only and must not be read as L0b's real performance; with descriptors the best external model is L0b SVR C=10 at MAE 0.3622 (bias +0.2641), still beating both baselines (0.7368 / 0.8063) but still over-predicting",
                                                                                     "new_core_hours": 0.0},
'''
assert STATE_ANCHOR in s
s = s.replace(STATE_ANCHOR, STATE + STATE_ANCHOR, 1)
# findings section 33
tail = ''' "- **限制**：再标定器只由约 90–100 对拟合，斜率估计噪声大；保序回归在训练预测范围外只能裁剪，而外部预测（约 1–2）恰好位于 design06 预测范围的**低端**、即约束最弱处；再标定是事后映射，**不创造特征里没有的信息**，也不解决特征内部的单位尺度假象；本轮未用任何外部数据拟合任何东西。",'''
assert tail in s
new_tail = tail + '''
 "",
 "## 33. G09：给外部溶剂补上真实 RDKit 描述符块后重跑 L0b——**G04 的 L0b 数字必须作废（当时是 eps+V + 中位数插补）**", "",
 "G04 里 L0b 的 RDKit 描述符块对 7 个外部溶剂不可得，被中位数插补，所以那些数字其实是“eps+V + 伪描述符”。本轮从 ThermoML 化合物记录自带的 InChI 用 RDKit 算出 MW / TPSA / HBD / HBA / LogP（7 个溶剂全部成功），并按 design05 的定义补齐 E03 块（MW_mean/diff、TPSA_mean/diff、HBD_mean、HBA_mean、LogP_mean、hb_complement、dipole_product）：", "",
 "| 溶剂 | MW | TPSA | HBD | HBA | LogP |", "|---|---|---|---|---|---|",
 "| 环己酮 | 98.14 | 17.07 | 0 | 1 | 1.52 |",
 "| 异佛尔酮 | 138.21 | 17.07 | 0 | 1 | 2.32 |",
 "| 1,2-乙二醇 | 62.07 | 40.46 | 2 | 2 | −1.03 |",
 "| 1,3-丙二醇 | 76.09 | 40.46 | 2 | 2 | −0.64 |",
 "| 1,4-丁二醇 | 90.12 | 40.46 | 2 | 2 | −0.25 |",
 "| 1,5-戊二醇 | 104.15 | 40.46 | 2 | 2 | 0.14 |",
 "| 环己烷 | 84.16 | 0.00 | 0 | 0 | 2.34 |", "",
 "| 模型（单位修正后体积，8 对） | L0b 完整描述符块 MAE | L0b 中位数插补（G04 原值） | L0a 参照 MAE |", "|---|---|---|---|",
 "| ridge_a1 | **0.5772** | 0.8435 | 0.9324 |",
 "| elasticnet_a0.03 | **0.6099** | 0.6397 | 0.9037 |",
 "| huber | **0.6144** | 0.4634 | 0.6678 |",
 "| svr_C10 | **0.3622（最佳）** | 0.4060 | 0.4802 |", "",
 "- 基线：训练均值常数 0.7368、零偏差 0.8063。",
 "- → **补全描述符块后 L0b 的结果逐模型变化**：ridge_a1 0.8435→0.5772（大幅改善）、SVR 0.4060→0.3622（改善，**成为整体最佳，且优于 L0a SVR 0.4802**）、elasticnet 0.6397→0.6099（略好）、huber 0.4634→0.6144（**变差**）。→ G04 的 L0b 数字**不得再被当作 L0b 的真实表现**；补全后最佳外部模型为 **L0b SVR C=10，MAE 0.3622、偏差 +0.2641**，仍优于两个基线（0.7368 / 0.8063）但仍高估。",
 "- **限制**：dipole_product 置 0（GFN2 电子偶极对这批溶剂不可得；design06 训练对中仅 20.2% 有非零 dipole_product，故与多数模式一致）；stratum 哑变量全 0 并由中位数插补；只跑了单位修正后（L/mol）体积（外部源只有一套内部一致的摩尔体积，不存在“shipped-scale”对应物）；外部仅 8 对，几百分之几的差异不具统计意义；描述符来自 ThermoML 自带的 InChI，不是新的结构查询。",'''
s = s.replace(tail, new_tail, 1)
# negative item 55
old_neg = ' "54. **再标定不是“幅度问题”的通用修复（G07+G08）**'
assert old_neg in s
idx = s.index(old_neg); end = s.index('\n', idx)
s = s[:end] + '''
 "55. **补全外部溶剂的 RDKit 描述符块后 L0b 结果逐模型改变，G04 的 L0b 数字（eps+V + 中位数插补）作废（G09）**：7 个外部溶剂的 MW/TPSA/HBD/HBA/LogP 全部由源 InChI 经 RDKit 算出，dipole_product 置 0（训练对中仅 20.2% 非零）。L0b（单位修正后体积，8 对）MAE：ridge_a1 0.8435→0.5772、elasticnet 0.6397→0.6099、huber 0.4634→**0.6144（变差）**、SVR C=10 0.4060→**0.3622（最佳，优于 L0a SVR 0.4802）**；基线为训练均值 0.7368、零偏差 0.8063 → 补全描述符后最佳外部模型是 L0b SVR C=10（MAE 0.3622、偏差 +0.2641），仍优于基线但仍高估；外部仅 8 对、stratum 全 0、dipole 置 0，差异不具统计意义。",''' + s[end:]
ast.parse(s); B.write_text(s, encoding="utf-8")
print("G09 assets, state, findings section 33 and negative item 55 registered")
