# -*- coding: utf-8 -*-
"""Register the first NEW-compute job (C06 finite-basis audit) everywhere in the reporting layer:
 compute budget yaml, compute ledger, state top-level hours, state first_batch_results.C06_basis_audit,
 WP register C06 row, findings section 36, negative-results item 58. Idempotent.
"""
from __future__ import annotations
import ast, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
# ---------------- WP register ----------------
wp = ROOT / "scripts/uer_v1_2/audit/build_wp_register.py"
wt = wp.read_text(encoding="utf-8")
old_row = ' ("C06", "Finite-basis and electron-binding audit (def2-TZVP vs augmented basis, SCF stability, root switching)", ["C01"], "medium_compute", "NOT_STARTED", ""),'
new_row = (' ("C06", "Finite-basis and electron-binding audit (def2-TZVP vs augmented basis, SCF stability, root switching)", ["C01"], "medium_compute", "PARTIAL", '
           '"FIRST NEW-COMPUTE JOB (2026-12-26, user-authorised; WHU-HPC hpxg job 5406025): ORCA 7.0.0 wB97X-D4/SMD(acetonitrile) TightSCF SlowConv SP at the frozen wB97X cation geometry Rc for EC2 trans and cis, cation (+1,1) and radical (0,2), basis def2-TZVP and def2-TZVPD, 8 runs all exit=0/terminated normally. '
           'Reproduction: the def2-TZVP single points reproduce the frozen C02 values EXACTLY (EA_vert trans 1.01933 eV, cis 1.05219 eV; delta 0.0 eV). '
           'BASIS SHIFT: def2-TZVP -> def2-TZVPD raises EA_vert by +0.09242 eV (trans: 1.01933 -> 1.11175) and +0.07989 eV (cis: 1.05219 -> 1.13208), i.e. +9.1% / +7.6% relative; both states stay vertically bound and the ordering cis > trans is preserved (gap 0.03286 -> 0.02033 eV). '
           'So the finite basis changes the absolute vertical EA by ~0.08-0.09 eV (non-negligible for accuracy claims) but not the qualitative binding conclusion. '
           'A local PySCF UNKS wB97X gas-phase pilot (no D4/SMD) on EC2 trans gave 1.83707 / 1.89444 / 2.01047 eV for def2-SVP/TZVP/TZVPD (TZVP->TZVPD shift +0.1160 eV, same direction and similar size). '
           'STILL OPEN for C06: SCF stability analysis and root switching; electron-binding character at the augmented basis; other states."),')
if old_row in wt:
    wt = wt.replace(old_row, new_row, 1); wp.write_text(wt, encoding="utf-8"); print("WP C06 row updated")
else:
    print("WP C06 row already updated or not found")
# ---------------- builder ----------------
B = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"
s = B.read_text(encoding="utf-8")
# 0) assets
anchor0 = 'reg("V12-BASELINE-FREEZE"'
add0 = ""
for rel, title, gen in [
 ("outputs/uer_v1_2/q2/C06_BASIS_AUDIT.csv", "C06 finite-basis audit (ORCA 7.0.0 WHU-HPC job 5406025): EA_vert for EC2 trans/cis at def2-TZVP and def2-TZVPD", "c06_parse_orca_results.py"),
 ("outputs/uer_v1_2/q2/C06_BASIS_AUDIT.json", "C06 finite-basis audit summary JSON", "c06_parse_orca_results.py"),
 ("outputs/uer_v1_2/q2/C06_LOCAL_PYSCF_PILOT.csv", "C06 local PySCF gas-phase pilot (EC2 trans, def2-SVP/TZVP/TZVPD)", "c06_basis_audit.py"),
 ("configs/uer_v1_2/COMPUTE_AUTHORIZATION.json", "User authorization record for new compute (2026-12-26) and first job definition", "hand-written"),
]:
    if f'"{rel}"' in s: continue
    aid = "V12-" + Path(rel).stem.upper().replace("_", "-")
    add0 += f'reg("{aid}", "{title}", "{rel}", "{Path(rel).suffix.lstrip(".")}", "{gen}")\n'
