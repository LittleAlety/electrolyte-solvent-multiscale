#!/usr/bin/env python3
"""EA20 stepwise binding electronic-energy cycle for DME:
  B_plus = E(C2+) - E(C1+) - E(M)
  B_zero = E(C2^0) - E(C1^0) - E(M)      (reduced states at the corresponding cation geometries, vertical)
  identity: EA2 - EA1 = B_plus - B_zero
All energies are read from raw total energies (frozen evidence JSONs, originally parsed from ORCA job.out);
B_zero is computed directly from total energies, not by inverting the identity. Closure is checked."""
from __future__ import annotations
import json
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"
H = 27.211386245988


def load(n):
    return json.loads((EV / n).read_text(encoding="utf-8"))


def cycle(name, e_c2p, e_c2z, e_c1p, e_c1z, e_m):
    bp = (e_c2p - e_c1p - e_m) * H
    b0 = (e_c2z - e_c1z - e_m) * H
    ea2 = (e_c2p - e_c2z) * H
    ea1 = (e_c1p - e_c1z) * H
    closure = (ea2 - ea1) - (bp - b0)
    return {"reference_C1": name, "E_C2_plus_Eh": e_c2p, "E_C2_zero_vertical_Eh": e_c2z, "E_C1_plus_Eh": e_c1p, "E_C1_zero_vertical_Eh": e_c1z, "E_M_neutral_DME_Eh": e_m,
            "B_plus_eV": round(bp, 6), "B_zero_eV": round(b0, 6), "EA2_eV": round(ea2, 6), "EA1_eV": round(ea1, 6),
            "EA2_minus_EA1_eV": round(ea2 - ea1, 6), "Bplus_minus_Bzero_eV": round(bp - b0, 6), "closure_error_eV": closure,
            "closure_closed": abs(closure) < 1e-6}


