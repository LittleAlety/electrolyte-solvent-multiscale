# -*- coding: utf-8 -*-
"""Register G10 (three new ThermoML sources) and G11 (tetraglyme+carbonate external evaluation) in the reporting builder."""
from __future__ import annotations
import ast, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
B = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"
s = B.read_text(encoding="utf-8")
anchor = 'reg("V12-BASELINE-FREEZE"'
add = ""
items = [
 ("outputs/uer_v1_2/external/G10_CARBONATE_SOURCES_SUMMARY.json", "G10 summary of three new ThermoML sources (carbonate/glyme; which is usable and which is already in design06)", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_CARBONATE_PURE_ALL.csv", "G10 pure-component eps/density rows of the three new sources", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_CARBONATE_MIXTURE_ALL.csv", "G10 mixture rows of the three new sources", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_10.1016_j.jct.2007.05.006_PURE.csv", "G10 pure rows of the tetraglyme+carbonate source (usable external)", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_10.1016_j.jct.2007.05.006_MIXTURE.csv", "G10 mixture rows of the tetraglyme+carbonate source (usable external)", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_10.1016_j.jct.2008.02.015_MIXTURE.csv", "G10 mixture rows of the triglyme source (already in design06 -> not external)", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_10.1016_j.jct.2008.02.015_PURE.csv", "G10 pure rows of the triglyme source (already in design06 -> not external)", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_10.1016_j.jct.2003.11.007_MIXTURE.csv", "G10 mixture rows of the density-only carbonate+dodecane source", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G10_10.1016_j.jct.2003.11.007_PURE.csv", "G10 pure rows of the density-only carbonate+dodecane source", "g10_carbonate_sources.py"),
 ("outputs/uer_v1_2/external/G11_EXTERNAL_TETRAGLYME_EVAL.csv", "G11 external evaluation on tetraglyme + DMC/DEC (10 pair-temperature conditions)", "g11_external_tetraglyme.py"),
 ("outputs/uer_v1_2/external/G11_EXTERNAL_TETRAGLYME_EVAL.json", "G11 external tetraglyme evaluation summary JSON", "g11_external_tetraglyme.py"),
]
for rel, title, gen in items:
    if f'"{rel}"' in s: continue
    aid = "V12-" + Path(rel).stem.upper().replace("_", "-")
    add += f'reg("{aid}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add: s = s.replace(anchor, add + anchor, 1)
