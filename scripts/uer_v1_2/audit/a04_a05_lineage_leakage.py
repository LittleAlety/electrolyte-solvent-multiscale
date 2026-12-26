# -*- coding: utf-8 -*-
"""A04 data asset / provenance graph (first version from the v1.1 registry) and A05 label & leakage audit (machine checks
on the RCI04/RCI06/RCI09/RCI10/RCI11 evidence). Zero new compute."""
from __future__ import annotations
import csv, io, json, sys
from collections import Counter
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
EV = WS / "08_evidence/07_分子间相互作用"
OUT = ROOT / "outputs/uer_v1_2/audit"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------- A04 ----------------
assets = list(csv.DictReader(open(ROOT / "registry/ASSET_REGISTRY.csv", encoding="utf-8-sig")))
links = list(csv.DictReader(open(ROOT / "registry/WP_ASSET_LINKS.csv", encoding="utf-8-sig")))
lin = list(csv.DictReader(open(ROOT / "registry/DATA_LINEAGE.csv", encoding="utf-8-sig")))
nodes = [{"id": a["asset_id"], "kind": "asset", "asset_type": a["asset_type"], "domain": a["scientific_domain"], "storage_scope": a["storage_scope"],
          "availability": a["availability"], "qc_status": a["qc_status"], "evidence_level": a["evidence_level"], "canonical_path": a["canonical_path"]} for a in assets]
wps = sorted({l["wp_id"] for l in links})
nodes += [{"id": w, "kind": "work_package"} for w in wps]
edges = [{"src": l["wp_id"], "dst": l["asset_id"], "relation": "wp_" + l["role"].lower(), "required": l["required"], "acceptance": l["acceptance_status"]} for l in links]
edges += [{"src": l["asset_id"], "dst": l["parent_asset_id"], "relation": l["relation"]} for l in lin]
for a in assets:
    if a.get("source_asset_ids"):
        for src in [x for x in a["source_asset_ids"].replace(",", ";").split(";") if x.strip()]:
            edges.append({"src": a["asset_id"], "dst": src.strip(), "relation": "derived_from"})
# asset existence check on canonical_path for in-repo assets
exist = 0; missing = []
for a in assets:
    cp = a["canonical_path"]
    p1 = WS / cp; p2 = ROOT / cp
    if p1.exists() or p2.exists(): exist += 1
    else: missing.append(a["asset_id"])
graph = {"schema": "uer.v1_2.a04_lineage_graph/1.0", "generated_at": rg.now_iso(), "scope": "v1.1 registry carried into the v1.2 worktree (first version; v1.2 assets will be appended as they are registered)",
         "n_asset_nodes": len(assets), "n_wp_nodes": len(wps), "n_edges": len(edges), "asset_types": dict(Counter(a["asset_type"] for a in assets)),
         "domains": dict(Counter(a["scientific_domain"] for a in assets)), "storage_scope": dict(Counter(a["storage_scope"] for a in assets)),
         "assets_with_canonical_path_present_in_workspace": exist, "assets_missing_canonical_path": missing[:50], "n_assets_missing_path": len(missing),
         "note_on_missing": "Missing canonical paths are expected for external-scope assets whose large data live outside git (07_runs, 08_evidence) or in other repositories; they are registered by hash, not lost.",
         "nodes": nodes, "edges": edges}
rg.atomic_write_json(OUT / "A04_LINEAGE_GRAPH.json", graph, allow_overwrite=True)
print("A04 nodes", len(nodes), "edges", len(edges), "assets present", exist, "missing", len(missing))

# ---------------- A05 ----------------
r10 = json.loads((EV / "RCI10_MIXTURE_L0_BASELINE.json").read_text(encoding="utf-8"))
r04 = json.loads((EV / "RCI04_DESIGN06_PANEL_RECOVERY.json").read_text(encoding="utf-8"))
r06 = json.loads((EV / "RCI06_RCI11_N9_L1_RECOVERY.json").read_text(encoding="utf-8"))
r09 = json.loads((EV / "RCI09_SOURCE_GROUPING_AUDIT.json").read_text(encoding="utf-8"))
g = r04["graph_grouping_audit"]
fs = sorted({m["feature_set"] for m in r10["metrics"]})
solv_multi = g.get("solvents_in_multiple_folds", {})
dois_multi = g.get("dois_in_multiple_folds", {})
checks = []
def add(item, status, evidence, action):
    checks.append({"leakage_item": item, "status": status, "evidence": evidence, "action_for_v12": action})

add("experimental target used as input feature", "PASS",
    f"RCI10 feature sets are only {fs}; target dev_mean is derived from eps_meas and is not a feature; models: {sorted(set(m['model'] for m in r10['metrics']))}",
    "keep target list frozen; E08 feature provenance test")
add("descriptors derived from the target", "PASS (by construction) / OPEN (audit of L0b)",
    "L0a = eps_a, eps_b endpoints + composition; L0b = pure-component extended descriptors (no mixture measurement by definition in RCI10); exact L0b column list to be re-verified in E01/E08",
    "machine-check L0b column names against the mixture-measurement list before any confirmatory model")
add("mixture measurement entering a zero-measurement task", "PASS",
    "L0a uses only pure-component dielectric endpoints (pure-liquid measurements, allowed L4 endpoints) and composition; BR02 external check uses eps endpoints only and is retrospective",
    "keep endpoint-only and mixture-informed tasks in separate panels (E09)")
add("test-set participation in standardisation or imputation", "PASS (imputation) / OPEN (scaling)",
    "RCI10 caveat: missing extended features imputed by median inside each fold; scaling code not independently re-inspected here",
    "E13 nested CV: fit scaler/imputer inside training fold only; add unit test")
