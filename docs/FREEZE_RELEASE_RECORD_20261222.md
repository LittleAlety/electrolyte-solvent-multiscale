# UER v1.1 Post-200 Freeze Release Record (2026-12-22)

This record links the final audited round-200 state to the regenerated SHA256 manifest and the post-200 freeze-maintenance commit. It is intentionally placed **outside** the `EA*` manifest glob so that the manifest does not need to hash a file that records the manifest's own hash (no recursion).

## Release chain
| Item | Value |
|---|---|
| Repository / branch | `LittleAlety/electrolyte-solvent-multiscale` · `research/uer-v1.0` |
| Round-200 audited stage HEAD (user-reviewed) | `869a4189cdca501e441874fb8e2d732cc11f94c4` |
| Post-200 freeze-maintenance commit (manifest + state + audit addendum) | `886f2c0202e7ba723c69f9277725f4157aef264d` |
| Evidence manifest | `docs/EA_EVIDENCE_MANIFEST_SHA256.csv` |
| Manifest size / records | 9,322 bytes · 62 records (doc 23, evidence 15, figure 5, registry 2, script 14, state 2, test 1) |
| Manifest SHA256 | `59d7309ca94b7519e07cb975fc9f1a881033e4dd5b3ae4797a95e6b18130edff` |
| RESEARCH_STATE.json SHA256 (identical copies) | `6264c9f748363216d0b6617a8482aac1ae081f99e3786ed0c2424d2c16e22a08` |
| RESEARCH_STATE.json locations | `registry/status/RESEARCH_STATE.json` and `00_project_management/releases/RESEARCH_STATE.json` (outside git; byte-identical) |

## Verification at the maintenance commit (no new compute)
- Manifest recomputation against working-tree files: **62/62 records match size and SHA256; 0 mismatches** (manifest itself excluded from its own record list).
- `register_v11_assets.py`: 0 new, 139 refreshed; **218 assets, 201 WP links**.
- `pytest tests/unified -q -p no:cacheprovider`: **166 passed**.
- `U11_EXP18_COST_LEDGER.json`: **284.37 core-h, 214 job records**; WHU-HPC queue **empty**; no running jobs.
- RESEARCH_STATE.json synced: `head=869a4189cdca501e441874fb8e2d732cc11f94c4`, tests unified=166/total=166, assets=218, wp_links=201, ledger 284.37/214, queue empty; WP v1_1 done=8/partial=56/in_progress=0/pending=0 from `docs/WORK_PACKAGE_REGISTER_v1.1.csv`; independent experimental data status `ONE_NEW_SYSTEM_OBTAINED` (not full independent validation); stage acceptance layers per user's round-200 decision; next phase `UER v1.1 — CONFIRMATION` status `READY_FOR_CONFIRMATION` with CFM01–CFM30 recorded.
- Note: `EA_FINAL_AUDIT_R195.md` changed between the Round-198 manifest (recorded 23,498 B) and the Round-200 file; that stale manifest entry is superseded by this regenerated manifest. The old manifest rows are not retained as current; the prior manifest remains recoverable from git history (`60a9bbbb` commit and earlier).

## Status at release
- 200轮执行阶段 **FINISHED**; EA专项探索阶段 **CONDITIONALLY_ACCEPTED**; EA科学确认阶段 **OPEN**; UER v1.1整体研究 **ACTIVE**; 下一阶段执行 **READY_FOR_CONFIRMATION**; 统一理论 **NOT_ESTABLISHED**; UER v1.1整体科学结题 **NOT_ACCEPTED** (goal remains active, not complete).
- This release record is committed immediately after the maintenance commit; the final branch HEAD is the commit that adds this file. No new calculations were started for this maintenance.
