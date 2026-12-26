# -*- coding: utf-8 -*-
"""Register G12 (low-deviation regime + G11 recalibration) in the reporting builder (idempotent)."""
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
 ("outputs/uer_v1_2/external/G12_LOW_DEVIATION_REGIME.json", "G12 low-deviation regime + G11 recalibration summary JSON", "g12_low_deviation_regime.py"),
 ("outputs/uer_v1_2/external/G12_G11_RECALIBRATED.csv", "G12 recalibrated G11 predictions (raw/linear/isotonic per model)", "g12_low_deviation_regime.py"),
]:
    if f'"{rel}"' in s: continue
    aid = "V12-" + Path(rel).stem.upper().replace("_", "-")
    add += f'reg("{aid}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add: s = s.replace(anchor, add + anchor, 1)
STATE_ANCHOR = '"G10_carbonate_sources": {"sources":'
STATE = '''"G12_low_deviation_regime": {"question": "is the G11 failure a prediction-range floor, or the same low-deviation over-prediction seen out-of-fold on design06? And does design06-fitted recalibration rescue G11?",
                                                                                     "low_deviation_oof_bias": {"L0a|ridge_a1": 0.404, "L0b|ridge_a1": 0.348, "L0a|elasticnet_a0.03": 0.417, "L0b|elasticnet_a0.03": 0.402, "L0a|huber": 0.48, "L0b|huber": 0.337, "L0a|svr_C10": 0.35, "L0b|svr_C10": 0.485},
                                                                                     "high_deviation_oof_bias": {"L0a|ridge_a1": -1.527, "L0b|ridge_a1": -1.373, "L0a|huber": -1.962, "L0b|svr_C10": -1.905},
                                                                                     "design06_share_true_below_0.37": 0.2353, "zero_deviation_baseline_mae": 0.3295,
                                                                                     "g11_recalibration_mae": {"L0a|elasticnet_a0.03": {"raw": 0.4196, "linear": 0.5553, "isotonic": 0.4712}, "L0a|huber": {"raw": 0.4776, "linear": 0.5446, "isotonic": 0.5124}, "L0a|ridge_a1": {"raw": 0.4947, "linear": 0.656, "isotonic": 0.5364}, "L0a|svr_C10": {"raw": 0.9381, "linear": 1.4072, "isotonic": 0.9229},
                                                                                                               "L0b|elasticnet_a0.03": {"raw": 0.5484, "linear": 0.4146, "isotonic": 0.3422}, "L0b|huber": {"raw": 0.618, "linear": 0.8864, "isotonic": 0.4656}, "L0b|ridge_a1": {"raw": 0.4877, "linear": 0.459, "isotonic": 0.3641}, "L0b|svr_C10": {"raw": 1.375, "linear": 1.6511, "isotonic": 1.1118}},
                                                                                     "models_beating_zero_after_recalibration": {},
                                                                                     "verdict": "the G11 failure is NOT a hard prediction-range floor (out-of-fold predictions of the same models reach near zero or negative) but the SAME low-deviation over-prediction seen out-of-fold on design06: for pairs with true mean|dev| < 0.5 the models predict about 0.60-0.74 (bias +0.34 to +0.48) and for true >= 1.5 they under-predict (bias -1.4 to -2.2); 23.5% of design06 targets are below 0.37. Applying design06-fitted recalibrators to G11 still does NOT beat the zero-deviation baseline (0.3295) for any model/recalibration combination, although isotonic recalibration brings the best L0b models close: L0b ElasticNet 0.5484 -> 0.3422 (4% above zero), L0b ridge 0.4877 -> 0.3641, L0b huber 0.6180 -> 0.4656, L0b SVR 1.3750 -> 1.1118; for the L0a models isotonic is neutral-to-worse; linear recalibration improves two L0b models (elasticnet 0.5484 -> 0.4146, ridge 0.4877 -> 0.4590) but worsens every L0a model and the other two L0b models",
                                                                                     "new_core_hours": 0.0},
'''
assert STATE_ANCHOR in s
s = s.replace(STATE_ANCHOR, STATE + STATE_ANCHOR, 1)
tail = ''' "- **限制**：该源的 ε 在 1 MHz 下测得（非零频）；'''
assert tail in s
new_tail = ''' "- **限制**：该源的 ε 在 1 MHz 下测得（非零频）；'''
# append findings section 35 after section 34's final limitation bullet
sec34_end = ''' "- **限制**：该源的 ε 在 1 MHz 下测得（非零频）；三个组分在 design06 中已出现（来自其他对），故这是**新体系**检验而非新组分检验；每条件 9–10 点；外部 V 用该论文自身密度、无单位歧义；n=10 个条件，几百分之几的差异不具统计意义；仍为回顾性（本轮才首次见到该源）。",'''
assert sec34_end in s
sec35 = sec34_end + '''
 "",
 "## 35. G12：G11 的失败是“低偏差区间的高估”——不是预测范围的地板；再标定也救不了碳酸酯体系", "",
 "**(a) 不是硬地板**：同一批模型在 design06 上的**外折**预测可低至 −1.4 到 −0.07（并非被截在 0.5），但在真实偏差 < 0.5 的区间（n=44）平均预测为 0.60–0.74，**高估 +0.34 至 +0.48**；在真实偏差 ≥ 1.5 的区间（n=32）平均预测偏低，**低估 −1.37 至 −2.23**。design06 的目标值中有 **23.5%** 低于 0.37（G11 的真值区间）。→ G11 的失败正是这个**低偏差区间高估**的再现，不是范围限制。",
 "**(b) 在 G11 上做再标定**（用 G07 外折预测拟合的线性/保序再标定器，应用到 G11 的预测）：", "",
 "| 模型 | 原始 MAE | 线性再标定 | 保序再标定 |", "|---|---|---|---|",
 "| L0a ElasticNet | **0.4196** | 0.5553 | 0.4712 |",
 "| L0a Huber | 0.4776 | 0.5446 | 0.5124 |",
 "| L0a ridge_a1 | 0.4947 | 0.6560 | 0.5364 |",
 "| L0a SVR C=10 | 0.9381 | 1.4072 | 0.9229 |",
 "| L0b ridge_a1 | 0.4877 | 0.4590 | **0.3641** |",
 "| L0b ElasticNet | 0.5484 | 0.4146 | **0.3422** |",
 "| L0b Huber | 0.6180 | 0.8864 | 0.4656 |",
 "| L0b SVR C=10 | 1.3750 | 1.6511 | 1.1118 |", "",
 "- → **没有任何模型/再标定组合能击败零偏差基线（0.3295）**，但保序再标定让 **L0b 模型大幅改善**（ElasticNet 0.5484→0.3422，只比零偏差基线高 4%；ridge 0.4877→0.3641；huber 0.6180→0.4656；SVR 1.3750→1.1118）；对 L0a 模型保序中性偏负。线性再标定只对两个 L0b 模型（elasticnet 0.5484→0.4146、ridge 0.4877→0.4590）有改善，对全部 L0a 模型与另两个 L0b 模型更差。",
 "- **诚实结论**：事后校准**不能**把碳酸酯/甘醇醚体系的外部预测拉到零偏差基线以下，但**保序再标定显著收窄了 L0b 的差距**（从 0.55 到 0.34）——这**不是**通用解，却提示 L0b 的幅度误差至少部分是可校准的；外部仅 10 条件，不能就此下结论。",'''
