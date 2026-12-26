# -*- coding: utf-8 -*-
"""Rewrite the two hand-written narrative documents (14_FINAL_REPORT.md, 11_SCIENTIFIC_CONCLUSIONS.md) so that every
unit-scale-affected claim carries the shipped / unit-corrected pair, and add an explicit correction annex.
Idempotent: the script removes a previously inserted annex/marker before re-inserting.
Zero new compute.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "docs/uer_v1_2"
ledger = json.loads((ROOT / "outputs/uer_v1_2/q4/UNIT_ARTEFACT_CONSOLIDATED.json").read_text(encoding="utf-8"))
h = ledger["headline"]; inv = ledger["unit_invariant"]
ANNEX = f"""
---

## 附录 U（单位尺度更正，Round 29–35）

**背景**：design06 的纯组分摩尔体积 V_a/V_b 在不同论文之间混用了两种尺度（L/mol 与 cm³/mol；150 个（论文 × 组分）记录中 45 个在 cm³/mol 尺度，74 个溶剂中 19 个在不同论文里带有两种尺度）。该问题继承自上游数据摄入（design06 逐行复制 design04/design05 的体积列），并非 v1.2 引入。

**判定**：用 **InChIKey 键控的结构推导摩尔质量**（RDKit MolWt，来自仓库 identity master + E07 的 PubChem 缓存）判定每条记录的单位分支（ρ·V 对 L/mol、ρ·V/1000 对 cm³/mol）。171 条记录全部有参照，**模糊 0 条**（相对误差 >5%），所选分支的相对误差中位数 **2.9×10⁻⁴**。

**影响台账**（`outputs/uer_v1_2/q4/UNIT_ARTEFACT_CONSOLIDATED.csv`，{ledger['counts']['rows_total']} 行；其中 {ledger['counts']['rows_with_numeric_pair']} 行有数值配对、**{ledger['counts']['rows_changed']} 行变化、{ledger['counts']['rows_with_sign_flip']} 行符号翻转**）：

| 条目 | 原值 | 单位修正后 |
|---|---|---|
| L0b−L0a R² 差距（Ridge） | {h['L0b_minus_L0a_gap_Ridge'][0]} | **{h['L0b_minus_L0a_gap_Ridge'][1]}** |
| L0b−L0a R² 差距（ElasticNet） | {h['L0b_minus_L0a_gap_EN'][0]} | **{h['L0b_minus_L0a_gap_EN'][1]}** |
| L0b−L0a R² 差距（Huber） | {h['L0b_minus_L0a_gap_Huber'][0]} | **{h['L0b_minus_L0a_gap_Huber'][1]}**（符号翻转） |
| L0b Huber 嵌套 CV R² | {h['L0b_huber_nested'][0]} | {h['L0b_huber_nested'][1]} |
| L0a Huber 嵌套 CV R² | {h['L0a_huber_nested'][0]} | **{h['L0a_huber_nested'][1]}**（成为最佳嵌套模型） |
| L0b LOFO（ridge）相对 MAE 改善 | {h['L0b_LOFO_ridge'][0]} | **{h['L0b_LOFO_ridge'][1]}**（崩溃更严重） |
| L0b 去 formamide（ridge） | {h['L0b_remove_formamide_ridge'][0]} | **{h['L0b_remove_formamide_ridge'][1]}**（跌破 10%） |
| 摩尔体积块高于置换 p95？ | 否 | **是** |
| GATE-4 的 C4（L0b ridge） | 通过 | **不通过** |

**单位无关（结论不变）**：{'；'.join(inv)}。

**必须重述的结论**：特征集优劣（L0b vs L0a）、模型优劣（Huber 在 L0a 还是 L0b）、鲁棒性四连击（LOFO / 去 formamide）、CI 排除集合、GATE-4 的 C4。

