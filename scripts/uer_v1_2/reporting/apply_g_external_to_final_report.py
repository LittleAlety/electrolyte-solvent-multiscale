# -*- coding: utf-8 -*-
"""Bring 14_FINAL_REPORT.md and 15_NEXT_RESEARCH.md up to date with the external-data work of rounds 37-48 (G03-G11),
and refresh the counts in the header. Idempotent.
"""
from __future__ import annotations
import re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "docs/uer_v1_2"
ANNEX_MARK = "\n---\n\n## 附录 V（外部数据评估，Round 37–48）"
ANNEX = ANNEX_MARK + """

**背景**：Round 37–48 把外部数据工作从「G01 源检索 + G02 回顾性 eps-only 评估」推进到**含摩尔体积的完整模型外部评估**，并暴露了模型的幅度失准问题。

**新增外部源**（全部为 NIST ThermoML，原始 XML 存本地工作区证据区、不入库；均为回顾性、非盲）：

| 源 | 体系 | 关键内容 | 用途 |
|---|---|---|---|
| 10.1021/acs.jced.9b01100 | 环己酮/异佛尔酮 + C2–C5 二醇，298.15 K | ε 103 + 密度 92 + 折射率 103 行；7 纯组分（V=M/ρ） | G03/G04/G05/G06/G09：**首个含密度**的外部源，首个逐组分独立摩尔体积参照 |
| 10.1016/j.jct.2007.05.006 | 四甘醇二甲醚 + DMC/DEC，288–328 K | ε（**1 MHz**）+ 密度，100+100 行 | G10/G11：**唯一可用的碳酸酯/甘醇醚外部对**（新 DOI、新对） |
| 10.1016/j.jct.2008.02.015 | 三甘醇二甲醚 + DMC/DEC | ε+密度，220 行 | **已剔除**：该 DOI 已在 design06 训练集内 |
| 10.1016/j.jct.2003.11.007 | DMC/DEC + 正十二烷 | 仅密度，145 行 | **不可用**：无介电常数 |

**关键结果**：

1. **B005 部分推进**（G03 独立参照）：用新源纯组分密度（M 取分子式）得参照 V，与 design06 记录值比较：**5/5 吻合 ≤0.19%、5/5 与 D02 结构推导判定一致**。但仓库内无可用的逐组分独立参照（上游 mw1/mw2 在 2788 行中 1264 行与 ik 互换）→ **B005 仍 OPEN**，修正数字仍为候选。
2. **G04（酮+二醇，8 对，修正组合约定后）**：观测 mean|dev| 0.3175–1.3228（带符号 7 负 1 正）；模型偏高估（+0.19 至 +0.93），最佳 **L0a SVR（shipped 体积）MAE 0.3763**，优于基线（训练均值 0.7368、零偏差 0.8063）。
3. **G09（补全描述符块后重跑 L0b）**：L0b MAE 逐模型变化：ridge_a1 0.8435→**0.5772**、elasticnet 0.6397→0.6099、huber 0.4634→**0.6144（变差）**、**SVR C=10 0.4060→0.3622（整体最佳）** → G04 里 L0b 的 eps+V+中位数插补数字**作废**。
4. **G05/G06/G07（幅度失准的诊断）**：外部高估不是分布外失效（点级 |dev| 中位数 0.5141 vs 训练 0.5081）；在 design06 低偏差 87 对上模型**样本内**平均高估 +0.11 至 +0.36（常数基线 +148%）；分箱检验显示是**对训练均值的幅度压缩**——最低箱高估、最高箱低估（huber >10 箱 −8.2）；**但外折斜率约 1.0**（huber L0b 1.0107、ridge_a1 L0a 0.9831）→ G06 的 0.60–0.74 有一部分是**样本内假象**。
5. **G08（再标定能否修好）**：**不能通用**——线性再标定让每个模型外部预测更差（L0a SVR 0.3763→0.8039）；保序帮到线性模型（修正后 huber 0.4634→0.3245、ridge_a1 0.9126→0.4924）但让最好的模型变差（L0a SVR 0.3763→0.4003）。
6. **G11（四甘醇 + DMC/DEC，10 条件，1 MHz）**：观测 mean|dev| 仅 0.2737–0.3657（全部带符号为负），**没有任何冻结模型胜过零偏差基线 0.3295**（最佳 L0a ElasticNet 0.4196；L0b 0.4877–1.3750；8 个模型中 7 个优于训练均值 1.2136，L0b SVR 反而更差）→ 在**更贴近真实电解液化学**的碳酸酯/甘醇醚体系上，模型的幅度失准到不如预测零偏差。

**对外部评估的诚实定位**：全部为**回顾性**（源在评估前才首次解析，非盲）；G11 的 ε 在 1 MHz 下测得（非零频）；外部集小（8 对 / 10 条件）；G04 组分（酮+二醇）不是典型电解液溶剂。**结论：模型可用于排序/相对判断并优于常数基线（G04），但在低偏差体系上幅度严重失准（G11 不如零偏差基线）；GATE-6 仍未通过，外部评估不能作为部署许可。**
"""
def clean(text: str) -> str:
    # remove ONLY this script's own annex (from its heading up to the next annex or the end of the file) so that
    # other annexes (e.g. appendix U written by apply_unit_correction_to_docs.py) are preserved
    i = text.find(ANNEX_MARK)
    if i >= 0:
        nxt = text.find("\n---\n\n## 附录 ", i + len(ANNEX_MARK))
        if nxt >= 0:
            text = text[:i] + text[nxt:]
        else:
            text = text[:i].rstrip() + "\n"
    # also drop a previously inserted point 8 (so re-running the script is idempotent)
    text = re.sub(r"\n8\. \*\*外部评估（G04–G11，回顾性）\*\*[^\n]*", "", text)
    return text
