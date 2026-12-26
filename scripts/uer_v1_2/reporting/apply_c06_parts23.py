# -*- coding: utf-8 -*-
"""Register the C06 parts 2-3 (SCF stability, ROKS alternative root, DME def2-TZVPD basis shift) — jobs 5407055,
5407123, 5407234 on WHU-HPC. Idempotent."""
from __future__ import annotations
import ast, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
# ---------- WP register: C06 PARTIAL -> DONE ----------
wp = ROOT / "scripts/uer_v1_2/audit/build_wp_register.py"
wt = wp.read_text(encoding="utf-8")
import re
m = re.search(r' \("C06", "[^"]*", \[[^\]]*\], "[a-z_]+", "PARTIAL", "[\s\S]*?"\),\n', wt)
new_row = None
if m is not None:
    new_row = (' ("C06", "Finite-basis and electron-binding audit (def2-TZVP vs augmented basis, SCF stability, root switching)", ["C01"], "medium_compute", "DONE", '
 '"DONE 2026-12-26/27 with NEW COMPUTE on WHU-HPC (jobs 5406025 def2-TZVP/TZVPD energies; 5407055 ROKS; 5407123 StabPerform; 5407234 DME def2-TZVPD). '
 '(1) SCF STABILITY (wB97X-D4/def2-TZVP, StabPerform): the two cations are stable (lowest stability eigenvalue +0.2176) and the cis radical is stable (+0.0154), but the TRANS RADICAL IS UNSTABLE - all 5 stability re-optimisation attempts were flagged unstable and ORCA aborted. So the trans EC2 radical at the frozen cis/trans cation geometry is not a wavefunction minimum and the trans EA_vert (1.01933 eV) rests on an unstable UKS reference. '
 '(2) ALTERNATIVE ROOT (ROKS): trans -692.817019351269 vs UKS -692.817053198238 Eh (ROKS 0.92 meV HIGHER), cis -692.818309191320 vs -692.818335040122 (0.70 meV higher) -> the spin-restricted solution is not lower, so no competing ROKS root; the trans instability therefore points to a broken-symmetry (spin-polarised) solution rather than to ROKS. '
 '(3) BASIS SENSITIVITY OF ELECTRON BINDING (DME CN=4, def2-TZVP -> def2-TZVPD): relaxed state E(rad)-E(cat) -0.90401 -> -0.99475 eV (shift -0.091 eV, same size as EC2s +0.092/+0.080); VERTICAL state at the cation geometry +0.04079 -> -0.87961 eV, i.e. a SIGN FLIP from unbound (+0.041 eV) to bound (-0.880 eV) with a -0.920 eV basis shift. '
 '=> the previously reported conclusion that the DME CN=4 vertical attachment is not bound at wB97X (-0.04079 eV) is NOT robust to diffuse functions and must be treated as basis-limited. '
 'This closes C06 (basis audit, stability, root switching) with a documented negative finding rather than a clean pass."),\n')
if new_row is not None:
    wt = wt[:m.start()] + new_row + wt[m.end():]
    wp.write_text(wt, encoding="utf-8")
    print("WP C06 -> DONE")
# ---------- builder ----------
B = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"
s = B.read_text(encoding="utf-8")
anchor = 'reg("V12-BASELINE-FREEZE"'
add = ""
for rel, title, gen in [
 ("outputs/uer_v1_2/q2/C06_PARTS23_RAW.csv", "C06 parts 2-3 raw energies/flags (stability, ROKS, DME def2-TZVPD)", "c06_parts23_parse.py"),
 ("outputs/uer_v1_2/q2/C06_PARTS23.json", "C06 parts 2-3 derived results (stability, ROKS gap, DME basis shift incl. sign flip)", "c06_parts23_parse.py"),
]:
    if f'"{rel}"' in s: continue
    aid = "V12-" + Path(rel).stem.upper().replace("_", "-")
    add += f'reg("{aid}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add: s = s.replace(anchor, add + anchor, 1)