**未闭合**：B005 —— 仓库内没有可用的逐组分独立参照（design04 源表的 `mw1/mw2` 在 2788 行中有 1264 行（45%）与 `ik_a/ik_b` **互换**，不能充当参照），真正核对**原始论文写明的摩尔体积**属外部工作。**因此所有“单位修正后”数字是候选而非定稿。**
"""
def clean(text: str) -> str:
    # remove ONLY this script's own annex (from its heading up to the next annex/end of file), never truncate later annexes
    marker = "\n---\n\n## 附录 U（单位尺度更正，Round 29–35）"
    i = text.find(marker)
    if i >= 0:
        nxt = text.find("\n---\n\n## 附录 ", i + len(marker))
        if nxt >= 0:
            text = text[:i] + text[nxt:]
        else:
            text = text[:i] + "\n"
    text = text.replace(" 〔单位修正：见附录 U〕", "")
    text = re.sub(r"\s*〔单位修正：见附录 U〕", "", text)
    return text
def annotate(text: str, pairs) -> str:
    """pairs: list of (needle, replacement) applied once each."""
    for old, new in pairs:
        if old in text and new not in text:
            text = text.replace(old, new, 1)
    return text
REPORT = DOC / "14_FINAL_REPORT.md"; CONCL = DOC / "11_SCIENTIFIC_CONCLUSIONS.md"
r = clean(REPORT.read_text(encoding="utf-8"))
r = annotate(r, [
 ("graph5 下 L0b ElasticNet R² 0.4890 / MAE 1.1597；",
  "graph5 下 L0b ElasticNet R² 0.4890 / MAE 1.1597（**单位修正后 0.4553 / 1.1522**）；"),
 ("仅 Huber 保持 L0b R² 0.4775；",
  "仅 Huber 保持 L0b R² 0.4775（**单位修正后 L0b Huber 0.4010、L0a Huber 0.3920 反而最佳**）；"),
 ("结构-only 最佳 graph5 R² 0.1677（RDKit-desc ET）、LOSO 0.5359（Morgan Ridge α=10），仍低于 L0b（0.4890/0.6380）。",
  "结构-only 最佳 graph5 R² 0.1677（RDKit-desc ET）、LOSO 0.5359（Morgan Ridge α=10），仍低于 L0b（0.4890/0.6380；单位修正后 0.4553/0.6380）。"),
 ("- E10：LOCO（34 分量）L0b 线性稳健（R² 0.49–0.51）；LOFO/留层塌缩（−1.6 至 −8.6）；去掉 4 对 formamide 后 L0b ridge 0.4793→0.1768、EN 0.4890→0.1795；去掉最大残差分量（8 对）→0.1631/0.0718；L0a 与 SVR 退化较小。",
  "- E10：LOCO（34 分量）L0b 线性稳健（R² 0.49–0.51）；LOFO/留层塌缩（−1.6 至 −8.6）；去掉 4 对 formamide 后 L0b ridge 0.4793→0.1768、EN 0.4890→0.1795；去掉最大残差分量（8 对）→0.1631/0.0718；L0a 与 SVR 退化较小。**单位修正后方向相反**：L0a 的 LOFO 失败部分消失（ridge −0.0128→+0.1065），而 L0b 的 LOFO 崩溃更严重（ridge −1.7113→−2.0586、huber −1.1978→−2.0965），且 L0b 的“去 formamide”优势跌破 10%（ridge 0.0996→0.0282）。"),
 ("L0b 线性/稀疏模型 R² 0.46–0.49（先验固定超参）。",
  "L0b 线性/稀疏模型 R² 0.46–0.49（先验固定超参；**单位修正后 0.38–0.46，且与 L0a 的差距缩小到 0.04–0.09，Huber 甚至翻转**）。"),
 ("该优势对**嵌套超参选择**（L0b ridge/EN 降到 0.30/0.32，仅 Huber 保持 0.4775）、",
  "该优势对**嵌套超参选择**（L0b ridge/EN 降到 0.30/0.32，仅 Huber 保持 0.4775；**单位修正后 L0b Huber 降到 0.4010**）、"),
 ("6. 结构-only 表示在完整 119 对上未超过 L0b；",
  "6. 结构-only 表示在完整 119 对上未超过 L0b（**单位修正后 L0b 0.4553，仍高于 L0a 0.3702**）；"),
 ("- **BLOCKERS**：B001（外部数据集不足，部分由 G01 新源缓解但仅 1 个新 DOI）；",
  "- **BLOCKERS**：B005（摩尔体积跨论文尺度混用：仓库内无可用逐组分独立参照，需回到原始论文核对；所有“单位修正后”数字为候选）；B001（外部数据集不足，部分由 G01 新源缓解但仅 1 个新 DOI）；"),
])
REPORT.write_text(r.rstrip() + "\n" + ANNEX, encoding="utf-8")
c = clean(CONCL.read_text(encoding="utf-8"))
c = annotate(c, [
 ("- graph5 折、固定超参：线性/稀疏最佳（L0b ElasticNet R² 0.4890/MAE 1.1597；L0a Huber MAE 1.0559）；核/树/样条弱（R² ≤ 0.16，除 poly2 0.41）。",
  "- graph5 折、固定超参：线性/稀疏最佳（L0b ElasticNet R² 0.4890/MAE 1.1597；L0a Huber MAE 1.0559）；核/树/样条弱（R² ≤ 0.16，除 poly2 0.41）。**单位修正后**：L0b ElasticNet 0.4553/1.1522、L0a Huber R² 0.3914、Huber MAE 1.0672。"),
 ("**Huber 保持最佳（L0a 0.3212/1.0548；L0b 0.4775/1.0651）**。",
  "**Huber 保持最佳（L0a 0.3212/1.0548；L0b 0.4775/1.0651）**。**单位修正后**：L0b Huber 0.4010/1.1405，L0a Huber 0.3920/1.0646 → 最佳嵌套模型变为 L0a Huber。"),
 ("L0b 高 R² 依赖少数高偏差对，不满足 GATE-4 的\"去掉关键单一组分不得决定性反转\"**。",
  "L0b 高 R² 依赖少数高偏差对，不满足 GATE-4 的\"去掉关键单一组分不得决定性反转\"**。**单位修正后**：L0a 的 LOFO 失败转为正（ridge −0.0128→+0.1065），L0b 的 LOFO 崩溃更严重（ridge −1.7113→−2.0586），且 L0b 去 formamide 优势 0.0996→0.0282（跌破 10%）→ C4 对 L0b 在修正后仍失败。"),
])
CONCL.write_text(c.rstrip() + "\n" + ANNEX, encoding="utf-8")
print("rewrote 14_FINAL_REPORT.md and 11_SCIENTIFIC_CONCLUSIONS.md with the unit-correction annex")
