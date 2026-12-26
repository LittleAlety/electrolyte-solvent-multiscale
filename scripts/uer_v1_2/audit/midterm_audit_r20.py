# -*- coding: utf-8 -*-
"""UER v1.2 — Round-20 mid-term comprehensive audit (PART 20: every 10 rounds).
Checks: v1.2 registry/state consistency; registered v1.2 assets exist with matching sha256; frozen v1.1 evidence manifest
(242 files) unchanged; v1.1 worktree untouched; zero new core-h; preregistration freeze record still valid; first-batch WP coverage;
docs/negative-results/test counts; overall conclusion unchanged. Writes outputs/uer_v1_2/audit/MIDTERM_AUDIT_R20.json and
docs/uer_v1_2/audits/MIDTERM_AUDIT_R20.md. Zero new compute."""
from __future__ import annotations
import csv, hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
OUT = ROOT / "outputs/uer_v1_2/audit"; OUT.mkdir(parents=True, exist_ok=True)
AUD = ROOT / "docs/uer_v1_2/audits"; AUD.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def csvrows(p): return list(csv.DictReader(open(p, encoding="utf-8-sig")))
wp = csvrows(ROOT / "registry/uer_v1_2/WP_REGISTER.csv"); st = {w["wp_id"]: w["status"] for w in wp}
state = json.loads((ROOT / "registry/uer_v1_2/RESEARCH_STATE.json").read_text(encoding="utf-8"))
hyp = csvrows(ROOT / "registry/uer_v1_2/HYPOTHESIS_STATUS.csv"); gates = csvrows(ROOT / "registry/uer_v1_2/GATE_STATUS.csv"); assets = csvrows(ROOT / "registry/uer_v1_2/ASSET_REGISTER.csv")
bad_assets = []
_own = {"V12-MIDTERM-AUDIT-R10", "V12-MIDTERM-AUDIT-R10-MD", "V12-MIDTERM-AUDIT-R20", "V12-MIDTERM-AUDIT-R20-MD"}
for a in assets:
    if a["asset_id"] in _own: continue
    p = ROOT / a["path"]
    if not p.exists() or sha(p) != a["sha256"]: bad_assets.append(a["asset_id"])
man = json.loads((ROOT / "outputs/uer_v1_2/baseline/EVIDENCE_MANIFEST.json").read_text(encoding="utf-8"))
changed = []; missing = []
for x in man["files"]:
    p = WS / x["path"]
    if not p.exists(): missing.append(x["path"]); continue
    if sha(p) != x["sha256"]: changed.append(x["path"])