STATE_ANCHOR = '"G09_external_l0b_full": {"question"'
STATE = '''"G10_carbonate_sources": {"sources": {"10.1016/j.jct.2008.02.015": {"title": "triglyme + (dimethyl or diethyl carbonate)", "raw_bytes": 191585, "mixture_rows": 220, "pure_rows": 30, "USABLE_AS_EXTERNAL": False, "why": "this DOI is ALREADY IN design06 (training data) -> using it as external would be leakage"},
                                                                                             "10.1016/j.jct.2003.11.007": {"title": "dimethyl or diethyl carbonate + n-dodecane", "raw_bytes": 125621, "mixture_rows": 145, "pure_rows": 21, "USABLE_AS_EXTERNAL": False, "why": "density only (no permittivity) -> cannot be evaluated for the eps target"},
                                                                                             "10.1016/j.jct.2007.05.006": {"title": "tetraglyme + (dimethyl or diethyl carbonate)", "raw_bytes": 180677, "mixture_rows": 200, "pure_rows": 30, "USABLE_AS_EXTERNAL": True, "why": "not in design06 and both pairs are new; carries permittivity + density across 5 temperatures; permittivity reported at 1 MHz (ThermoML Frequency constraint)"}},
                                                                                             "finding": "of the three newly retrieved carbonate/glyme sources only 10.1016/j.jct.2007.05.006 is a legitimate external test; the triglyme source is already part of the design06 training set and the dodecane source has no permittivity"},
                                                         "G11_external_tetraglyme": {"doi": "10.1016/j.jct.2007.05.006", "pairs": ["tetraglyme + dimethyl carbonate", "tetraglyme + diethyl carbonate"], "n_conditions": 10, "temperatures_K": [288.15, 298.15, 308.15, 318.15, 328.15],
                                                                                              "observed_mean_abs_dev_range": [0.2737, 0.3657], "observed_mean_signed_dev_range": [-0.3657, -0.2737],
                                                                                              "baselines": {"zero_deviation_mae": 0.3295, "training_mean_mae": 1.2136},
                                                                                              "models_mae": {"L0a|elasticnet_a0.03": 0.4196, "L0a|huber": 0.4776, "L0b|ridge_a1": 0.4877, "L0a|ridge_a1": 0.4947, "L0b|elasticnet_a0.03": 0.5484, "L0b|huber": 0.618, "L0a|svr_C10": 0.9381, "L0b|svr_C10": 1.375},
                                                                                              "verdict": "on this NEW carbonate/glyme external set the observed mean|dev| is only 0.27-0.37 (all signed deviations negative, i.e. eps below the volume-fraction reference), and NO frozen model beats the zero-deviation baseline (0.3295): the best model is L0a ElasticNet at 0.4196, and the L0b models are worse still (0.4877-1.3750) because they predict deviations of order 1 while the truth is ~0.3 -> the models over-predict in the low-deviation regime, exactly as the G06/G07 range-compression diagnosis predicts; the training-mean baseline (1.2136) is much worse than the models, so the models still carry ranking information but their magnitudes are badly calibrated for these systems",
                                                                                              "new_core_hours": 0.0},
'''
assert STATE_ANCHOR in s
s = s.replace(STATE_ANCHOR, STATE + STATE_ANCHOR, 1)
# findings section 34
tail = ''' "- **限制**：dipole_product 置 0（GFN2 电子偶极对这批溶剂不可得；design06 训练对中仅 20.2% 有非零 dipole_product，故与多数模式一致）；stratum 哑变量全 0 并由中位数插补；只跑了单位修正后（L/mol）体积（外部源只有一套内部一致的摩尔体积，不存在“shipped-scale”对应物）；外部仅 8 对，几百分之几的差异不具统计意义；描述符来自 ThermoML 自带的 InChI，不是新的结构查询。",'''
assert tail in s
new_tail = tail + '''
 "",
 "## 34. G10 + G11：三个新的碳酸酯/甘醇醚 ThermoML 源——只有一个可用作外部检验，而它给出的是**“零偏差基线胜过所有模型”**", "",
 "本轮从 NIST ThermoML 抓到并解析了三个含 **碳酸酯/甘醇醚**（真实电解液溶剂）的源：", "",
 "| DOI | 体系 | 原始 XML | 混合物行 | 可作外部？ |", "|---|---|---|---|---|",
 "| 10.1016/j.jct.2008.02.015 | 三甘醇二甲醚 + DMC/DEC | 191585 B | 220 | **否**——该 DOI **已在 design06 中**（训练数据），用作外部即泄漏 |",
 "| 10.1016/j.jct.2003.11.007 | DMC/DEC + 正十二烷 | 125621 B | 145 | **否**——只有密度、无介电常数 |",
 "| 10.1016/j.jct.2007.05.006 | 四甘醇二甲醚 + DMC/DEC | 180677 B | 200 | **是**（新 DOI、两个新体系、含 ε 与密度、5 个温度） |", "",
 "→ 第一个及时被识破：若把 10.1016/j.jct.2008.02.015 当外部集会使结论虚高（它就在训练面板里）。",
 "→ 可用的 10.1016/j.jct.2007.05.006 的介电常数是在 **Frequency = 1 MHz** 下测的（ThermoML 约束），不是零频——需在结论中标注。", "",
 "**G11 外部评估（2 个新体系 × 5 个温度 = 10 个条件，每条件 10 个混合点；V 由该论文自身密度按 M/ρ 算出）**：", "",
 "| 体系 | T (K) | 观测 mean abs dev | 带符号 dev |", "|---|---|---|---|",
 "| tetraglyme + DMC | 288.15 | 0.3657 | −0.3657 |",
 "| tetraglyme + DMC | 298.15 | 0.3365 | −0.3365 |",
 "| tetraglyme + DMC | 308.15 | 0.3221 | −0.3221 |",
 "| tetraglyme + DMC | 318.15 | 0.2975 | −0.2975 |",
 "| tetraglyme + DMC | 328.15 | 0.2737 | −0.2737 |",
 "| tetraglyme + DEC | 288.15 | 0.3626 | −0.3626 |",
 "| tetraglyme + DEC | 298.15 | 0.3594 | −0.3594 |",
 "| tetraglyme + DEC | 308.15 | 0.3458 | −0.3458 |",
 "| tetraglyme + DEC | 318.15 | 0.3260 | −0.3260 |",
 "| tetraglyme + DEC | 328.15 | 0.3054 | −0.3054 |", "",
 "| 模型（10 条件） | MAE | 偏差 |", "|---|---|---|",
 "| L0a ElasticNet（最佳） | **0.4196** | +0.4086 |",
 "| L0a Huber | 0.4776 | +0.4776 |",
 "| L0b ridge_a1 | 0.4877 | −0.2488 |",
 "| L0a ridge_a1 | 0.4947 | +0.4947 |",
 "| L0b ElasticNet | 0.5484 | −0.5484 |",
 "| L0b Huber | 0.6180 | +0.6180 |",
 "| L0a SVR C=10 | 0.9381 | +0.9381 |",
 "| L0b SVR C=10 | 1.3750 | +1.3750 |",
 "| **基线：零偏差** | **0.3295** | 0 |",
 "| 基线：训练均值 | 1.2136 | — |", "",
 "- → **没有任何冻结模型胜过“零偏差”基线（0.3295）**：观测 mean|dev| 只有 0.27–0.37（全部带符号为负，即 ε 低于体积分数线性参照），而模型预测的是 0.5–1.4 → **在高偏差为主的训练分布下学到的幅度对这类低偏差体系过大**，正是 G06/G07 诊断的“范围压缩/回归均值”在外的体现。",
 "- → 训练均值基线（1.2136）远差于模型 → 模型仍携带**排序信息**，但其**幅度**对这类体系严重失准。",
 "- → 这是比 G04（酮+二醇）更贴近真实电解液化学的外部检验，且结论更不利：在**碳酸酯/甘醇醚**体系上模型输给了最简单的零偏差预测。",
 "- **限制**：该源的 ε 在 1 MHz 下测得（非零频）；三个组分在 design06 中已出现（来自其他对），故这是**新体系**检验而非新组分检验；每条件 9–10 点；外部 V 用该论文自身密度、无单位歧义；n=10 个条件，几百分之几的差异不具统计意义；仍为回顾性（本轮才首次见到该源）。",'''
