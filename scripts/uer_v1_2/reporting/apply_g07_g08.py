# -*- coding: utf-8 -*-
"""Register the G07 / G08 assets and state blocks in the reporting builder (idempotent)."""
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
 ("outputs/uer_v1_2/q4/G07_RECALIBRATION_CV.csv", "G07 out-of-fold recalibration CV (identity / linear / isotonic per pair and fold)", "g07_recalibration_cv.py"),
 ("outputs/uer_v1_2/q4/G07_RECALIBRATION_CV.json", "G07 recalibration CV summary (MAE, slopes, out-of-fold bins)", "g07_recalibration_cv.py"),
 ("outputs/uer_v1_2/external/G08_EXTERNAL_RECALIBRATED.csv", "G08 external predictions with and without recalibration", "g08_external_recalibrated.py"),
 ("outputs/uer_v1_2/external/G08_EXTERNAL_RECALIBRATED.json", "G08 external recalibration summary JSON", "g08_external_recalibrated.py"),
]:
    if f'"{rel}"' in s: continue
    aid = "V12-" + Path(rel).stem.upper().replace("_", "-")
    add += f'reg("{aid}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add: s = s.replace(anchor, add + anchor, 1)
STATE_ANCHOR = '"G06_symmetric_regime": {"question": "is the low-end over-prediction one-sided, or is the whole range compressed towards the training mean?",'
assert STATE_ANCHOR in s, "state anchor not found"
STATE = '''"G07_recalibration": {"question": "can a post-hoc recalibration repair the G06 compression without destroying the ranking?",
                                                                                     "design": {"outer": "frozen design06 graph5 folds (grouped by component), 5 folds", "recalibrators": ["identity", "linear", "isotonic"],
                                                                                                "leakage_control": "the recalibrator is fitted on the TRAINING fold predictions only", "pairs": 119},
                                                                                     "out_of_fold_slope_identity": {"shipped|L0b|huber": 1.0107, "shipped|L0a|ridge_a1": 0.9831, "shipped|L0a|svr_C10": 1.3536, "resolved|L0b|huber": 0.9668},
                                                                                     "out_of_fold_pearson": {"shipped|L0b|huber": 0.6842, "shipped|L0a|ridge_a1": 0.5564, "shipped|L0a|svr_C10": 0.3799, "resolved|L0b|huber": 0.6274},
                                                                                     "recalibration_mae": {"shipped|L0b|huber": {"identity": 1.0828, "linear": 1.0923, "isotonic": 0.9948, "baseline": 1.3651},
                                                                                                            "shipped|L0a|ridge_a1": {"identity": 1.2707, "linear": 1.278, "isotonic": 1.1069, "baseline": 1.3651}},
                                                                                     "finding": "OUT-OF-FOLD the slope of predicted-vs-true is about 1.0 (huber L0b shipped 1.0107, ridge_a1 L0a 0.9831, huber L0b corrected 0.9668) instead of the 0.60-0.74 measured in-sample in G06 -> part of the apparent compression was an IN-SAMPLE artifact; the low-end over-prediction nevertheless SURVIVES out-of-fold (bias +0.17 to +0.40 in the two lowest bins) and the high-end under-prediction gets worse (bias -8.2 for huber in the >10 bin); isotonic recalibration lowers the out-of-fold MAE (huber L0b 1.0828 -> 0.9948, ridge_a1 1.2707 -> 1.1069) while linear recalibration does not (1.0923 / 1.278)",
                                                                                     "new_core_hours": 0.0},
"G08_external_recalibrated": {"question": "does the recalibration that helps out-of-fold also improve the EXTERNAL (G04) predictions?",
                                                                                                      "procedure": "recalibrator fitted on OUT-OF-FOLD design06 predictions (no leakage), applied to the external predictions of the full-panel model",
                                                                                                      "external_mae": {"shipped|L0a|svr_C10": {"raw": 0.3763, "linear": 0.8039, "isotonic": 0.4003, "baseline_const": 0.7368},
                                                                                                                       "shipped|L0b|huber": {"raw": 0.6155, "linear": 0.7793, "isotonic": 0.6146, "baseline_const": 0.7368},
                                                                                                                       "resolved|L0b|huber": {"raw": 0.4634, "linear": 0.6329, "isotonic": 0.3245, "baseline_const": 0.7368},
                                                                                                                       "shipped|L0a|ridge_a1": {"raw": 0.9126, "linear": 1.0552, "isotonic": 0.4924, "baseline_const": 0.7368}},
                                                                                                      "verdict": "the recalibration does NOT transfer cleanly: linear recalibration makes the external predictions clearly WORSE for every model (L0a SVR 0.3763 -> 0.8039) because the out-of-fold slope is ~1 and the linear map therefore amplifies the low-end over-prediction; isotonic recalibration HELPS the linear models (huber L0b corrected 0.4634 -> 0.3245, ridge_a1 0.9126 -> 0.4924) and is neutral for huber L0b shipped (0.6155 -> 0.6146) but HURTS the best model (L0a SVR 0.3763 -> 0.4003) -> no recalibration improves every model, and with 8 external pairs the differences of a few hundredths are not significant; the honest conclusion is that post-hoc recalibration is NOT a general fix for the magnitude problem",
                                                                                                      "new_core_hours": 0.0},
'''
s = s.replace(STATE_ANCHOR, STATE + STATE_ANCHOR, 1)
ast.parse(s); B.write_text(s, encoding="utf-8")
print("G07/G08 assets and state registered")
