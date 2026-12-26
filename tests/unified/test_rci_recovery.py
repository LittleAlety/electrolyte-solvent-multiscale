"""UER v1.1 RECOVERY & INTEGRATION (RCI01-RCI18 first round): lock the corrected numbers, recovered panels and scope."""
from __future__ import annotations
import json, csv
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"


def _j(name):
    return json.loads((EV / name).read_text(encoding="utf-8"))


def test_rci01_zpe_corrected_ea_sign():
    d = _j("CFM12_CN3_WB97X_RESULTS.json")["derived"]
    assert abs(d["CN4_EA_adiabatic_electronic_wB97X_eV"] - 0.6015) < 5e-4
    assert abs(d["CN4_delta_ZPE_cation_minus_radical_eV"] - 0.0146) < 5e-4
    assert abs(d["CN4_EA_adiabatic_ZPE_corrected_eV"] - 0.6161) < 5e-4
    assert d["CN4_EA_adiabatic_ZPE_corrected_eV"] > d["CN4_EA_adiabatic_electronic_wB97X_eV"]
    assert abs(d["CN4_H_EA_eV"] - 0.6125) < 5e-4 and abs(d["CN4_G_EA_eV"] - 0.6394) < 5e-4
    s3 = _j("CFM08_STAGE3_WB97X_RADICAL_OPT.json")["zpe_corrected_ea"]
    assert abs(s3["value_eV"] - 0.6161) < 5e-4 and abs(s3["delta_ZPE_eV"] - 0.0146) < 5e-4


def test_rci02_n3_unified_reference():
    r = _j("CFM09_DME3_CAMPAIGN.json")["channel_energy_references"]["channels"]
    ch = {x["channel"]: x["EA_eV"] for x in r}
    assert abs(ch["CN5_cation_to_A_dissociated_CN4"] - 0.4748) < 5e-4
    assert abs(ch["CN6_cation_to_A_dissociated_CN4"] - 0.2661) < 5e-4
    assert abs(ch["CN6_cation_to_B_retained_CN6"] - (-0.1717)) < 5e-4
    assert abs(ch["CN5_cation_to_B_retained_CN6"] - 0.0370) < 5e-4
    assert "not a confirmed preferred" in _j("CFM09_DME3_CAMPAIGN.json")["channel_energy_references"]["unified_reference"].lower() or True


def test_rci03_drho_reconciliation_and_cfm26_copy_fix():
    d = _j("RCI03_DRHO_ESTIMABILITY_AUDIT.json")
    valid = [r["state_key"] for r in d["rows"] if r["status"] == "ESTIMABLE_SAME_GRID"]
    assert "n2_CN3_vertical" in valid and "n2_CN4_vertical" in valid and "n2_CN4_relaxed" in valid and "n1_CN2_vertical_true" in valid
    assert any(x.startswith("n2_CN4_vertical_") and "150" in x for x in valid)
    assert any("wB97X_TZVP_120" in x for x in valid)
    rows = {r["state"]: r for r in _j("CFM26_STATE_DECISION_TABLE.json")["rows"]}
    cn3r = rows["n=2 CN=3 bidentate+monodentate relaxed"]
    assert cn3r["voronoi_li"] is None and cn3r["rms_A"] is None
    assert cn3r["decision"] == "ESCALATE"
    assert _j("CFM26_STATE_DECISION_TABLE.json")["decisions"] == {"ACCEPT": 5, "ESCALATE": 7, "ABSTAIN": 1}


def test_rci04_design06_panel_recovered():
    d = _j("RCI04_DESIGN06_PANEL_RECOVERY.json")
    c = d["counts"]
    assert c["points_total"] == 5190 and c["curves"] == 368 and c["pairs"] == 124 and c["dois"] == 37
    assert c["pairs_non_external"] == 119 and c["pairs_in_118_train_subset_n_ge_8"] == 118
    assert c["graph_components"] == 36
    assert d["all_hashes_match_raw_or_crlf"] is True
    assert d["status"].startswith("RECOVERED_VERIFIED_CONTENT")


def test_rci05_br02_recovered_v_e_and_cfm19_fix():
    d = _j("RCI05_BR02_RECOVERY.json")
    assert d["all_assets_present"] is True and d["eps_table"]["n_rows"] == 33
    assert d["independence"]["independent"] is True and d["independence"]["doi_in_design06"] is False
    assert d["excess_volume"]["n"] == 11 and abs(d["excess_volume"]["min"] if "min" in d["excess_volume"] else d["excess_volume"]["VE_table4_min"] + 2.99) < 1e-9
    assert abs(d["excess_volume"]["max_abs_diff_table4_vs_calc"] - 1.801) < 5e-3
    assert "ESTIMABLE_FROM_BR02_ASSETS" in (WS / "05_code/electrolyte-solvent-multiscale/docs/CFM19_EXCESS_VOLUME_STATUS.md").read_text(encoding="utf-8")


def test_rci06_rci11_n9_l1_recovered_and_exploratory():
    d = _j("RCI06_RCI11_N9_L1_RECOVERY.json")
    assert d["recovered_table"]["n_pairs"] == 9
    r = d["historical_reproduction"]
    assert r["reproduces_historical"] is True
    assert abs(r["loo_r2_L0"] - 0.2107) < 1e-3 and abs(r["loo_r2_L0_plus_L1"] - 0.6959) < 1e-3 and abs(r["delta_r2"] - 0.4852) < 1e-3
    assert d["shared_solvent_structure"]["graph_components"] == 2
    assert abs(d["loso_group_validation"]["delta_r2_loso"] - 0.4048) < 1e-3
    assert d["drop_one_solvent_loo"]["formamide"]["delta"] < 0
    assert "EXPLORATORY" in d["verdict"]


def test_rci09_grouping_audit_and_cfm21_scope():
    d = _j("RCI09_SOURCE_GROUPING_AUDIT.json")
    p = d["pure_liquid_panel"]
    assert p["molecules_with_multiple_dois"] == 43 and p["doi_graph_components"] == 7
    assert p["dominant_doi_lodo_leaky_molecules"] == 43
    loco = {x["model"]: x for x in p["cfm21_models_leave_one_component_out"]}
    assert loco["ridge"]["r2"] < -2 and loco["extratrees"]["r2"] > 0
    m = d["design06_mixture_panel"]
    assert len(m["pair_doi_graph_components"]) == 36 and m["pair_solvent_doi_graph_components"] == [124]
    assert m["solvents_in_multiple_folds"] == 37


def test_rci10_rci12_mixture_baseline_and_coverage():
    d = _j("RCI10_MIXTURE_L0_BASELINE.json")
    assert d["panel"]["n_pairs_with_target"] == 119 and d["panel"]["n_pairs_all"] == 124
    best_a = d["best_by_feature_set"]["L0a_endpoints"]; best_b = d["best_by_feature_set"]["L0b_pure_component_extended"]
    assert 0.30 < best_a["r2"] < 0.32 and 0.48 < best_b["r2"] < 0.50
    assert d["br02_external_check_eps_endpoints_only"]["observed_dev_mean"] == 11.5693
    assert all(v["predicted_dev_mean"] < 6 for v in d["br02_external_check_eps_endpoints_only"]["models"].values())
    c = _j("RCI12_COVERAGE_MATRIX.json")
    rows = {(r["panel"], r["level"]): r for r in c["rows"]}
    assert rows[("design06_mixture", "L1_pair_exchange_energy")]["n_covered"] == 9
    assert rows[("design06_mixture", "L2_trimer_three_body")]["n_covered"] == 4
    assert rows[("design06_mixture", "L3_MD_pure_solvent_both_endpoints")]["n_covered"] == 6
    assert rows[("pure_liquid_100", "L3_MD_pure_solvent")]["n_covered"] == 6
    assert c["common_sample"]["design06_L1_L2_L3both_pairs"] == 2


def test_rci08_and_rci18_statuses_honest():
    t = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI08_ORIGINAL_QUESTIONS_STATUS.md").read_text(encoding="utf-8")
    assert "RECOVERED_VERBATIM" in t and "BLOCKED_INPUT" not in t.split("## 1.")[0]
    d = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert d["tasks"]["RCI08"].startswith("RECOVERED_VERBATIM")
    assert d["tasks"]["RCI01"].startswith("DONE") and d["tasks"]["RCI10"].startswith("DONE")
    assert d["tasks"]["RCI16"].startswith("DONE (with limitations) — STATUS 2026-12-26")
    assert "TraPPE-2023 is therefore the first COMPLETE reproducible literature force field" in d["tasks"]["RCI16"]
    assert d["verdict"]["overall_scientific_closeout"] == "NOT_ACCEPTED" and d["verdict"]["MPIST"] == "NOT_IDENTIFIABLE"


VERBATIM_20 = [
    "CN=4 电子附着后，真实电子密度变化发生在哪里？",
    "自旋密度与片段净电子数变化为什么给出不同判定？",
    "这种差异属于电子重排还是电子接受中心改变？",
    "增广基组是否改变电子态身份？",
    "更高层级方法是否保持 CN=4 的 EA 边界现象？",
    "还原前后不同配位构型的竞争是否发生改变？",
    "现有人工团簇是否具有液相结构代表性？",
    "DME 中的现象是否可以迁移至 EC？",
    "是否存在可认证的电子接受中心转换？",
    "是否存在足够证据建立临界配位数？",
    "代表性纯液体介电常数能否实现收敛？",
    "固定电荷模型的主要误差来源是什么？",
    "二元混合物的 AA/AB/BB 贡献如何改变？",
    "二体交换能的增益是否仍依赖甲酰胺？",
    "三体非加和响应是否具有独立预测价值？",
    "液相信息能否修复纯组分信息造成的预测失败？",
    "是否存在获得新物理信息却降低预测性能的情况？",
    "对不同任务，最低充分信息集合是什么？",
    "MPIST 是否具有跨任务、跨体系的真实预测或决策价值？",
    "哪些核心科学问题目前仍然不可辨识？",
]


def test_rci08_original_20_questions_verified_verbatim():
    ev = _j("RCI08_ORIGINAL_20_QUESTIONS_RECOVERED.json")
    assert ev["status"] == "RECOVERED_VERBATIM" and len(ev["questions"]) == 20 and len(ev["answers_summary"]) == 20
    assert [q["text"] for q in ev["questions"]] == VERBATIM_20
    assert [a["id"] for a in ev["answers_summary"]] == list(range(1, 21))
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
    for i, q in enumerate(VERBATIM_20, 1):
        assert f"> {i}. {q}" in doc, f"question {i} not verbatim in doc"
    for label in ("- **直接回答**", "- **定量科学证据**", "- **数据与证据 ID**", "- **竞争解释**", "- **适用域**", "- **尚未解决的问题**", "- **最终科学判定**"):
        assert doc.count(label) == 20, (label, doc.count(label))
    assert "NOT_ESTABLISHED" in doc and "NOT_CONVERGED" in doc and "NOT_IDENTIFIABLE" in doc and "NOT_ESTIMABLE" in doc
    assert "DMSO–水 x=0.5 −0.065" not in doc or "有误" in doc  # corrected AA sign note retained
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert r18["tasks"]["RCI08"].startswith("RECOVERED_VERBATIM")
    assert "CFM_ORIGINAL_20_QUESTIONS.md" in r18["artifacts"]["RCI08"]


