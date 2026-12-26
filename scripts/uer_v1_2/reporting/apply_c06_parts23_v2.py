# -*- coding: utf-8 -*-
"""Append C06 parts 2-3 findings (section 38) and negative item 60 to the reporting builder, plus ledger/state updates.
All string lines are emitted with json.dumps so quoting can never be mangled."""
from __future__ import annotations
import ast, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
B = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"
s = B.read_text(encoding="utf-8")

def emit(lines):
    return "\n".join(json.dumps(l, ensure_ascii=False) + "," for l in lines)

# ---- 1) findings section 38 (append after section 37's last bullet) ----
if "## 38. C06 后半" not in s:
    anchor = ' "- **C05 完成**（DONE）：v1.1 遗留的 CN=2 与 n=1 的 wB97X NDO 缺口已补齐。",'
    assert anchor in s, "section 37 tail anchor missing"
    sec = [
        "",
        "## 38. C06 后半（WHU-HPC 5407055 / 5407123 / 5407234）：**SCF 稳定性查出 trans 自由基不稳定；加弥散基组让 DME CN=4 垂直附着的「不束缚」结论翻转**",
        "",
        "**(a) SCF 稳定性（StabPerform，wB97X-D4/def2-TZVP）**：", "",
        "| 物种 | 最低稳定性本征值 | 判定 |", "|---|---|---|",
        "| trans 阳离子 | +0.2176 | **稳定** |",
        "| cis 阳离子 | +0.2176 | **稳定** |",
        "| cis 自由基 | +0.0154 | **稳定** |",
        "| **trans 自由基** | 连续 5 次均为负 | **不稳定（ORCA 中止）** |", "",
        "→ trans EC2 自由基的 UKS 波函数在冻结几何上**不是极小点**（5/5 次重优化仍判不稳定后中止）→ **C02 的 trans EA_vert = 1.01933 eV 建立在非稳定 UKS 参考之上**，应视为暂定值。", "",
        "**(b) 替代根（ROKS）**：trans ROKS −692.817019351269 vs UKS −692.817053198238 Eh（高 0.92 meV）；cis ROKS −692.818309191320 vs −692.818335040122（高 0.70 meV）→ **自旋限制解并不更低**，trans 的不稳定指向**破对称（自旋极化）解**而非 ROKS。", "",
        "**(c) 电子束缚的基组敏感性（DME n=2 CN=4，def2-TZVP → def2-TZVPD）**：", "",
        "| 态 | def2-TZVP E(rad)−E(cat) | def2-TZVPD | 基组位移 | 结论变化 |", "|---|---|---|---|---|",
        "| CN=4 relaxed | −0.90401 eV | −0.99475 eV | −0.09074 eV | 仍束缚 |",
        "| CN=4 **vertical** | **+0.04079 eV（不束缚）** | **−0.87961 eV（束缚）** | **−0.9204 eV** | **符号翻转：不束缚 → 束缚** |", "",
        "→ **直接挑战已发表结论**：v1.1/C02 的「DME CN=4 垂直附着在 wB97X 下不束缚（−0.04079 eV）」**对弥散函数不稳健**——加弥散后不仅束缚，而且束缚 0.88 eV。该结论必须标注为**基组受限**。",
        "→ 与 EC2 的 +0.092 / +0.080 eV 相比，DME 垂直态位移（−0.92 eV）大一个量级 → **基组敏感性强烈依赖态，不可外推**。",
        "- **成本**：5407055（1.0778）+ 5407123（2.6444）+ 5407234（5.0267）= **8.7489 core-h**；v1.2 累计 **20.1025 core-h**（batch1 上限 50）。",
    ]
    s = s.replace(anchor, anchor[:-1] + ",\n" + emit(sec), 1)
    # the anchor line already ended with '"),' logic: rebuild tail safely
# ---- 2) negative item 60 ----
if '"60.' not in s:
    m = re.search(r'( "59\. \*\*C05 wB97X NDO 补全[^\n]*?)\n', s)
    assert m, "item 59 not found"
    item = " \"60. **C06 后半两条硬负面结果：trans EC2 自由基 UKS 波函数不稳定；DME CN=4 垂直附着的「不束缚」随弥散基组翻转（WHU-HPC 5407055/5407123/5407234）**：StabPerform 显示 trans/cis 阳离子与 cis 自由基稳定（+0.2176/+0.2176/+0.0154），但 **trans 自由基 5/5 次判不稳定并中止** → C02 的 trans EA_vert 1.01933 eV 建立在非稳定参考上，应视为暂定；ROKS 解比 UKS 高 0.70–0.92 meV，故不稳定指向破对称解。DME n=2 CN=4：relaxed −0.90401→−0.99475 eV（−0.091 eV）；**vertical +0.04079→−0.87961 eV（−0.920 eV，符号翻转，由不束缚变束缚 0.88 eV）** → 「DME CN=4 垂直附着不束缚」受基组限制、不能引用；基组敏感性随态差异极大不可外推。新增 8.7489 core-h，累计 20.1025 core-h。\","
    s = s[:m.end()] + item + "\n" + s[m.end():]