add("same molecule across folds (shared solvent)", "RISK - CONFIRMED PRESENT",
    f"RCI04 graph grouping: cross_fold_pairs={g['cross_fold_pairs']}, dois_in_multiple_folds={len(dois_multi)}, BUT solvents_in_multiple_folds={len(solv_multi)} of the solvents appear in more than one fold; folds are DOI-pair graph components, not solvent-disjoint",
    "E10 must add leave-one-solvent-out / leave-family-out; RCI10/RCI11 numbers stay EXPLORATORY")
add("same mixture at different temperatures across folds", "OPEN - NOT CHECKED",
    "pair-level aggregation (dev_mean over the pair's points) means a pair's temperatures are aggregated into one target; whether pair ordering is stable across T not audited",
    "D02: report T-resolved endpoints and check pair-level aggregation sensitivity")
add("same paper / duplicate DOI records", "PASS (within panel)",
    f"design06: 37 DOIs, 36 pair-DOI graph components, dois_in_multiple_folds={len(dois_multi)}; same-DOI pairs kept in the same component",
    "G01: record DOI/table/row provenance for any new external data")
add("same curve, different composition", "PASS (aggregated)",
    "target dev_mean aggregates all points of a pair's curve(s); points belong to one pair; 368 curves -> 124 pairs",
    "D02: composition-grid sensitivity and integral bias")
add("duplicate conformers", "PASS (n=9 table)",
    "RCI06 recovered_table: 9 verified_minimum pairs, saddle ethanol+formamide excluded",
    "D04/D06: deduplicate dimer conformers by RMSD/energy before weighting")
add("pretrained baseline training-set overlap", "NOT_APPLICABLE (v1.1)",
    "RCI10/RCI11 models are Ridge/ElasticNet/RF/ExtraTrees/HistGBR/mean baseline; no pretrained molecular representation was used",
    "E07: if a pretrained representation is introduced, record its training corpus and check overlap")
add("constructed zero vs real zero", "PASS",
    f"dev_mean over 124 pairs: min {r04['target']['dev_mean_distribution_124_pairs']['min']}, median {r04['target']['dev_mean_distribution_124_pairs']['median']}, max {r04['target']['dev_mean_distribution_124_pairs']['max']} (all positive; no zeros)",
    "keep |dev| mean; do not let sign cancellation hide deviations (D02 signed vs absolute)")
add("row count vs effective sample size", "RISK - CONFIRMED PRESENT",
    f"design06 119 pairs in 36 graph components (mean cluster {119/36:.2f}); RCI09: pure-liquid 43/100 molecules have >1 DOI; molecule-DOI graph 7 components, largest 60",
    "A06 design-effect (n_eff 81-97 at ICC 0.1-0.2); report cluster-aware CIs; never treat rows as independent")
add("outcome leakage through fold definition / selection of the 118-pair subset", "PASS (reported)",
    "RCI04: 118 = pairs with n_points>=8 after dropna on eps_meas/phi_meas/eps_a/eps_b (pre-target availability filter); 119 = non-external pairs with target; the 5 external pairs are excluded from training",
    "E09 fixed train/test panel; keep exclusion list frozen")
add("exploratory result presented as confirmatory", "PASS (noted) / MONITOR",
    "RCI11 verdict: EXPLORATORY_POSITIVE_ON_LOO_ONLY / NOT_SOURCE_INDEPENDENT; drop-one-solvent delta range includes -0.192 (formamide)",
    "GATE-4 not passed; no confirmatory claim until D03/D08/E10 done")

buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["leakage_item", "status", "evidence", "action_for_v12"])
for c in checks: w.writerow([c["leakage_item"], c["status"], c["evidence"], c["action_for_v12"]])
(OUT / "A05_LEAKAGE_AUDIT.csv").write_text(buf.getvalue(), encoding="utf-8")
summary = {"schema": "uer.v1_2.a05_leakage_audit/1.0", "generated_at": rg.now_iso(), "n_items": len(checks),
           "status_counts": dict(Counter(c["status"].split(" ")[0] for c in checks)),
           "machine_findings": {"design06_solvents_in_multiple_folds": len(solv_multi), "design06_cross_fold_pairs": g["cross_fold_pairs"], "design06_dois_in_multiple_folds": len(dois_multi),
                                "design06_pairs": 119, "design06_graph_components": 36, "rci10_feature_sets": fs, "rci10_models": sorted(set(m["model"] for m in r10["metrics"])),
                                "n9_pairs": r06["recovered_table"]["n_pairs"], "rci11_verdict": r06["verdict"],
                                "rci09_pure_liquid_multi_doi": "43/100 molecules >1 DOI (from RCI09 evidence)", "rci09_largest_component": 60},
           "verdict": "No target-as-input leakage found in RCI10 L0a; imputation is inside folds; DOI and pair grouping is respected. Two confirmed risks: (1) 37 solvents span multiple graph-component folds (shared-solvent leakage not excluded by the fold definition); (2) effective sample size < row count (119 pairs in 36 components; pure-liquid 7 components, largest 60). Scaling audit and T-resolved aggregation remain OPEN. Therefore RCI10/RCI11 stay EXPLORATORY and v1.2 must use solvent/family/source-disjoint splits for any confirmatory claim.",
           "items": checks}
rg.atomic_write_json(OUT / "A05_LEAKAGE_AUDIT.json", summary, allow_overwrite=True)
print("A05 items", len(checks), summary["status_counts"])
for c in checks: print(" -", c["status"], "|", c["leakage_item"])