s = s.replace(tail, new_tail, 1)
old_neg = ' "55. **补全外部溶剂的 RDKit 描述符块后 L0b 结果逐模型改变'
assert old_neg in s
idx = s.index(old_neg); end = s.index('\n', idx)
s = s[:end] + '''
 "56. **三个新碳酸酯/甘醇醚源中只有一个可作外部检验；它给出的结论比 G04 更不利——零偏差基线（0.3295）胜过所有冻结模型（G10+G11）**：10.1016/j.jct.2008.02.015（三甘醇二甲醚+DMC/DEC）**已在 design06 训练集内**，用作外部即泄漏；10.1016/j.jct.2003.11.007（DMC/DEC+十二烷）只有密度、无介电常数；只有 10.1016/j.jct.2007.05.006（四甘醇二甲醚+DMC/DEC，ε 在 **1 MHz** 下测得）可作外部。G11（2 新体系 × 5 温度 = 10 条件）：观测 mean|dev| 0.2737–0.3657（全部带符号为负），最佳模型 L0a ElasticNet MAE 0.4196、L0a Huber 0.4776、L0b ridge 0.4877、L0a ridge 0.4947、L0b ElasticNet 0.5484、L0b Huber 0.6180、L0a SVR 0.9381、L0b SVR 1.3750 → **没有一个胜过零偏差基线 0.3295**；训练均值基线 1.2136 远差于模型 → 模型有排序信息但幅度严重失准（与 G06/G07 的回归均值诊断一致）。限制：1 MHz 而非零频、组分已在 design06（新对非新组分）、n=10、回顾性。",''' + s[end:]
ast.parse(s); B.write_text(s, encoding="utf-8")
print("G10/G11 assets, state, findings section 34 and negative item 56 registered")
