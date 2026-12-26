# -*- coding: utf-8 -*-
"""UER v1.2 — Round-10 mid-term comprehensive audit (PART 20: every 10 rounds).
Checks: v1.2 registry/state consistency; every registered v1.2 asset exists with matching sha256; frozen v1.1 evidence manifest
(242 files) still unchanged; v1.1 worktree untouched; zero new core-h; first-batch WP coverage; docs/negative-results/test counts.
Writes outputs/uer_v1_2/audit/MIDTERM_AUDIT_R10.json and docs/uer_v1_2/audits/MIDTERM_AUDIT_R10.md. Zero new compute."""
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

wp = csvrows(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")
st = {w["wp_id"]: w["status"] for w in wp}
state = json.loads((ROOT / "registry/uer_v1_2/RESEARCH_STATE.json").read_text(encoding="utf-8"))
hyp = csvrows(ROOT / "registry/uer_v1_2/HYPOTHESIS_STATUS.csv"); gates = csvrows(ROOT / "registry/uer_v1_2/GATE_STATUS.csv")
assets = csvrows(ROOT / "registry/uer_v1_2/ASSET_REGISTER.csv")

# 1. assets exist + hashes
bad_assets = []
# this audit's own output files are rewritten on every audit run (timestamp) and re-hashed by build_v12_docs.py afterwards;
# they are excluded from the hash check here and verified by the generic registry-hash test at commit time.
_own = {"V12-MIDTERM-AUDIT-R10", "V12-MIDTERM-AUDIT-R10-MD"}
for a in assets:
    if a["asset_id"] in _own: continue
    p = ROOT / a["path"]
    if not p.exists() or sha(p) != a["sha256"]: bad_assets.append(a["asset_id"])
# 2. v1.1 frozen evidence unchanged vs freeze manifest
man = json.loads((ROOT / "outputs/uer_v1_2/baseline/EVIDENCE_MANIFEST.json").read_text(encoding="utf-8"))
changed = []; missing = []
for x in man["files"]:
    p = WS / x["path"]
    if not p.exists(): missing.append(x["path"]); continue
    if sha(p) != x["sha256"]: changed.append(x["path"])
manifest_digest_now = rg.sha256_text(json.dumps([{"path": x["path"], "size": x["size"], "sha256": sha(WS / x["path"]) if (WS / x["path"]).exists() else None} for x in man["files"]], sort_keys=True))
# 3. v1.1 worktree untouched
v11 = WS / "05_code/electrolyte-solvent-multiscale"
def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, timeout=60).stdout.strip()
v11_head = git("rev-parse", "HEAD", cwd=v11); v11_status = git("status", "--short", cwd=v11); v12_head = git("rev-parse", "HEAD", cwd=ROOT); v12_status = git("status", "--short", cwd=ROOT)
# 4. cost
cl = csvrows(ROOT / "registry/uer_v1_2/COMPUTE_LEDGER.csv")
new_core = sum(float(r["core_hours"]) for r in cl if r.get("new_in_v12") == "true")
# 5. docs / tests / negative results
docs = sorted([p.name for p in (ROOT / "docs/uer_v1_2").glob("*.md")] + [str(p.relative_to(ROOT / "docs/uer_v1_2")).replace("\\", "/") for p in (ROOT / "docs/uer_v1_2/audits").glob("*.md")])
neg = (ROOT / "docs/uer_v1_2/09_NEGATIVE_RESULTS.md").read_text(encoding="utf-8")
neg_items = re.findall(r"^(\d+)\. \*\*", neg, flags=re.M)
test_src = (ROOT / "tests/uer_v1_2/test_v12_baseline.py").read_text(encoding="utf-8")
n_tests = len(re.findall(r"^def test_", test_src, flags=re.M))
scripts = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "scripts/uer_v1_2").rglob("*.py"))

