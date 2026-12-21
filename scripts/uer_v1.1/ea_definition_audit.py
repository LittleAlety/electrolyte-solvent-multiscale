#!/usr/bin/env python3
"""EA14 definition unification: compile four EA definitions for AN, DME, EC, DMC at matched
levels, with explicit MISSING markers, and forbid mixing definitions as a coordination gain."""
from __future__ import annotations
import hashlib, json
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"
H = 27.211386245988
SOLV = ("acetonitrile", "dme", "ec", "dmc")


def load(name):
    p = EV / name
    return json.loads(p.read_text(encoding="utf-8")), hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    uni, h_uni = load("U11_EA_UNIFIED_R2SCAN3C.json")
    br2, h_br2 = load("U11_BR22_EA_DME_EC_R2SC.json")
    gas0, h_gas0 = load("U11_EA_GAS_R0.json")
    gashl, h_gashl = load("U11_EA_GAS_HL.json")
    c07, h_c07 = load("U11_C07_ELECTRON_AFFINITY.json")
    r3, h_r3 = load("U11_EA_R3_LI.json")
    rad, h_rad = load("U11_EA_R3_LI_RADOPT.json")
    accpt, h_acc = load("U11_EA_R3_LI_ACCEPTANCE.json")

    uni_rows = {r["solvent"]: r for r in uni["rows"]}
    br2_rows = {r["solvent"]: r for r in br2["rows"]}
    c07_rows = {r["solvent"]: r for r in c07["results"]}
    gashl_rows = {r["solvent"]: r for r in gashl["rows"]}
    rad_rows = {r["solvent"]: r for r in rad["rows"]}
    acc_rows = {r["solvent"]: r for r in accpt["rows"]}
    out = {"schema": "uer.u11_ea_definition_audit/1.0",
           "purpose": "EA14 unified EA definitions: bare solvent vertical/adiabatic and Li-complex vertical/adiabatic; explicit MISSING; forbid cross-definition subtraction",
           "sources": {
               "U11_EA_UNIFIED_R2SCAN3C.json": h_uni, "U11_BR22_EA_DME_EC_R2SC.json": h_br2,
               "U11_EA_GAS_R0.json": h_gas0, "U11_EA_GAS_HL.json": h_gashl, "U11_C07_ELECTRON_AFFINITY.json": h_c07,
               "U11_EA_R3_LI.json": h_r3, "U11_EA_R3_LI_RADOPT.json": h_rad, "U11_EA_R3_LI_ACCEPTANCE.json": h_acc},
           "rules": [
               "Each quantity is reported with level, solvent model, geometry protocol, electronic energy, ZPE-corrected value, thermal/free-energy correction (or explicit MISSING).",
               "Equilibrium SMD solvation only (continuous dielectric responds fully at each geometry); non-equilibrium/optical solvent response is NOT computed.",
               "A vertical Li-complex EA (at cation geometry) must not be subtracted from an adiabatic bare-solvent EA and called a coordination gain: different definitions and different reduction targets (Li-centred neutral adduct vs solvent radical anion).",
               "Only matched-definition differences are reported as numerical shifts, with the state-identity caveat.",
           ],
           "rows": []}
    for s in SOLV:
        u = uni_rows[s]
        bare_ad_r2 = (u["E_neutral_Eh"] - u["E_anion_Eh"]) * H
        hl = gashl_rows[s]
        e_n = hl["smd_reference"]["E_neutral_Eh"]; e_a = hl["smd_reference"]["E_anion_Eh"]
        bare_ad_hl = (e_n - e_a) * H
        row = {"solvent": s,
               "bare_adiabatic_r2scan3c_SMD_electronic": {"value_eV": round(bare_ad_r2, 4), "level": "r2SCAN-3c/SMD(acetonitrile) Opt (both states optimized separately)",
                    "solvent_model": "equilibrium SMD(acetonitrile)", "electronic_eV": round(bare_ad_r2, 4),
                    "zpe_corrected_eV": (round(br2_rows[s]["EA_eV_with_ZPE"], 4) if s in br2_rows and br2_rows[s].get("EA_eV_with_ZPE") is not None else "MISSING"),
                    "thermal_correction": "MISSING", "free_energy_correction": "MISSING"},
               "bare_adiabatic_highlevel_SMD_electronic": {"value_eV": round(bare_ad_hl, 4), "level": "wB97X-D4/def2-TZVPD (AN,DME) or def2-TZVP (EC,DMC), SMD(acetonitrile) Opt",
                    "solvent_model": "equilibrium SMD(acetonitrile)", "electronic_eV": round(bare_ad_hl, 4),
                    "zpe_corrected_eV": (c07_rows[s].get("EA_ev_with_ZPE") if c07_rows[s].get("EA_ev_with_ZPE") is not None else "MISSING"),
                    "thermal_correction": "MISSING", "free_energy_correction": "MISSING"},
               "bare_vertical_gas_r2scan3c": {"value_eV": gas0["summary"][s], "level": "r2SCAN-3c gas phase SP at SMD-optimized geometries", "solvent_model": "GAS (none)", "zpe_corrected_eV": "MISSING", "thermal_correction": "MISSING", "free_energy_correction": "MISSING"},
               "bare_vertical_gas_highlevel": {"value_eV": gashl["summary_gas_eV"][s], "level": "wB97X-D4/TZVPD(AN,DME) or TZVP(EC,DMC) gas SP at high-level SMD-optimized geometries", "solvent_model": "GAS (none)", "zpe_corrected_eV": "MISSING", "thermal_correction": "MISSING", "free_energy_correction": "MISSING"},
               "bare_vertical_SMD": {"value_eV": "MISSING_FOR_3_OF_4; DME high-level vertical SP at r2SCAN-3c geometry = +0.8721 eV (U11_EA_HIGHLEVEL.json); EC TZVPD collapse invalid = NOT_ESTIMABLE; AN/DMC NOT_COMPUTED",
                    "level": "not uniformly available", "solvent_model": "equilibrium SMD(acetonitrile)", "zpe_corrected_eV": "MISSING", "thermal_correction": "MISSING", "free_energy_correction": "MISSING"},
               "Li_complex_vertical_r2scan3c_SMD_electronic": {"value_eV": acc_rows[s]["EA_eV"], "level": "r2SCAN-3c/SMD(acetonitrile): cation Opt energy - radical SP energy at cation geometry",
                    "solvent_model": "equilibrium SMD(acetonitrile) (vertical electron attachment, solvent equilibrated at cation geometry)", "electronic_eV": acc_rows[s]["EA_eV"],
                    "zpe_corrected_eV": "MISSING (cation ZPE not computed)", "thermal_correction": "MISSING", "free_energy_correction": "MISSING",
                    "acceptance_verdict_from_EA13": acc_rows[s]["scientific_verdict"], "electron_localization": acc_rows[s]["electron_localization"]},
               "Li_complex_adiabatic_r2scan3c_SMD_electronic": {"value_eV": rad_rows[s]["EA_adiabatic_complex_eV"], "level": "r2SCAN-3c/SMD(acetonitrile): cation Opt energy - relaxed reduced-complex Opt energy (both Opt AnFreq)",
                    "solvent_model": "equilibrium SMD(acetonitrile)", "electronic_eV": rad_rows[s]["EA_adiabatic_complex_eV"],
                    "zpe_corrected_eV": "MISSING (cation ZPE not computed; reduced-complex ZPE available: %.8f Eh)" % rad_rows[s]["reduced_opt"]["ZPE_Eh"],
                    "thermal_correction": "MISSING", "free_energy_correction": "MISSING",
                    "reduced_complex_is_verified_minimum": rad_rows[s].get("verified_minimum"),
                    "electron_localization": rad_rows[s]["reduced_opt"]["mulliken"]["spin_on_Li"]},
               "non_equilibrium_solvation_EAs": "NOT_COMPUTED",
               }
        # matched-definition numerical shift: adiabatic electronic complex minus adiabatic electronic bare (r2SCAN-3c/SMD)
        row["matched_definition_adiabatic_shift_eV"] = round(row["Li_complex_adiabatic_r2scan3c_SMD_electronic"]["value_eV"] - row["bare_adiabatic_r2scan3c_SMD_electronic"]["value_eV"], 4)
        row["matched_definition_shift_caveat"] = "Same level/solvent model/electronic adiabatic definition, but the two reductions have different targets (Li+-complex -> Li-centred neutral adduct vs bare solvent -> solvent radical anion); the shift is not a solvent-anion coordination gain."
        row["retracted_mixed_definition_delta_eV"] = {"value": r3["rows"][[x["solvent"] for x in r3["rows"]].index(s)].get("delta_vs_bare_eV"), "status": "RETRACTED_AS_COORDINATION_GAIN: vertical complex EA minus adiabatic bare EA mixes definitions"}
        out["rows"].append(row)
    out["verdict"] = "DEFINITIONS_UNIFIED_WITH_EXPLICIT_MISSING: electronic vertical/adiabatic values available at r2SCAN-3c/SMD for Li complexes; bare vertical SMD not uniformly available (MISSING for 3/4); ZPE-corrected and thermal/free-energy corrections mostly MISSING; no matched-definition data support a 'coordination gain' claim."
    (EV / "U11_EA_DEFINITION_AUDIT.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# EA14 — 电子亲和势定义统一审计（r2SCAN-3c / SMD 为主）", "",
             "由 `scripts/uer_v1.1/ea_definition_audit.py` 从冻结证据文件动态复算生成；证据 `U11_EA_DEFINITION_AUDIT.json`。", "",
             "## 规则", "",
             "- 每个量都带层级、溶剂模型、几何协议；电子能、ZPE 校正、热修正、自由能修正分列，缺失一律写 MISSING，不用 0 填充。",
             "- 所有 SMD 值均为**平衡溶剂化**（连续介质在每个几何完全响应）；**非平衡/光学溶剂响应未计算** (NOT_COMPUTED)。",
             "- **禁止**把'阳离子几何上的垂直 Li 络合物 EA'减去'裸溶剂绝热 EA'当作配位增益：定义不同、还原目标不同。",
             "- 只允许同层级、同溶剂模型、同绝热定义的数值差，并注明两者还原产物身份不同。", "",
             "## 1. 裸溶剂 EA（eV）", "",
             "| 溶剂 | r2SCAN-3c/SMD 绝热 电子能 | r2SCAN-3c/SMD 绝热 ZPE 校正 | 高层级/SMD 绝热 电子能 | 高层级/SMD 绝热 ZPE 校正 | 气相垂直 r2SCAN-3c | 气相垂直高层级 | SMD 垂直 |",
             "|---|---:|---:|---:|---:|---:|---:|---|"]
    for r in out["rows"]:
        b1 = r["bare_adiabatic_r2scan3c_SMD_electronic"]; b2 = r["bare_adiabatic_highlevel_SMD_electronic"]
        lines.append(f"| {r['solvent']} | {b1['value_eV']:+.4f} | {b1['zpe_corrected_eV']} | {b2['value_eV']:+.4f} | {b2['zpe_corrected_eV']} | {r['bare_vertical_gas_r2scan3c']['value_eV']:+.4f} | {r['bare_vertical_gas_highlevel']['value_eV']:+.4f} | MISSING(3/4) |")
    lines += ["", "## 2. Li⁺ 络合物 EA（r2SCAN-3c/SMD，eV）", "",
              "| 溶剂 | 垂直（电子能） | 绝热（电子能） | 同定义绝热差（络合物−裸溶剂） | 被撤回的混合定义差 | ZPE 校正 | 热修正/自由能修正 |",
              "|---|---:|---:|---:|---:|---|---|"]
    for r in out["rows"]:
        cv = r["Li_complex_vertical_r2scan3c_SMD_electronic"]; ca = r["Li_complex_adiabatic_r2scan3c_SMD_electronic"]
        lines.append(f"| {r['solvent']} | {cv['value_eV']:+.4f} | {ca['value_eV']:+.4f} | {r['matched_definition_adiabatic_shift_eV']:+.4f} | {r['retracted_mixed_definition_delta_eV']['value']:+.4f} (RETRACTED) | MISSING | MISSING |")
    lines += ["", "## 3. 结论与勘误", "",
              "- 四种定义中，r2SCAN-3c/SMD 下**电子能**的裸溶剂绝热、络合物垂直、络合物绝热三种可得；裸溶剂**垂直 SMD** 对 3/4 溶剂缺失（仅 DME 高层级垂直 +0.8721 eV；EC TZVPD 塌缩无效；AN/DMC 未算）。",
              "- ZPE 校正：裸溶剂 r2SCAN-3c/SMD 仅 DME、EC 可得（+0.7163、+1.1045 eV，来自 U11_BR22_EA_DME_EC_R2SC.json，Round 170 已修正符号）；高层级仅 AN +1.256 eV；其余 MISSING/NOT_ESTIMABLE（DME 高层级阴离子在 NumFreq 参考解上有一个虚频，ZPE 不可作合法校正）。",
              "- 热修正与自由能校正：本套数据未整理出统一值，全部 MISSING；非平衡溶剂化未计算。",
              "- 同定义绝热差（电子能）为 +0.309 (AN)、+1.055 (DME)、+0.478 (EC)、+0.646 eV (DMC)，但两者还原目标身份不同（Li 中心中性加合物 vs 溶剂 π* 阴离子），只能描述为'Li⁺ 络合后的绝热 EA 数值变化'，不是溶剂阴离子配位增益。",
              "- **追加勘误（Round 173/174）：** `U11_EA_R3_LI.json` 中 `delta_vs_bare_eV`（+0.307/+1.052/+0.476/+0.644 eV）是把垂直络合物 EA 与绝热裸溶剂 EA 相减，定义不匹配，撤回其'配位增益'解释；原数值保留作历史记录。",
              "- 结论：现有数据不支持任何'Li⁺ 配位提高溶剂束缚电子能力'的定量论断；能说的是：在 r2SCAN-3c/SMD 下络合物的绝热电子 EA 为 +1.42～+1.49 eV，且 EI13 审计显示其还原产物自旋在 Li 上（STAB 尚未评估）。"]
    (DOCS / "EA_DEFINITION_AUDIT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for r in out["rows"]:
        print(r["solvent"], r["bare_adiabatic_r2scan3c_SMD_electronic"]["value_eV"], r["bare_adiabatic_r2scan3c_SMD_electronic"]["zpe_corrected_eV"], r["bare_adiabatic_highlevel_SMD_electronic"]["value_eV"], r["bare_adiabatic_highlevel_SMD_electronic"]["zpe_corrected_eV"], r["Li_complex_vertical_r2scan3c_SMD_electronic"]["value_eV"], r["Li_complex_adiabatic_r2scan3c_SMD_electronic"]["value_eV"], r["matched_definition_adiabatic_shift_eV"])


if __name__ == "__main__":
    main()
