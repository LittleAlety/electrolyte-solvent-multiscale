# -*- coding: utf-8 -*-
"""Register the C05 wB97X NDO completion (WHU-HPC job 5406783) in the reporting layer. Idempotent."""
from __future__ import annotations
import ast, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
# ---- builder ----
B = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"
s = B.read_text(encoding="utf-8")
anchor = 'reg("V12-BASELINE-FREEZE"'
add = ""
for rel, title, gen in [
 ("outputs/uer_v1_2/q2/C05_NDO_WB97X.csv", "C05 wB97X NDO completion for DME CN=2 / n=1 (WHU-HPC 5406783)", "c05_ndo_analysis.py"),
 ("outputs/uer_v1_2/q2/C05_NDO_WB97X.json", "C05 wB97X NDO completion summary JSON", "c05_ndo_analysis.py"),
]:
    if f'"{rel}"' in s: continue
    aid = "V12-" + Path(rel).stem.upper().replace("_", "-")
    add += f'reg("{aid}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add: s = s.replace(anchor, add + anchor, 1)
# ledger + state hours
s = s.replace('"new_core_hours": 9.9714, "new_core_hours_breakdown": {"whu_hpc_job_5406025": 3.66, "local_pyscf_pilot": 6.3114,', '"new_core_hours": 11.3536, "new_core_hours_breakdown": {"whu_hpc_job_5406025": 3.66, "whu_hpc_job_5406783": 1.3822, "local_pyscf_pilot": 6.3114,', 1)
# state first_batch_results C05 block
a2 = '"first_batch_results": {"C06_basis_audit":'
assert a2 in s
c05 = '''"first_batch_results": {"C05_ndo_wb97x": {"job": "WHU-HPC hpxg 5406783 (ORCA 7.0.0 wB97X-D4/def2-TZVP/SMD(acetonitrile))",
                                                          "states": {"dme_n2_cn2_relaxed": {"E_diff_eV": -1.30141, "r2scan_E_diff_eV": -1.29722, "delta_eV": -0.0042, "top_ndo_Li_loewdin": 0.9296, "top_ndo_Li_mulliken": 1.0159, "n_ndo_positive": 3, "ndo_sum": 1.0326},
                                                                     "dme_n1_cn2_relaxed": {"E_diff_eV": -1.39848, "r2scan_E_diff_eV": -1.34318, "delta_eV": -0.0553, "top_ndo_Li_loewdin": 0.9537, "top_ndo_Li_mulliken": 0.9923, "n_ndo_positive": 3, "ndo_sum": 1.031},
                                                                     "dme_n1_cn2_vertical": {"E_diff_eV": -1.37464, "r2scan_E_diff_eV": -1.32534, "delta_eV": -0.0493, "top_ndo_Li_loewdin": 0.9508, "top_ndo_Li_mulliken": 0.9927, "n_ndo_positive": 3, "ndo_sum": 1.031}},
                                                          "verdict": "at the wB97X level all three low-coordination DME states still show a single dominant NDO with occupation 1.000 and 93-95% Loewdin weight on Li, i.e. the excess electron stays essentially Li-centred; the functional choice (r2SCAN-3c vs wB97X-D4) moves E(rad)-E(cat) by only 0.004-0.055 eV, far below the ~0.5-1 eV differences between coordination states",
                                                          "core_hours": 1.3822, "new_core_hours": 11.3536},
                                 "C06_basis_audit":'''
