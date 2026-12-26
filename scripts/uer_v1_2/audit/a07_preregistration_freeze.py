# -*- coding: utf-8 -*-
"""A07 preregistration freeze record: sha256 of the frozen configs/registries at freeze time + git HEAD + statement.
Run AFTER build_wp_register.py and build_v12_docs.py (so the configs already carry frozen: true). Zero new compute."""
from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
FILES = ["configs/uer_v1_2/hypotheses.yaml", "configs/uer_v1_2/endpoints.yaml", "configs/uer_v1_2/splits.yaml", "configs/uer_v1_2/qc.yaml", "configs/uer_v1_2/compute_budget.yaml", "configs/uer_v1_2/acquisition.yaml",
         "registry/uer_v1_2/HYPOTHESIS_STATUS.csv", "registry/uer_v1_2/GATE_STATUS.csv", "outputs/uer_v1_2/baseline/A06_POWER_SIMULATION.json"]
# NOTE: WP_REGISTER.csv / WP_DEPENDENCIES.csv are progress trackers whose status columns legitimately change as work proceeds; they are NOT frozen here.
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True).stdout.strip()
hy = (ROOT / "configs/uer_v1_2/hypotheses.yaml").read_text(encoding="utf-8")
assert "frozen: true" in hy
rec = {"schema": "uer.v1_2.preregistration_freeze/1.0", "stage": "UER v1.2 — BOUNDARY", "status": "FROZEN", "frozen_at": rg.now_iso(), "goal_round": 12,
       "git_head_at_freeze": head, "commit_note": "the freeze takes effect with the commit that adds this record; any later change to a frozen file requires a registry/uer_v1_2/CORRIGENDA.csv entry with a pre-unblinding/post-unblinding flag",
       "files": {f: sha(ROOT / f) for f in FILES},
       "scope": ["H1201-H1212 primary tests, primary endpoints, primary models/baselines, splits, effect directions, minimum meaningful effects, stopping rules (docs/uer_v1_2/04_PREREGISTRATION.md, 05_STATISTICAL_ANALYSIS_PLAN.md)",
                 "multiple-testing plan: 12 main hypotheses Holm-Bonferroni FWER 0.05; exploratory BH FDR 0.10 with explicit uncorrected label",
                 "power-informed MDE from A06 power simulation (n=9 power 0.119 at delta-R2=0.10; n=30 0.415; n=50 0.670)",
                 "GATE-4 main-effect threshold: relative MAE/RMSE improvement >=10% with 95% CI excluding zero, independent source/component extrapolation, no decisive reversal on removing a single key component (configs/uer_v1_2/acquisition.yaml)"],
       "what_is_NOT_frozen": ["no confirmatory test has been run yet; all v1.2 analyses so far are exploratory (RCI10/RCI11 lineage)",
                             "the hypotheses remain status PROPOSED; thresholds frozen = decision rules fixed, not hypotheses confirmed",
                             "post-freeze data additions (G01 new sources, D04-D10 new calculations) are planned work, not amendments to the rules"],
       "compute_budget_note": "50/200/500 core-h are planning ceilings only, not a granted authorization; v1.2 new core-h so far = 0.0"}
(ROOT / "configs/uer_v1_2/PREREGISTRATION_FREEZE.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("frozen record written; files", len(FILES), "| head", head[:8])
for f in FILES: print("  ", f, rec["files"][f][:12])