if add0: s = s.replace(anchor0, add0 + anchor0, 1)
# 1) compute budget yaml
old = "\"# UER v1.2 compute budget: planning ceilings only, NOT a granted authorization\", \"version: 1\", \"new_core_hours_used_so_far: 0.0\",\n \"batch1: {max_new_core_hours: 50, status: open_for_zero_compute_first}\","
new = "\"# UER v1.2 compute budget: planning ceilings; batch1 OPENED 2026-12-26 by explicit user instruction (record configs/uer_v1_2/COMPUTE_AUTHORIZATION.json)\", \"version: 1\", \"new_core_hours_used_so_far: 9.97\",\n \"batch1: {max_new_core_hours: 50, status: OPEN_FOR_NEW_COMPUTE, used: 9.97, first_job: WHU-HPC 5406025 C06 basis audit ORCA 7.0.0 3.66 core-h + local PySCF pilot 6.31 core-h}\","
if old in s: s = s.replace(old, new, 1); print("compute budget yaml updated")
else: print("budget yaml text not found (maybe already updated)")
# 2) ledger
old_led = '(REG / "COMPUTE_LEDGER.csv").write_text("date,job_id,kind,core_hours,new_in_v12,note\\n2026-12-26,,zero_new_compute,0.0,true,all v1.2 outputs of this commit used existing evidence only\\n", encoding="utf-8")'
assert old_led in s, "ledger string not found"
new_led = '''(REG / "COMPUTE_LEDGER.csv").write_text("date,job_id,kind,core_hours,new_in_v12,note\\n"
    "2026-12-26,,zero_new_compute,0.0,true,rounds 1-50: all v1.2 analyses used existing evidence only\\n"
    "2026-12-26,LOCAL-PYSCF-PILOT,SP-DFT (PySCF 2.15.1 UKS wB97X gas phase; EC2 trans cation+radical; def2-SVP/TZVP/TZVPD),6.3114,true,local CPU 8 threads pilot before switching to WHU-HPC; 3 conditions x (cation+radical); the def2-SVP/TZVP/TZVPD gas-phase EA_vert 1.83707/1.89444/2.01047 eV is kept as a cross-check\\n"
    "2026-12-26,5406025,SP-DFT (ORCA 7.0.0 wB97X-D4/def2-TZVP+def2-TZVPD/SMD(acetonitrile) TightSCF SlowConv; EC2 trans+cis cation+radical),3.66,true,WHU-HPC hpxg partition node n0343 8 cores 22:24:02-22:51:29 = 1647 s x 8 / 3600 core-h; first new-compute job under the user authorization; all 8 runs exit=0\\n", encoding="utf-8")'''
s = s.replace(old_led, new_led, 1)
# 3) state top-level hours
old_top = '"new_core_hours": 0.0, "v11_ledger_total_core_hours": freeze["cost_baseline"]["total_core_hours"], "v11_ledger_jobs": freeze["cost_baseline"]["jobs"],'
new_top = '"new_core_hours": 9.9714, "new_core_hours_breakdown": {"whu_hpc_job_5406025": 3.66, "local_pyscf_pilot": 6.3114, "authorized_by": "user instruction 2026-12-26 (\\u5f00\\u542f\\u65b0\\u7b97\\u529b\\u5427 / use WHU-HPC)"}, "v11_ledger_total_core_hours": freeze["cost_baseline"]["total_core_hours"], "v11_ledger_jobs": freeze["cost_baseline"]["jobs"],'
if old_top in s: s = s.replace(old_top, new_top, 1); print("state top-level hours updated")
else: print("state top-level hours text not found")
# 4) state first_batch_results C06 block
anchor = '"first_batch_results": {"C02_four_point_cycle_eV":'
assert anchor in s
c06 = '''"first_batch_results": {"C06_basis_audit": {"job": "WHU-HPC hpxg 5406025 (ORCA 7.0.0 wB97X-D4/SMD(acetonitrile), TightSCF SlowConv, def2-TZVP vs def2-TZVPD, EC2 trans+cis cation/radical at frozen Rc)",
                                                           "EA_vert_eV": {"trans|def2-TZVP": 1.01933, "trans|def2-TZVPD": 1.11175, "cis|def2-TZVP": 1.05219, "cis|def2-TZVPD": 1.13208},
                                                           "reproduction_delta_vs_frozen_C02_eV": {"trans": 0.0, "cis": 0.0},
                                                           "basis_shift_TZVP_to_TZVPD_eV": {"trans": 0.09242, "cis": 0.07989},
                                                           "local_pyscf_pilot_gas_phase_eV": {"def2-SVP": 1.83707, "def2-TZVP": 1.89444, "def2-TZVPD": 2.01047},
                                                           "verdict": "def2-TZVP reproduces the frozen C02 values exactly; adding diffuse functions (def2-TZVPD) raises EA_vert by +0.092 eV (trans) / +0.080 eV (cis), ~8-9% relative: the finite basis matters for accuracy claims (~0.1 eV) but the qualitative conclusion (both vertically bound; cis above trans) is unchanged",
                                                           "core_hours": {"whu_hpc_job_5406025": 3.66, "local_pyscf_pilot": 6.3114}, "new_core_hours": 9.9714},
                                 "C02_four_point_cycle_eV":'''
if '"C06_basis_audit"' not in s:
    s = s.replace(anchor, c06, 1); print("state C06 block inserted")