# ledger: append three rows
i = s.find('_LEDGER_TEXT = "\\n".join([')
j = s.find('(REG / "COMPUTE_LEDGER.csv").write_text(_LEDGER_TEXT')
assert i > 0 and j > i
block = s[i:j]
extra = [
 "2026-12-27,5407055,NDO-ROKS [ORCA 7.0.0 wB97X-D4/def2-TZVP/SMD; EC2 trans+cis radical ROKS alternative-root check]|1.0778|true|WHU-HPC hpxg node n0343 8 cores 00:08:05 = 485 s x 8 / 3600 core-h; ROKS 0.70-0.92 meV above UKS; the 4 StabPerform jobs in this batch failed on an invalid keyword and were resubmitted as 5407123",
 "2026-12-27,5407123,SCF-stability [ORCA 7.0.0 wB97X-D4/def2-TZVP/SMD; EC2 trans/cis cation+radical StabPerform at the frozen geometry]|2.6444|true|WHU-HPC hpxg node n0334 8 cores 00:19:50 = 1190 s x 8 / 3600 core-h; 3 stable + the trans radical UNSTABLE (5/5 tries; ORCA aborted)",
 "2026-12-27,5407234,SP-DFT [ORCA 7.0.0 wB97X-D4/def2-TZVPD/SMD; DME n=2 CN=4 relaxed and vertical; cation+radical]|5.0267|true|WHU-HPC hpxg node n0368 8 cores 00:37:42 = 2262 s x 8 / 3600 core-h; DME CN=4 vertical flips from unbound +0.041 to bound -0.880 eV",
]
# rebuild the list literal with the extra rows appended
import re as _re
lit = block
rows = _re.findall(r"    '([^']*)',\n", lit)
if not rows:
    rows = _re.findall(r'    "([^"]*)",\n', lit)
assert len(rows) >= 4, rows
rows = [r.replace("|", ",") for r in rows] + extra
newlit = '_LEDGER_TEXT = "\\n".join([\n' + ',\n'.join("    " + repr(r) for r in rows) + ',\n]) + "\\n"\n'
s = s[:i] + newlit + s[j:]
# hours
old_top = '"new_core_hours": 11.3536, "new_core_hours_breakdown": {"whu_hpc_job_5406025": 3.66, "whu_hpc_job_5406783": 1.3822, "local_pyscf_pilot": 6.3114,'
assert old_top in s
new_top = '"new_core_hours": 20.1025, "new_core_hours_breakdown": {"whu_hpc_job_5406025": 3.66, "whu_hpc_job_5406783": 1.3822, "whu_hpc_job_5407055": 1.0778, "whu_hpc_job_5407123": 2.6444, "whu_hpc_job_5407234": 5.0267, "local_pyscf_pilot": 6.3114,'
s = s.replace(old_top, new_top, 1)
# state block
a2 = '"first_batch_results": {"C05_ndo_wb97x":'
assert a2 in s
c06 = '''"first_batch_results": {"C06_parts23": {"jobs": {"roks": "5407055", "stability": "5407123", "dme_tzvpd": "5407234"},
                                                          "scf_stability": {"trans_cation": "stable (+0.2176)", "cis_cation": "stable (+0.2176)", "cis_radical": "stable (+0.0154)", "trans_radical": "UNSTABLE (5/5 tries, ORCA aborted)"},
                                                          "roks_gap_meV": {"trans": 0.921, "cis": 0.703},
                                                          "dme_cn4_basis_shift_eV": {"relaxed": {"tzvp": -0.90401, "tzvpd": -0.99475, "shift": -0.09074}, "vertical": {"tzvp": 0.04079, "tzvpd": -0.87961, "shift": -0.9204, "sign_flip": True}},
                                                          "verdict": "the trans EC2 radical UKS wavefunction is NOT stable (so the trans EA_vert rests on an unstable reference); no lower ROKS root exists; and the basis-set question is decisive for one published claim - the DME CN=4 vertical attachment flips from unbound (+0.041 eV at def2-TZVP) to bound (-0.880 eV at def2-TZVPD), so that conclusion is basis-limited",
                                                          "core_hours": {"5407055": 1.0778, "5407123": 2.6444, "5407234": 5.0267}, "new_core_hours": 20.1025},
                                 "C05_ndo_wb97x":'''