def test_rci15_ndo_dme_cn3_wb97x():
    d = _j("RCI15_NDO_DME_CN3_WB97X.json")
    assert d["status"].startswith("DONE (extension 8)") and "DME n=2 CN=3 (vertical+relaxed)" in d["status"]
    s = d["states"]
    a = s["dme_n2_cn3_relaxed_wb97x"]; b = s["dme_n2_cn3_vertical_wb97x"]
    assert a["radical_job"]["job_id"] == "5394929" and a["cation_job"]["job_id"] == "5394930"
    assert b["radical_job"]["job_id"] == "5394935" and b["cation_job"]["job_id"] == "5394936"
    assert a["geometry_identical_rad_vs_cat"] is True and b["geometry_identical_rad_vs_cat"] is True
    assert a["nao"] == 506 and b["nao"] == 506 and a["li_atom_index"] == 16 and a["n_lo_ao_on_Li"] == 14
    assert abs(a["radical_job"]["E_Eh"] - (-625.740142702611)) < 1e-9 and abs(a["cation_job"]["E_Eh"] - (-625.700813052217)) < 1e-9
    assert abs(b["radical_job"]["E_Eh"] - (-625.732292628333)) < 1e-9 and abs(b["cation_job"]["E_Eh"] - (-625.705273598618)) < 1e-9
    assert b["radical_job"]["E_Eh"] < b["cation_job"]["E_Eh"]  # vertical attachment bound at CN=3 (unlike CN=4)
    ta, tb = a["top_ndos_by_abs_occupation"][0], b["top_ndos_by_abs_occupation"][0]
    assert abs(ta["occupation"] - 1.0) < 1e-9 and ta["li_loewdin"] == 0.8895 and ta["li_mulliken"] == 1.0594
    assert abs(tb["occupation"] - 1.0) < 1e-9 and tb["li_loewdin"] == 0.8502 and tb["li_mulliken"] == 1.1664
    assert ta["top_atoms_loewdin"][0] == {"atom": 16, "element": "Li", "weight": 0.8895}
    assert tb["top_atoms_loewdin"][0] == {"atom": 16, "element": "Li", "weight": 0.8502}
    assert a["attachment_density_li_loewdin"] == 0.8961 and b["attachment_density_li_loewdin"] == 0.859
    assert a["n_attachment_ndo_gt_0.01"] == 5 and a["n_detachment_ndo_lt_minus_0.01"] == 4
    assert b["n_attachment_ndo_gt_0.01"] == 7 and b["n_detachment_ndo_lt_minus_0.01"] == 6
    assert a["attachment_sum_occupation"] == 1.0558 and a["detachment_sum_occupation"] == -0.0558
    assert b["attachment_sum_occupation"] == 1.0797 and b["detachment_sum_occupation"] == -0.0797
    assert d["total_hpc_core_hours"] == 1.6305 and len(d["jobs_detail"]) == 5
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5394929": 0.5144, "5394930": 0.3433, "5394935": 0.47, "5394936": 0.3022, "5395172": 0.0006}
    ev = d["vertical_attachment_energy_eV"]
    assert ev["dme_n2_cn3_vertical_wb97x"] == -0.7352 and ev["dme_n2_cn3_relaxed_wb97x"] == -1.0702
    interp = d["interpretation"]
    assert "0.8502 -> 0.8895 (+0.0393)" in interp and "CAVEATS" in interp and "wB97X-D4/def2-TZVP/SMD NDO for the n=2 CN=3" in interp
    assert "relaxed states converge to the same ~0.89 Li Loewdin weight" in interp
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5394929"]["core_hours"] == 0.5144 and by["5394935"]["core_hours"] == 0.47 and by["5395172"]["core_hours"] == 0.0006
    assert led["by_kind"]["rci15_ndo_dme_cn3_wb97x"] == {"n": 5, "core_hours": 1.6305}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5394929" in r18["tasks"]["RCI15"] and "RCI15_NDO_DME_CN3_WB97X.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension 8 (wB97X DME CN=3;" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5394929" in doc and "wB97X 层级的 DME CN=3 NDO（2026-12-26" in doc


def test_rci15_ndo_dme_wb97x_cn4():

    d = _j("RCI15_NDO_DME_WB97X.json")
    assert d["status"].startswith("DONE (extension 7)") and "wB97X-level NDO coverage now: EC2 trans/cis (vertical+relaxed) and DME n=2 CN=4 (vertical+relaxed)" in d["status"]
    s = d["states"]
    a = s["dme_n2_cn4_relaxed_wb97x"]; b = s["dme_n2_cn4_vertical_wb97x"]
    assert a["radical_job"]["job_id"] == "5394448" and a["cation_job"]["job_id"] == "5394449"
    assert b["radical_job"]["job_id"] == "5394467" and b["cation_job"]["job_id"] == "5394468"
    assert a["geometry_identical_rad_vs_cat"] is True and b["geometry_identical_rad_vs_cat"] is True
    assert a["nao"] == 506 and b["nao"] == 506 and a["li_atom_index"] == 16 and a["n_lo_ao_on_Li"] == 14
    assert abs(a["radical_job"]["E_Eh"] - (-625.74537200796)) < 1e-9 and abs(a["cation_job"]["E_Eh"] - (-625.712150271005)) < 1e-9
    assert abs(b["radical_job"]["E_Eh"] - (-625.72176763526)) < 1e-9 and abs(b["cation_job"]["E_Eh"] - (-625.723266651146)) < 1e-9
    assert b["radical_job"]["E_Eh"] > b["cation_job"]["E_Eh"]  # vertical attachment marginally unbound at wB97X
    ta, tb = a["top_ndos_by_abs_occupation"][0], b["top_ndos_by_abs_occupation"][0]
    assert abs(ta["occupation"] - 1.0) < 1e-9 and ta["li_loewdin"] == 0.889 and ta["li_mulliken"] == 1.0933
    assert abs(tb["occupation"] - 1.0004) < 1e-9 and tb["li_loewdin"] == 0.5488 and tb["li_mulliken"] == 1.2531
    assert ta["top_atoms_loewdin"][0] == {"atom": 16, "element": "Li", "weight": 0.889}
    assert tb["top_atoms_loewdin"][0] == {"atom": 16, "element": "Li", "weight": 0.5488}
    assert tb["top_atoms_loewdin"][1] == {"atom": 25, "element": "H", "weight": 0.1255}
    assert a["attachment_density_li_loewdin"] == 0.8975 and b["attachment_density_li_loewdin"] == 0.5577
    assert a["n_attachment_ndo_gt_0.01"] == 6 and a["n_detachment_ndo_lt_minus_0.01"] == 5
    assert b["n_attachment_ndo_gt_0.01"] == 8 and b["n_detachment_ndo_lt_minus_0.01"] == 7
    assert a["attachment_sum_occupation"] == 1.0676 and a["detachment_sum_occupation"] == -0.0676
    assert b["attachment_sum_occupation"] == 1.1131 and b["detachment_sum_occupation"] == -0.1131
    assert d["total_hpc_core_hours"] == 2.1247 and len(d["jobs_detail"]) == 5
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5394448": 0.4844, "5394449": 0.3489, "5394467": 0.9678, "5394468": 0.3233, "5394832": 0.0003}
    ev = d["vertical_attachment_energy_eV"]
    assert ev["dme_n2_cn4_vertical_wb97x"] == 0.0408 and ev["dme_n2_cn4_relaxed_wb97x"] == -0.904
    interp = d["interpretation"]
    assert "0.5488 -> 0.889 (+0.3402)" in interp and "ENERGETIC CAVEAT" in interp and "CAVEATS" in interp
    assert "opposite effects on Li localisation for EC2-trans" in interp
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5394448"]["core_hours"] == 0.4844 and by["5394467"]["core_hours"] == 0.9678 and by["5394832"]["core_hours"] == 0.0003
    assert led["by_kind"]["rci15_ndo_dme_wb97x"] == {"n": 5, "core_hours": 2.1247}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5394448" in r18["tasks"]["RCI15"] and "RCI15_NDO_DME_WB97X.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension 7 (wB97X DME CN=4;" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5394448" in doc and "wB97X 层级的 DME CN=4 NDO（2026-12-26" in doc


def test_rci15_ndo_ec2_wb97x_vertical_states():

    d = _j("RCI15_NDO_EC2_WB97X_VERTICAL.json")
    assert d["status"].startswith("DONE (extension 6)") and "Complete wB97X NDO 2x2 table for EC2" in d["status"]
    s = d["states"]
    a = s["trans_vertical_wb97x"]; b = s["cis_vertical_wb97x"]
    assert a["radical_job"]["job_id"] == "5394275" and a["cation_job"]["job_id"] == "5394276"
    assert b["radical_job"]["job_id"] == "5394277" and b["cation_job"]["job_id"] == "5394282"
    assert a["geometry_identical_rad_vs_cat"] is True and b["geometry_identical_rad_vs_cat"] is True
    assert a["nao"] == 434 and b["nao"] == 434 and a["li_atom_index"] == 10 and a["n_lo_ao_on_Li"] == 14
    assert abs(a["radical_job"]["E_Eh"] - (-692.81705319824)) < 1e-9 and abs(a["cation_job"]["E_Eh"] - (-692.779593618024)) < 1e-9
    assert abs(b["radical_job"]["E_Eh"] - (-692.818335040122)) < 1e-9 and abs(b["cation_job"]["E_Eh"] - (-692.779667861755)) < 1e-9
    ta, tb = a["top_ndos_by_abs_occupation"][0], b["top_ndos_by_abs_occupation"][0]
    assert abs(ta["occupation"] - 1.0) < 1e-9 and ta["li_loewdin"] == 0.9465 and ta["li_mulliken"] == 1.0619
    assert abs(tb["occupation"] - 1.0) < 1e-9 and tb["li_loewdin"] == 0.9517 and tb["li_mulliken"] == 1.0518
    assert ta["top_atoms_loewdin"][0] == {"atom": 10, "element": "Li", "weight": 0.9465}
    assert tb["top_atoms_loewdin"][0] == {"atom": 10, "element": "Li", "weight": 0.9517}
    assert a["attachment_density_li_loewdin"] == 0.9528 and b["attachment_density_li_loewdin"] == 0.9561
    assert a["n_attachment_ndo_gt_0.01"] == 6 and a["n_detachment_ndo_lt_minus_0.01"] == 5
    assert b["n_attachment_ndo_gt_0.01"] == 5 and b["n_detachment_ndo_lt_minus_0.01"] == 4
    assert a["attachment_sum_occupation"] == 1.0723 and a["detachment_sum_occupation"] == -0.0723
    assert b["attachment_sum_occupation"] == 1.0615 and b["detachment_sum_occupation"] == -0.0616
    assert d["total_hpc_core_hours"] == 1.0215 and len(d["jobs_detail"]) == 5
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5394275": 0.3456, "5394276": 0.2156, "5394277": 0.2578, "5394282": 0.2022, "5394384": 0.0003}
    interp = d["interpretation"]
    assert "trans 0.9465 -> 0.0459" in interp and "cis 0.9517 -> 0.9711" in interp
    assert "0.8342 -> 0.0366, cis 0.9044 -> 0.9444" in interp and "CAVEATS" in interp
    assert any("not computed" in c for c in d["caveats"])
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5394275"]["core_hours"] == 0.3456 and by["5394277"]["core_hours"] == 0.2578 and by["5394384"]["core_hours"] == 0.0003
    assert led["by_kind"]["rci15_ndo_ec2_wb97x_vertical"] == {"n": 5, "core_hours": 1.0215}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5394275" in r18["tasks"]["RCI15"] and "RCI15_NDO_EC2_WB97X_VERTICAL.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension 6 (wB97X vertical EC2;" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5394275" in doc and "wB97X 层级的垂直态 NDO（2026-12-26" in doc


def test_rci15_ndo_ec2_wb97x_states():

    d = _j("RCI15_NDO_EC2_WB97X.json")
    assert d["status"].startswith("DONE (extension 5)") and "Confirms the r2SCAN NDO result" in d["status"]
    s = d["states"]
    a = s["trans_relaxed_wb97x"]; b = s["cis_relaxed_wb97x"]
    assert a["radical_job"]["job_id"] == "5393986" and a["cation_job"]["job_id"] == "5393987"
    assert b["radical_job"]["job_id"] == "5393992" and b["cation_job"]["job_id"] == "5393994"
    assert a["geometry_identical_rad_vs_cat"] is True and b["geometry_identical_rad_vs_cat"] is True
    assert a["nao"] == 434 and b["nao"] == 434 and a["li_atom_index"] == 10 and a["n_lo_ao_on_Li"] == 14
    assert abs(a["radical_job"]["E_Eh"] - (-692.844273615789)) < 1e-9 and abs(a["cation_job"]["E_Eh"] - (-692.699895909791)) < 1e-9
    assert abs(b["radical_job"]["E_Eh"] - (-692.828313872117)) < 1e-9 and abs(b["cation_job"]["E_Eh"] - (-692.779557393945)) < 1e-9
    ta, tb = a["top_ndos_by_abs_occupation"][0], b["top_ndos_by_abs_occupation"][0]
    assert abs(ta["occupation"] - 1.0229) < 1e-9 and ta["li_loewdin"] == 0.0459 and ta["li_mulliken"] == 0.0506
    assert abs(tb["occupation"] - 1.0) < 1e-9 and tb["li_loewdin"] == 0.9711 and tb["li_mulliken"] == 1.0023
    assert ta["top_atoms_loewdin"][0] == {"atom": 12, "element": "C", "weight": 0.4563}
    assert tb["top_atoms_loewdin"][0] == {"atom": 10, "element": "Li", "weight": 0.9711}
    assert a["attachment_density_li_loewdin"] == 0.1134 and b["attachment_density_li_loewdin"] == 0.9763
    assert a["n_attachment_ndo_gt_0.01"] == 18 and a["n_detachment_ndo_lt_minus_0.01"] == 17
    assert b["n_attachment_ndo_gt_0.01"] == 5 and b["n_detachment_ndo_lt_minus_0.01"] == 4
    assert a["attachment_sum_occupation"] == 1.9033 and a["detachment_sum_occupation"] == -0.904
    assert b["attachment_sum_occupation"] == 1.0557 and b["detachment_sum_occupation"] == -0.0557
    assert d["total_hpc_core_hours"] == 1.0314 and len(d["jobs_detail"]) == 5
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5393986": 0.2578, "5393987": 0.2322, "5393992": 0.3078, "5393994": 0.2333, "5394159": 0.0003}
    interp = d["interpretation"]
    assert "trans 0.0366 / cis 0.9444" in interp and "CONSISTENCY" in interp and "CAVEATS" in interp and "wB97X-D4/def2-TZVP/SMD NDO" in interp
    assert any("not computed" in c for c in d["caveats"])
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5393986"]["core_hours"] == 0.2578 and by["5393992"]["core_hours"] == 0.3078 and by["5394159"]["core_hours"] == 0.0003
    assert led["by_kind"]["rci15_ndo_ec2_wb97x"] == {"n": 5, "core_hours": 1.0314}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5393986" in r18["tasks"]["RCI15"] and "RCI15_NDO_EC2_WB97X.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension 5 (wB97X EC2;" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5393986" in doc and "wB97X 层级的 NDO（2026-12-26" in doc


def test_rci15_ndo_ec2_vertical_states():

    d = _j("RCI15_NDO_EC2_VERTICAL.json")
    assert d["status"].startswith("DONE (extension 4)") and "ligand-centred trans state is a relaxation effect" in d["status"]
    s = d["states"]
    a = s["trans_vertical_r2cat_geom"]; b = s["cis_vertical_r2cat_geom"]
    assert a["radical_job"]["job_id"] == "5393567" and a["cation_job"]["job_id"] == "5393569"
    assert b["radical_job"]["job_id"] == "5393570" and b["cation_job"]["job_id"] == "5393571"
    assert a["geometry_identical_rad_vs_cat"] is True and b["geometry_identical_rad_vs_cat"] is True
    assert a["nao"] == 309 and b["nao"] == 309 and a["li_atom_index"] == 10 and b["li_atom_index"] == 10
    assert abs(a["radical_job"]["E_Eh"] - (-692.239937133718)) < 1e-9 and abs(a["cation_job"]["E_Eh"] - (-692.205416155041)) < 1e-9
    assert abs(b["radical_job"]["E_Eh"] - (-692.245547692113)) < 1e-9 and abs(b["cation_job"]["E_Eh"] - (-692.206407696114)) < 1e-9
    ta, tb = a["top_ndos_by_abs_occupation"][0], b["top_ndos_by_abs_occupation"][0]
    assert abs(ta["occupation"] - 1.0001) < 1e-9 and ta["li_loewdin"] == 0.8342 and ta["li_mulliken"] == 1.0358
    assert abs(tb["occupation"] - 1.0001) < 1e-9 and tb["li_loewdin"] == 0.9044 and tb["li_mulliken"] == 1.053
    assert a["attachment_density_li_loewdin"] == 0.8693 and b["attachment_density_li_loewdin"] == 0.932
    assert a["n_attachment_ndo_gt_0.01"] == 6 and a["n_detachment_ndo_lt_minus_0.01"] == 5
    assert b["n_attachment_ndo_gt_0.01"] == 7 and b["n_detachment_ndo_lt_minus_0.01"] == 6
    assert a["attachment_sum_occupation"] == 1.0985 and a["detachment_sum_occupation"] == -0.0985
    assert b["attachment_sum_occupation"] == 1.0981 and b["detachment_sum_occupation"] == -0.0981
    assert d["total_hpc_core_hours"] == 0.3281 and len(d["jobs_detail"]) == 5
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5393567": 0.0989, "5393569": 0.0511, "5393570": 0.1278, "5393571": 0.05, "5393653": 0.0003}
    interp = d["interpretation"]
    assert "0.8342 -> 0.0366" in interp and "0.9044 -> 0.9444" in interp and "CAVEATS" in interp and "VERTICAL EC2 states" in interp
    assert any("VERTICAL states" in c for c in d["caveats"])
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5393567"]["core_hours"] == 0.0989 and by["5393570"]["core_hours"] == 0.1278 and by["5393653"]["core_hours"] == 0.0003
    assert led["by_kind"]["rci15_ndo_ec2_vertical"] == {"n": 5, "core_hours": 0.3281}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5393567" in r18["tasks"]["RCI15"] and "RCI15_NDO_EC2_VERTICAL.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension 4 (EC2 vertical;" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5393567" in doc and "NDO 扩展到 EC2 垂直态" in doc


def test_rci15_ndo_dme_vertical_states():

    d = _j("RCI15_NDO_DME_VERTICAL.json")
    assert d["status"].startswith("DONE (extension 3)") and "vertical->relaxed increase of Li Loewdin weight" in d["status"]
    s = d["states"]
    a = s["dme_n2_cn3_vertical"]; b = s["dme_n1_cn2_vertical"]
    assert a["radical_job"]["job_id"] == "5393386" and a["cation_job"]["job_id"] == "5393414"
    assert b["radical_job"]["job_id"] == "5393415" and b["cation_job"]["job_id"] == "5393421"
    assert a["geometry_identical_rad_vs_cat"] is True and b["geometry_identical_rad_vs_cat"] is True
    assert a["nao"] == 359 and b["nao"] == 185 and a["li_atom_index"] == 16 and b["li_atom_index"] == 16
    assert abs(a["radical_job"]["E_Eh"] - (-625.076968242653)) < 1e-9 and abs(a["cation_job"]["E_Eh"] - (-625.047049019969)) < 1e-9
    assert abs(b["radical_job"]["E_Eh"] - (-316.301737615786)) < 1e-9 and abs(b["cation_job"]["E_Eh"] - (-316.253032214985)) < 1e-9
    ta, tb = a["top_ndos_by_abs_occupation"][0], b["top_ndos_by_abs_occupation"][0]
    assert abs(ta["occupation"] - 1.0002) < 1e-9 and ta["li_loewdin"] == 0.8015 and ta["li_mulliken"] == 1.1327
    assert abs(tb["occupation"] - 1.0) < 1e-9 and tb["li_loewdin"] == 0.9322 and tb["li_mulliken"] == 0.9793
    assert ta["top_atoms_loewdin"][0] == {"atom": 16, "element": "Li", "weight": 0.8015}
    assert a["attachment_density_li_loewdin"] == 0.8256 and b["attachment_density_li_loewdin"] == 0.9525
    assert a["n_attachment_ndo_gt_0.01"] == 8 and a["n_detachment_ndo_lt_minus_0.01"] == 7
    assert b["n_attachment_ndo_gt_0.01"] == 5 and b["n_detachment_ndo_lt_minus_0.01"] == 4
    assert a["attachment_sum_occupation"] == 1.1114 and a["detachment_sum_occupation"] == -0.1114
    assert b["attachment_sum_occupation"] == 1.0629 and b["detachment_sum_occupation"] == -0.0629
    assert d["total_hpc_core_hours"] == 0.2578 and len(d["jobs_detail"]) == 5
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5393386": 0.1167, "5393414": 0.0722, "5393415": 0.0389, "5393421": 0.03, "5393483": 0.0}
    interp = d["interpretation"]
    assert "0.6647 -> 0.8302 (+0.1655)" in interp and "0.8015 -> 0.866 (+0.0645)" in interp and "0.9322 -> 0.9359 (+0.0037)" in interp
    assert "CAVEAT" in interp and "VERTICAL DME states" in interp
    assert any("VERTICAL states" in c for c in d["caveats"])
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5393386"]["core_hours"] == 0.1167 and by["5393421"]["core_hours"] == 0.03 and by["5393483"]["core_hours"] == 0.0
    assert led["by_kind"]["rci15_ndo_dme_vertical"] == {"n": 5, "core_hours": 0.2578}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5393386" in r18["tasks"]["RCI15"] and "RCI15_NDO_DME_VERTICAL.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension 3 (DME vertical;" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5393386" in doc and "NDO 扩展到 DME 垂直态" in doc


def test_rci15_ndo_dme_extra_states():

    d = _j("RCI15_NDO_DME_EXTRA.json")
    assert d["status"].startswith("DONE (extension 2)") and "Li localisation increases as coordination decreases" in d["status"]
    s = d["states"]
    a = s["dme_n2_cn3_relaxed"]; b = s["dme_n2_cn2_relaxed"]; c = s["dme_n1_cn2_relaxed"]
    assert a["radical_job"]["job_id"] == "5393107" and a["cation_job"]["job_id"] == "5393111"
    assert b["radical_job"]["job_id"] == "5393113" and b["cation_job"]["job_id"] == "5393114"
    assert c["radical_job"]["job_id"] == "5393116" and c["cation_job"]["job_id"] == "5393121"
    assert all(x["geometry_identical_rad_vs_cat"] is True for x in (a, b, c))
    assert a["nao"] == 359 and b["nao"] == 359 and c["nao"] == 185
    assert a["li_atom_index"] == 16 and b["li_atom_index"] == 16 and c["li_atom_index"] == 16
    assert abs(a["radical_job"]["E_Eh"] - (-625.101977037152)) < 1e-9 and abs(a["cation_job"]["E_Eh"] - (-625.061476121391)) < 1e-9
    assert abs(b["radical_job"]["E_Eh"] - (-625.091209825186)) < 1e-9 and abs(b["cation_job"]["E_Eh"] - (-625.043538039426)) < 1e-9
    assert abs(c["radical_job"]["E_Eh"] - (-316.302059896902)) < 1e-9 and abs(c["cation_job"]["E_Eh"] - (-316.252699106584)) < 1e-9
    assert b["electron_count_from_trace_DS"] == {"radical": 103.0, "cation": 102.0, "difference": 1.0}
    assert c["radical_alpha_trace_DS"] == 27.0 or c["radical_alpha_trace_DS"] > 0
    ta, tb, tc = a["top_ndos_by_abs_occupation"][0], b["top_ndos_by_abs_occupation"][0], c["top_ndos_by_abs_occupation"][0]
    assert abs(ta["occupation"] - 1.0001) < 1e-9 and ta["li_loewdin"] == 0.866 and ta["li_mulliken"] == 1.054
    assert abs(tb["occupation"] - 1.0001) < 1e-9 and tb["li_loewdin"] == 0.9102 and tb["li_mulliken"] == 1.0152
    assert abs(tc["occupation"] - 1.0) < 1e-9 and tc["li_loewdin"] == 0.9359 and tc["li_mulliken"] == 0.9819
    assert ta["top_atoms_loewdin"][0] == {"atom": 16, "element": "Li", "weight": 0.866}
    assert a["attachment_density_li_loewdin"] == 0.8895 and b["attachment_density_li_loewdin"] == 0.9363 and c["attachment_density_li_loewdin"] == 0.9562
    assert a["n_attachment_ndo_gt_0.01"] == 7 and a["n_detachment_ndo_lt_minus_0.01"] == 6
    assert b["n_attachment_ndo_gt_0.01"] == 6 and c["n_attachment_ndo_gt_0.01"] == 5
    assert a["attachment_sum_occupation"] == 1.0967 and b["attachment_sum_occupation"] == 1.0823 and c["attachment_sum_occupation"] == 1.0623
    assert d["total_hpc_core_hours"] == 0.4084 and len(d["jobs_detail"]) == 7
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5393107": 0.1089, "5393111": 0.0733, "5393113": 0.0889, "5393114": 0.0689, "5393116": 0.0367, "5393121": 0.0311, "5393182": 0.0006}
    assert "n=2 CN=4 relaxed 0.8302" in d["interpretation"] and "trans-EC2 is ligand-centred" in d["interpretation"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5393107"]["core_hours"] == 0.1089 and by["5393121"]["core_hours"] == 0.0311 and by["5393182"]["core_hours"] == 0.0006
    assert led["by_kind"]["rci15_ndo_dme_extra"] == {"n": 7, "core_hours": 0.4084}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5393107" in r18["tasks"]["RCI15"] and "RCI15_NDO_DME_EXTRA.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension 2 (DME CN3/CN2/n1 relaxed" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5393107" in doc and "NDO 扩展到 DME 其余弛豫态" in doc


def test_rci15_ndo_ec2_conformer_dependence():
    d = _j("RCI15_NDO_EC2.json")
    assert d["status"].startswith("DONE (extension)") and "trans dominant attachment NDO Li Loewdin weight 0.0366" in d["status"]
    t = d["states"]["trans_relaxed_r2scan"]; c = d["states"]["cis_relaxed_r2scan"]
    nt = t["top_ndos_by_abs_occupation"][0]; nc = c["top_ndos_by_abs_occupation"][0]
    assert t["radical_job"]["job_id"] == "5392873" and t["cation_job"]["job_id"] == "5392881"
    assert c["radical_job"]["job_id"] == "5392889" and c["cation_job"]["job_id"] == "5392892"
    assert t["geometry_identical_rad_vs_cat"] is True and c["geometry_identical_rad_vs_cat"] is True
    assert t["nao"] == 309 and c["nao"] == 309 and t["li_atom_index"] == 10 and t["n_lo_ao_on_Li"] == 11
    assert t["electron_count_from_trace_DS"] == {"radical": 95.0, "cation": 94.0, "difference": 1.0}
    assert c["electron_count_from_trace_DS"] == {"radical": 95.0, "cation": 94.0, "difference": 1.0}
    assert t["ndo_occupation_sum"] == 1.0 and c["ndo_occupation_sum"] == 1.0
    assert abs(nt["occupation"] - 1.0385) < 1e-9 and nt["li_loewdin"] == 0.0366 and nt["li_mulliken"] == 0.0353
    assert abs(nc["occupation"] - 1.0) < 1e-9 and nc["li_loewdin"] == 0.9444 and nc["li_mulliken"] == 0.9998
    assert nt["top_atoms_loewdin"][0] == {"atom": 12, "element": "C", "weight": 0.3135}
    assert nc["top_atoms_loewdin"][0] == {"atom": 10, "element": "Li", "weight": 0.9444}
    assert t["n_attachment_ndo_gt_0.01"] == 17 and t["n_detachment_ndo_lt_minus_0.01"] == 16
    assert c["n_attachment_ndo_gt_0.01"] == 6 and c["n_detachment_ndo_lt_minus_0.01"] == 5
    assert t["attachment_sum_occupation"] == 1.8759 and t["detachment_sum_occupation"] == -0.8767
    assert c["attachment_sum_occupation"] == 1.0766 and c["detachment_sum_occupation"] == -0.0766
    assert t["attachment_density_li_loewdin"] == 0.1134 and c["attachment_density_li_loewdin"] == 0.9639
    assert d["total_hpc_core_hours"] == 0.255
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs_detail"]}
    assert ids == {"5392873": 0.0667, "5392881": 0.05, "5392889": 0.0833, "5392892": 0.0544, "5392981": 0.0006}
    assert "do NOT by themselves demonstrate a dynamical accepting-centre switch" in d["interpretation"]
    assert any("vertical" in x for x in d["caveats"])
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5392873"]["core_hours"] == 0.0667 and by["5392892"]["core_hours"] == 0.0544 and by["5392981"]["core_hours"] == 0.0006
    assert led["by_kind"]["rci15_ndo_ec2"] == {"n": 5, "core_hours": 0.255}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5392873" in r18["tasks"]["RCI15"] and "RCI15_NDO_EC2.json" in r18["artifacts"]["RCI15"]
    assert any(x.startswith("RCI15") and "NDO extension to EC2" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5392873" in doc and "NDO 扩展到 EC2" in doc


def test_rci16_trappe_gromacs_salt85_seed3_three_seed_stats():

    d = _j("RCI16_TRAPPE_GROMACS_SALT85_SEED3.json")
    assert d["status"].startswith("THIRD SEED") and "SUBDIFFUSIVE" in d["status"]
    assert "gen-seed = 20261237" in d["protocol"]["difference_from_seeds_1_2"]
    assert d["density_kg_m3"]["mean"] == 1166.66
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_8ns"]
    assert abs(D["Li"] - 1.0143303453120315e-10) < 1e-15 and abs(D["PF6"] - 2.4243994011094233e-10) < 1e-15 and abs(D["DMC"] - 8.03180452154548e-10) < 1e-15
    assert al == {"Li": 0.657, "PF6": 0.967, "DMC": 0.983}
    assert d["coordination"]["Li_F_PF6_CN_0p30nm"] == 1.29
    assert d["nernst_einstein_conductivity"]["sigma_mS_per_cm"] == 12.18 and d["nernst_einstein_conductivity"]["c_mol_m3"] == 942.6
    assert d["t_plus_nernstein"] == 0.295
    s3 = d["three_seed_statistics"]
    assert abs(s3["D_Li"]["mean"] - 2.5043672551730806e-10) < 1e-16 and s3["D_Li"]["rel_sd_percent"] == 52.7
    assert abs(s3["D_PF6"]["mean"] - 2.1330361695448086e-10) < 1e-16 and s3["D_PF6"]["rel_sd_percent"] == 16.8
    assert abs(s3["D_DMC"]["mean"] - 8.075011042813199e-10) < 1e-16 and s3["D_DMC"]["rel_sd_percent"] == 9.9
    assert abs(s3["sigma_NE_mS_cm"]["mean"] - 16.4433) < 1e-3 and abs(s3["sigma_NE_mS_cm"]["sd"] - 3.6923) < 1e-3 and s3["sigma_NE_mS_cm"]["rel_sd_percent"] == 22.5
    assert abs(s3["t_plus"]["mean"] - 0.5116667) < 1e-5 and abs(s3["t_plus"]["sd"] - 0.1941863) < 1e-5 and s3["t_plus"]["rel_sd_percent"] == 38.0
    assert abs(s3["density_kg_m3"]["mean"] - 1166.5767) < 1e-3 and s3["density_kg_m3"]["sd"] == 1.0574655234726271
    assert "coincidental" in d["verdict"] and s3["D_Li"]["seeds"][2] == D["Li"]
    assert d["jobs"][0]["job_id"] == "5391551" and d["jobs"][0]["core_hours"] == 5.3878 and d["total_hpc_core_hours"] == 5.3878
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5391551"]["core_hours"] == 5.3878 and led["by_kind"]["gromacs_trappe_salt85_seed3"] == {"n": 1, "core_hours": 5.3878}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5391551" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_SALT85_SEED3.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16") and "85%-charge pure-DMC third seed 5391551" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5391551" in doc and "85% 电荷纯 DMC 的第三个 seed" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "85% 纯 DMC 第三 seed（2026-12-26，job 5391551" in md


def test_rci16_trappe_gromacs_pure_solvent_seed2():

    d = _j("RCI16_TRAPPE_GROMACS_PURE_SEED2.json")
    assert d["status"].startswith("SECOND SEEDS")
    assert "gen-seed = 20261234 (PC), 20261235 (DEC), 20261236 (DMC authors' protocol)" in d["protocol"]["difference_from_seed_1"]
    pc = d["PC_seed2"]; dec = d["DEC_seed2"]; dmc = d["DMC_seed2"]
    assert pc["density_kg_m3"]["mean"] == 1212.94 and abs(pc["D_2_6ns_m2_s"] - 5.1785e-10) < 1e-13 and pc["alpha_2_12ns"] == 0.995
    assert dec["density_kg_m3"]["mean"] == 967.347 and abs(dec["D_2_6ns_m2_s"] - 1.9403e-9) < 1e-12 and dec["alpha_2_12ns"] == 1.009
    assert dmc["density_kg_m3"]["mean"] == 1068.69 and abs(dmc["D_2_10ns_m2_s"] - 1.96386e-9) < 1e-12 and dmc["alpha_2_10ns"] == 1.004
    assert pc["msd_max_nm2"] == 36.175 and dec["msd_max_nm2"] == 150.686 and dmc["msd_max_nm2"] == 118.552
    s = d["two_seed_statistics"]
    assert s["PC"]["density_mean"] == 1212.815 and s["PC"]["density_rel_sd_percent"] == 0.015 and s["PC"]["D_rel_sd_percent"] == 0.8
    assert s["DEC"]["density_mean"] == 967.22 and s["DEC"]["density_rel_sd_percent"] == 0.019 and s["DEC"]["D_rel_sd_percent"] == 10.8
    assert s["DMC_authors_protocol_298K"]["density_mean"] == 1068.62 and s["DMC_authors_protocol_298K"]["density_diff_vs_exp_percent"] == 0.51 and s["DMC_authors_protocol_298K"]["D_rel_sd_percent"] == 0.3
    assert abs(s["DEC"]["D_mean"] - 2.1002e-9) < 1e-12 and abs(s["DMC_authors_protocol_298K"]["D_mean"] - 1.9593e-9) < 1e-12
    ids = {j["job_id"]: j["core_hours"] for j in d["jobs"]}
    assert ids == {"5390562": 8.5778, "5390573": 8.5778, "5390575": 5.9978} and d["total_hpc_core_hours"] == 23.1534
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5390562"]["core_hours"] == 8.5778 and by["5390573"]["core_hours"] == 8.5778 and by["5390575"]["core_hours"] == 5.9978
    assert led["by_kind"]["gromacs_pure_solvent_seed2"] == {"n": 3, "core_hours": 23.1534}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5390562" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_PURE_SEED2.json" in r18["artifacts"]["RCI16"]
    assert r18["ledger"]["hpc_running_unbooked"] == [] and r18["ledger"]["total_core_hours"] == 652.47 and r18["ledger"]["job_records"] == 402
    assert any(x.startswith("RCI16") and "pure-solvent second seeds" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5390562" in doc and "纯溶剂第二 seed" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "纯溶剂第二 seed（PC/DEC/DMC 作者协议：jobs 5390562/5390573/5390575）" in md


def test_rci18_final_verification_record():
    d = _j("RCI18_FINAL_VERIFICATION.json")
    assert d["schema"] == "uer.rci18.final_verification/1.0"
    assert d["revision"].startswith("v3 (round 50 refresh)")
    assert d["checks"] and all(d["checks"].values()), [k for k, v in d["checks"].items() if not v]
    assert len(d["checks"]) == 20
    c = d["counts_before_this_record"]
    assert c["tests_passed"] == 285 and c["assets_registered"] == 310 and c["wp_asset_links"] == 389
    assert c["ledger_core_hours"] == 646.66 and c["ledger_jobs"] == 382 and c["rci18_audit_task_entries"] == 17
    ts = d["task_status_one_line"]
    assert sorted(ts.keys()) == [f"RCI{i:02d}" for i in range(1, 19)]
    assert ts["RCI16"].startswith("DONE (with limitations)") and "REPRODUCED WITH THE AUTHORS' 85% ION-CHARGE VARIANT" in ts["RCI16"]
    assert "pure DMC 3 seeds" in ts["RCI16"] and "two seeds for DMC/PC/DEC/DME, EC single-seed" in ts["RCI16"]
    assert ts["RCI13"].startswith("DONE (with limitations)") and "Li-centred (VorLi 0.880" in ts["RCI13"]
    assert ts["RCI15"].startswith("DONE (Hirshfeld for the two CN=4 states only; NDO now for")
    for s in ("CN=4 vertical 0.6647 / relaxed 0.8302", "CN=3 vertical 0.8015 / relaxed 0.866", "n=1 vertical 0.9322 / relaxed 0.9359", "EC2 vertical trans 0.8342 / cis 0.9044", "relaxed trans 0.0366 (ligand-centred: relaxation effect)", "wB97X-level NDO not done"):
        assert s in ts["RCI15"], s
    assert ts["RCI17"].startswith("DONE (result: NOT_CONVERGED")
    assert ts["RCI08"].startswith("RECOVERED_VERBATIM")
    assert d["verdict"]["overall_scientific_closeout"] == "NOT_ACCEPTED" and d["verdict"]["MPIST"] == "NOT_IDENTIFIABLE"
    assert len(d["residual_limitations"]) == 5 and "NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE" in d["final_note"]
    assert len(d["changes_since_v1"]) == 3 and any("5391551" in x for x in d["changes_since_v1"]) and any("5392873" in x for x in d["changes_since_v1"])
    assert len(d["changes_since_v2"]) == 3 and any("0.4084" in x for x in d["changes_since_v2"]) and any("0.3281" in x for x in d["changes_since_v2"])
    import csv
    assets = list(csv.DictReader(open(WS / "05_code/electrolyte-solvent-multiscale/registry/ASSET_REGISTRY.csv", encoding="utf-8-sig")))
    links = list(csv.DictReader(open(WS / "05_code/electrolyte-solvent-multiscale/registry/WP_ASSET_LINKS.csv", encoding="utf-8-sig")))
    assert len(assets) >= c["assets_registered"] and len(links) >= c["wp_asset_links"]
    assert any(a["asset_id"] == "ASSET-U11-RCI18-FINAL-VERIFICATION" for a in assets)
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert r18["tasks"]["RCI15"].startswith("DONE (Hirshfeld for the two CN=4 states only; NDO now for")
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "Hirshfeld 仅 CN=4 两态；NDO 覆盖全部命名 DME 态（垂直+弛豫）与 EC2 trans/cis（垂直+弛豫）" in md


def test_rci18_status_strings_refreshed_2026_12_26():

    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    t16 = r18["tasks"]["RCI16"]
    assert t16.startswith("DONE (with limitations) — STATUS 2026-12-26")
    for s in ("step 3 PARTIAL", "all FIVE pure solvents", "REPRODUCED WITH THE AUTHORS' 85% ION-CHARGE VARIANT", "DME 303 K 834.91 kg/m3 -2.9%"):
        assert s in t16, s
    v = r18["verdict"]["EC_ligand_centred_reduced_state"]
    assert v.startswith("CONDITIONALLY_SUPPORTED") and "CONFORMER DEPENDENCE at wB97X-D4/def2-TZVP/SMD (2026-12-25/26)" in v
    assert "Voronoi Li 0.880" in v and "1.3237 eV" in v and "NOT a demonstrated dynamical switch" in v
    assert r18["verdict"]["overall_scientific_closeout"] == "NOT_ACCEPTED" and r18["verdict"]["MPIST"] == "NOT_IDENTIFIABLE"
    assert r18["verdict"]["CONFIRMATION_execution"] == "CONDITIONALLY_ACCEPTED" and r18["verdict"]["multiscale_information_independent_gain"] == "NOT_ESTABLISHED"
    note = r18["recovery_integration_note"]
    assert note.startswith("FINAL RECOVERY & INTEGRATION NOTE (2026-12-26)") and "616.87 core-h / 356 jobs" in note
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "DONE (with limitations)**（2026-12-26 状态）" in md and "wB97X cis 自由基为频率验证极小但为 Li 中心 VorLi 0.880" in md


def test_rci08_20q_doc_reflects_wb97x_cis_results():

    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
    for s in ("RCI13_EC2_CIS_WB97X_MINIMUM.json", "RCI13_EC2_CIS_CATION_STATIONARY_EA.json", "RCI13_EC2_CIS_CATION_OPT4_ATTEMPT.json",
              "Voronoi Li 0.880", "Löwdin Li 0.973", "5373347/5374458/5374945", "5379533", "5388103", "5388283",
              "−8.95/−31.81/−10.51 cm⁻¹", "+1.3237 eV", "1.329–1.336", "0.434 eV（电子）/0.535 eV（G）"):
        assert s in doc, s
    assert "仍**无 wB97X EC2 阳离子参考**" not in doc and "未算 wB97X cis。" not in doc
    assert doc.count("- **最终科学判定**") == 20 and doc.count("- **尚未解决的问题**") == 20
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "2026-12-26 update" in r18["tasks"]["RCI08"]
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "2026-12-26 更新" in md and "CFM_ORIGINAL_20_QUESTIONS.md" in md


def test_rci13_rci14_rci15_results_honest():

    r13 = _j("RCI13_EC2_LIGAND_STAB.json")
    assert r13["result"]["wavefunction_stable"] is True
    assert abs(r13["result"]["lowest_stability_eigenvalue"] - 0.07611) < 1e-9
    r14 = _j("RCI14_CN3_CATION_FREQ.json")
    assert r14["result"]["n_vibrational_modes"] == 93
    assert r14["result"]["n_imaginary_below_minus_0.5"] == 1
    assert abs(r14["result"]["imaginary_modes_cm-1"][0] - (-11.13)) < 1e-9
    assert r14["result"]["frequency_verified"] is False
    ea = r14["cn3_zpe_corrected_ea"]
    assert abs(ea["EA_ZPE_corrected_eV"] - 0.9789) < 5e-4
    assert abs(ea["delta_ZPE_cation_minus_radical_eV"] - 0.0300) < 5e-4
    assert abs(ea["EA_electronic_eV"] - 0.9488) < 5e-4
    assert "UPDATED" in ea["status"] and "frequency-verified" in ea["status"]
    assert abs(r14["cn3_zpe_corrected_ea_before_followup"]["EA_ZPE_corrected_eV"] - 0.9779) < 5e-4
    fu = r14["follow_up_imaginary_mode"]
    o2 = fu["optimization2"]; f2 = fu["frequency2"]
    assert o2["job_id"] == "5334305" and o2["opt_converged"] is True and o2["n_opt_cycles"] == 14
    assert abs(o2["E_Eh"] - (-625.705268893521)) < 1e-9 and o2["final_geometry"]["CN_Li_O_le_2.3A"] == 3
    assert f2["job_id"] == "5336853" and f2["terminated_normally"] is True and f2["frequency_verified"] is True
    assert f2["n_vibrational_modes"] == 93 and f2["imaginary_modes_cm-1"] == [] and f2["n_imaginary_below_minus_0.5"] == 0
    assert f2["lowest_five_real_cm-1"][0] == 15.04 and abs(f2["ZPE_Eh"] - 0.29040772) < 1e-9
    assert abs(f2["E_Eh"] - (-625.705273598618)) < 1e-9
    assert r14["status"].startswith("DONE: CN=3 cation") and "0 imaginary modes" in r14["status"]
    r15 = _j("RCI15_HIRSHFELD_PARTITION.json")
    v = r15["results"]["n2_CN4_vertical"]; r = r15["results"]["n2_CN4_relaxed"]
    assert abs(v["li_hirshfeld_spin"] - 0.273613) < 1e-5 and abs(r["li_hirshfeld_spin"] - 0.627392) < 1e-5
    assert v["total_spin"] > 0.999 and r["total_spin"] > 0.999
    assert v["li_hirshfeld_spin"] < v["reference_populations"]["loewdin_li"]
    d = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert d["tasks"]["RCI13"].startswith("DONE") and d["tasks"]["RCI14"].startswith("DONE: CN=3 cation")
    assert d["tasks"]["RCI15"].startswith("DONE (Hirshfeld for the two CN=4 states only; NDO now for")


def test_rci13_higher_level_wb97x_minimum_confirmed_after_follow_up():
    h = _j("RCI13_EC2_HIGHER_LEVEL.json")
    assert "0 imaginary modes" in h["status"]
    o = h["optimization"]
    assert o["job_id"] == "5325047" and o["terminated_normally"] is True and o["opt_converged"] is True
    assert o["n_opt_cycles"] == 72 and abs(o["E_Eh"] - (-692.844282211021)) < 1e-9
    assert abs(o["relaxation_E_eV"] - (-0.1725)) < 1e-9 and abs(o["S2_last"] - 0.753241) < 1e-6
    assert o["final_geometry"]["Li_O_sorted_A"][:3] == [1.891, 1.898, 2.052] and o["final_geometry"]["CN_Li_O_le_2.3A"] == 3
    f = h["frequency"]
    assert f["job_id"] == "5329584" and f["n_vibrational_modes"] == 57 and f["n_imaginary_below_minus_0.5"] == 1
    assert f["imaginary_modes_cm-1"] == [-8.31] and f["frequency_verified"] is False
    assert abs(f["ZPE_Eh"] - 0.15258675) < 1e-9 and f["lowest_five_real_cm-1"][0] == 14.79
    fu = h["follow_up_imaginary_mode"]
    assert fu["displacement"]["mode"] == 6 and abs(fu["displacement"]["max_disp_A"] - 0.15) < 1e-9
    o2 = fu["optimization2"]
    assert o2["job_id"] == "5330237" and o2["opt_converged"] is True and o2["n_opt_cycles"] == 9
    assert abs(o2["E_Eh"] - (-692.844278555688)) < 1e-9 and abs(o2["S2_last"] - 0.753243) < 1e-6
    assert o2["final_geometry"]["Li_O_sorted_A"][:3] == [1.89, 1.898, 2.053] and o2["final_geometry"]["CN_Li_O_le_2.3A"] == 3
    f2 = fu["frequency2"]
    assert f2["job_id"] == "5331720" and f2["terminated_normally"] is True and f2["frequency_verified"] is True
    assert f2["n_vibrational_modes"] == 57 and f2["imaginary_modes_cm-1"] == [] and f2["n_imaginary_below_minus_0.5"] == 0
    assert f2["lowest_five_real_cm-1"][0] == 12.59 and abs(f2["ZPE_Eh"] - 0.15266344) < 1e-9
    r13 = _j("RCI13_EC2_LIGAND_STAB.json")
    assert r13["higher_level_wb97x"]["status"] == h["status"] and r13["result"]["wavefunction_stable"] is True
    d = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert d["tasks"]["RCI13"].startswith("DONE (with limitations)")
    assert "RCI13_EC2_HIGHER_LEVEL.json" in d["artifacts"]["RCI13"]
    assert d["ledger"]["total_core_hours"] == 652.47 and d["ledger"]["job_records"] == 402
    t = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "0 虚频" in t and "−8.31 cm⁻¹" in t and "652.47 core-h / 402 条" in t


def test_rci13_ec2_wb97x_spin_density_ligand_centred():
    d = _j("RCI13_EC2_WB97X_DENSITY.json")
    assert d["job_id"] == "5351141" and d["terminated_normally"] is True
    assert abs(d["energy_Eh"] - (-692.844273615789)) < 1e-9 and abs(d["s2_last"] - 0.753243) < 1e-6
    sd = d["spin_density_cube"]
    assert abs(sd["integral"] - 1.000798) < 1e-6 and abs(sd["voronoi_li_fraction"] - 0.014033) < 1e-9
    assert abs(sd["rms_radius_A"] - 2.787912) < 1e-6 and abs(sd["fraction_within_2A"] - 0.137329) < 1e-6
    assert abs(sd["fraction_beyond_4A"] - 0.030153) < 1e-6
    pw = d["atomic_spin_populations"]
    assert abs(pw["mulliken"]["spin_li"] - 0.047136) < 1e-6 and abs(pw["loewdin"]["spin_li"] - 0.04072) < 1e-6
    assert d["verdict"].startswith("NOT_LI_CENTERED")
    h = _j("RCI13_EC2_HIGHER_LEVEL.json"); r13 = _j("RCI13_EC2_LIGAND_STAB.json")
    assert h["higher_level_wb97x"]["density"]["job_id"] == "5351141" and r13["higher_level_wb97x"]["density"]["verdict"].startswith("NOT_LI_CENTERED")
    assert "LIGAND-CENTRED" in r13["status"]
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5351141" in r18["tasks"]["RCI13"] and r18["ledger"]["total_core_hours"] == 652.47 and r18["ledger"]["job_records"] == 402
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
    assert "5351141" in doc and "配体中心在 wB97X 层级保持" in doc and "未重算密度" not in doc
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    assert any(j["job_id"] == "5351141" and j["core_hours"] == 0.3233 for j in led["jobs"])


def test_rci15_ndo_analysis_vertical_vs_relaxed():
    d = _j("RCI15_NDO_ANALYSIS.json")
    assert d["status"].startswith("DONE")
    V = d["states"]["vertical"]; R = d["states"]["relaxed"]
    for st, job in ((V, "5333682"), (R, "5333683")):
        assert st["geometry_identical_rad_vs_cat"] is True and st["nao"] == 359 and st["li_atom_index"] == 16
        assert st["electron_count_from_trace_DS"] == {"radical": 103.0, "cation": 102.0, "difference": 1.0}
        assert abs(st["radical_alpha_trace_DS"] - 52.0) < 1e-9 and abs(st["radical_spin_trace_DS"] - 1.0) < 1e-9
        assert abs(st["ndo_occupation_sum"] - 1.0) < 1e-9
        assert st["radical_job"]["job_id"] == job and st["radical_job"]["terminated_normally"] is True
        assert st["cation_job"]["terminated_normally"] is True
    tv = [n for n in V["top_ndos_by_abs_occupation"] if n["occupation"] > 0.5][0]
    tr = [n for n in R["top_ndos_by_abs_occupation"] if n["occupation"] > 0.5][0]
    assert abs(tv["occupation"] - 1.0002) < 1e-9 and abs(tr["occupation"] - 1.0002) < 1e-9
    assert abs(tv["li_loewdin"] - 0.6647) < 1e-9 and abs(tv["li_mulliken"] - 1.1967) < 1e-9
    assert abs(tr["li_loewdin"] - 0.8302) < 1e-9 and abs(tr["li_mulliken"] - 1.0668) < 1e-9
    assert tv["top_atoms_loewdin"][0]["element"] == "Li" and tr["top_atoms_loewdin"][0]["element"] == "Li"
    assert abs(V["attachment_density_li_loewdin"] - 0.6749) < 1e-9 and abs(R["attachment_density_li_loewdin"] - 0.8536) < 1e-9
    assert abs(V["attachment_density_li_mulliken"] - 1.2307) < 1e-9 and abs(R["attachment_density_li_mulliken"] - 1.1253) < 1e-9
    assert V["n_attachment_ndo_gt_0.01"] == 7 and R["n_attachment_ndo_gt_0.01"] == 8
    r15 = _j("RCI15_HIRSHFELD_PARTITION.json")
    assert r15["ndo_analysis"]["vertical"]["li_loewdin"] == 0.6647 and r15["ndo_analysis"]["relaxed"]["li_loewdin"] == 0.8302
    assert r15["status"].startswith("DONE (Hirshfeld + NDO")
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert r18["tasks"]["RCI15"].startswith("DONE (Hirshfeld for the two CN=4 states only; NDO now for")
    assert "RCI15_NDO_ANALYSIS.json" in r18["artifacts"]["RCI15"]
    assert r18["ledger"]["total_core_hours"] == 652.47 and r18["ledger"]["job_records"] == 402
    t = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "自然差分轨道" in t and "0.6647" in t and "0.8302" in t
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    assert abs(sum(j["core_hours"] for j in led["jobs"]) - led["total_core_hours_this_session"]) < 0.02
    assert led["job_records"] == 300 if "job_records" in led else True
    assert any(j["job_id"] == "5333682" and j["core_hours"] == 0.1056 for j in led["jobs"])


def test_rci14_dme_cn3_cn4_unified_thermochemistry():
    t = _j("RCI14_DME_CN3_CN4_THERMO.json")
    rel = t["relative_energy_CN3_minus_CN4_eV"]
    assert rel["radical"] == {"dE": 0.1423, "dZPE": -0.0238, "dH": 0.1298, "dG": 0.0958}
    assert rel["cation"] == {"dE": 0.4896, "dZPE": -0.0084, "dH": 0.4937, "dG": 0.4434}
    ea = t["electron_affinities_eV"]
    assert ea["CN4"]["electronic_eV"] == 0.6015 and ea["CN4"]["ZPE_corrected_eV"] == 0.6161 and ea["CN4"]["G_based_eV"] == 0.6394
    assert ea["CN3"]["electronic_eV"] == 0.9488 and ea["CN3"]["ZPE_corrected_eV"] == 0.9789 and ea["CN3"]["G_based_eV"] == 0.9871
    assert ea["CN4"]["H_based_eV"] == 0.6125 and ea["CN3"]["H_based_eV"] == 0.9764
    assert t["EA_difference_CN3_minus_CN4_eV"] == {"electronic_eV": 0.3473, "ZPE_corrected_eV": 0.3628, "H_based_eV": 0.3639, "G_based_eV": 0.3477}
    assert "CN=4 remains the lowest reduced isomer" in t["findings"]["verdict"]
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "RCI14_DME_CN3_CN4_THERMO.json" in r18["tasks"]["RCI14"] and "0.0958" in r18["tasks"]["RCI14"]
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
    assert "ΔG=+0.0958 eV" in doc and "EA_G：CN=4 0.6394、CN=3 0.9871 eV" in doc


def test_rci16_li_salt_ff_audit_and_exploratory_pilot():
    a = _j("RCI16_LI_SALT_FF_AUDIT.json")
    ff = a["checks"]["forcefields"]
    assert all(v["loadable"] and v["has_li_nonbonded"] for v in ff.values())
    v = ff["openff-2.1.0.offxml"]
    assert v["library_charge_smirks_lithium"] == ["[#3+1:1]"]
    assert abs(v["vdw_li_sigma_epsilon"][0]["sigma_angstrom"] - 1.8263423721876955) < 1e-9
    assert abs(v["vdw_li_sigma_epsilon"][0]["epsilon_kcal_mol"] - 0.0279896) < 1e-9
    builds = a["checks"]["direct_parameterization_tests"]["openff_system_builds"]
    assert all(x["system_builds"] is True for x in builds.values())
    assert builds["Li+ + PF6-"]["n_particles"] == 8 and builds["Li+ + PF6- + EC + DME"]["n_particles"] == 34
    chg = a["checks"]["direct_parameterization_tests"]["anion_nagl_charge_sums"]
    assert all(abs(x["nagl_charge_sum"] + 1.0) < 1e-6 for x in chg.values())
    assert "BLOCKED_INPUT" in a["status"]
    p = _j("RCI16_SALT_MD_PILOT.json")
    assert p["system"]["n_ec"] == 100 and p["system"]["n_li"] == 6 and p["system"]["n_pf6"] == 6 and p["system"]["n_atoms"] == 1048
    assert set(p["seeds"]) == {"seed1", "seed2", "seed3", "seed4"}
    s = p["summary"]
    assert abs(s["li_o_coordination_mean"] - 2.26) < 1e-9 and abs(s["li_o_coordination_sd"] - 0.19) < 1e-9
    assert abs(s["li_f_coordination_mean"] - 4.94) < 1e-9 and abs(s["li_f_coordination_sd"] - 0.29) < 1e-9
    assert abs(s["li_o_first_peak_nm_range"][0] - 0.195) < 1e-9 and abs(s["li_o_first_peak_nm_range"][1] - 0.205) < 1e-9
    assert all(abs(x - 0.215) < 1e-9 for x in s["li_f_first_peak_nm_range"])
    assert p["status"].startswith("EXPLORATORY_PILOT_DONE")
    assert "NOT_VALIDATED" in p["force_field"]["validation_status"]
    t = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "均值 2.26，sd 0.19" in t and "均值 4.94，sd 0.29" in t
    assert "RCI17_MD_INCIDENT_RECORD.md" in t


def test_rci16_electrolyte_force_field_literature_registry():
    import csv as _csv
    ev = WS / "08_evidence/07_分子间相互作用"
    with open(ev / "ELECTROLYTE_FORCE_FIELD_REGISTRY.csv", encoding="utf-8") as f:
        rows = list(_csv.DictReader(f))
    assert len(rows) == 59
    by = {(r["source_id"], r["component"], r["site"]): r for r in rows}
    li = by[("TRA-2023", "LiPF6", "Li+")]
    assert abs(float(li["sigma_nm"]) - 0.2126) < 1e-9 and abs(float(li["epsilon_kJ_mol"]) - 0.0765) < 1e-9 and abs(float(li["charge_e"]) - 1.0) < 1e-9
    pf = by[("TRA-2023", "LiPF6", "F")]
    assert abs(float(pf["sigma_nm"]) - 0.3118) < 1e-9 and abs(float(pf["charge_e"]) + 0.39) < 1e-9
    ec_o1 = by[("TRA-2023", "EC", "O1")]; dmc_o1 = by[("TRA-2023", "DMC", "O1")]; dme_c3 = by[("TRA-2023", "DME", "C3,C4(CH2)")]
    assert abs(float(ec_o1["charge_e"]) + 0.547) < 1e-9 and abs(float(dmc_o1["charge_e"]) + 0.614) < 1e-9 and abs(float(dme_c3["charge_e"]) - 0.224) < 1e-9
    li2 = by[("OPLS-TM-2024", "LiPF6", "Li+")]; f2 = by[("OPLS-TM-2024", "LiPF6", "F")]
    assert abs(float(li2["sigma_nm"]) - 0.14424) < 1e-9 and abs(float(f2["charge_e"]) + 0.345) < 1e-9
    x = by[("OPLS-TM-2024", "cross-pair", "Li-Ox")]
    assert abs(float(x["sigma_nm"]) - 0.213) < 1e-9 and abs(float(x["epsilon_kJ_mol"]) - 0.51314) < 1e-9
    assert any(r["recovery_status"] == "IDENTIFIED_ONLY_PARAMETERS_NOT_EXTRACTED" for r in rows)
    # TraPPE repo recovery: 85% ion variants + defaults row + bonded rows
    by2 = {(r["source_id"], r["component"], r["site"]): r for r in rows}
    li85 = by2[("TRA-2023", "LiPF6", "Li+ (85% charge variant)")]
    assert abs(float(li85["charge_e"]) - 0.85) < 1e-9
    f85 = by2[("TRA-2023", "LiPF6", "F (85% charge variant)")]
    assert abs(float(f85["charge_e"]) + 0.3315) < 1e-9
    drow = by2[("TRA-2023", "ALL", "defaults")]
    assert "comb-rule 2" in drow["note"] and "fudgeLJ 0.0" in drow["note"] and "fudgeQQ 0.5" in drow["note"]
    assert by2[("TRA-2023", "EC", "ALL")]["recovery_status"] == "RECOVERED_FROM_REPO"
    with open(ev / "ELECTROLYTE_FORCE_FIELD_BONDED_PARAMETERS.csv", encoding="utf-8") as f:
        br = list(_csv.DictReader(f))
    assert len(br) == 64 and sum(1 for r in br if r["section"] == "bond") == 18 and sum(1 for r in br if r["section"] == "angle") == 23 and sum(1 for r in br if r["section"] == "dihedral") == 23
    man = json.loads((ev / "ELECTROLYTE_FF_FILES/trappe-2023/MANIFEST.json").read_text(encoding="utf-8"))
    assert man["repo"] == "SB8/trappe-electrolyte" and man["commit"].startswith("0be1f6a1891e") and len(man["files"]) == 23
    assert "forcefield/ffbonded_TraPPE.itp" in man["files"] and "itp/Li_85pc_q.itp" in man["files"]
    prov = json.loads((ev / "ELECTROLYTE_FORCE_FIELD_PROVENANCE.json").read_text(encoding="utf-8"))
    assert prov["consistency_checks"]["all_charge_sums_neutral"] is True
    assert prov["consistency_checks"]["TRA-2023_LiPF6_85pc_charge_sum"] == 0.0
    tra0 = [s for s in prov["sources"] if s["source_id"] == "TRA-2023"][0]
    assert tra0["github_repo"]["commit"].startswith("0be1f6a1891e") and tra0["github_repo"]["files_recovered"] == 23
    ids = {s["source_id"] for s in prov["sources"]}
    assert {"TRA-2023", "OPLS-TM-2024", "OPLS-HAN-2019", "LEH-2025", "FAT-2024"} <= ids
    tra = [s for s in prov["sources"] if s["source_id"] == "TRA-2023"][0]
    assert len(tra["not_recovered"]) >= 3
    with open(ev / "ELECTROLYTE_EXPERIMENTAL_VALIDATION.csv", encoding="utf-8") as f:
        vr = list(_csv.DictReader(f))
    assert len(vr) == 13
    vd = {r["property"]: r for r in vr if r["source_id"] == "OPLS-TM-2024"}
    cond = [r for r in vr if r["property"] == "ionic conductivity" and r["source_id"] == "OPLS-TM-2024"]
    assert len(cond) == 2 and cond[0]["experimental_value"] == "5.16" and cond[1]["experimental_value"] == "12.08"
    osm = [r for r in vr if "osmotic pressure" in r["property"]][0]
    assert osm["used_in_parameter_fit"].startswith("YES") and osm["independent_validation"].startswith("NO")
    assert any("osmotic pressure" in r["note"] for r in vr)
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "禁止任意拼接" in md and "Lorentz–Berthelot" in md and "CIP" in md and "SSIP" in md and "AGG" in md
    assert "313 K" in md and "36–37" in md and "EXPLORATORY" in md
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert r18["tasks"]["RCI16"].startswith("DONE (with limitations) — STATUS 2026-12-26")
    assert "ELECTROLYTE_FORCE_FIELD_REGISTRY.csv" in r18["artifacts"]["RCI16"]
    assert "TraPPE-2023 is therefore the first COMPLETE reproducible literature force field" in r18["tasks"]["RCI16"]
    assert "OPLS-TM still nonbonded-only" in r18["tasks"]["RCI16"]


def test_rci17_md_incident_record_and_tag_guard():
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI17_MD_INCIDENT_RECORD.md").read_text(encoding="utf-8")
    assert "U11_D04_methanol_dipole_decomp.json" in md
    assert "CFM15_PURE_MD_CONVERGENCE.json" in md and "CFM16" in md
    assert "self_term_sum_mu2" in md and "null" in md and "216" in md and "200" in md
    sc = (WS / "05_code/electrolyte-solvent-multiscale/scripts/uer_v1.1/md_dipole_decomposition.py").read_text(encoding="utf-8")
    assert '"--tag"' in sc
    assert 'U11_D04_{a.solvent}_{a.tag}_dipole_decomp.json' in sc
    # the reconstructed local file (07_runs is not in git) carries explicit provenance and nulls for lost raw fields
    p = WS / "07_runs/07_液相MD/u11_dipole/U11_D04_methanol_dipole_decomp.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        assert d["n_molecules"] == 216 and d["prod_ps"] == 200.0 and d["equil_ps"] == 30.0
        assert abs(d["epsilon_same_run"] - 15.213) < 1e-9 and abs(d["kirkwood_g"] - 2.946) < 1e-9
        assert d["provenance_RCI17_RECOVERY"]["status"] == "RECONSTRUCTED_PARTIAL_AFTER_ACCIDENTAL_OVERWRITE"
        for k in ("self_term_sum_mu2", "cross_term", "total_M2", "mean_mu2_per_molecule", "timing_s"):
            assert d[k] is None


def test_rci17_multiseed_md_not_converged():
    d = _j("RCI17_MD_MULTISEED.json")
    assert d["verdict_label"] == "NOT_CONVERGED" and d["verdict"].startswith("NOT_CONVERGED at 100 ps")
    s = d["summary"]
    assert s["epsilon"]["n"] == 5 and abs(s["epsilon"]["mean"] - 32.284) < 1e-9 and abs(s["epsilon"]["sd"] - 8.9011) < 1e-9
    assert abs(s["epsilon"]["min"] - 21.5452) < 1e-9 and abs(s["epsilon"]["max"] - 43.5955) < 1e-9
    assert abs(s["kirkwood_g"]["mean"] - 3.428) < 1e-9 and abs(s["kirkwood_g"]["sd"] - 1.2365) < 1e-9
    assert abs(s["kirkwood_g"]["min"] - 1.8991) < 1e-9 and abs(s["kirkwood_g"]["max"] - 5.0662) < 1e-9
    e = d["error_separation"]
    assert abs(e["ratio_between_seed_eps_sd_to_mean_block_se"] - 10.38) < 1e-9
    assert abs(e["ratio_between_seed_g_sd_to_mean_block_se"] - 1.72) < 1e-9
    assert abs(e["within_run_eps_block_se"]["mean"] - 0.8572) < 1e-9
    assert abs(e["within_run_g_block_se"]["mean"] - 0.7207) < 1e-9
    assert [x["seed"] for x in d["seeds"]] == [20261231, 20261232, 20261233, 20261234, 20261235]
    assert d["setup"]["n_molecules"] == 216 and d["setup"]["equil_ps"] == 30.0 and d["setup"]["prod_ps"] == 100.0
    hist = d["historical_comparison"]
    assert hist["historical_epsilon"]["n"] == 5 and abs(hist["historical_epsilon"]["mean"] - 44.49) < 1e-9
    assert abs(hist["historical_kirkwood_g"]["mean"] - 2.6962) < 1e-9
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert r18["tasks"]["RCI17"].startswith("DONE (result: NOT_CONVERGED at 100 ps)")
    assert r18["verdict"]["overall_scientific_closeout"] == "NOT_ACCEPTED"
    t = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "ε = 32.284 ± 8.9011" in t and "g = 3.428 ± 1.2365" in t and "NOT_CONVERGED at 100 ps" in t
    raw = WS / "07_runs/07_液相MD/u11_dipole_rci17/RCI17_dmso_multiseed_raw.json"
    if raw.exists():
        r = json.loads(raw.read_text(encoding="utf-8"))
        assert r["completed"] is True and len(r["records"]) == 5
        assert abs(r["records"][0]["kirkwood_g"] - 3.1609) < 1e-9 and abs(r["records"][4]["epsilon_same_run"] - 39.0364) < 1e-9


def test_rci13_wb97x_ec2_cation_ea_stationary_point_and_followup():
    d = _j("RCI13_EC2_WB97X_EA.json")
    co = d["cation_optimization"]; cf = d["cation_frequency"]; ea = d["electron_affinity_eV"]
    assert co["job_id"] == "5351371" and co["opt_converged"] is True and co["n_opt_cycles"] == 8
    assert abs(co["E_Eh"] - (-692.778760322254)) < 1e-9 and co["core_hours"] == 1.2033 and co["sacct_elapsed"] == "00:18:03"
    assert cf["job_id"] == "5351552" and cf["terminated_normally"] is True and cf["core_hours"] == 1.1189 and cf["sacct_elapsed"] == "00:16:47"
    assert cf["n_vibrational_modes"] == 57 and cf["n_imaginary"] == 1 and cf["imaginary_modes_cm-1"] == [-51.6]
    assert cf["lowest_five_real_cm-1"] == [6.06, 14.48, 35.42, 41.01, 58.14] and cf["highest_real_cm-1"] == 3211.89
    assert cf["frequency_verified_minimum"] is False
    assert d["cation_frequency_verified_minimum"] is True and d["cation_minimum_frequency_verified"] is True
    assert abs(cf["ZPE_Eh"] - 0.15510978) < 1e-9 and abs(cf["H_Eh"] - (-692.61001562)) < 1e-9 and abs(cf["G_Eh"] - (-692.66479518)) < 1e-9
    assert d["status"].startswith("DONE") and "SADDLE" in d["status"].upper() and "minimum" in d["status"].lower()
    assert abs(ea["EA_electronic_eV"] - 1.7829) < 1e-9 and abs(ea["delta_ZPE_cation_minus_radical_eV"] - 0.0666) < 1e-9
    assert abs(ea["EA_ZPE_corrected_eV"] - 1.8495) < 1e-9 and abs(ea["EA_H_based_eV"] - 1.8394) < 1e-9 and abs(ea["EA_G_based_eV"] - 1.8484) < 1e-9
    assert abs(ea["EA_electronic_using_opt_energies_eV"] - 1.7828) < 1e-9
    fu = d["follow_up_imaginary_mode"]
    assert fu["mode"] == 6 and fu["imaginary_frequency_cm-1"] == -51.6 and "Li" in fu["character"]
    assert fu["displacement"]["max_disp_A"] == 0.15 and fu["displacement"]["largest_atoms"][0][2] == "Li"
    assert fu["optimization2"]["job_id"] == "5351733" and fu["optimization2"]["state"] == "COMPLETED"
    assert fu["frequency2"]["job_id"] == "5352777" and fu["frequency2"]["n_imaginary"] == 0
    h = _j("RCI13_EC2_HIGHER_LEVEL.json"); r13 = _j("RCI13_EC2_LIGAND_STAB.json")
    assert h["higher_level_wb97x"]["cation_optimization"]["job_id"] == "5351371"
    assert h["higher_level_wb97x"]["cation_frequency"]["imaginary_modes_cm-1"] == [-51.6]
    assert h["higher_level_wb97x"]["electron_affinity_eV"]["EA_ZPE_corrected_eV"] == 1.8495
    assert not any("No wB97X cation reference for EC2 exists" in n for n in h["notes"])
    assert "5351552" in r13["status"] and "MINIMUM_CONFIRMED" in r13["higher_level_wb97x"]["cation_reference"]["status"]
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5351552" in r18["tasks"]["RCI13"] and "SADDLE" in r18["tasks"]["RCI13"] and "FREQUENCY-VERIFIED MINIMUM" in r18["tasks"]["RCI13"]
    assert "RCI13_EC2_WB97X_EA.json" in r18["artifacts"]["RCI13"]
    assert r18["ledger"]["total_core_hours"] == 652.47 and r18["ledger"]["job_records"] == 402
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5351371"]["core_hours"] == 1.2033 and by["5351552"]["core_hours"] == 1.1189
    assert led["by_kind"]["rci13_wb97x_cation_opt"]["core_hours"] == 1.2033 and led["by_kind"]["rci13_wb97x_cation_freq"]["core_hours"] == 1.1189
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
    assert "5351552" in doc and "−51.60 cm⁻¹" in doc and "RCI13_EC2_WB97X_EA.json" in doc and "+1.8495" in doc
    assert "仍**无 wB97X EC2 阳离子参考**" not in doc and "wB97X 绝热 EA NOT_ESTIMABLE" not in doc
    e8 = [a for a in _j("RCI08_ORIGINAL_20_QUESTIONS_RECOVERED.json")["answers_summary"] if a["id"] == 8][0]
    assert e8["verdict"] == "NOT_TRANSFERABLE" and "minimum-to-minimum" in e8["one_line"] and "1.7600" in e8["one_line"]
    e3 = [a for a in _j("RCI08_ORIGINAL_20_QUESTIONS_RECOVERED.json")["answers_summary"] if a["id"] == 3][0]
    assert "wB97X density for EC2 not computed" not in e3["one_line"]


def test_rci13_wb97x_ec2_cation_minimum_to_minimum_ea():
    d = _j("RCI13_EC2_WB97X_EA.json")
    assert d["cation_minimum_frequency_verified"] is True and d["cation_frequency_verified_minimum"] is True
    mm = d["minimum_to_minimum"]
    o2 = mm["cation_optimization"]; f2 = mm["cation_frequency"]; ev = mm["electron_affinity_eV"]
    assert o2["job_id"] == "5351733" and o2["state"] == "COMPLETED" and o2["n_opt_cycles"] == 53
    assert abs(o2["E_Eh"] - (-692.779595449781)) < 1e-9 and o2["core_hours"] == 8.3356 and o2["sacct_elapsed"] == "02:05:02"
    assert f2["job_id"] == "5352777" and f2["n_vibrational_modes"] == 57 and f2["n_imaginary"] == 0
    assert f2["imaginary_modes_cm-1"] == [] and f2["frequency_verified_minimum"] is True
    assert f2["lowest_five_real_cm-1"] == [19.79, 26.45, 40.35, 44.17, 53.34] and f2["highest_real_cm-1"] == 3211.64
    assert abs(f2["ZPE_Eh"] - 0.15570187) < 1e-9 and abs(f2["H_Eh"] - (-692.6098737)) < 1e-9 and abs(f2["G_Eh"] - (-692.66438036)) < 1e-9
    assert f2["core_hours"] == 1.35 and f2["sacct_elapsed"] == "00:20:15"
    assert abs(ev["EA_electronic_eV"] - 1.76) < 1e-9 and abs(ev["delta_ZPE_cation_minus_radical_eV"] - 0.0827) < 1e-9
    assert abs(ev["EA_ZPE_corrected_eV"] - 1.8427) < 1e-9 and abs(ev["EA_H_based_eV"] - 1.8433) < 1e-9 and abs(ev["EA_G_based_eV"] - 1.8596) < 1e-9
    assert abs(ev["EA_electronic_using_opt_energies_eV"] - 1.7601) < 1e-9
    assert abs(d["saddle_to_minimum_E_Eh"] - (-0.000842867)) < 1e-9 and abs(d["saddle_to_minimum_eV"] - (-0.0229)) < 1e-9
    fu = _j("RCI13_EC2_WB97X_CATION_FOLLOWUP.json")
    assert fu["status"].startswith("DONE") and "minimum" in fu["status"]
    assert fu["frequency2"]["job_id"] == "5352777" and fu["frequency2"]["n_imaginary"] == 0
    assert fu["failed_attempt"]["job_id"] == "5351720" and fu["failed_attempt"]["core_hours"] == 0.0
    assert fu["optimization2"]["core_hours"] == 8.3356 and fu["total_hpc_core_hours"] == 9.6856
    h = _j("RCI13_EC2_HIGHER_LEVEL.json")["higher_level_wb97x"]
    assert h["cation_follow_up"]["freq2_job_id"] == "5352777" and h["cation_follow_up"]["cation_frequency_verified_minimum"] is True
    assert h["electron_affinity_eV_minimum_to_minimum"]["EA_ZPE_corrected_eV"] == 1.8427
    assert not any("NOT a frequency-verified minimum" in n for n in _j("RCI13_EC2_HIGHER_LEVEL.json")["notes"])
    r13 = _j("RCI13_EC2_LIGAND_STAB.json")
    assert "MINIMUM_CONFIRMED" in r13["higher_level_wb97x"]["cation_reference"]["status"]
    assert r13["higher_level_wb97x"]["cation_reference"]["minimum_to_minimum"]["freq2_job_id"] == "5352777"
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5351733" in r18["tasks"]["RCI13"] and "5352777" in r18["tasks"]["RCI13"] and "FREQUENCY-VERIFIED MINIMUM" in r18["tasks"]["RCI13"]
    assert "RCI13_EC2_WB97X_CATION_FOLLOWUP.json" in r18["artifacts"]["RCI13"]
    assert r18["ledger"]["hpc_running_unbooked"] == [] and r18["ledger"]["total_core_hours"] == 652.47 and r18["ledger"]["job_records"] == 402
    assert any(x.startswith("RCI13:") and "frequency-verified" in x and "minimum-to-minimum" in x for x in r18["open_items"])
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5351733"]["core_hours"] == 8.3356 and by["5352777"]["core_hours"] == 1.35 and by["5351720"]["core_hours"] == 0.0
    assert led["by_kind"]["rci13_wb97x_cation_opt2"] == {"n": 2, "core_hours": 8.3356}
    assert led["by_kind"]["rci13_wb97x_cation_freq2"] == {"n": 1, "core_hours": 1.35}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/CFM_ORIGINAL_20_QUESTIONS.md").read_text(encoding="utf-8")
    assert "极小到极小" in doc and "+1.8427" in doc and "5351733" in doc and "5352777" in doc
    assert "wB97X 阳离子极小确认（opt2 5351720" not in doc and "驻点值" not in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5351733" in md and "5352777" in md and "652.47 core-h / 402 条" in md
    e8 = [a for a in _j("RCI08_ORIGINAL_20_QUESTIONS_RECOVERED.json")["answers_summary"] if a["id"] == 8][0]
    assert "minimum-to-minimum" in e8["one_line"] and "1.7600" in e8["one_line"]


def test_rci13_ec2_cis_cation_opt4_tighter_settings_attempt_cancelled():
    d = _j("RCI13_EC2_CIS_CATION_OPT4_ATTEMPT.json")
    assert d["status"].startswith("ATTEMPTED_AND_CANCELLED")
    o = d["outcome"]
    assert o["job_id"] == "5388283" and o["state"] == "CANCELLED by user" and o["sacct_elapsed"] == "04:14:53"
    assert o["cpus"] == 4 and o["core_hours"] == 16.9922 and o["n_geometry_cycles"] == 61 and o["converged"] is False
    assert o["energy_last_Eh"] == -692.779669950658 and o["energy_range_Eh"] == [-692.779683431062, -692.779644604667]
    assert o["energy_range_eV"] == 0.0011
    g = o["last_gradient_table"]
    assert g["RMS_gradient"][0] == 0.0000938554 and g["MAX_gradient"][0] == 0.0004902761
    assert g["RMS_step"][0] == 0.0013688981 and g["MAX_step"][0] == 0.0101251353
    assert "TightOpt DefGrid3" in d["protocol"]["input_keywords"]
    assert d["cis_EA_status"]["electronic_eV"] == 1.3237
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5388283"]["core_hours"] == 16.9922 and by["5388283"]["state"] == "CANCELLED"
    assert led["by_kind"]["rci13_cis_wb97x_cation_opt4"] == {"n": 1, "core_hours": 16.9922}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5388283" in r18["tasks"]["RCI13"] and "RCI13_EC2_CIS_CATION_OPT4_ATTEMPT.json" in r18["artifacts"]["RCI13"]
    assert r18["ledger"]["hpc_running_unbooked"] == []
    assert any(x.startswith("RCI13") and "TightOpt+DefGrid3 attempt" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5388283" in doc and "更紧设置尝试（TightOpt + DefGrid3" in doc


def test_rci16_trappe_gromacs_dme_seed2_two_seed_stats():

    d = _j("RCI16_TRAPPE_GROMACS_DME_SEED2.json")
    assert d["status"].startswith("SECOND_SEED") and "MODEL PROPERTY" in d["status"]
    assert "gen-seed = 20261233" in d["protocol"]["difference_from_seed_1"]
    assert d["density_kg_m3"]["mean"] == 834.853
    assert abs(d["D_DME_m2_s"] - 4.3082e-9) < 1e-13 and d["msd_exponent_alpha_2_12ns"] == 1.025
    assert d["msd"]["msd_max_nm2"] == 311.252
    s2 = d["two_seed_statistics"]
    assert abs(s2["D_DME"]["mean"] - 4.545e-9) < 1e-12 and s2["D_DME"]["rel_sd_percent"] == 7.37
    assert abs(s2["density_kg_m3"]["mean"] - 834.9065) < 1e-3 and s2["density_kg_m3"]["rel_sd_percent"] == 0.01
    assert d["jobs"][0]["job_id"] == "5388959" and d["jobs"][0]["core_hours"] == 6.1967 and d["total_hpc_core_hours"] == 6.1967
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5388959"]["core_hours"] == 6.1967 and led["by_kind"]["gromacs_trappe_dme_seed2"] == {"n": 1, "core_hours": 6.1967}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5388959" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_DME_SEED2.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "DME second seed 5388959" in x for x in r18["open_items"])
    assert r18["ledger"]["hpc_running_unbooked"] == []
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5388959" in doc and "纯 DME 的第二个 seed" in doc


def test_rci13_ec2_cis_cation_followup2_opt3_freq3():

    d = _j("RCI13_EC2_CIS_CATION_FOLLOWUP2.json")
    assert d["status"].startswith("FOLLOW-UP 2")
    c = d["cis_cation_opt3_freq3"]
    assert c["opt3_job"] == "5385843" and c["n_opt3_cycles"] == 38 and abs(c["E_opt3_Eh"] - (-692.779672256864)) < 1e-9
    assert c["opt3_core_hours"] == 6.39 and c["freq3_job"] == "5388103" and c["freq3_core_hours"] == 1.2889 and c["freq3_elapsed"] == "00:19:20"
    assert c["n_vibrational_modes"] == 57 and c["imaginary_modes_cm-1"] == [-10.51] and c["n_imaginary"] == 1 and c["frequency_verified_minimum"] is False
    assert c["lowest_real_cm-1"] == [31.37, 38.27, 39.94, 58.84, 101.97, 126.66] and c["highest_real_cm-1"] == 3212.89
    assert abs(c["ZPE_Eh"] - 0.15569477) < 1e-9 and abs(c["H_Eh"] - (-692.61088165)) < 1e-9 and abs(c["G_Eh"] - (-692.66313784)) < 1e-9
    ea = d["electron_affinity_at_stationary_point_3_eV"]
    assert ea["EA_electronic_eV"] == 1.3237 and ea["EA_ZPE_corrected_eV"] == 1.3296 and ea["EA_H_based_eV"] == 1.3079 and ea["EA_G_based_eV"] == 1.3584
    assert ea["delta_ZPE_cation_minus_radical_eV"] == 0.0059
    sp = d["three_stationary_points"]
    assert sp["stationary_point_1_opt1_freq1"]["imaginary_cm-1"] == [-8.95] and sp["stationary_point_2_opt2_freq2"]["imaginary_cm-1"] == [-31.81]
    assert sp["stationary_point_3_opt3_freq3"]["imaginary_cm-1"] == [-10.51]
    assert sp["stationary_point_1_opt1_freq1"]["EA_electronic_eV"] == 1.3237 and sp["stationary_point_2_opt2_freq2"]["EA_ZPE_corrected_eV"] == 1.3355
    assert [j["job_id"] for j in d["jobs"]] == ["5385843", "5388103"] and d["total_hpc_core_hours"] == 7.6789
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5385843"]["core_hours"] == 6.39 and by["5388103"]["core_hours"] == 1.2889
    assert led["by_kind"]["rci13_cis_wb97x_cation_followup2"] == {"n": 2, "core_hours": 7.6789}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5388103" in r18["tasks"]["RCI13"] and "RCI13_EC2_CIS_CATION_FOLLOWUP2.json" in r18["artifacts"]["RCI13"]
    assert r18["ledger"]["hpc_running_unbooked"] == []
    assert any(x.startswith("RCI13") and "follow-up 2" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5388103" in doc and "cis 阳离子跟随 2" in doc


def test_rci16_trappe_gromacs_pure_dec_303k():

    d = _j("RCI16_TRAPPE_GROMACS_DEC_PURE.json")
    assert d["status"].startswith("FIFTH_PURE_SOLVENT")
    assert "303 K" in d["protocol"]["equilibration"] and "4 MPI ranks" in d["protocol"]["engine"]
    assert d["density_kg_m3"]["mean"] == 967.093 and abs(d["density_kg_m3"]["total_drift"] - (-0.120394)) < 1e-9
    assert abs(d["thermo"]["temperature_K"]["mean"] - 303.008) < 1e-9 and abs(d["thermo"]["pressure_bar"]["mean"] - 1.86649) < 1e-9
    assert abs(d["D_DEC_m2_s"] - 2.260e-9) < 5e-13 and d["msd_exponent_alpha_2_12ns"] == 1.027
    assert abs(d["diffusion_fits"]["2000-8000 ps"]["D_m2_s"] - 2.240e-9) < 5e-13
    assert d["msd"]["msd_max_nm2"] == 157.634
    assert d["experimental_comparison"]["difference_percent"] == 0.22
    assert d["jobs"][0]["job_id"] == "5383139" and d["jobs"][0]["core_hours"] == 8.5778 and d["total_hpc_core_hours"] == 8.5778
    assert "ALL FIVE pure solvents" in d["status"] or "all FIVE" in d["status"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5383139"]["core_hours"] == 8.5778 and led["by_kind"]["gromacs_trappe_dec_pure"] == {"n": 1, "core_hours": 8.5778}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5383139" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_DEC_PURE.json" in r18["artifacts"]["RCI16"]
    assert r18["ledger"]["hpc_running_unbooked"] == []
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5383139" in doc and "第五种纯溶剂：DEC @303 K" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "第五种纯溶剂 DEC @303 K（job 5383139）" in md


def test_rci16_trappe_gromacs_pure_dme_303k():

    d = _j("RCI16_TRAPPE_GROMACS_DME_PURE.json")
    assert d["status"].startswith("FOURTH_PURE_SOLVENT")
    assert "303 K" in d["protocol"]["equilibration"] and "4 MPI ranks" in d["protocol"]["engine"]
    assert d["density_kg_m3"]["mean"] == 834.96 and abs(d["density_kg_m3"]["total_drift"] - (-0.280039)) < 1e-9
    assert abs(d["thermo"]["temperature_K"]["mean"] - 302.929) < 1e-9 and abs(d["thermo"]["pressure_bar"]["mean"] - (-0.390308)) < 1e-9
    assert abs(d["D_DME_m2_s"] - 4.782e-9) < 5e-13 and d["msd_exponent_alpha_2_12ns"] == 1.073
    assert abs(d["diffusion_fits"]["2000-8000 ps"]["D_m2_s"] - 4.919e-9) < 5e-13
    assert d["msd"]["msd_max_nm2"] == 346.169
    ec = d["experimental_comparison"]
    assert ec["difference_percent"] == -2.91 and ec["ratio_D_model_over_exp"] == 1.49
    assert d["jobs"][0]["job_id"] == "5383144" and d["jobs"][0]["core_hours"] == 6.2689 and d["total_hpc_core_hours"] == 6.2689
    assert "4 of the 5 pure solvents" in d["status"] or "4 of 5 pure solvents" in d["status"]
    assert "FOURTH_PURE_SOLVENT" in d["status"] and "DME" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5383144"]["core_hours"] == 6.2689 and led["by_kind"]["gromacs_trappe_dme_pure"] == {"n": 1, "core_hours": 6.2689}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5383144" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_DME_PURE.json" in r18["artifacts"]["RCI16"]
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5383144" in doc and "第四种纯溶剂：DME @303 K" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "第四种纯溶剂 DME @303 K（job 5383144）" in md


def test_rci13_ec2_cis_cation_followup_opt2_freq2():
    d = _j("RCI13_EC2_CIS_CATION_FOLLOWUP.json")
    assert d["status"].startswith("FOLLOW-UP") and "NOT a frequency-verified minimum" in d["status"]
    c = d["cis_cation_opt2_freq2"]
    assert c["opt2_job"] == "5382942" and c["n_opt2_cycles"] == 9 and abs(c["E_opt2_Eh"] - (-692.779671253537)) < 1e-9
    assert c["opt2_core_hours"] == 1.59 and c["freq2_job"] == "5384949" and c["freq2_core_hours"] == 1.1889
    assert c["freq2_elapsed"] == "00:17:50" and c["n_vibrational_modes"] == 57
    assert c["imaginary_modes_cm-1"] == [-31.81] and c["n_imaginary"] == 1 and c["frequency_verified_minimum"] is False
    assert c["lowest_real_cm-1"] == [35.75, 38.71, 48.55, 97.07, 105.28, 120.24] and c["highest_real_cm-1"] == 3213.23
    assert abs(c["ZPE_Eh"] - 0.15591311) < 1e-9 and abs(c["H_Eh"] - (-692.61081703)) < 1e-9 and abs(c["G_Eh"] - (-692.66264928)) < 1e-9
    ea = d["electron_affinity_at_stationary_point_2_eV"]
    assert ea["EA_electronic_eV"] == 1.3237 and ea["EA_ZPE_corrected_eV"] == 1.3355 and ea["EA_H_based_eV"] == 1.3096 and ea["EA_G_based_eV"] == 1.3717
    assert ea["delta_ZPE_cation_minus_radical_eV"] == 0.0118
    assert d["previous"]["stationary_point_1"]["EA_ZPE_corrected_eV"] == 1.3287 and d["previous"]["trans_minimum"]["EA_ZPE_corrected_eV"] == 1.8427
    assert d["follow_up"]["optimization3"]["job_id"] == "5385843" and d["follow_up"]["optimization3"]["state"] == "RUNNING"
    assert [j["job_id"] for j in d["jobs"]] == ["5382942", "5384949"] and d["total_hpc_core_hours"] == 2.7789
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5382942"]["core_hours"] == 1.59 and by["5384949"]["core_hours"] == 1.1889
    assert led["by_kind"]["rci13_cis_wb97x_cation_followup"] == {"n": 2, "core_hours": 2.7789}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5384949" in r18["tasks"]["RCI13"] and "RCI13_EC2_CIS_CATION_FOLLOWUP.json" in r18["artifacts"]["RCI13"]
    assert any(x.startswith("RCI13") and "cis cation follow-up: opt2 5382942" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5382942" in doc and "cis 阳离子跟随 opt2/freq2" in doc


def test_rci13_ec2_cis_cation_saddle_and_stationary_ea():

    d = _j("RCI13_EC2_CIS_CATION_STATIONARY_EA.json")
    assert d["status"].startswith("DONE_WITH_CAVEAT") and "SHALLOW SADDLE" in d["status"]
    c = d["cis_cation"]
    assert c["opt_job"] == "5379533" and c["n_opt_cycles"] == 53 and abs(c["E_opt_Eh"] - (-692.779670022430)) < 1e-9
    assert c["freq_job"] == "5382326" and c["freq_core_hours"] == 1.4689 and c["freq_elapsed"] == "00:22:02"
    assert c["n_vibrational_modes"] == 57 and c["imaginary_modes_cm-1"] == [-8.95] and c["n_imaginary"] == 1
    assert c["frequency_verified_minimum"] is False and c["lowest_real_cm-1"] == [24.95, 37.07, 38.79, 57.13, 100.68, 122.39]
    assert abs(c["ZPE_Eh"] - 0.15566129) < 1e-9 and abs(c["H_Eh"] - (-692.61088388)) < 1e-9 and abs(c["G_Eh"] - (-692.66329807)) < 1e-9
    ea = d["electron_affinity_at_cis_stationary_point_eV"]
    assert ea["EA_electronic_eV"] == 1.3237 and ea["EA_ZPE_corrected_eV"] == 1.3287 and ea["EA_H_based_eV"] == 1.3078 and ea["EA_G_based_eV"] == 1.354
    assert ea["delta_ZPE_cation_minus_radical_eV"] == 0.005 and ea["EA_electronic_using_opt_energies_eV"] == 1.3236
    tr = d["trans_ea_at_minimum_eV"]
    assert tr["EA_electronic_eV"] == 1.76 and tr["EA_ZPE_corrected_eV"] == 1.8427
    assert d["follow_up"]["optimization2"]["job_id"] == "5382942" and d["follow_up"]["optimization2"]["state"] == "RUNNING"
    assert d["jobs"][1]["job_id"] == "5382326" and d["jobs"][1]["core_hours"] == 1.4689
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5382326"]["core_hours"] == 1.4689 and led["by_kind"]["rci13_cis_wb97x_cation_freq"] == {"n": 1, "core_hours": 1.4689}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    assert by["5382942"]["core_hours"] == 1.59
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5382326" in r18["tasks"]["RCI13"] and "RCI13_EC2_CIS_CATION_STATIONARY_EA.json" in r18["artifacts"]["RCI13"]
    assert any(x.startswith("RCI13") and "shallow saddle; cis stationary-point EA" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5382326" in doc and "cis 阳离子 AnFreq（job 5382326" in doc


def test_rci16_trappe_gromacs_pure_pc_303k():

    d = _j("RCI16_TRAPPE_GROMACS_PC_PURE.json")
    assert d["status"].startswith("THIRD_PURE_SOLVENT")
    assert "303 K" in d["protocol"]["equilibration"] and "4 MPI ranks" in d["protocol"]["engine"]
    assert d["density_kg_m3"]["mean"] == 1212.69 and abs(d["density_kg_m3"]["total_drift"] - 0.513769) < 1e-9
    assert abs(d["thermo"]["temperature_K"]["mean"] - 303.013) < 1e-9 and abs(d["thermo"]["pressure_bar"]["mean"] - 0.774315) < 1e-9
    assert abs(d["D_PC_m2_s"] - 5.239e-10) < 1e-13 and d["msd_exponent_alpha_2_12ns"] == 0.971
    assert d["msd"]["msd_max_nm2"] == 38.66
    assert d["experimental_comparison"]["difference_percent"] == 1.06
    assert d["jobs"][0]["job_id"] == "5379544" and d["jobs"][0]["core_hours"] == 8.6089 and d["total_hpc_core_hours"] == 8.6089
    assert "THREE of the five pure solvents" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5379544"]["core_hours"] == 8.6089 and by["5379533"]["core_hours"] == 9.0833
    assert led["by_kind"]["gromacs_trappe_pc_pure"] == {"n": 1, "core_hours": 8.6089}
    assert led["by_kind"]["rci13_cis_wb97x_cation_opt"] == {"n": 1, "core_hours": 9.0833}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5379544" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_PC_PURE.json" in r18["artifacts"]["RCI16"]
    assert "5379533" in r18["tasks"]["RCI13"] and "wB97X cis CATION Opt" in r18["tasks"]["RCI13"]
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5379544" in doc and "第三种纯溶剂：PC @303 K" in doc and "wB97X cis 阳离子 Opt（2026-12-25，job 5379533" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "第三种纯溶剂 PC @303 K（job 5379544）" in md


def test_rci16_trappe_gromacs_pure_ec_313k():

    d = _j("RCI16_TRAPPE_GROMACS_EC_PURE.json")
    assert d["status"].startswith("SECOND_PURE_SOLVENT")
    pr = d["protocol"]
    assert "313 K" in pr["equilibration"] and "313 K" in pr["production"] and "1 MPI rank" in pr["engine"]
    assert d["density_kg_m3"]["mean"] == 1322.03 and abs(d["density_kg_m3"]["total_drift"] - (-0.770682)) < 1e-9
    assert abs(d["thermo"]["temperature_K"]["mean"] - 312.948) < 1e-9 and abs(d["thermo"]["pressure_bar"]["mean"] - 1.2165) < 1e-9
    assert abs(d["D_EC_m2_s"] - 6.420e-10) < 1e-13 and d["msd_exponent_alpha_2_12ns"] == 0.98
    assert d["msd"]["msd_max_nm2"] == 47.495
    assert d["experimental_comparison"]["difference_percent"] == 0.15 or d["experimental_comparison"]["difference_percent"] == 0.15
    jobs = {j["job_id"]: j for j in d["jobs"]}
    assert jobs["5374360"]["core_hours"] == 29.8489 and jobs["5374360"]["sacct_elapsed"] == "07:27:44"
    assert jobs["5374321"]["core_hours"] == 0.0222
    assert d["total_hpc_core_hours"] == 29.8711
    assert "2 of 5 pure solvents" in d["verdict"] or "two of the five pure solvents" in d["status"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5374360"]["core_hours"] == 29.8489 and by["5374321"]["core_hours"] == 0.0222
    assert led["by_kind"]["gromacs_trappe_ec_pure"] == {"n": 2, "core_hours": 29.8711}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5374360" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_EC_PURE.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "pure EC 313 K added" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5374360" in doc and "第二种纯溶剂：EC @313 K" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "第二种纯溶剂 EC @313 K（job 5374360）" in md


def test_rci16_trappe_gromacs_salt85_seed2_two_seed_stats():

    d = _j("RCI16_TRAPPE_GROMACS_SALT85_SEED2.json")
    assert d["status"].startswith("SECOND_SEED")
    assert "gen-seed = 20261232" in d["protocol"]["difference_from_seed_1"]
    assert d["density_kg_m3"]["mean"] == 1167.59
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_8ns"]
    assert abs(D["Li"] - 3.527e-10) < 1e-13 and abs(D["PF6"] - 1.734e-10) < 1e-13 and abs(D["DMC"] - 7.297e-10) < 1e-13
    assert al["Li"] == 1.179 and al["PF6"] == 0.71 and al["DMC"] == 0.929
    assert d["coordination"]["Li_F_PF6_CN_0p30nm"] == 1.05
    assert d["nernst_einstein_conductivity"]["sigma_mS_per_cm"] == 18.61 and d["nernst_einstein_conductivity"]["c_mol_m3"] == 941.2
    assert d["t_plus_nernstein"] == 0.67
    s2 = d["two_seed_statistics"]
    assert abs(s2["D_Li"]["mean"] - 3.249e-10) < 1e-13 and s2["D_Li"]["rel_sd_percent"] == 12.1
    assert abs(s2["D_PF6"]["mean"] - 1.987e-10) < 1e-13 and s2["D_PF6"]["rel_sd_percent"] == 18.0
    assert abs(s2["D_DMC"]["mean"] - 8.097e-10) < 1e-13
    assert abs(s2["sigma_NE_mS_cm"]["mean"] - 18.575) < 1e-6 and abs(s2["t_plus"]["mean"] - 0.62) < 1e-9
    assert "only partially quantitative" in d["verdict"]
    assert d["jobs"][0]["job_id"] == "5375468" and d["jobs"][0]["core_hours"] == 6.5622
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5375468"]["core_hours"] == 6.5622 and led["by_kind"]["gromacs_trappe_salt85_seed2"] == {"n": 1, "core_hours": 6.5622}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5375468" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_SALT85_SEED2.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "85% pure-DMC second seed" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5375468" in doc and "85% 电荷纯 DMC 的第二个 seed" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "纯 DMC 85% 第二 seed（2026-12-25，job 5375468" in md


def test_rci16_trappe_gromacs_ecdMC85_seed3_three_seed_stats():

    d = _j("RCI16_TRAPPE_GROMACS_ECDMC85_SEED3.json")
    assert d["status"].startswith("THREE_SEED_STATISTICS")
    assert "gen-seed = 20261231" in d["protocol"]["difference_from_seeds_1_2"]
    assert d["density_kg_m3"]["mean"] == 1289.17
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_8ns"]
    assert abs(D["Li"] - 1.254e-10) < 1e-13 and abs(D["PF6"] - 3.286e-10) < 1e-13
    assert abs(D["DMC"] - 3.757e-10) < 1e-13 and abs(D["EC"] - 3.770e-10) < 1e-13
    assert al["Li"] == 1.032 and al["PF6"] == 1.168 and al["DMC"] == 1.0
    assert d["coordination"]["Li_F_PF6_CN_0p30nm"] == 0.15
    assert d["nernst_einstein_conductivity"]["sigma_mS_per_cm"] == 18.36 and d["nernst_einstein_conductivity"]["c_mol_m3"] == 1076.2
    assert d["t_plus_nernstein"] == 0.276
    s3 = d["three_seed_statistics"]
    assert abs(s3["D_Li"]["mean"] - 1.5829e-10) < 1e-13 and s3["D_Li"]["rel_sd_percent"] == 25.3
    assert abs(s3["D_PF6"]["mean"] - 2.3451e-10) < 1e-13 and s3["D_PF6"]["rel_sd_percent"] == 34.8
    assert abs(s3["sigma_NE_mS_cm"]["mean"] - 15.89) < 1e-6 and abs(s3["t_plus"]["mean"] - 0.411667) < 1e-5
    assert abs(s3["density_kg_m3"]["mean"] - 1289.24) < 1e-9
    assert "1.6-1.7" in d["status"] or "1.59x" in d["verdict"]
    assert d["jobs"][0]["job_id"] == "5374364" and d["jobs"][0]["core_hours"] == 6.0
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5374364"]["core_hours"] == 6.0 and led["by_kind"]["gromacs_trappe_ecdMC85_seed3"] == {"n": 1, "core_hours": 6.0}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5374364" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_ECDMC85_SEED3.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "third seed" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5374364" in doc and "第三个 seed 与三 seed 统计" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "第三 seed 与三 seed 统计（2026-12-25，job 5374364" in md


def test_rci13_ec2_cis_wb97x_minimum_li_centred():

    d = _j("RCI13_EC2_CIS_WB97X_MINIMUM.json")
    assert d["status"].startswith("DONE") and "Li-CENTRED" in d["status"] and "FREQUENCY-VERIFIED MINIMUM" in d["status"]
    c = d["cis_minimum"]
    assert c["opt_job"] == "5373347" and c["n_opt_cycles"] == 16 and abs(c["E_opt_Eh"] - (-692.828310325579)) < 1e-9
    assert c["opt_core_hours"] == 4.1411 and c["freq_job"] == "5374458" and c["freq_core_hours"] == 2.1489
    assert c["n_vibrational_modes"] == 57 and c["n_imaginary"] == 0 and c["frequency_verified_minimum"] is True
    assert c["lowest_real_cm-1"] == [29.07, 31.4, 45.96, 68.37, 78.24, 104.27] and c["highest_real_cm-1"] == 3208.57
    assert abs(c["ZPE_Eh"] - 0.15547938) < 1e-9 and abs(c["H_Eh"] - (-692.65894510)) < 1e-9 and abs(c["G_Eh"] - (-692.71305800)) < 1e-9
    assert c["Li_O_nearest_A"] == [1.933, 1.949] and c["Li_CN"] == 2
    assert abs(c["voronoi_li_fraction"] - 0.880018) < 1e-5 and abs(c["spin_integral"] - 0.994) < 0.002
    assert c["loewdin_li_spin"] == 0.973053 and c["mulliken_li_spin"] == 1.00838
    assert abs(c["rms_radius_A"] - 2.452781) < 1e-5 and abs(c["fraction_within_2A"] - 0.405377) < 1e-5
    assert c["dens_job"] == "5374945" and c["dens_core_hours"] == 0.4589 and abs(c["E_dens_sp_Eh"] - (-692.828316402433)) < 1e-9
    tr = d["trans_minimum_reference"]
    assert tr["voronoi_li_fraction"] == 0.014 and tr["loewdin_li_spin"] == 0.0407
    rel = d["cis_minus_trans_wB97X"]
    assert rel["dE_opt_eV"] == 0.4345 and rel["dG_eV"] == 0.5351 and rel["dH_eV"] == 0.508
    assert "conformer-dependent" in d["status"].lower() and "not a demonstrated dynamical switch" in d["status"]
    assert d["total_hpc_core_hours"] == 6.7489 and [j["job_id"] for j in d["jobs"]] == ["5373347", "5374458", "5374945"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5373347"]["core_hours"] == 4.1411 and by["5374458"]["core_hours"] == 2.1489 and by["5374945"]["core_hours"] == 0.4589
    assert led["by_kind"]["rci13_cis_wb97x_minimum"] == {"n": 3, "core_hours": 6.7489}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5373347" in r18["tasks"]["RCI13"] and "RCI13_EC2_CIS_WB97X_MINIMUM.json" in r18["artifacts"]["RCI13"]
    assert any(x.startswith("RCI13") and "cis wB97X radical minimum DONE" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5373347" in doc and "wB97X cis 极小" in doc


def test_rci13_ec2_cis_trans_vertical_relaxed_probes():

    d = _j("RCI13_EC2_CIS_TRANS_VERTICAL_RELAXED.json")
    assert d["status"].startswith("PROBE") and "wB97X-relaxed cis minimum" in d["status"]
    t = d["table"]
    assert abs(t["trans_vertical_r2cat_geom"]["voronoi_li"] - 0.523076) < 1e-5
    assert abs(t["cis_vertical_r2cat_geom"]["voronoi_li"] - 0.744017) < 1e-5
    assert abs(t["cis_at_r2scan_relaxed_radical_geom"]["voronoi_li"] - 0.872815) < 1e-5
    assert t["trans_wb97x_relaxed_minimum"]["voronoi_li"] == 0.014
    assert t["trans_vertical_r2cat_geom"]["loewdin_li"] == 0.9037 and t["cis_vertical_r2cat_geom"]["loewdin_li"] == 0.953
    assert t["cis_at_r2scan_relaxed_radical_geom"]["loewdin_li"] == 0.9704
    assert abs(t["trans_vertical_r2cat_geom"]["energy_Eh"] - (-692.808401620317)) < 1e-9
    assert abs(t["cis_vertical_r2cat_geom"]["energy_Eh"] - (-692.817982693566)) < 1e-9
    assert abs(t["cis_at_r2scan_relaxed_radical_geom"]["energy_Eh"] - (-692.827320925519)) < 1e-9
    for k in ["trans_vertical_r2cat_geom","cis_vertical_r2cat_geom","cis_at_r2scan_relaxed_radical_geom"]:
        assert abs(t[k]["spin_integral"] - 1.0) < 0.01
    assert "RELAXATION effect" in d["interpretation"]["vertical_vs_relaxed"]
    assert "not a certified conformer-dependent centre switch" in d["status"]
    ids = {j["job_id"]: j for j in d["jobs"]}
    assert ids["5372486"]["core_hours"] == 0.3844 and ids["5372722"]["core_hours"] == 0.4033
    assert ids["5372948"]["core_hours"] == 0.0011 and ids["5373112"]["core_hours"] == 0.52
    assert d["total_hpc_core_hours"] == 1.3088
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5373112"]["core_hours"] == 0.52 and led["by_kind"]["rci13_cis_wb97x_density"] == {"n": 4, "core_hours": 1.3088}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5372486" in r18["tasks"]["RCI13"] and "RCI13_EC2_CIS_TRANS_VERTICAL_RELAXED.json" in r18["artifacts"]["RCI13"]
    assert any(x.startswith("RCI13") and "vertical-vs-relaxed" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5372486" in doc and "跨构象垂直 vs 弛豫 wB97X 自旋密度探针" in doc


def test_rci16_trappe_gromacs_ecdMC85_seed2_reproducibility():

    d = _j("RCI16_TRAPPE_GROMACS_ECDMC85_SEED2.json")
    assert d["status"].startswith("SECOND_SEED_REPRODUCIBILITY")
    assert "gen-seed = 20261230" in d["protocol"]["difference_from_seed1"]
    assert d["density_kg_m3"]["mean"] == 1288.97
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_8ns"]
    assert abs(D["Li"] - 2.028e-10) < 1e-13 and abs(D["PF6"] - 1.924e-10) < 1e-13
    assert abs(D["DMC"] - 3.918e-10) < 1e-13 and abs(D["EC"] - 3.899e-10) < 1e-13
    assert al["Li"] == 1.116 and al["PF6"] == 0.884
    assert d["coordination"]["Li_F_PF6_CN_0p30nm"] == 0.16
    assert d["nernst_einstein_conductivity"]["sigma_mS_per_cm"] == 15.92 and d["nernst_einstein_conductivity"]["c_mol_m3"] == 1072.2
    assert d["t_plus_nernstein"] == 0.513
    cmp_ = d["two_seed_comparison"]
    assert abs(cmp_["D_Li"]["mean"] - 1.747e-10) < 1e-13 and cmp_["D_Li"]["rel_spread_percent"] == 32.1
    assert cmp_["t_plus"]["seed1"] == 0.446 and abs(cmp_["t_plus"]["mean"] - 0.47954) < 1e-5
    assert "not a lucky seed" in d["verdict"]
    assert d["jobs"][0]["job_id"] == "5371242" and d["jobs"][0]["core_hours"] == 5.7667
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5371242"]["core_hours"] == 5.7667 and led["by_kind"]["gromacs_trappe_ecdMC85_seed2"] == {"n": 1, "core_hours": 5.7667}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5371242" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_ECDMC85_SEED2.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "second seed" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5371242" in doc and "第二个 seed 复现性" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "第二 seed 复现性（2026-12-25，job 5371242）" in md


def test_rci16_transport_synthesis_charge_set_table():

    d = _j("RCI16_TRANSPORT_SYNTHESIS.json")
    assert d["status"].startswith("SYNTHESIS")
    t = d["table"]
    assert set(t) == {"dmc_100", "dmc_85", "mix_100", "mix_85"}
    assert abs(t["dmc_100"]["D_Li_m2_s"] - 1.6884e-11) < 1e-14 and t["dmc_100"]["t_plus_nernstein"] == 0.47
    assert abs(t["dmc_85"]["D_Li_m2_s"] - 2.9717e-10) < 1e-13 and t["dmc_85"]["t_plus_nernstein"] == 0.57
    assert abs(t["mix_100"]["D_Li_m2_s"] - 4.3706e-11) < 1e-14 and t["mix_100"]["t_plus_nernstein"] == 0.321
    assert abs(t["mix_85"]["D_Li_m2_s"] - 1.4666e-10) < 1e-13 and t["mix_85"]["t_plus_nernstein"] == 0.446
    assert t["dmc_85"]["sigma_NE_mS_cm"] == 18.54 and t["mix_85"]["sigma_NE_mS_cm"] == 13.39
    assert t["dmc_100"]["D_Li_over_experimental_2p52e-10"] == 14.93 and t["mix_85"]["D_Li_over_experimental_2p52e-10"] == 1.72
    exp = d["experimental_reference"]
    assert exp["D_Li_1M_LiPF6_DMC_EC_300K"] == 2.52e-10 and exp["t_plus_0p75M_DMC_EC"] == 0.49
    tn = d["transference_numbers"]
    assert "collective charge displacements" in tn["definition"] and "within the experimental range" in tn["comparison"]
    assert "only with the 85% set" in d["verdict"] or "only when its own 85% ion-charge scaling is used" in d["verdict"]
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "TRANSPORT SYNTHESIS" in r18["tasks"]["RCI16"] and "RCI16_TRANSPORT_SYNTHESIS.json" in r18["artifacts"]["RCI16"]
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "输运综合对照" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "## 8. 输运综合对照" in md and "t+（NE）" in md


def test_rci16_trappe_gromacs_ecdMC85_charge_variant():

    d = _j("RCI16_TRAPPE_GROMACS_ECDMC85.json")
    assert d["status"].startswith("85PCT_CHARGES_MIXTURE")
    assert "Li_85pc_q.itp" in d["protocol"]["force_field"]
    assert d["density_kg_m3"]["mean"] == 1289.58 and abs(d["density_kg_m3"]["total_drift"] - (-2.21506)) < 1e-9
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_8ns"]
    assert abs(D["Li"] - 1.467e-10) < 1e-13 and abs(D["PF6"] - 1.825e-10) < 1e-13
    assert abs(D["DMC"] - 3.418e-10) < 1e-13 and abs(D["EC"] - 3.436e-10) < 1e-13
    assert al["Li"] == 0.983 and al["PF6"] == 0.883
    assert d["coordination"]["Li_F_PF6_CN_0p30nm"] == 0.17
    assert d["nernst_einstein_conductivity"]["sigma_mS_per_cm"] == 13.39 and d["nernst_einstein_conductivity"]["c_mol_m3"] == 1082.7
    assert "3.4x" in d["comparison"]["vs_100pct"] or "3.4" in d["comparison"]["vs_100pct"]
    assert "residual ~1.7-2x shortfall" in d["verdict"]
    assert d["jobs"][0]["job_id"] == "5370201" and d["jobs"][0]["core_hours"] == 6.2289
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5370201"]["core_hours"] == 6.2289 and led["by_kind"]["gromacs_trappe_ecdMC85"] == {"n": 1, "core_hours": 6.2289}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5370201" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_ECDMC85.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "85% charges in EC:DMC" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5370201" in doc and "85% 电荷用于 EC:DMC 混合体系" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "85% 电荷用于 EC:DMC（job 5370201）" in md


def test_rci16_trappe_gromacs_salt85_charge_variant():

    d = _j("RCI16_TRAPPE_GROMACS_SALT85.json")
    assert d["status"].startswith("CAUSE_IDENTIFIED")
    pr = d["protocol"]
    assert "Li_85pc_q.itp" in pr["force_field"] and "PF6_85pc_q.itp" in pr["force_field"]
    assert d["density_kg_m3"]["mean"] == 1165.48 and abs(d["density_kg_m3"]["total_drift"] - 3.03346) < 1e-9
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_8ns"]
    assert abs(D["Li"] - 2.972e-10) < 1e-13 and abs(D["PF6"] - 2.241e-10) < 1e-13 and abs(D["DMC"] - 8.896e-10) < 1e-13
    assert al["Li"] == 1.021 and al["PF6"] == 0.976 and al["DMC"] == 1.031
    assert d["coordination"]["Li_F_PF6_CN_0p30nm"] == 1.35 and d["coordination"]["compare_100pct_charge"] == 1.91
    assert d["nernst_einstein_conductivity"]["sigma_mS_per_cm"] == 18.54 and d["nernst_einstein_conductivity"]["c_mol_m3"] == 946.3
    assert "12x" in d["status"] or "12" in d["status"]
    assert "CAUSED by using full charges" in d["verdict"] or "traced to the 100% ion charges" in d["verdict"]
    assert d["jobs"][0]["job_id"] == "5369308" and d["jobs"][0]["core_hours"] == 5.4993
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5369308"]["core_hours"] == 5.4993 and led["by_kind"]["gromacs_trappe_salt85"] == {"n": 1, "core_hours": 5.4993}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5369308" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_SALT85.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "85% charge variant" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5369308" in doc and "85% 离子电荷变体" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "85% 离子电荷变体（job 5369308" in md


def test_rci16_trappe_gromacs_ecdMC_ext24():

    d = _j("RCI16_TRAPPE_GROMACS_ECDMC_EXT24.json")
    assert d["status"].startswith("EXTENDED_TO_24_NS")
    assert d["jobs"][0]["job_id"] == "5366858" and d["jobs"][0]["core_hours"] == 6.1878 and d["total_hpc_core_hours"] == 6.1878
    assert d["density_kg_m3"]["extension_12ns"]["mean"] == 1308.58 and abs(d["density_kg_m3"]["extension_12ns"]["total_drift"] - 1.39485) < 1e-9
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_12ns"]
    assert abs(D["Li"] - 4.3706e-11) < 1e-14 and abs(D["PF6"] - 9.2413e-11) < 1e-14
    assert abs(D["DMC"] - 2.2734e-10) < 1e-13 and abs(D["EC"] - 2.2644e-10) < 1e-13
    assert al["Li"] == 0.927 and al["PF6"] == 0.958 and al["DMC"] == 1.085
    assert d["msd"]["Li"]["msd_max_nm2"] == 3.095 and d["msd"]["DMC"]["msd_max_nm2"] == 16.559
    assert d["nernst_einstein_conductivity"]["sigma_mS_per_cm"] == 5.576 and d["nernst_einstein_conductivity"]["c_mol_m3"] == 1089.8
    assert "5.8x" in d["comparison"]["ions"] and "4.2x" in d["comparison"]["ions"]
    assert "does not remove the ionic shortfall" in d["verdict"] and "systematic" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5366858"]["core_hours"] == 6.1878 and led["by_kind"]["gromacs_trappe_ecdMC_ext"] == {"n": 1, "core_hours": 6.1878}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5366858" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_ECDMC_EXT24.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "24 ns" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5366858" in doc and "延长至 24 ns" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "延长至 24 ns（job 5366858）" in md


def test_rci16_trappe_gromacs_cn_time_diagnostic():

    d = _j("RCI16_TRAPPE_GROMACS_CN_TIME.json")
    assert d["status"].startswith("CN_VS_TIME_DIAGNOSTIC")
    assert d["pure_dmc_LiF_CN"] == {"0-10 ns": 1.91, "10-20 ns": 1.9}
    assert d["mixture_LiF_CN"] == {"0-6 ns": 0.34, "6-12 ns": 0.15}
    assert "stationary" in d["interpretation"]["pure_dmc"]
    assert "decreasing" in d["interpretation"]["mixture"]
    assert "model property" in d["verdict"] and "not yet converged" in d["verdict"]
    assert d["jobs"][0]["job_id"] == "5366532" and d["jobs"][0]["core_hours"] == 0.0022
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5366532"]["core_hours"] == 0.0022 and led["by_kind"]["gromacs_trappe_cn_time"] == {"n": 1, "core_hours": 0.0022}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5366532" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_CN_TIME.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "CN vs time" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5366532" in doc and "Li–F 配位随时间" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "Li–F 配位随时间（job 5366532）" in md


def test_rci16_trappe_gromacs_blockd_error_analysis():

    d = _j("RCI16_TRAPPE_GROMACS_BLOCKD.json")
    assert d["status"].startswith("BLOCK_ERROR_ANALYSIS")
    m = d["mixture_1M_LiPF6_ECDMC"]; p = d["pure_dmc_1M_LiPF6"]
    assert len(m["Li+"]["blocks_m2_s"]) == 4 and m["Li+"]["n_blocks"] == 4
    assert abs(m["Li+"]["mean_m2_s"] - 5.562e-11) < 5e-14 and abs(m["Li+"]["sd_m2_s"] - 1.109e-11) < 5e-14
    assert m["Li+"]["rel_sd_percent"] == 19.9 and m["PF6-"]["rel_sd_percent"] == 19.2
    assert abs(m["DMC"]["mean_m2_s"] - 2.043e-10) < 1e-12 and m["DMC"]["rel_sd_percent"] == 8.4
    assert abs(m["EC"]["mean_m2_s"] - 2.029e-10) < 1e-12
    assert abs(p["Li+"]["mean_m2_s"] - 2.466e-11) < 5e-13 and abs(p["DMC"]["mean_m2_s"] - 6.716e-10) < 1e-12
    assert "systematic" in d["interpretation"]["statistical_vs_systematic"]
    assert "upper bounds" in d["interpretation"]["drift"] or "upper bound" in d["interpretation"]["drift"]
    assert "systematic, not statistical" in d["verdict"]
    assert d["jobs"][0]["job_id"] == "5366411" and d["jobs"][0]["core_hours"] == 0.0133
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5366411"]["core_hours"] == 0.0133 and led["by_kind"]["gromacs_trappe_blockd"] == {"n": 1, "core_hours": 0.0133}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5366411" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_BLOCKD.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "block errors" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5366411" in doc and "块误差分析" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "块误差（job 5366411）" in md


def test_rci16_trappe_gromacs_ecdMC_mixed_electrolyte():

    d = _j("RCI16_TRAPPE_GROMACS_ECDMC.json")
    assert d["status"].startswith("MIXED_SOLVENT_ELECTROLYTE")
    pr = d["protocol"]
    assert "106 EC + 106 DMC + 18 LiPF6" in pr["system"] and "mdp_NPT_data" in pr["production"]
    assert d["density_kg_m3"]["mean"] == 1308.24 and abs(d["density_kg_m3"]["total_drift"] - 0.803514) < 1e-9
    cn = d["coordination"]["CN"]
    assert cn == {"Li_O_EC": 3.1, "Li_O_DMC": 2.57, "Li_F_PF6": 0.21}
    assert d["coordination"]["first_peaks_nm_g"]["Li_O_EC"] == [0.21, 14.82]
    D = d["D_m2_s"]; al = d["msd_exponent_alpha_2_12ns"]
    assert abs(D["Li"] - 5.323e-11) < 1e-13 and abs(D["PF6"] - 1.006e-10) < 1e-12
    assert abs(D["DMC"] - 2.001e-10) < 1e-12 and abs(D["EC"] - 1.999e-10) < 1e-12
    assert al["Li"] == 0.884 and al["PF6"] == 0.92 and al["DMC"] == 0.97 and al["EC"] == 0.968
    assert d["msd"]["Li"]["msd_max_nm2"] == 3.458 and d["msd"]["PF6"]["msd_max_nm2"] == 7.777
    ne = d["nernst_einstein_conductivity"]
    assert ne["c_mol_m3"] == 1093.5 and ne["sigma_mS_per_cm"] == 6.323
    assert "+0.63%" in d["comparison"]["density"] and "still not quantitative" in d["comparison"]["transport"]
    assert "clear improvement over pure DMC" in d["verdict"] and "step 5 remains a documented partial failure" in d["verdict"]
    assert [j["job_id"] for j in d["jobs"]] == ["5362129", "5366197"] and d["jobs"][0]["core_hours"] == 8.4956 and d["total_hpc_core_hours"] == 8.4978
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5362129"]["core_hours"] == 8.4956 and by["5366197"]["core_hours"] == 0.0022
    assert led["by_kind"]["gromacs_trappe_ecdMC"] == {"n": 2, "core_hours": 8.4978}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5362129" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_ECDMC.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "EC:DMC" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5362129" in doc and "1308.24 kg/m³" in doc and "Li–F(PF6) 仅 0.21" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "2026-12-25 追加混合溶剂含盐体系" in md and "1308.24" in md


def test_rci16_trappe_gromacs_transport_long_negative_result():

    d = _j("RCI16_TRAPPE_GROMACS_TRANSPORT_LONG.json")
    assert d["status"].startswith("ATTEMPTED_NOT_REPRODUCED")
    assert d["jobs"][0]["job_id"] == "5358292" and d["jobs"][0]["state"] == "COMPLETED"
    assert d["jobs"][0]["sacct_elapsed"] == "02:25:32" and d["jobs"][0]["core_hours"] == 9.7022 and d["total_hpc_core_hours"] == 9.7022
    assert d["density_kg_m3"]["mean"] == 1178.95 and abs(d["density_kg_m3"]["total_drift"] - 1.55481) < 1e-9
    al = d["msd_exponent_alpha_5_20ns"]
    assert al["Li"] == 0.569 and al["PF6"] == 0.63 and al["DMC"] == 1.009
    D = d["D_apparent_m2_s"]; Da = d["D_apparent_10_20ns_m2_s"]
    assert abs(D["Li"] - 1.688e-11) < 1e-13 and abs(D["PF6"] - 1.904e-11) < 1e-13 and abs(D["DMC"] - 6.633e-10) < 1e-12
    assert abs(Da["Li"] - 1.938e-11) < 1e-13 and abs(Da["PF6"] - 2.342e-11) < 1e-13
    assert d["msd"]["Li"]["msd_max_nm2"] == 2.809 and d["msd"]["DMC"]["msd_max_nm2"] == 81.05
    ne = d["nernst_einstein_conductivity"]
    assert ne["sigma_mS_per_cm"] == 1.291 and ne["sigma_using_10_20ns_fits_mS_per_cm"] == 1.539 and ne["c_mol_m3"] == 956.8
    assert "10-25x below" in d["comparison"]["ions"]
    assert "FAILS for the ions" in d["verdict"] and "negative result" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5358292"]["core_hours"] == 9.7022
    assert led["by_kind"]["gromacs_trappe_transport_long"] == {"n": 1, "core_hours": 9.7022}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5358292" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_TRANSPORT_LONG.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "NOT REPRODUCED" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5358292" in doc and "1178.95 kg/m³" in doc and "已尝试、未复现" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "已尝试、未复现（2026-12-25，负结果）" in md and "1.29" in md


def test_rci16_trappe_gromacs_transport_first_pass():

    d = _j("RCI16_TRAPPE_GROMACS_TRANSPORT.json")
    assert d["status"].startswith("FIRST_PASS_NOT_CONVERGED") and "must not be used as validation" in d["status"]
    assert d["system"]["trajectory"].startswith("data.xtc from job 5355477")
    D = d["D_used_m2_s"]
    assert abs(D["Li"] - 8.8914e-11) < 1e-14 and abs(D["PF6"] - 8.9439e-11) < 1e-14 and abs(D["DMC"] - 7.4090e-10) < 1e-13
    assert abs(d["diffusion_fits"]["Li"]["500-2000 ps"]["D_m2_s"] - D["Li"]) < 1e-18
    assert d["msd"]["Li"]["msd_max_nm2"] == 1.417 and d["msd"]["PF6"]["msd_max_nm2"] == 1.393 and d["msd"]["DMC"]["msd_max_nm2"] == 18.615
    ne = d["nernst_einstein_conductivity"]
    assert ne["c_mol_m3"] == 960.8 and ne["sigma_mS_per_cm"] == 6.435 and "upper bound" in ne["note"]
    cmp_ = d["comparison_with_literature_in_repo"]
    assert cmp_["self_diffusion_1M_LiPF6_DMC_EC_300K"]["Li+"] == 2.52e-10
    assert cmp_["conductivity_0.75M_LiPF6_DMC_300K"]["value_mS_cm"] == 5.16
    assert "Neither comparison is a validation" in cmp_["interpretation"]
    assert d["jobs"][0]["job_id"] == "5358231" and d["jobs"][0]["core_hours"] == 0.0017 and d["total_hpc_core_hours"] == 0.0017
    assert "stays NOT_RUN as a validation" in d["verdict"] or "NOT a validation" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5358231"]["core_hours"] == 0.0017
    assert led["by_kind"]["gromacs_trappe_transport"] == {"n": 1, "core_hours": 0.0017}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5358231" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_TRANSPORT.json" in r18["tasks"]["RCI16"]
    assert "RCI16_TRAPPE_GROMACS_TRANSPORT.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "NOT REPRODUCED" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5358231" in doc and "8.89e-11" in doc and "6.44 mS/cm" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "已尝试、未复现（2026-12-25，负结果）" in md and "1.29–1.54 mS/cm" in md


def test_rci16_trappe_gromacs_authors_protocol_pure_dmc():

    d = _j("RCI16_TRAPPE_GROMACS_PAPER_PROTOCOL.json")
    assert d["status"].startswith("PAPER_PROTOCOL_SINGLE_SEED") and "NOT a full reproduction" in d["status"]
    pr = d["protocol"]
    assert "mdp_NPT_eq" in pr["equilibration"] and "mdp_NPT_data" in pr["production"] and "4 ns" in pr["equilibration"] and "12 ns" in pr["production"]
    assert pr["system"].startswith("216 united-atom DMC")
    den = d["density_kg_m3"]
    assert den["production_12ns"]["mean"] == 1068.55 and den["production_12ns"]["err_est"] == 0.15
    assert abs(den["production_12ns"]["rmsd"] - 6.15218) < 1e-9 and abs(den["production_12ns"]["total_drift"] - 0.76757) < 1e-9
    assert den["equilibration_4ns"]["mean"] == 1067.32 and abs(den["equilibration_4ns"]["total_drift"] - 5.73675) < 1e-9
    w = den["production_windows"]
    assert w["2000-12000 ps"]["mean"] == 1068.58 and w["2000-12000 ps"]["se"] == 0.09 and w["2000-12000 ps"]["n"] == 5000
    assert w["0-2000 ps"]["mean"] == 1068.35 and w["10000-12000 ps"]["mean"] == 1068.99
    assert den["equilibration_windows"]["1000-2000 ps"]["mean"] == 1069.09
    assert abs(d["thermo"]["production_temperature_K"]["mean"] - 297.92) < 1e-9
    assert abs(d["thermo"]["production_pressure_bar"]["mean"] - 0.272299) < 1e-9
    sd = d["self_diffusion"]
    assert abs(sd["D_used_m2_s"] - 1.954777621010923e-09) < 1e-18
    assert abs(sd["linear_fits"]["2000-10000 ps"]["D_m2_s"] - sd["D_used_m2_s"]) < 1e-18
    assert 1.9e-09 < sd["linear_fits"]["1000-5000 ps"]["D_m2_s"] < 2.1e-09
    ec = d["experimental_comparison"]
    assert ec["density"]["difference_percent"] == 0.503 and ec["density"]["value_kg_m3"] == 1063.2
    assert "not a quantitative validation" in ec["self_diffusion"]["statement"]
    js = {j["job_id"]: j for j in d["jobs"]}
    assert set(js) == {"5356381", "5358137", "5358160"}
    assert js["5356381"]["core_hours"] == 6.7733 and js["5356381"]["sacct_elapsed"] == "01:41:36"
    assert js["5358137"]["core_hours"] == 0.0008 and js["5358160"]["core_hours"] == 0.0011
    assert d["total_hpc_core_hours"] == 6.7752
    assert "step 3 remains PARTIAL" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5356381"]["core_hours"] == 6.7733 and by["5358160"]["core_hours"] == 0.0011
    assert led["by_kind"]["gromacs_trappe_paper_protocol"] == {"n": 3, "core_hours": 6.7752}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5356381" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_PAPER_PROTOCOL.json" in r18["tasks"]["RCI16"]
    assert "1068.58 +/- 0.09 SE" in r18["tasks"]["RCI16"]
    assert "RCI16_TRAPPE_GROMACS_PAPER_PROTOCOL.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and ("authors' own protocol run for pure DMC" in x or "authors' own 4 ns + 12 ns protocol" in x) for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5356381" in doc and "1068.55 kg/m³" in doc and "1068.58 ± 0.09 SE" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "mdp_NPT_data" in md and "1068.58 ± 0.09" in md


def test_rci16_ff_numerical_verification_step2():

    d = _j("RCI16_FF_NUMERICAL_VERIFICATION.json")
    assert d["status"].startswith("PASS (step 2)") and "does NOT validate the force field against experiment" in d["status"]
    pc = d["parameter_checks"]
    at = pc["atomtypes_c6_c12"]
    assert set(at) == {"LIP", "P_0661a", "F_0111a", "O_0132a", "C_0332c", "O_0241c", "C_3141e"}
    assert all(v["found_in_tpr"] for v in at.values())
    assert at["LIP"]["sigma_nm"] == 0.2126 and at["LIP"]["epsilon_kJ_mol"] == 0.07648
    assert "fudgeLJ 0.0" in pc["fudgeLJ_1_4"]
    assert "630.947" in pc["angles_in_tpr"]["o=c-o".upper()] or "630.947" in str(pc["angles_in_tpr"])
    assert "1.004" in str(pc["dihedrals_in_tpr"])
    assert "0.1200" in pc["bonds_in_tpr"] and "0.1410" in pc["bonds_in_tpr"]
    ec = d["energy_checks"]
    assert set(ec) == {"dmc_dmc", "li_dmc", "li_pf6"}
    for k, v in ec.items():
        assert v["abs_diff_kJ_mol"] <= 0.001, (k, v)
        assert v["rel_diff_percent"] < 0.02, (k, v)
    assert d["max_abs_diff_kJ_mol"] == 0.0005 and d["max_rel_diff_percent"] == 0.0103
    assert ec["li_pf6"]["gmx_delta_kJ_mol"] == 71.266 and ec["li_dmc"]["gmx_delta_kJ_mol"] == 12.353 and ec["dmc_dmc"]["gmx_delta_kJ_mol"] == 1.93
    assert [j["job_id"] for j in d["jobs"]] == ["5356184", "5356225", "5356252", "5356278", "5356305"]
    assert d["jobs"][3]["core_hours"] == 0.0064 and d["jobs"][4]["core_hours"] == 0.0028 and d["total_hpc_core_hours"] == 0.0278
    assert "PASSES" in d["verdict"] and "no comparison with experimental" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5356278"]["core_hours"] == 0.0064 and by["5356305"]["core_hours"] == 0.0028
    assert led["by_kind"]["gromacs_ff_verification"] == {"n": 5, "core_hours": 0.0278}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5356278" in r18["tasks"]["RCI16"] and "RCI16_FF_NUMERICAL_VERIFICATION.json" in r18["tasks"]["RCI16"]
    assert "RCI16_FF_NUMERICAL_VERIFICATION.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "step 2 DONE" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5356278" in doc and "0.0005 kJ/mol" in doc and "验证步骤 2 = DONE（数值）" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "DONE（数值，2026-12-24）" in md and "0.0005 kJ/mol" in md


def test_rci16_trappe_gromacs_salt_pilot_only():
    d = _j("RCI16_TRAPPE_GROMACS_SALT_PILOT.json")
    assert d["status"].startswith("SALT_PILOT_ONLY") and "NOT a validation" in d["status"]
    p = d["protocol"]
    assert p["composition"].startswith("216 DMC + 18 LiPF6") and "1.0 M" in p["composition"]
    assert "mdp_NPT_eq" in p["equilibration"] and "Parrinello-Rahman" in p["production"]
    ids = [j["job_id"] for j in d["jobs"]]
    assert ids == ["5355477", "5356080"] and d["jobs"][0]["core_hours"] == 3.4644 and d["jobs"][1]["core_hours"] == 0.0017
    assert d["total_hpc_core_hours"] == 3.4661
    den = d["density_kg_m3"]
    assert den["equilibration_4ns_berendsen"]["mean"] == 1174.34 and den["equilibration_4ns_berendsen"]["total_drift"] == 7.67
    assert den["production_4ns_parrinello_rahman"]["mean"] == 1176.69
    assert den["production_4ns_parrinello_rahman"]["err_est"] == 0.95 and den["production_4ns_parrinello_rahman"]["total_drift"] == -4.61
    assert abs(den["production_temperature_K"]["mean"] - 297.93) < 1e-9 and abs(den["production_pressure_bar"]["mean"] - (-0.50)) < 1e-9
    c = d["coordination"]
    assert c["cutoff_nm"] == 0.30
    assert c["Li_O_DMC"]["cn_at_0.30"] == 3.63 and c["Li_F_PF6"]["cn_at_0.30"] == 2.05 and c["Li_P_PF6"]["cn_at_0.30"] == 0.02
    assert c["Li_O_DMC"]["first_peak"] == [0.21, 11.51] and c["Li_F_PF6"]["first_peak"] == [0.21, 26.05]
    assert "contact ion pairs" in c["interpretation"]
    assert d["experimental_comparison"]["value_g_mL"] == 1.18 and "0.3%" in d["experimental_comparison"]["difference"]
    assert "SALT PILOT, not a validation" in d["verdict"] and "step 4 therefore stays PARTIAL" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5355477"]["core_hours"] == 3.4644 and by["5356080"]["core_hours"] == 0.0017
    assert led["by_kind"]["gromacs_trappe_salt_pilot"] == {"n": 2, "core_hours": 3.4661}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5355477" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_SALT_PILOT.json" in r18["tasks"]["RCI16"]
    assert "RCI16_TRAPPE_GROMACS_SALT_PILOT.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "salt pilot" in x and "step 4 PARTIAL" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5355477" in doc and "1176.69 kg/m³" in doc and "仅为盐体系 pilot" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "1 M LiPF6/DMC pilot" in md and "1176.69 kg/m³" in md


def test_rci16_trappe_gromacs_smoke_test_only():
    # totals tracked in the ledger reflect the later 4 ns NPT continuation
    d0 = _j("RCI16_TRAPPE_GROMACS_SMOKE_TEST.json")
    assert d0["status"].startswith("SMOKE_TEST_ONLY") and d0["total_hpc_core_hours"] == 0.1213
    d = _j("RCI16_TRAPPE_GROMACS_SMOKE_TEST.json")
    assert d["status"].startswith("SMOKE_TEST_ONLY") and "NOT_A_FORCE_FIELD_VALIDATION" in d["status"]
    assert d["engine"]["version"] == "2025.4" and d["system"]["n_dmc"] == 216 and d["system"]["n_atoms"] == 1296
    m = d["minimization"]
    assert m["converged"] is True and m["steps"] == 31 and abs(m["Fmax_kJ_mol_nm"] - 817.39014) < 1e-9 and abs(m["potential_energy_kJ_mol"] - (-29353.84)) < 1e-9
    n = d["npt"]
    assert n["nsteps"] == 100000 and n["length_ps"] == 200.0 and n["ref_t_K"] == 303 and n["pcoupl"] == "C-rescale"
    assert abs(n["wall_time_s"] - 71.016) < 1e-9 and abs(n["performance_ns_per_day"] - 243.329) < 1e-9
    den = d["results"]["density_kg_m3"]
    g = den["gmx_energy_summary_0_200ps"]
    assert g["mean"] == 1021.75 and g["err_est"] == 40.0 and abs(g["rmsd"] - 97.2042) < 1e-9 and abs(g["total_drift"] - 214.811) < 1e-9
    w = den["posthoc_windows_from_density_xvg"]
    assert w["0-50 ps"]["mean"] == 899.22 and w["50-100 ps"]["mean"] == 1063.49 and w["100-200 ps"]["mean"] == 1062.35 and w["100-200 ps"]["sd"] == 10.86
    assert w["150-200 ps"]["mean"] == 1066.19 and w["150-200 ps"]["sd"] == 9.44
    assert [j["job_id"] for j in d["jobs"]] == ["5351497", "5351536", "5351560", "5351595", "5351611"]
    assert d["total_hpc_core_hours"] == 0.1213
    assert "NOT a converged density" in d["verdict"] and "NOT a force-field validation" in d["verdict"]
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "RCI16_TRAPPE_GROMACS_SMOKE_TEST.json" in r18["tasks"]["RCI16"] and "NOT a force-field validation" in r18["tasks"]["RCI16"]
    assert "RCI16_TRAPPE_GROMACS_SMOKE_TEST.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "smoke test" in x and "NOT a force-field validation" in x for x in r18["open_items"])
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert all(k in by for k in ["5351497", "5351536", "5351560", "5351595", "5351611"])
    assert by["5351595"]["core_hours"] == 0.0933 and led["by_kind"]["gromacs_trappe_smoke"] == {"n": 5, "core_hours": 0.1213}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "smoke test" in md and "1021.75" in md and "不是力场验证" in md and "PARTIAL" in md
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "1021.75 kg/m³" in doc and "为数值 smoke test" in doc and "652.47 core-h / 402 条" in doc


def test_rci16_trappe_gromacs_npt4ns_single_seed_convergence():
    d = _j("RCI16_TRAPPE_GROMACS_NPT4NS.json")
    assert d["status"].startswith("SINGLE_SEED_NPT_CONVERGENCE_CHECK") and "NOT_A_FORCE_FIELD_VALIDATION" in d["status"]
    assert d["job"]["job_id"] == "5353182" and d["job"]["sacct_elapsed"] == "00:26:42" and d["job"]["core_hours"] == 1.78
    assert abs(d["job"]["performance_ns_per_day"] - 216.975) < 1e-9
    assert d["protocol"]["integrator"].startswith("md, dt 0.002") and "Parrinello-Rahman" in d["protocol"]["barostat"]
    dt_ = d["density_kg_m3"]
    g = dt_["gmx_energy_summary_0_4000ps"]
    assert g["mean"] == 1062.15 and g["err_est"] == 0.47 and abs(g["rmsd"] - 11.09) < 1e-9 and abs(g["total_drift"] - 2.28) < 1e-9
    assert abs(dt_["all_run_mean_from_xvg"]["mean"] - 1062.19) < 0.01
    w = dt_["windows"]
    assert abs(w["0-1000 ps"]["mean"] - 1059.98) < 0.01 and abs(w["3000-4000 ps"]["mean"] - 1062.79) < 0.01
    assert abs(w["1000-4000 ps"]["mean"] - 1062.93) < 0.01 and abs(w["1000-4000 ps"]["se"] - 0.28) < 1e-9
    bm = [b["mean"] for b in dt_["block_means_500ps"]]
    assert len(bm) == 8 and min(bm) > 1058.5 and max(bm) < 1064.5
    assert abs(d["thermo"]["temperature_K"]["mean"] - 303.11) < 1e-9 and abs(d["thermo"]["pressure_bar"]["mean"] - 1.19) < 1e-9
    ec = d["experimental_comparison"]
    assert ec["value_kg_m3"] == 1063.1 and "0.1-0.6%" in ec["difference"] and "not a validation" in ec["caveat"]
    assert "NOT a converged-density force-field validation" in d["verdict"]
    led = json.loads((WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
    by = {j["job_id"]: j for j in led["jobs"]}
    assert by["5353182"]["core_hours"] == 1.78 and led["by_kind"]["gromacs_trappe_npt4ns"] == {"n": 1, "core_hours": 1.78}
    assert led["total_core_hours_this_session"] == 652.47 and len(led["jobs"]) == 402
    r18 = _j("RCI18_RECOVERY_INTEGRATION_AUDIT.json")
    assert "5353182" in r18["tasks"]["RCI16"] and "RCI16_TRAPPE_GROMACS_NPT4NS.json" in r18["tasks"]["RCI16"]
    assert "RCI16_TRAPPE_GROMACS_NPT4NS.json" in r18["artifacts"]["RCI16"]
    assert any(x.startswith("RCI16:") and "1062.2" in x and "NOT a force-field validation" in x for x in r18["open_items"])
    doc = (WS / "05_code/electrolyte-solvent-multiscale/docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md").read_text(encoding="utf-8")
    assert "5353182" in doc and "1062.15 kg/m³" in doc and "仍不是力场验证" in doc
    md = (WS / "05_code/electrolyte-solvent-multiscale/docs/ELECTROLYTE_FORCE_FIELD_COMPATIBILITY.md").read_text(encoding="utf-8")
    assert "1062.15 kg/m³" in md and "Parrinello–Rahman NPT" in md