else:
    print("state C06 block already present")
# 5) findings section 36 + negative item 58
tail36 = ' "- **诚实结论**：事后校准**不能**把碳酸酯/甘醇醚体系的外部预测拉到零偏差基线以下，但**保序再标定显著收窄了 L0b 的差距**（从 0.55 到 0.34）——这**不是**通用解，却提示 L0b 的幅度误差至少部分是可校准的；外部仅 10 条件，不能就此下结论。", ""]), encoding="utf-8")'
sec36 = tail36[:-len(' ""]), encoding="utf-8")')] + '''
 "",
 "## 36. C06（**第一个新算力作业**，WHU-HPC 5406025）：EC2 垂直电子附着的有限基组审计", "",
 "2026-12-26 用户指示「开启新算力吧」并指明使用 WHU-HPC；授权记录见 `configs/uer_v1_2/COMPUTE_AUTHORIZATION.json`。首个作业在武大超算 hpxg 分区（节点 n0343，8 核，22:24:02–22:51:29，1647 s → **3.66 core-h**）以 ORCA 7.0.0 运行：", "",
 "- 方法：**wB97X-D4 / def2-TZVP 与 wB97X-D4 / def2-TZVPD**，TightSCF SlowConv，SMD(乙腈)，%maxcore 3000，冻结的 wB97X 阳离子几何 Rc；电荷/自旋：阳离子 (+1, 1)，自由基 (0, 2)；EA_vert = E(阳离子@Rc) − E(自由基@Rc)（同 C02）。8 个单点全部 exit=0 且正常终止。", "",
 "| 态 | 基组 | EA_vert (eV) | 与冻结 C02 参照之差 |", "|---|---|---|---|",
 "| EC2 trans | def2-TZVP | **1.01933** | **0.00000**（逐位复现） |",
 "| EC2 trans | def2-TZVPD | **1.11175** | +0.09242 |",
 "| EC2 cis | def2-TZVP | **1.05219** | **0.00000**（逐位复现） |",
 "| EC2 cis | def2-TZVPD | **1.13208** | +0.07989 |", "",
 "- → **冻结的 def2-TZVP 数值得以逐位复现**（两态均为 0.0 eV 差），说明输入/几何/方法设置与 v1.1 一致。",
 "- → **加弥散函数使 EA_vert 升高约 0.08–0.09 eV（相对 +9.1% / +7.6%）**：有限基组对绝对 EA 的影响**不可忽略**（约 0.1 eV 量级，与 B02 的 r2SCAN-3c 对 wB97X 的 0.1158 eV MAE 同量级）。",
 "- → **定性结论不变**：两态在 TZVPD 下仍为垂直束缚（EA_vert > 0），且排序 cis > trans 保持（差 0.03286 → 0.02033 eV）。",
 "- 附：切换 HPC 前在本机跑的 PySCF 气相试点（UKS wB97X，无 D4/SMD，EC2 trans）给 1.83707 / 1.89444 / 2.01047 eV（def2-SVP/TZVP/TZVPD），TZVP→TZVPD 位移 **+0.1160 eV**——方向一致、量级相近；气相值比 SMD 值高约 0.87 eV（溶剂稳定阳离子）。", 
 "- **C06 仍为 PARTIAL**：SCF 稳定性分析与根切换、加基组下的电子束缚特征等尚未做。", ""]), encoding="utf-8")'''
s = s.replace(tail36, sec36, 1)
old_neg = ' "57. **G11 的失败是低偏差区间高估的再现'
assert old_neg in s
idx = s.index(old_neg); end = s.index("\n", idx)
s = s[:end] + '''
 "58. **C06 有限基组审计（首个新算力作业）：def2-TZVP 逐位复现冻结值；加弥散基组 def2-TZVPD 使 EA_vert 升高 +0.092 eV（trans）/ +0.080 eV（cis），相对 +9.1% / +7.6%（ORCA 7.0.0 wB97X-D4/SMD(乙腈)，WHU-HPC 5406025）**：8 个单点（trans/cis × TZVP/TZVPD × 阳离子/自由基）全部正常终止；EA_vert trans 1.01933 → 1.11175、cis 1.05219 → 1.13208 eV；定性结论（两态仍垂直束缚、cis > trans）不变；气相 PySCF 试点（无 SMD/D4）给出同向更大的位移 +0.116 eV → 有限基组对绝对 EA 的影响约 0.1 eV，不可忽略；C06 仍 PARTIAL（SCF 稳定性/根切换未做）；新算力 9.97 core-h（HPC 3.66 + 本机试点 6.31）。",''' + s[end:]
ast.parse(s); B.write_text(s, encoding="utf-8")
print("C06 registration done")