s = s.replace(a2, c06, 1)
# findings section 38 + negative item 60
tail37 = ' "- **C05 完成**（DONE）：v1.1 遗留的 CN=2 与 n=1 的 wB97X NDO 缺口已补齐。",'
assert tail37 in s
sec38 = tail37 + "\n" + "\n".join([
"",
"## 38. C06 后半（WHU-HPC 5407055 / 5407123 / 5407234）：**SCF 稳定性查出 trans 自由基不稳定；加弥散基组让 DME CN=4 垂直附着的“不束缚”结论翻转**",
"",
"**(a) SCF 稳定性（StabPerform，wB97X-D4/def2-TZVP）**：",
"",
"| 物种 | 最低稳定性本征值 | 判定 |",
"|---|---|---|",
"| trans 阳离子 | +0.2176 | **稳定** |",
"| cis 阳离子 | +0.2176 | **稳定** |",
"| cis 自由基 | +0.0154 | **稳定** |",
"| **trans 自由基** | 连续 5 次均为负值 | **不稳定（ORCA 中止）** |",
"",
"→ trans EC2 自由基的 UKS 波函数在冻结几何上**不是极小点**（5/5 次重优化仍判不稳定后中止）→ **C02 报告的 trans EA_vert = 1.01933 eV 建立在非稳定 UKS 参考之上**，应视为暂定值。",
"",
"**(b) 替代根（ROKS）**：trans ROKS −692.817019351269 vs UKS −692.817053198238 Eh（ROKS 高 0.92 meV）；cis ROKS −692.818309191320 vs −692.818335040122（高 0.70 meV）→ **自旋限制解并不更低**，所以 trans 的不稳定指向**破对称（自旋极化）解**而非 ROKS。",
"",
"**(c) 电子束缚的基组敏感性（DME n=2 CN=4，def2-TZVP → def2-TZVPD）**：",
"",
"| 态 | def2-TZVP E(rad)−E(cat) | def2-TZVPD | 基组位移 | 结论变化 |",
"|---|---|---|---|---|",
"| CN=4 relaxed | −0.90401 eV | −0.99475 eV | −0.09074 eV | 仍束缚，量级变化 |",
"| CN=4 **vertical** | **+0.04079 eV（不束缚）** | **−0.87961 eV（束缚）** | **−0.9204 eV** | **符号翻转：不束缚 → 束缚** |",
"",
"→ **这是对已发表结论的直接挑战**：v1.1/C02 的“DME CN=4 垂直附着在 wB97X 下不束缚（−0.04079 eV）”**对弥散函数不稳健**——加弥散后不仅束缚，而且束缚 0.88 eV。该结论必须标注为**基组受限**，不能作为“垂直附着不束缚”的证据。",
"→ 与 EC2 的 +0.092 / +0.080 eV 相比，DME 垂直态的位移（−0.92 eV）大一个量级，说明**基组敏感性强烈依赖态**，不能用单一体系外推。",
"- **成本**：三作业 5407055（1.0778）+ 5407123（2.6444）+ 5407234（5.0267）= **8.7489 core-h**；v1.2 累计 **20.1025 core-h**（batch1 上限 50）。全部 8 个成功单点正常终止（trans 自由基因不稳定由 ORCA 主动中止，属预期内的诊断结果）。",
]) + "\n"
s = s.replace(tail37, sec38, 1)
old_neg = ' "59. **C05 wB97X NDO 补全'
assert old_neg in s
idx = s.index(old_neg); end = s.index("\n", idx)
s = s[:end] + '''
 "60. **C06 后半的两条硬负面结果：trans EC2 自由基 UKS 波函数不稳定；DME CN=4 垂直附着的“不束缚”结论随弥散基组翻转（WHU-HPC 5407055/5407123/5407234）**：StabPerform 显示 trans/cis 阳离子与 cis 自由基稳定（+0.2176/+0.2176/+0.0154），但 **trans 自由基 5/5 次判不稳定并中止** → C02 的 trans EA_vert 1.01933 eV 建立在非稳定参考上，应视为暂定；ROKS 解比 UKS 高 0.70–0.92 meV，故不稳定指向破对称解。DME n=2 CN=4：relaxed 态 −0.90401→−0.99475 eV（−0.091 eV）；**vertical 态 +0.04079→−0.87961 eV（−0.920 eV，符号翻转，由不束缚变束缚 0.88 eV）** → “DME CN=4 垂直附着不束缚”的结论受基组限制，不能引用；基组敏感性随态差异极大，不可外推。新增 8.7489 core-h，累计 20.1025 core-h。",''' + s[end:]
ast.parse(s); B.write_text(s, encoding="utf-8")
print("C06 parts2-3 registered")