def main():
    uni = load("U11_EA_UNIFIED_R2SCAN3C.json")
    e_m = [r for r in uni["rows"] if r["solvent"] == "dme"][0]["E_neutral_Eh"]
    r3 = load("U11_EA_R3_LI.json")
    mono = [r for r in r3["rows"] if r["solvent"] == "dme"][0]
    e_c1p_mono = mono["cation_opt"]["E_Eh"]; e_c1z_mono = mono["radical_sp"]["E_Eh"]
    ea19 = load("U11_EA19_DME_BIDENTATE.json")["bidentate"]
    e_c1p_bi = ea19["cation_opt"]["E_Eh"]; e_c1z_bi = ea19["radical_vertical_sp"]["E_Eh"]
    ea20 = load("U11_EA20_LI_DME2.json")
    e_c2p = ea20["cation_opt"]["E_Eh"]; e_c2z = ea20["radical_vertical_sp"]["E_Eh"]
    controls = load("U11_EA20_LI_DME2_CONTROLS.json")
    ctrl_rows = {r["control"]: r for r in controls["rows"]}
    c_cn2 = ctrl_rows["A_two_monodentate_target_CN2"]; c_cn4 = ctrl_rows["B_two_bidentate_target_CN4"]
    e_cn2p = c_cn2["cation_opt"]["E_Eh"]; e_cn2z = c_cn2["radical_vertical_sp"]["E_Eh"]
    e_cn4p = c_cn4["cation_opt"]["E_Eh"]; e_cn4z = c_cn4["radical_vertical_sp"]["E_Eh"]
    out = {"schema": "uer.u11_ea20_binding_cycle/1.1",
           "purpose": "DME stepwise binding electronic-energy cycle: second DME binding to cation vs reduced complex (vertical reduced states at cation geometries), all r2SCAN-3c/SMD(acetonitrile)",
           "definition": "B_plus=E(C2+)-E(C1+)-E(M); B_zero=E(C2^0)-E(C1^0)-E(M); identity EA2-EA1=B_plus-B_zero",
           "geometry_protocol": "C2+ and C1+ at their own r2SCAN-3c/SMD optimized geometries; reduced C2^0, C1^0 vertical SP at the corresponding cation geometries; M neutral DME at its r2SCAN-3c/SMD optimized geometry",
           "energy_source": "raw total electronic energies parsed from ORCA job.out and frozen in U11_EA20_LI_DME2.json, U11_EA19_DME_BIDENTATE.json, U11_EA_R3_LI.json, U11_EA_UNIFIED_R2SCAN3C.json",
           "cycles": [cycle("CN=3 n=2 (bidentate+monodentate) vs bidentate n=1 C1", e_c2p, e_c2z, e_c1p_bi, e_c1z_bi, e_m),
                      cycle("CN=2 n=2 (two monodentate) vs bidentate n=1 C1", e_cn2p, e_cn2z, e_c1p_bi, e_c1z_bi, e_m),
                      cycle("CN=4 n=2 (two bidentate) vs bidentate n=1 C1", e_cn4p, e_cn4z, e_c1p_bi, e_c1z_bi, e_m),
                      cycle("CN=3 n=2 vs monodentate O1 n=1 C1 (secondary)", e_c2p, e_c2z, e_c1p_mono, e_c1z_mono, e_m)],
           "caveats": ["Electronic energies only; fixed-cation-geometry vertical reduced states. NOT a relaxed binding free energy and no ZPE/thermal/BSSE/conformer/Boltzmann corrections.",
                       "B_zero is computed directly from total energies (not by inverting EA differences); closure is an algebraic consistency check of the parsed numbers.",
                       "B_plus/B_zero values are negative here (stabilization defined as E(product)-E(reactants); negative = binding). Magnitudes are reported in eV.",
                       "Only one n=2 candidate; CN and n are both different from n=1 references; the cycle explains the EA difference between the chosen C1 and C2, not a CN-resolved effect."]}
    (EV / "U11_EA20_DME_BINDING_CYCLE.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for c in out["cycles"]:
        print(c["reference_C1"], "B+", c["B_plus_eV"], "B0", c["B_zero_eV"], "EA2-EA1", c["EA2_minus_EA1_eV"], "B+-B0", c["Bplus_minus_Bzero_eV"], "closure", c["closure_error_eV"], c["closure_closed"])
    # markdown
    lines = ["# EA20 逐级结合电子能循环（DME）", "",
             "脚本 `scripts/uer_v1.1/ea20_binding_cycle.py`；证据 `U11_EA20_DME_BINDING_CYCLE.json`。所有能量从 ORCA `job.out` 解析并冻结于证据 JSON，参考能量无硬编码。", "",
             "定义：`B_plus = E(C2+) − E(C1+) − E(M)`；`B_zero = E(C2^0) − E(C1^0) − E(M)`；恒等式 `EA2 − EA1 = B_plus − B_zero`。负值表示结合放能。", "",
             "几何协议：C2+、C1+ 各自 r2SCAN-3c/SMD(乙腈) 优化几何；还原态 C2^0、C1^0 在对应阳离子几何上的垂直 SP；M 为中性 DME 的 r2SCAN-3c/SMD 优化几何。仅电子能。", "",
             "| C1 参考 | B_plus (eV) | B_zero (eV) | EA2−EA1 (eV) | B_plus−B_zero (eV) | 闭合误差 (eV) |", "|---|---:|---:|---:|---:|---:|"]
    for c in out["cycles"]:
        lines.append(f"| {c['reference_C1']} | {c['B_plus_eV']:+.4f} | {c['B_zero_eV']:+.4f} | {c['EA2_minus_EA1_eV']:+.4f} | {c['Bplus_minus_Bzero_eV']:+.4f} | {c['closure_error_eV']:+.2e} |")
    lines += ["", "说明：",
              "- 以双齿 n=1 为 C1：CN=3 的 B_plus = −0.6734 eV，B_zero = −0.1630 eV，EA2−EA1 = −0.5103 eV；第二 DME 对阳离子的稳定化比对当前垂直还原态强约 0.51 eV，完全解释 EA 从 1.3253 降至 0.8150 eV。",
              "- 以单齿 O1 n=1 为 C1（次要参考，仅 CN=3 算例）：B_plus = −1.2566 eV，B_zero = −0.5841 eV，EA2−EA1 = −0.6724 eV。",
              "- **CN=2（两个单齿）：** B_plus = −0.0785 eV，B_zero = +0.4413 eV，EA2−EA1 = −0.5198 eV；B_zero 为正表示第二 DME 对垂直还原态（两个单齿）相对 C1^0+M 是失稳的，而阳离子仅轻微稳定 → EA 下降约 0.52 eV。",
              "- **CN=4（两个双齿）：** B_plus = −1.2140 eV，B_zero = −0.1855 eV，EA2−EA1 = −1.0285 eV；第二 DME 对 CN=4 阳离子的稳定化极强（−1.214 eV），对垂直还原态仅 −0.186 eV，差异 −1.029 eV → EA 从 1.3253 骤降至 0.2968 eV。",
              "- **比较：** 三个 n=2 候选相对同一双齿 n=1 参考的 EA 下降（−0.52、−0.51、−1.03 eV）均被各自的 B_plus−B_zero 精确闭合（误差 0）；但 B_plus 与 B_zero 的绝对值差别很大——CN=4 的阳离子异常强稳定化（−1.21 eV）而还原态稳定化有限，是其 EA 低至 0.297 eV 的直接能量来源。CN=3 的 B_zero（−0.163 eV）比 CN=2（+0.441 eV）更负，说明其垂直还原态更受第二 DME 稳定化；CN=4 的 B_zero（−0.1855 eV）与 CN=3 接近，但 B_plus 更负得多。",
              "- 这是**固定阳离子几何的电子能循环**（还原态为各阳离子几何上的垂直 SP），不是弛豫结合自由能；无 ZPE、热/熵、BSSE、构象系综或玻尔兹曼权重。",
              "- B_zero 由原始总能量直接复算（非用代数式反推）；闭合误差数值上为零是同一批总能量代数恒等式的自洽检验，不构成独立实验验证。"]
    (DOCS / "EA20_BINDING_CYCLE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