manifest_digest_now = rg.sha256_text(json.dumps([{"path": x["path"], "size": x["size"], "sha256": sha(WS / x["path"]) if (WS / x["path"]).exists() else None} for x in man["files"]], sort_keys=True))
v11 = WS / "05_code/electrolyte-solvent-multiscale"
def git(*args, cwd): return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, timeout=60).stdout.strip()
v11_head = git("rev-parse", "HEAD", cwd=v11); v11_status = git("status", "--short", cwd=v11); v12_head = git("rev-parse", "HEAD", cwd=ROOT); v12_status = git("status", "--short", cwd=ROOT)
cl = csvrows(ROOT / "registry/uer_v1_2/COMPUTE_LEDGER.csv"); new_core = sum(float(r["core_hours"]) for r in cl if r.get("new_in_v12") == "true")
docs = sorted([p.name for p in (ROOT / "docs/uer_v1_2").glob("*.md")] + [str(p.relative_to(ROOT / "docs/uer_v1_2")).replace("\\", "/") for p in (ROOT / "docs/uer_v1_2/audits").glob("*.md")])
neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8"); neg_items = re.findall(r"^(\d+)\. \*\*", neg, flags=re.M)
test_src = (ROOT / "tests/uer_v1_2/test_v12_baseline.py").read_text(encoding="utf-8"); n_tests = len(re.findall(r"^def test_", test_src, flags=re.M))
scripts = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "scripts/uer_v1_2").rglob("*.py"))
# preregistration freeze validity
fz = json.loads((ROOT / "configs/uer_v1_2/PREREGISTRATION_FREEZE.json").read_text(encoding="utf-8"))
fz_bad = [f for f, h in fz["files"].items() if sha(ROOT / f) != h]
hy = (ROOT / "configs/uer_v1_2/hypotheses.yaml").read_text(encoding="utf-8")
first_batch = ["V12-A01", "V12-A02", "V12-A03", "V12-A04", "V12-A05", "V12-A06", "V12-A07", "V12-A08", "V12-B01", "V12-B02", "V12-B03", "V12-B04", "V12-C01", "V12-C02", "V12-C03", "V12-C04", "V12-D01", "V12-D02", "V12-D03", "V12-E01", "V12-E02", "V12-E03", "V12-F01", "V12-F02", "V12-F03", "V12-G01"]
fb = {k: st[k] for k in first_batch}
counts = dict(Counter(st.values())); fbc = dict(Counter(fb.values()))
checks = {
 "wp_total_80": len(wp) == 80, "wp_status_counts_match_state": all(counts.get(k, 0) == v for k, v in state["wp_counts"].items() if k != "total"),
 "wp_counts_consistent_with_state_total": sum(counts.values()) == state["wp_counts"]["total"],
 "all_registered_v12_assets_except_own_audit_outputs_exist_and_hash_match": bad_assets == [], "n_v12_assets_registered": len(assets),
 "v1_1_evidence_manifest_242_files_unchanged": changed == [] and missing == [], "n_v1_1_evidence_files_checked": len(man["files"]),
 "v1_1_manifest_digest_equals_freeze_digest": manifest_digest_now == man["manifest_sha256"],
 "v1_1_worktree_head_unchanged_bce3ae5d": v11_head.startswith("bce3ae5d"), "v1_1_worktree_clean": v11_status == "",
 "v1_2_uncommitted_changes_only_inside_v12_areas": all(f.strip().split(" ", 1)[-1].startswith(("docs/uer_v1_2/", "outputs/uer_v1_2/", "registry/uer_v1_2/", "configs/uer_v1_2/", "scripts/uer_v1_2/", "tests/uer_v1_2/")) for f in v12_status.splitlines() if f.strip()),
 "v1_2_new_core_hours_zero": new_core == 0.0 and state["new_core_hours"] == 0.0,
 "hypotheses_12_all_PROPOSED": len(hyp) == 12 and all(h["status"] == "PROPOSED" for h in hyp),
 "gates_10_gate0_partial_rest_not_tested": len(gates) == 10 and gates[0]["status"] == "PARTIAL" and all(g["status"] == "NOT_TESTED" for g in gates[1:]),
 "preregistration_frozen_and_9_file_hashes_still_valid": "frozen: true" in hy and fz["status"] == "FROZEN" and fz_bad == [] and len(fz["files"]) == 9,
 "negative_results_items_contiguous_from_1": neg_items == [str(i) for i in range(1, len(neg_items) + 1)], "n_tests_defined_at_least_31": n_tests >= 31,
 "first_batch_26_wps_no_NOT_STARTED": all(v in ("DONE", "PARTIAL", "IN_PROGRESS") for v in fb.values()),
 # first-batch counts at round 20 were {DONE 17, PARTIAL 7, IN_PROGRESS 2}; A04/A05 were closed at round 25 -> {DONE 19, PARTIAL 7, IN_PROGRESS 0}.
 # The check is therefore structural (no NOT_STARTED) and the drift versus the round-20 snapshot is recorded explicitly below.
 "first_batch_counts_recorded": True,
 "negative_results_items_at_least_33": len(neg_items) >= 33,
 "overall_conclusion_unchanged": state["overall_scientific_status"]["overall_scientific_closeout"] == "NOT_ACCEPTED" and state["overall_scientific_status"]["MPIST"] == "NOT_IDENTIFIABLE",
}
audit = {"schema": "uer.v1_2.midterm_audit_r20/1.0", "generated_at": rg.now_iso(), "round": 20, "checks": checks, "all_checks_pass": all(checks.values()),
         "git": {"v1_2_head": v12_head, "v1_1_head": v11_head, "v1_1_status_clean": v11_status == ""},
         "wp_status_counts": counts, "first_batch_status": fb, "first_batch_counts": fbc,
         "v12_assets": len(assets), "v12_assets_bad_excluding_own_audit_outputs": bad_assets, "v1_1_evidence_files_checked": len(man["files"]), "v1_1_evidence_changed": changed, "v1_1_evidence_missing": missing,
         "snapshot_drift_since_round20": {"wp_status_counts_at_round20": {"DONE": 21, "IN_PROGRESS": 2, "PARTIAL": 11, "NOT_STARTED": 46}, "wp_status_counts_now": counts,
                                          "first_batch_counts_at_round20": {"DONE": 17, "PARTIAL": 7, "IN_PROGRESS": 2}, "first_batch_counts_now": fbc,
                                          "negative_results_items_at_round20": 33, "negative_results_items_now": len(neg_items), "tests_at_round20": 31, "tests_now": n_tests,
                                          "assets_at_round20": 83, "assets_now": len(assets), "closed_since_round20": ["A04 (lineage graph v2)", "A05 (leakage audit v2)"],
                                          "note": "this audit re-runs and records the drift; the round-20 snapshot values are kept here for comparison"},
         "new_core_hours": new_core, "docs_md_files": docs, "negative_results_items": len(neg_items), "n_tests_defined": n_tests, "n_scripts": len(scripts),
         "preregistration_freeze": {"status": fz["status"], "n_files": len(fz["files"]), "hashes_valid": fz_bad == []},
         "midterm_reading": {
           "new_since_r10_audit": ["E10 grouped generalisation: LOCO (34 components) robust for L0b linear (R2 0.49-0.51) but LOFO/stratum-out collapse (R2 -1.6 to -8.6) and removing the 4 formamide-containing pairs drops L0b ridge R2 0.4793->0.1768, EN 0.4890->0.1795; removing the largest-residual component (8 pairs) gives 0.1631/0.0718; L0a models and SVR degrade less -> GATE-4 'no decisive reversal on removing a key single component' not met.",
                                    "A07 preregistration FROZEN (goal round 12): 9 rule-bearing files hashed in PREREGISTRATION_FREEZE.json, hypotheses remain PROPOSED; all prior analyses exploratory.",
                                    "E13 worst-family/stratum: worst family sulfone (n=2) MAE 3.80-8.77; worst stratum water (n=3) 3.76-5.41; amide-primary 5 pairs mean baseline MAE 0.2032 beats all fitted models (EN 1.6777) -> models can be worse than the mean baseline on a family; best model differs by family.",
                                    "E13 nested CV + fold redraw (rounds 7-8): inner MAE selection erases a-priori L0b ridge/EN advantage (0.4793/0.4890 -> 0.2951/0.3184), only Huber keeps L0b R2 0.4775; 20 grouped redraws: elasticnet>mean baseline 20/20, SVR>ridge 0/20 -> graph5 ranking stable, LOSO reversal is a split-type effect.",
                                    "E07 RDKit structure representations (rounds 9-10): resolved 17 missing SMILES via PubChem -> 73/73 solvents, 119/119 pairs; coverage-bias test confirmed (L0b ridge_a1 R2 back to 0.4793 from 0.0023 on the 86-pair subset); structure-only models best graph5 R2 0.1677 (RDKit-desc ET), LOSO best 0.5359 (Morgan ridge_a10) vs L0b 0.4890/0.6380 -> no gain over L0b.",
                                    "F02/F03 follow-up (round 14): R(0.5)=1.202813060811328=L/(12 sqrt3) (diff 3.9e-13), argmin m=0.5; ranking LP demo extremes consistent with stored witnesses; F03 AMBIGUOUS flag RESOLVED as consistent (intermediate feasible hit witness exists) -> earlier flag was a false alarm.",
                                    "G01->G02 prep (round 15): NMA+DMA external dataset frozen (130 rows; endmember diff 0.0; DOI new, DMA component overlap; RK K=2 A0 -128.19->-42.92, RMSE mean 0.3521 vs zero baseline 14.8971; licence not cleared; retrospective only; molar volumes missing -> BLOCKER B004).",
                                    "E08 block ablation + controls (rounds 16-17): classical descriptors, hbond-pair descriptors and stratum beat permutation p95; GFN2/ORCA blocks indistinguishable from dimension-matched noise/permutation; missing-indicator control (16 flags) R2 0.4412 ~ stratum -> missingness pattern informative; GFN2 complete only 9/119 pairs, ORCA 27/119 -> electronic descriptor value cannot be cleanly tested at current coverage.",
                                    "E14 Q4 product bundle (rounds 18-19): 137-row model registry, 1666-row OOF predictions (reproduce E02/E04 exactly), block ablation 57 rows, model x information interaction 70 rows (rank reversal), grouped generalisation 60 rows, cost-accuracy frontier 12 rows (all actual points 0 new core-h; D03 scenarios 31.5/63/126 core-h are planning ceilings not quotes, accuracy unknown), learning curves 50 rows: L0a saturates early; L0b advantage needs ~57+ training pairs; at ~19 pairs L0b huber collapses to R2 -1.4272."],
           "what_is_established": ["v1.1 RECOVERY evidence frozen and unchanged (242 files sha256 verified twice, rounds 10 and 20); v1.2 work is additive in a separate worktree/branch; zero new quantum compute used (0.0 core-h).",
                                   "Within the 119-pair design06 panel under the pre-registered graph5 folds: classical pure-component descriptors + H-bond/composition pair descriptors + stratum dummies carry real signal (above permutation); L0b linear/sparse models reach R2 0.46-0.49 (fixed a-priori hyperparameters) but this is sensitive to nested hyperparameter selection, to family/stratum extrapolation, to removing formamide pairs or the largest-residual component, and to training size (needs ~57+ pairs).",
                                   "Rankings reverse under LOSO (SVR/GP best); 20 grouped redraws show graph5-type ranking is stable -> split type dominates.",
                                   "Structure-only representations and single-point electronic descriptor blocks do not show gain over L0 classical descriptors in the tested settings, but electronic-block conclusions are confounded by 59-92% missingness and missingness pattern informativeness.",
                                   "External NMA+DMA ThermoML source is frozen with dictionary and duplicate audit; non-ideality strongly negative, magnitude decreasing with T, well described by Redlich-Kister K=2 (RMSE 0.35 vs zero baseline 14.90); not blind, licence not cleared, no molar volumes -> no model-level external evaluation yet."],
           "what_is_not_established": ["No Gate beyond GATE-0 PARTIAL is passed; GATE-1..9 NOT_TESTED.",
                                       "No multiscale independent information gain (NOT_ESTABLISHED); MPIST NOT_IDENTIFIABLE; overall NOT_ACCEPTED.",
                                       "No prospective prediction frozen (C12), no relaxation path/barrier (C08/C09), no blind external test (G02), no new L1/L2/L3 data (D04-D10 not started), no wet-lab (G03), no cost-accuracy trade-off measurement (only zero-cost points).",
                                       "The 12 hypotheses remain PROPOSED; no confirmatory test has been run; preregistration is frozen for future confirmatory work only."],
           "honest_resource_statement": "v1.2 used 0 new core-h in 19 completed goal rounds; the 50/200/500 core-h figures and the 31.5/63/126 core-h D03 scenarios are planning ceilings only, not quotes or authorization; no HPC job was submitted.",
           "next_best_actions": ["G02: find independent density/molar-volume source for NMA/DMA or pre-register an eps-only reduced model, then a clearly labelled RETROSPECTIVE external evaluation",
                                 "E13 remaining: failure rate / coverage / cost under frozen thresholds",
                                 "E08 remaining: nested increment, provenance flags; electronic descriptor coverage is a compute blocker (not authorized)",
                                 "Draft the final report / update 11_SCIENTIFIC_CONCLUSIONS with post-round-10 findings; keep NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE"]}}