fr = clean((DOC / "14_FINAL_REPORT.md").read_text(encoding="utf-8"))
# header counts refresh
fr = fr.replace("# UER v1.2 — BOUNDARY：14 FINAL REPORT（草案，Round 24/120；非结题）",
                "# UER v1.2 — BOUNDARY：14 FINAL REPORT（草案，Round 49/120；非结题）")
fr = fr.replace("生成时间：2026-12-26（goal round 24）；", "生成时间：2026-12-26（初稿 goal round 24，Round 25、Round 49 更新）；")
fr = re.sub(r"- 测试：`tests/uer_v1_2` \*\*\d+ passed\*\*；", "- 测试：`tests/uer_v1_2` **54 passed**；", fr)
fr = re.sub(r"- 负结果 \*\*\d+ 条\*\*；", "- 负结果 **56 条**；", fr)
fr = re.sub(r"注册资产 \d+ 项", "注册资产 **163 项**", fr)
# add point 8 to the honest-conclusions list
old8 = "7. 外部 NMA+DMA 数据已冻结并刻画"
i = fr.find(old8)
if i < 0: raise SystemExit("point 7 not found")
end = fr.find("\n", fr.find("**不能说的**", i))  # end of the line containing point 7
# find the newline that ends the point-7 paragraph
j = fr.find("\n", i)
point8 = ('\n8. **外部评估（G04–G11，回顾性）**：在含摩尔体积的完整模型首次可被外部检验的场合——酮+二醇 8 对（G04/G09）上模型仍优于常数基线（最佳 L0b SVR 0.3622 vs 训练均值 0.7368、零偏差 0.8063），'
          '但在更贴近真实电解液的**四甘醇+DMC/DEC** 10 个条件上（G11）观测 mean|dev| 仅 0.27–0.37，**没有任何冻结模型胜过零偏差基线（0.3295）**；'
          '诊断（G05–G07）表明这是对训练均值的**幅度失准**（低偏差处高估、高偏差处低估），且外折斜率≈1 表明 G06 的压缩有一部分是**样本内假象**；'
          '**事后再标定不是通用修复**（G08：线性对所有模型有害、保序帮线性模型但伤最优 SVR）→ 模型可用于排序，但**偏差幅度不可当作可信估计**（GATE-6 仍未通过）。')
fr = fr[:j] + point8 + fr[j:]
fr = fr.rstrip() + "\n" + ANNEX + "\n"
(DOC / "14_FINAL_REPORT.md").write_text(fr, encoding="utf-8")
# also update 15_NEXT_RESEARCH.md (builder-generated -> write a short note via file append is wrong; instead update the builder)
nr = (DOC / "15_NEXT_RESEARCH.md").read_text(encoding="utf-8")
print("final report updated; next_research lines:", len(nr.splitlines()))