s = s.replace(sec34_end, sec35, 1)
old_neg = ' "56. **三个新碳酸酯/甘醇醚源中只有一个可作外部检验；它给出的结论比 G04 更不利——零偏差基线（0.3295）胜过所有冻结模型（G10+G11）**'
assert old_neg in s
idx = s.index(old_neg); end = s.index('\n', idx)
s = s[:end] + '''
 "57. **G11 的失败是低偏差区间高估的再现（非预测范围地板）；保序再标定让 L0b 接近但仍未击败零偏差基线（G12）**：out-of-fold 预测可低至 −1.4 至 −0.07（无硬地板），但真实偏差 <0.5 的区间（n=44）平均预测 0.60–0.74（高估 +0.34 至 +0.48），真实 ≥1.5 的区间（n=32）低估 −1.37 至 −2.23；design06 目标值中 23.5% 低于 0.37。用 G07 外折预测拟合的再标定器应用到 G11：**没有任何模型/再标定组合击败零偏差基线 0.3295**，但保序再标定让 L0b 大幅改善（ElasticNet 0.5484→0.3422，仅高 4%；ridge 0.4877→0.3641；huber 0.6180→0.4656；SVR 1.3750→1.1118），对 L0a 中性偏负；线性只改善两个 L0b 模型、全部 L0a 更差；外部 n=10 条件、回顾性。",''' + s[end:]
ast.parse(s); B.write_text(s, encoding="utf-8")
print("G12 registered")