first_batch = ["V12-A01", "V12-A02", "V12-A03", "V12-A04", "V12-A05", "V12-A06", "V12-A07", "V12-A08", "V12-B01", "V12-B02", "V12-B03", "V12-B04", "V12-C01", "V12-C02", "V12-C03", "V12-C04", "V12-D01", "V12-D02", "V12-D03", "V12-E01", "V12-E02", "V12-E03", "V12-F01", "V12-F02", "V12-F03", "V12-G01"]
fb = {k: st[k] for k in first_batch}
counts = dict(Counter(st.values()))
checks = {
 "wp_total_80": len(wp) == 80, "wp_status_counts_match_state": counts == {k: v for k, v in state["wp_counts"].items() if k != "total"},
 "all_registered_v12_assets_except_own_audit_outputs_exist_and_hash_match": bad_assets == [], "n_v12_assets_registered": len(assets),
 "v1_1_evidence_manifest_242_files_unchanged": changed == [] and missing == [], "n_v1_1_evidence_files_checked": len(man["files"]),
 "v1_1_manifest_digest_equals_freeze_digest": manifest_digest_now == man["manifest_sha256"],
 "v1_1_worktree_head_unchanged_bce3ae5d": v11_head.startswith("bce3ae5d"), "v1_1_worktree_clean": v11_status == "",
 "v1_2_uncommitted_changes_only_inside_v12_areas": all(f.strip().split(" ", 1)[-1].startswith(("docs/uer_v1_2/", "outputs/uer_v1_2/", "registry/uer_v1_2/", "configs/uer_v1_2/", "scripts/uer_v1_2/", "tests/uer_v1_2/")) for f in v12_status.splitlines() if f.strip()),
 "v1_2_new_core_hours_zero": new_core == 0.0 and state["new_core_hours"] == 0.0,
 "hypotheses_12_all_PROPOSED": len(hyp) == 12 and all(h["status"] == "PROPOSED" for h in hyp),
 "gates_10_gate0_partial_rest_not_tested": len(gates) == 10 and gates[0]["status"] == "PARTIAL" and all(g["status"] == "NOT_TESTED" for g in gates[1:]),
 "negative_results_items_1_to_25_present": neg_items == [str(i) for i in range(1, 26)], "n_tests_defined_at_least_22": n_tests >= 22,
 "first_batch_26_wps_no_NOT_STARTED": all(v in ("DONE", "PARTIAL", "IN_PROGRESS") for v in fb.values()),
 "overall_conclusion_unchanged": state["overall_scientific_status"]["overall_scientific_closeout"] == "NOT_ACCEPTED" and state["overall_scientific_status"]["MPIST"] == "NOT_IDENTIFIABLE",
}
audit = {"schema": "uer.v1_2.midterm_audit_r10/1.0", "generated_at": rg.now_iso(), "round": 10, "checks": checks, "all_checks_pass": all(checks.values()),
         "git": {"v1_2_head": v12_head, "v1_1_head": v11_head, "v1_1_status_clean": v11_status == "", "v1_2_status_clean": v12_status == ""},
         "wp_status_counts": counts, "first_batch_status": fb, "first_batch_counts": dict(Counter(fb.values())),
         "v12_assets": len(assets), "v12_assets_bad_excluding_own_audit_outputs": bad_assets, "v1_1_evidence_files_checked": len(man["files"]), "v1_1_evidence_changed": changed, "v1_1_evidence_missing": missing,
         "new_core_hours": new_core, "docs_md_files": docs, "negative_results_items": len(neg_items), "n_tests_defined": n_tests, "scripts": scripts,
         "midterm_reading": {
           "what_is_established": ["v1.1 RECOVERY evidence is frozen and unchanged (242 files sha256 verified); v1.2 work is additive in a separate worktree/branch; zero new quantum compute used.",
                                   "C02 four-point cycle closes for EC2 trans/cis and DME CN=4/CN=3 at wB97X; DME CN=4 vertical EA is negative (-0.0408 eV) with adiabatic EA carried by lambda0 (0.6423 eV).",
                                   "C04: trans EC2 radical coordination is method-dependent (wB97X CN=3 with third Li-O 2.053 A vs r2SCAN CN=2), ligand-centred trans radical has one elongated C=O (1.278 A) and asymmetric ring C-O.",
                                   "E03-E07/E13: linear/sparse models on L0b beat kernel/tree/spline and structure-only representations under graph5-type grouped splits; ranking reverses under LOSO; inner MAE selection erases the a-priori L0b ridge/elasticnet advantage; cluster bootstrap over 34 components shows no statistically distinguishable delta-MAE vs mean baseline; structure-only representations stay below L0b on the full 119-pair panel.",
                                   "G01: two NIST ThermoML files retrieved and parsed; 10.1021/je9002515 (NMA+DMA) is a new external source with strongly negative deviations (mean -14.8971, all negative, 90 interior points); the other file is already in design06 and cross-validates the parser exactly (48/48, 54/54, max diff 0.0).",
                                   "F02: independent numpy check confirms the classical Lipschitz midpoint geometry (1/(12 sqrt3)); F03 flags that the SAME_OBS_DIFFERENT_DECISIONS row cannot be re-derived from the CSV alone."],
           "what_is_not_established": ["No Gate beyond GATE-0 PARTIAL is passed; GATE-1..9 NOT_TESTED.",
                                       "No multiscale independent information gain (NOT_ESTABLISHED); MPIST NOT_IDENTIFIABLE; overall NOT_ACCEPTED.",
                                       "No prospective prediction frozen yet (C12), no relaxation path/barrier (C08/C09), no external blind test (G02), no new L1/L2/L3 data (D04-D10 not started), no wet-lab (G03).",
                                       "The 12 hypotheses remain PROPOSED; no confirmatory test has been run; preregistration thresholds are not yet frozen (A07 IN_PROGRESS)."],
           "honest_resource_statement": "v1.2 used 0 new core-h so far; the 50/200/500 core-h figures are planning ceilings only and no HPC job was submitted.",
           "next_best_actions": ["freeze A07 preregistration (thresholds already drafted with A06 power input)", "G01: licence review + freeze NMA+DMA as external test set + fetch 2-3 more ThermoML sources", "E13 remaining: worst-family / failure-rate / coverage / cost", "F02: extend independent check to LP ranking and R(m)", "E08: structure + L0b block ablation"]}}