s = s.replace(a2, c05, 1)
# findings section 37 + negative item 59
tail36 = ' "- **C06 仍为 PARTIAL**：SCF 稳定性分析与根切换、加基组下的电子束缚特征等尚未做。",'
assert tail36 in s
sec37 = tail36 + '''
 "",
 "## 37. C05（**第二个新算力作业**，WHU-HPC 5406783）：DME CN=2 / n=1 的 wB97X NDO 补全", "",
 "v1.1 只在 r2SCAN-3c 层面做过 DME 的低配位态；本轮在武大超算（hpxg，节点 n0343，8 核，23:13:20–23:23:40，622 s → **1.3822 core-h**）用 ORCA 7.0.0 补齐 **wB97X-D4/def2-TZVP/SMD(乙腈)** 的单点：`Print[P_Overlap]/[P_Density]/[P_SpinDensity]`，自由基 (0,2) 与阳离子 (+1,1) 在**同一冻结几何**上，外加 Molden 导出以恢复 AO→原子映射。6 个作业全部 exit=0、正常终止。", "",
 "| 态 | E(rad)−E(cat) wB97X (eV) | r2SCAN-3c 同态 (eV) | 差 | 主导 NDO 占据 | Li 权重 (Mulliken / Loewdin) | 正 NDO 数 / 和 |", "|---|---|---|---|---|---|---|",
 "| DME n=2 CN=2 relaxed | −1.30141 | −1.29722 | −0.0042 | 1.000 | 1.0159 / 0.9296 | 3 / 1.0326 |",
 "| DME n=1 CN=2 relaxed | −1.39848 | −1.34318 | −0.0553 | 1.000 | 0.9923 / 0.9537 | 3 / 1.0310 |",
 "| DME n=1 CN=2 vertical | −1.37464 | −1.32534 | −0.0493 | 1.000 | 0.9927 / 0.9508 | 3 / 1.0310 |", "",
 "- → **在 wB97X 层面，低配位 DME 态的过剩电子仍然基本局域在 Li 上**：每个态都是单一主导 NDO（占据 1.000），Li 的 Loewdin 权重 **0.930–0.954**、Mulliken 0.992–1.016，与 CN=4、CN=3 的 wB97X 结论一致。",
 "- → **泛函选择的影响很小**：同一几何下 r2SCAN-3c 与 wB97X-D4 的 E(rad)−E(cat) 只差 **0.004–0.055 eV**，远小于不同配位态之间约 0.5–1 eV 的差异 → 该量对泛函不敏感，C05 的结论稳健。",
 "- → 正 NDO 之和为 1.031–1.033（略高于 1 电子，源于自旋密度处理与数值精度；与 v1.1 同量级），三个正 NDO 中只有一个是主承载者，其余占据仅 0.015–0.016。",
 "- **C05 完成**（DONE）：v1.1 遗留的 CN=2 与 n=1 的 wB97X NDO 缺口已补齐。",'''
s = s.replace(tail36, sec37, 1)
old_neg = ' "58. **C06 有限基组审计（首个新算力作业）'
assert old_neg in s
idx = s.index(old_neg); end = s.index("\n", idx)
s = s[:end] + '''
 "59. **C05 wB97X NDO 补全：低配位 DME 态的过剩电子仍基本局域在 Li 上（Loewdin 0.93–0.95），且该量对泛函不敏感（r2SCAN-3c vs wB97X-D4 差 0.004–0.055 eV）（WHU-HPC 5406783）**：DME n=2 CN=2 relaxed、n=1 CN=2 relaxed、n=1 CN=2 vertical 三态在 wB97X-D4/def2-TZVP/SMD 下均为单一主导 NDO（占据 1.000，Li Mulliken 0.992–1.016 / Loewdin 0.930–0.954），正 NDO 数 3、和 1.031–1.033；E(rad)−E(cat) = −1.30141 / −1.39848 / −1.37464 eV，对比同态 r2SCAN-3c 的 −1.29722 / −1.34318 / −1.32534 eV → 差 −0.004 / −0.055 / −0.049 eV，远小于配位态之间 0.5–1 eV 的差异；6 个单点全部正常终止；新增 1.3822 core-h，v1.2 累计 11.3536 core-h。",''' + s[end:]
ast.parse(s); B.write_text(s, encoding="utf-8")
print("C05 registered")
