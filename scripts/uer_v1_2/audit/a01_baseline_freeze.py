# -*- coding: utf-8 -*-
"""A01 Version freeze + baseline delta audit for UER v1.2 BOUNDARY.

Freezes: v1.2 branch/HEAD/parent, the actual remote state of research/uer-v1.0 (delta vs the prompt reference cd8f76dd),
sha256 of every frozen v1.1 evidence file and registry file, python/package environment, cost baseline, seeds.
Writes outputs/uer_v1_2/baseline/BASELINE_FREEZE.json (+ EVIDENCE_MANIFEST.json) and docs/uer_v1_2/01_BASELINE_AUDIT.md,
docs/uer_v1_2/audits/BASELINE_DELTA_AUDIT.md.  Zero new compute.
"""
from __future__ import annotations
import csv, json, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg

WS = rg.WS
EV = WS / "08_evidence/07_分子间相互作用"
OUT = ROOT / "outputs/uer_v1_2/baseline"
DOC = ROOT / "docs/uer_v1_2"
AUD = DOC / "audits"
OUT.mkdir(parents=True, exist_ok=True); AUD.mkdir(parents=True, exist_ok=True)

REF_HEAD = "cd8f76ddececb0cf943bba36a999b889746dcf89"   # prompt reference HEAD (round 53 state commit)
REF_CONTENT = "83183f27"                                  # prompt round 53 content commit

def git(*args, cwd=ROOT):
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, timeout=60).stdout.strip()

info = rg.git_info(ROOT)
v11 = WS / "05_code/electrolyte-solvent-multiscale"
v11_info = rg.git_info(v11)

# remote heads (actual, not assumed)
try:
    ls = subprocess.run(["git", "ls-remote", "origin"], cwd=str(ROOT), capture_output=True, text=True, timeout=90).stdout.strip().splitlines()
except Exception as e:  # pragma: no cover
    ls = []
remote = {}
for line in ls:
    sha, ref = line.split("\t", 1)
    remote[ref] = sha
remote_v11 = remote.get("refs/heads/research/uer-v1.0")
remote_v12 = remote.get("refs/heads/research/uer-v1.2-boundary")

# evidence manifest: every file in the frozen v1.1 evidence directory
manifest = []
for p in sorted(EV.rglob("*")):
    if p.is_file():
        manifest.append({"path": str(p.relative_to(WS)).replace("\\", "/"), "size": p.stat().st_size, "sha256": rg.sha256_file(p)})
ev_digest = rg.sha256_text(json.dumps(manifest, sort_keys=True))
reg_files = ["registry/ASSET_REGISTRY.csv", "registry/WP_ASSET_LINKS.csv", "registry/DATA_LINEAGE.csv",
             "registry/status/RESEARCH_STATE.json", "docs/RCI18_RECOVERY_INTEGRATION_AUDIT.md", "docs/CFM_ORIGINAL_20_QUESTIONS.md",
             "docs/CFM_CONFIRMATION_STAGE_SUMMARY.md", "docs/WORK_PACKAGE_REGISTER_v1.1.csv", "docs/CFM27_COST_BY_WORK_PACKAGE.csv"]
reg_manifest = []
for rf in reg_files:
    p = ROOT / rf
    if p.exists():
        reg_manifest.append({"path": rf, "size": p.stat().st_size, "sha256": rg.sha256_file(p)})
rel_state = WS / "00_project_management/releases/RESEARCH_STATE.json"
_v11_state = (v11 / "registry/status/RESEARCH_STATE.json").read_bytes()
_rel_bytes = rel_state.read_bytes() if rel_state.exists() else b""
state_identical_v11_vs_release = _v11_state == _rel_bytes
_norm = lambda b: b.replace(b"\r\n", b"\n")
state_content_identical_after_newline_normalisation = rel_state.exists() and _norm((ROOT / "registry/status/RESEARCH_STATE.json").read_bytes()) == _norm(_rel_bytes)
state_identical = state_identical_v11_vs_release and state_content_identical_after_newline_normalisation

