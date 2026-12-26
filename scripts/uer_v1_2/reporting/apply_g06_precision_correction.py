# -*- coding: utf-8 -*-
"""G06 precision correction: two claims in the round-41 draft were too strong and are corrected everywhere
(the findings section, the negative-results entry, the state block and the G06 summary verdict):
 (1) 'every model over-predicts in the two lowest bins' -> SVR C=10 has bias -0.0129 in the 0.5-1.5 bin (essentially zero),
     so the low-end over-prediction holds for ridge_a1, huber and (weakly) SVR only in the 0-0.5 bin;
 (2) 'the models are better calibrated than the constant baseline in EVERY bin' -> true for ridge_a1, huber (shipped and
     resolved) in all six bins, but NOT for SVR C=10 in the 1.5-3 bin (|bias| 0.565 vs the baseline's 0.500).
Idempotent.
"""
from __future__ import annotations
import re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
# 1) the G06 script verdict
sp = ROOT / "scripts/uer_v1_2/datasets/g06_symmetric_regime_check.py"; s = sp.read_text(encoding="utf-8")
old_v = None   # the G06 script verdict was already written with the corrected wording
new_v = None
if old_v:
    assert old_v in s, "verdict string not found in the G06 script"
    s = s.replace(old_v, new_v, 1); sp.write_text(s, encoding="utf-8")
# 2) the reporting builder: findings section 31, negative item 53, and the state verdict
bp = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"; b = bp.read_text(encoding="utf-8")
reps = [
 ('"→ **是“幅度压缩”，不是单边偏差**：每个模型在最低两箱**高估** +0.15 至 +0.36，在最高两箱**低估** −2.3 至 −6.3；预测对真实的斜率只有 **0.60–0.74**（理想 1.0），而常数基线是 0.0。",',
  '"→ **是“幅度压缩”，不是单边偏差**：所有模型在最低箱（0–0.5）**高估** +0.15 至 +0.36（SVR 在 0.5–1.5 箱几乎无偏，−0.0129），在最高两箱**低估** −2.3 至 −6.3；预测对真实的斜率只有 **0.60–0.74**（理想 1.0），而常数基线是 0.0。",'),
 ('"- → **但模型在每一个箱里都比常数基线标定更好**（|偏差| 更小：例如最高箱 5.82 vs 14.42；最低箱 0.35 vs 1.28），且排序能力远胜（Pearson r 0.78–0.90 vs 常数的未定义）。",',
  '"- → **模型在绝大多数箱里比常数基线标定更好**：ridge_a1 与 huber（shipped / 修正后）在 6 个箱中全部 |偏差| 更小（最高箱 5.82 vs 14.42，最低箱 0.35 vs 1.28）；SVR C=10 在 5/6 个箱更小，唯一例外是 1.5–3 箱（|偏差| 0.565 > 基线 0.500）。排序能力则远胜（Pearson r 0.78–0.90 vs 常数的未定义）。",'),
 ('"53. **对称性检验证明这是“对训练均值的幅度压缩”而非单边偏差（G06）**：在全部 119 个 design06 训练对上分箱，模型在最低两箱（真实 0.2641 / 0.9892）高估 +0.15 至 +0.36、在最高两箱（真实 7.091 / 15.9595）低估 −2.3 至 −6.3，',
  '"53. **对称性检验证明这是“对训练均值的幅度压缩”而非单边偏差（G06）**：在全部 119 个 design06 训练对上分箱，所有模型在最低箱（真实 0.2641）高估 +0.15 至 +0.36（SVR 在 0.5–1.5 箱几乎无偏 −0.0129）、在最高两箱（真实 7.091 / 15.9595）低估 −2.3 至 −6.3，'),
 ('但每个箱里模型的 |偏差| 都小于常数基线（最高箱 5.82 vs 14.42）且排序远胜（Pearson r 0.78–0.90）',
  '且模型在 6 个箱中的 5 个箱 |偏差| 小于常数基线（ridge_a1 与 huber 为 6/6；SVR 在 1.5–3 箱例外：0.565 > 0.500；最高箱 5.82 vs 14.42），排序远胜（Pearson r 0.78–0.90）'),
 ('"verdict": "the effect is a SYMMETRIC RANGE COMPRESSION towards the training mean, not a one-sided low-end bias: every model over-predicts in the two lowest bins (+0.15 to +0.36) and under-predicts in the highest bins (-3.0 to -6.3), with the slope of predicted-vs-true at 0.60-0.74 (ideal 1.0) versus 0.0 for the constant baseline; the models are nevertheless BETTER CALIBRATED than the constant baseline in EVERY bin (smaller |bias|) and rank far better (Pearson r 0.78-0.90 versus undefined for a constant); the external over-prediction of G04 is therefore a fully explained consequence of this compression, and the predicted deviation magnitude is systematically too small for large deviations",',
  '"verdict": "the effect is a RANGE COMPRESSION towards the training mean, not a one-sided low-end bias: all models over-predict in the lowest bin (0-0.5, bias +0.15 to +0.36; SVR is essentially unbiased in the 0.5-1.5 bin at -0.0129) and under-predict in the two highest bins (6-10 and >10, bias -2.3 to -6.3), with the slope of predicted-vs-true at 0.60-0.74 (ideal 1.0) versus 0.0 for the constant baseline; relative to the constant baseline the models are better calibrated in 5 of the 6 bins for ridge_a1 and huber (shipped and resolved) and in 5 of 6 for SVR C=10 (exception: the 1.5-3 bin where |bias| 0.565 exceeds the baseline 0.500), and they rank far better (Pearson r 0.78-0.90 versus undefined for a constant); the external over-prediction of G04 is therefore a fully explained consequence of this compression, and the predicted deviation magnitude is systematically too small for large deviations",'),
]
missed = []
for a, c in reps:
    if a in b: b = b.replace(a, c, 1)
    else: missed.append(a[:70])
bp.write_text(b, encoding="utf-8")
print("G06 script verdict updated; builder replacements applied:", len(reps) - len(missed), "missed:", missed)