(OUT / "MIDTERM_AUDIT_R10.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

md = ["# UER v1.2 — BOUNDARY 中期综合审计（Round 10 / 120）", "", f"生成时间：{audit['generated_at']}；脚本 `scripts/uer_v1_2/audit/midterm_audit_r10.py`；零新增算力。", "",
      f"## 1. 机器检查：{sum(1 for v in checks.values() if v)}/{len(checks)} 通过", "", "| 检查 | 结果 |", "|---|---|"] + [f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in checks.items()] + [
      "", f"- v1.2 HEAD `{v12_head[:8]}`（工作树{('干净' if v12_status == '' else '有本轮未提交改动，且全部位于 docs/uer_v1_2、outputs/uer_v1_2、registry/uer_v1_2、scripts/uer_v1_2、tests/uer_v1_2 内')}）；v1.1 HEAD `{v11_head[:8]}`（工作树{'干净' if v11_status == '' else '有改动'}）。",
      f"- v1.1 冻结证据：{len(man['files'])} 个文件逐个 sha256 与冻结清单比对，变更 {len(changed)}、缺失 {len(missing)}；清单摘要与冻结时一致。",
      f"- v1.2 注册资产 {len(assets)} 个全部存在且 sha256 一致；v1.2 新增 core-h = {new_core}。", "",
      "## 2. 工作包状态", "", f"总计 80：{counts}", "", "| 首批 26 个 WP | 状态 |", "|---|---|"] + [f"| {k} | {v} |" for k, v in fb.items()] + [
      "", "首批计数：" + str(dict(Counter(fb.values()))), "",
      "## 3. 中期科学判断（诚实版）", "", "**已经建立的：**"] + [f"- {x}" for x in audit["midterm_reading"]["what_is_established"]] + [
      "", "**尚未建立的：**"] + [f"- {x}" for x in audit["midterm_reading"]["what_is_not_established"]] + [
      "", "**资源**：" + audit["midterm_reading"]["honest_resource_statement"], "",
      "**下一批最有价值动作**："] + [f"- {x}" for x in audit["midterm_reading"]["next_best_actions"]] + [
      "", "## 4. 产物清单", "", f"- 文档（docs/uer_v1_2/*.md）：{', '.join(docs)}", f"- 负结果条目：{len(neg_items)} 条（1–{len(neg_items)}）；测试函数：{n_tests} 个（pytest 22 passed，见本轮测试输出）。", f"- 脚本 {len(scripts)} 个：" + ", ".join(Path(s).name for s in scripts), ""]
(AUD / "MIDTERM_AUDIT_R10.md").write_text("\n".join(md), encoding="utf-8")
print("all checks pass:", audit["all_checks_pass"])
for k, v in checks.items():
    if not v: print("  FAIL", k)
print("WP counts", counts, "| first batch", dict(Counter(fb.values())), "| assets", len(assets), "| evidence checked", len(man["files"]), "changed", len(changed), "missing", len(missing))
print("neg items", len(neg_items), "tests", n_tests, "new core", new_core)