# ---- 3) ledger rows ----
i = s.find('_LEDGER_TEXT = "\\n".join([')
j = s.find('(REG / "COMPUTE_LEDGER.csv").write_text(_LEDGER_TEXT')
assert i > 0 and j > i
rows = re.findall(r"^    '([^']*)',$|^    \"([^\"]*)\",$", s[i:j], re.M)
rows = [a or b for a, b in rows]
if not any("5407123" in r for r in rows):
    rows += [
      "2026-12-27,5407055,NDO-ROKS [ORCA 7.0.0 wB97X-D4/def2-TZVP/SMD; EC2 trans+cis radical ROKS]|1.0778|true|WHU-HPC hpxg n0343 8 cores 00:08:05 = 485 s x 8 / 3600; ROKS 0.70-0.92 meV above UKS",
      "2026-12-27,5407123,SCF-stability [ORCA 7.0.0 wB97X-D4/def2-TZVP/SMD; EC2 cation+radical StabPerform]|2.6444|true|WHU-HPC hpxg n0334 8 cores 00:19:50 = 1190 s x 8 / 3600; 3 stable + trans radical UNSTABLE",
      "2026-12-27,5407234,SP-DFT [ORCA 7.0.0 wB97X-D4/def2-TZVPD/SMD; DME n=2 CN=4 relaxed+vertical cation/radical]|5.0267|true|WHU-HPC hpxg n0368 8 cores 00:37:42 = 2262 s x 8 / 3600; DME CN=4 vertical flips unbound +0.041 -> bound -0.880 eV",
    ]
    rows = [r.replace("|", ",") for r in rows]
    newlit = '_LEDGER_TEXT = "\\n".join([\n' + ",\n".join("    " + json.dumps(r, ensure_ascii=False) for r in rows) + ',\n]) + "\\n"\n'
    s = s[:i] + newlit + s[j:]
# ---- 4) hours ----
s = s.replace('"new_core_hours": 11.3536, "new_core_hours_breakdown": {"whu_hpc_job_5406025": 3.66, "whu_hpc_job_5406783": 1.3822, "local_pyscf_pilot": 6.3114,',
              '"new_core_hours": 20.1025, "new_core_hours_breakdown": {"whu_hpc_job_5406025": 3.66, "whu_hpc_job_5406783": 1.3822, "whu_hpc_job_5407055": 1.0778, "whu_hpc_job_5407123": 2.6444, "whu_hpc_job_5407234": 5.0267, "local_pyscf_pilot": 6.3114,', 1)
# ---- 5) assets ----
anchor2 = 'reg("V12-BASELINE-FREEZE"'
add = ""
for rel, title, gen in [("outputs/uer_v1_2/q2/C06_PARTS23_RAW.csv", "C06 parts 2-3 raw energies/flags (stability, ROKS, DME def2-TZVPD)", "c06_parts23_parse.py"),
                        ("outputs/uer_v1_2/q2/C06_PARTS23.json", "C06 parts 2-3 derived results (stability, ROKS gap, DME basis shift incl. sign flip)", "c06_parts23_parse.py")]:
    if f'"{rel}"' in s: continue
    add += f'reg("V12-{Path(rel).stem.upper().replace("_","-")}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add: s = s.replace(anchor2, add + anchor2, 1)
# ---- 6) state block ----
if '"C06_parts23"' not in s:
    a2 = '"first_batch_results": {"C05_ndo_wb97x":'
    assert a2 in s
    st = ('"first_batch_results": {"C06_parts23": {"jobs": {"roks": "5407055", "stability": "5407123", "dme_tzvpd": "5407234"},\n'
          '                                                          "scf_stability": {"trans_cation": "stable (+0.2176)", "cis_cation": "stable (+0.2176)", "cis_radical": "stable (+0.0154)", "trans_radical": "UNSTABLE (5/5 tries, ORCA aborted)"},\n'
          '                                                          "roks_gap_meV": {"trans": 0.921, "cis": 0.703},\n'
          '                                                          "dme_cn4_basis_shift_eV": {"relaxed": {"tzvp": -0.90401, "tzvpd": -0.99475, "shift": -0.09074}, "vertical": {"tzvp": 0.04079, "tzvpd": -0.87961, "shift": -0.9204, "sign_flip": True}},\n'
          '                                                          "verdict": "the trans EC2 radical UKS wavefunction is NOT stable (the trans EA_vert rests on an unstable reference); no lower ROKS root; and the DME CN=4 vertical attachment flips from unbound (+0.041 eV at def2-TZVP) to bound (-0.880 eV at def2-TZVPD), so that published conclusion is basis-limited",\n'
          '                                                          "core_hours": {"5407055": 1.0778, "5407123": 2.6444, "5407234": 5.0267}, "new_core_hours": 20.1025},\n'
          '                                 "C05_ndo_wb97x":')
    s = s.replace(a2, st, 1)
ast.parse(s)
B.write_text(s, encoding="utf-8")
print("applied: section 38, item 60, ledger, hours, assets, state")