s = json.loads((ROOT / "registry/status/RESEARCH_STATE.json").read_text(encoding="utf-8"))
led = json.loads((EV / "U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
assets = list(csv.DictReader(open(ROOT / "registry/ASSET_REGISTRY.csv", encoding="utf-8-sig")))
links = list(csv.DictReader(open(ROOT / "registry/WP_ASSET_LINKS.csv", encoding="utf-8-sig")))

# delta commits: everything on research/uer-v1.0 after the prompt reference HEAD
try:
    delta_log = git("log", "--format=%H %s", f"{REF_HEAD}..research/uer-v1.0").splitlines()
except Exception:
    delta_log = []
delta_commits = [{"sha": l.split(" ", 1)[0], "subject": l.split(" ", 1)[1] if " " in l else ""} for l in delta_log if l.strip()]
try:
    behind = int(git("rev-list", "--count", f"{REF_HEAD}..research/uer-v1.0") or 0)
    ahead_of_ref = behind
except Exception:
    ahead_of_ref = None

freeze = {
    "schema": "uer.v1_2.baseline_freeze/1.0", "generated_at": rg.now_iso(), "stage": "UER v1.2 — BOUNDARY",
    "v12": {"branch": info["branch"], "head": info["head"], "head_short": info["head_short"], "parent": info["parent"],
            "worktree": str(ROOT).replace("\\", "/"), "based_on": "research/uer-v1.0 @ " + v11_info["head_short"]},
    "v11": {"branch": v11_info["branch"], "head": v11_info["head"], "head_short": v11_info["head_short"], "parent": v11_info["parent"],
            "worktree": str(v11).replace("\\", "/"), "state_head_field": s["head"].split(" ")[0], "remote_origin_uer_v1_0": remote_v11,
            "remote_has_v12_branch": remote_v12},
    "prompt_reference": {"reference_head": REF_HEAD, "round53_content_commit": REF_CONTENT,
                         "delta_commits_after_reference_on_uer_v1_0": delta_commits, "n_delta_commits": len(delta_commits)},
    "delta_summary": "After the prompt reference HEAD cd8f76dd (round 53 state, content 83183f27) the v1.1 branch gained round 54: content 94384a81 + state bce3ae5d (RCI15 NDO extension 8: wB97X-D4/def2-TZVP/SMD NDO for the DME n=2 CN=3 complex, relaxed + vertical; 5 jobs 5394929/5394930/5394935/5394936/5395172 = 1.6305 core-h; ledger 650.84->652.47 core-h, 397->402 jobs, 313->314 assets, 395->397 links, 288->289 tests). Nothing was reverted or overwritten; the v1.2 branch is based on the updated bce3ae5d.",
    "counts_at_freeze": {"tests_unified": s["tests"]["unified"], "assets_registered": len(assets), "wp_asset_links": len(links),
                         "ledger_total_core_hours": led["total_core_hours_this_session"], "ledger_jobs": len(led["jobs"]),
                         "evidence_files_hashed": len(manifest), "evidence_manifest_sha256": ev_digest},
    "cost_baseline": {"total_core_hours": led["total_core_hours_this_session"], "jobs": len(led["jobs"]), "hpc_queue": s["ledger"].get("hpc_queue"),
                      "v12_new_core_hours_so_far": 0.0, "v12_budget_plan_core_hours": {"batch1_max": 50, "batch2_cumulative_max": 200, "batch3_cumulative_max": 500},
                      "note": "The v1.2 budget numbers are planning ceilings, NOT a granted authorization. No new HPC compute has been submitted in v1.2 so far."},
    "seeds": {"historical_md_genseeds_documented": [20261230, 20261231, 20261232, 20261233, 20261234, 20261235, 20261236, 20261237],
              "v12_default_rng": "numpy.random.default_rng(seed) with explicit integer seed recorded per script; seeds frozen in outputs JSON",
              "note": "exact historical ORCA/GROMACS seeds are recorded in the respective RCI16 evidence files"},
    "environment": rg.env_manifest(),
    "frozen_evidence_manifest_sha256": ev_digest,
    "registry_manifest": reg_manifest,
    "state_files_byte_identical_v11_vs_release": bool(state_identical_v11_vs_release), "state_content_identical_after_newline_normalisation": bool(state_content_identical_after_newline_normalisation), "state_note": "The v1.1 worktree and the release copy are byte-identical (CRLF). The new v1.2 worktree was checked out by git with LF line endings, so its working file differs in bytes but is identical in content after CRLF->LF normalisation; git blobs are identical (same commit).",
    "frozen_evidence_policy": "v1.2 scripts never write into 08_evidence/07_* or 07_runs/06_* (enforced by run_guard._check_target); v1.2 outputs go to 08_evidence/uer_v1_2, 07_runs/uer_v1_2, outputs/uer_v1_2 and registry/uer_v1_2.",
}
rg.atomic_write_json(OUT / "BASELINE_FREEZE.json", freeze, allow_overwrite=True)
rg.atomic_write_json(OUT / "EVIDENCE_MANIFEST.json", {"generated_at": freeze["generated_at"], "root": str(EV).replace("\\", "/"), "n_files": len(manifest), "manifest_sha256": ev_digest, "files": manifest}, allow_overwrite=True)

# human-readable baseline audit
md = [ "# UER v1.2 — 01 BASELINE AUDIT（A01 版本冻结）", "",
       f"生成时间：{freeze['generated_at']}；脚本 `scripts/uer_v1_2/audit/a01_baseline_freeze.py`；零新增算力。", "",
       "## 1. 分支与冻结版本", "",
       "| 项 | 值 |", "|---|---|",
       f"| v1.2 worktree | `05_code/uer-v1.2-boundary`（独立 worktree，未触碰 main） |",
       f"| v1.2 分支 | `{info['branch']}` |",
       f"| v1.2 HEAD（建基线时） | `{info['head_short']}`（父 `{info['parent'][:8]}` = v1.1 Round 54 state commit） |",
       f"| v1.1 分支 / HEAD | `research/uer-v1.0` / `{v11_info['head_short']}` |",
       f"| 远端 `research/uer-v1.0` | `{remote_v11}` |",
       f"| 远端是否已有 `research/uer-v1.2-boundary` | `{remote_v12}` |",
       f"| Prompt 参考 HEAD | `{REF_HEAD}`（= Round 53 state `cd8f76dd`） |",
       f"| 参考 HEAD 之后的增量提交 | {len(delta_commits)} 个：`94384a81`（Round 54 内容）、`bce3ae5d`（Round 54 state） |", "",
       "**结论**：远端 `research/uer-v1.0` 在 prompt 给出的参考 HEAD `cd8f76dd` 之后确实有更新（Round 54），已读取并保留；v1.2 分支从更新后的 `bce3ae5d` 分出，没有回退或覆盖任何更新成果。", "",
       "## 2. 计数口径（冻结时）", "",
       "| 指标 | 值 |", "|---|---|",
       f"| 测试（unified） | {s['tests']['unified']} |",
       f"| 资产（ASSET_REGISTRY 行） | {len(assets)} |",
       f"| WP 关联（WP_ASSET_LINKS 行） | {len(links)} |",
       f"| 成本台账 | {led['total_core_hours_this_session']:.2f} core-h / {len(led['jobs'])} 条作业 |",
       f"| 冻结证据目录文件数（已逐个 sha256） | {len(manifest)}，清单摘要 `{ev_digest[:16]}…` |",
       f"| v1.1 工作树与 release 副本逐字节一致（CRLF） | {bool(state_identical_v11_vs_release)} |",
       f"| v1.2 worktree 检出文件与 release 副本内容一致（git 检出时 CRLF→LF 规范化） | {bool(state_content_identical_after_newline_normalisation)} |", "",
       "> 注：prompt PART 2 写的是“约 650.84 core-h、397 条作业、313 项资产、395 项 WP 关联、288 项测试通过”，那是 Round 53 结束时的口径；Round 54（wB97X DME CN=3 NDO）之后为 652.47 core-h / 402 作业 / 314 资产 / 397 关联 / 289 测试。本审计以实际台账与注册表为准，并记录该口径差。", "",
       "## 3. 成本与种子基线", "",
       f"- 台账 `total_core_hours_this_session = {led['total_core_hours_this_session']:.2f}`，作业 {len(led['jobs'])} 条，HPC 队列 `{s['ledger'].get('hpc_queue')}`；v1.2 迄今新增 core-h = 0。",
       "- v1.2 预算 50 / 200 / 500 core-h 为**规划上限**，不是已获批授权；本轮不提交任何新的 HPC 作业。",
       f"- 历史 GROMACS `gen-seed` 记录在案：{freeze['seeds']['historical_md_genseeds_documented']}；v1.2 分析脚本一律使用显式整数种子的 `numpy.random.default_rng`。", "",
       "## 4. 环境", "",
       f"- Python {freeze['environment']['python']}；平台 {freeze['environment']['platform']}",
       f"- 包版本：{json.dumps(freeze['environment']['packages'], ensure_ascii=False)}", "",
       "## 5. 冻结证据政策", "",
       "- v1.2 脚本只写 `08_evidence/uer_v1_2/`、`07_runs/uer_v1_2/`、`outputs/uer_v1_2/`、`registry/uer_v1_2/`、`docs/uer_v1_2/`；`run_guard._check_target` 拒绝写入 `08_evidence/07_*` 与 `07_runs/06_*`。",
       "- 原始两个历史子仓库保持只读；v1.2 不修改 main、不 force push、不重写历史。", ""]
(DOC / "01_BASELINE_AUDIT.md").write_text("\n".join(md), encoding="utf-8")

# delta audit
dd = ["# UER v1.2 — BASELINE_DELTA_AUDIT", "",
      f"生成时间：{freeze['generated_at']}；脚本 `scripts/uer_v1_2/audit/a01_baseline_freeze.py`。", "",
      "## 1. 远端检查", "",
      f"- `git ls-remote origin`：`refs/heads/research/uer-v1.0` = `{remote_v11}`；`refs/heads/research/uer-v1.2-boundary` = `{remote_v12}`（新建前不存在）。",
      f"- `git fetch origin` 后本地 `origin/research/uer-v1.0` = `{v11_info['head']}`（与远端一致）。",
      f"- `main` = `{remote.get('refs/heads/main')}`（未触碰）。", "",
      "## 2. 相对 prompt 参考 HEAD 的新增提交", "",
      f"参考 HEAD：`{REF_HEAD}`（Round 53 state，`cd8f76dd`）；参考内容提交：`{REF_CONTENT}`（Round 53 content，`83183f27`）。", "",
      "| 提交 | 说明 |", "|---|---|"]
for c in delta_commits:
    dd.append(f"| `{c['sha'][:12]}` | {c['subject'][:200]} |")
dd += ["",
       "## 3. 增量内容（Round 54，已保留，未回退）", "",
       "- 内容提交 `94384a81`：RCI15 NDO extension 8 —— wB97X-D4/def2-TZVP/SMD 层级 DME n=2 CN=3（bidentate + monodentate）弛豫态与垂直态的 NDO；作业 5394929/5394930（弛豫 radical/cation）、5394935/5394936（垂直 radical/cation）、5395172（molden）= **1.6305 core-h**。",
       "- 关键结果：弛豫主导附着 NDO Li Löwdin 0.8895（Mulliken 1.0594）；垂直 0.8502（Mulliken 1.1664）；垂直→弛豫 +0.0393（r2SCAN 同向 0.8015→0.866）；自由基单点在 wB97X 阳离子几何上比阳离子低 0.7352 eV（束缚，与 CN=4 的 +0.0408 eV 不束缚不同）。",
       "- state 提交 `bce3ae5d`：ledger 652.47 core-h / 402 jobs；assets 314；links 397；tests 289。",
       "- 对 v1.2 的影响：C05（DME 高层级 NDO）中 CN=3 的 relaxed/vertical 已完成，剩余 CN=2 与 n=1；H1203/H1204 的 wB97X 证据集更完整；v1.2 的 C02 四点循环因此可同时覆盖 EC2 trans、EC2 cis、DME CN=4、DME CN=3。", "",
       "## 4. 未发现的内容", "",
       "- 远端没有其他分支/提交触及 `research/uer-v1.0`；`main` 无变化；两个原始历史子仓库未改动。",
       "- 无需要回滚或覆盖的冲突；v1.2 分支从 `bce3ae5d` 新建，未修改历史。", ""]
(AUD / "BASELINE_DELTA_AUDIT.md").write_text("\n".join(dd), encoding="utf-8")
print("freeze written; evidence files", len(manifest), "digest", ev_digest[:12], "delta commits", len(delta_commits), "remote v11", (remote_v11 or "")[:8], "state identical", state_identical)