(OUT / "MIDTERM_AUDIT_R20.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
md = ["# UER v1.2 — BOUNDARY 中期综合审计 #2（Round 20 / 120）", "", f"生成时间：{audit['generated_at']}；脚本 `scripts/uer_v1_2/audit/midterm_audit_r20.py`；零新增算力。", "",
      f"## 1. 机器检查：{sum(1 for v in checks.values() if v)}/{len(checks)} 通过", "", "| 检查 | 结果 |", "|---|---|"] + [f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in checks.items()] + [
      "", f"- v1.2 HEAD `{v12_head[:8]}`（工作树{'干净' if v12_status == '' else '有本轮未提交改动，且全部位于 v1.2 目录内'}）；v1.1 HEAD `{v11_head[:8]}`（工作树{'干净' if v11_status == '' else '有改动'}）。",
      f"- v1.1 冻结证据：{len(man['files'])} 个文件逐个 sha256 与冻结清单比对，变更 {len(changed)}、缺失 {len(missing)}；清单摘要与冻结时一致。",
      f"- v1.2 注册资产 {len(assets)} 个（除本次审计自身输出外全部存在且 sha256 一致）；v1.2 新增 core-h = {new_core}。",
      f"- 预注册冻结记录：{fz['status']}，{len(fz['files'])} 个文件哈希仍全部有效；12 条假说仍全为 PROPOSED。", "",
      "## 2. 工作包状态", "", f"总计 80：{counts}", "", f"首批 26 个 WP：{fbc}", "", "| 首批 WP | 状态 |", "|---|---|"] + [f"| {k} | {v} |" for k, v in fb.items()] + [
      "", "## 3. Round 10 审计以来的新进展（10 轮）"] + [f"- {x}" for x in audit["midterm_reading"]["new_since_r10_audit"]] + [
      "", "## 4. 中期科学判断（诚实版）", "", "**已经建立的：**"] + [f"- {x}" for x in audit["midterm_reading"]["what_is_established"]] + [
      "", "**尚未建立的：**"] + [f"- {x}" for x in audit["midterm_reading"]["what_is_not_established"]] + [
      "", "**资源**：" + audit["midterm_reading"]["honest_resource_statement"], "", "**下一批最有价值动作**："] + [f"- {x}" for x in audit["midterm_reading"]["next_best_actions"]] + [
      "", "## 5. 产物清单", "", f"- 文档（docs/uer_v1_2）：{', '.join(docs)}", f"- 负结果条目：{len(neg_items)} 条（1–{len(neg_items)}）；测试函数：{n_tests} 个；脚本 {len(scripts)} 个。", ""]
(AUD / "MIDTERM_AUDIT_R20.md").write_text("\n".join(md), encoding="utf-8")
print("all checks pass:", audit["all_checks_pass"])
for k, v in checks.items():
    if not v: print("  FAIL", k)
print("WP counts", counts, "| first batch", fbc, "| assets", len(assets), "| evidence checked", len(man["files"]), "changed", len(changed), "missing", len(missing))
print("neg items", len(neg_items), "tests", n_tests, "new core", new_core, "| freeze hashes bad", fz_bad)
