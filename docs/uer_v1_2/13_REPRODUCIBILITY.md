# UER v1.2 — 13 REPRODUCIBILITY

生成时间：2026-12-26T13:17:32+08:00。

```bash
PY='E:/Claude Code/electrolyte-solvent-workspace/99_local/environments/unified/Scripts/python.exe'
cd 'E:/Claude Code/electrolyte-solvent-workspace/05_code/uer-v1.2-boundary'
$PY -X utf8 scripts/uer_v1_2/audit/build_wp_register.py
$PY -X utf8 scripts/uer_v1_2/audit/a01_baseline_freeze.py
$PY -X utf8 scripts/uer_v1_2/audit/a02_a03_acceptance_traceability.py
$PY -X utf8 scripts/uer_v1_2/audit/a04_a05_lineage_leakage.py
$PY -X utf8 scripts/uer_v1_2/statistics/a06_power_simulation.py
$PY -X utf8 scripts/uer_v1_2/quantum/c01_state_table.py
$PY -X utf8 scripts/uer_v1_2/quantum/c02_four_point_cycle.py
$PY -X utf8 scripts/uer_v1_2/reporting/build_v12_docs.py
$PY -X utf8 -m pytest tests/uer_v1_2 -q -p no:cacheprovider
```

所有 v1.2 输出位于 `outputs/uer_v1_2/`、`registry/uer_v1_2/`、`docs/uer_v1_2/`；历史 v1.1 证据只读。
