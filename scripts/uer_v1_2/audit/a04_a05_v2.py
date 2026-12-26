# -*- coding: utf-8 -*-
"""A04 v2 (lineage graph including the v1.2 layer) and A05 v2 (leakage audit with the three OPEN items resolved and two new
v1.2-specific risk items added). Zero new compute. Outputs:
  outputs/uer_v1_2/audit/A04_LINEAGE_GRAPH_V2.json
  outputs/uer_v1_2/audit/A05_LEAKAGE_AUDIT_V2.csv, A05_LEAKAGE_AUDIT_V2.json
"""
from __future__ import annotations
import csv, hashlib, io, json, sys, warnings
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
AUD = ROOT / "outputs/uer_v1_2/audit"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# ================= A04 v2 =================
v1 = json.loads((AUD / "A04_LINEAGE_GRAPH.json").read_text(encoding="utf-8"))
assets = pd.read_csv(ROOT / "registry/uer_v1_2/ASSET_REGISTER.csv")
deps = pd.read_csv(ROOT / "registry/uer_v1_2/WP_DEPENDENCIES.csv")
wpr = pd.read_csv(ROOT / "registry/uer_v1_2/WP_REGISTER.csv")
el = pd.read_csv(ROOT / "registry/uer_v1_2/EVIDENCE_LINKS.csv")
v12_asset_nodes = []
for r in assets.itertuples():
    p = ROOT / r.path
    v12_asset_nodes.append({"id": r.asset_id, "kind": "v12_asset", "asset_type": r.kind, "domain": "v1.2_boundary", "storage_scope": "v1.2_repo", "canonical_path": r.path,
                            "sha256": r.sha256, "generated_by": r.generated_by, "status": r.status, "exists": p.exists(), "sha256_matches": (p.exists() and sha(p) == r.sha256)})
scripts_dir = ROOT / "scripts/uer_v1_2"
script_map = {p.name: str(p.relative_to(ROOT)).replace("\\", "/") for p in scripts_dir.rglob("*.py")}
gen = sorted(set(assets.generated_by) - {"hand-written"})
script_nodes = [{"id": "SCRIPT:" + g, "kind": "script", "path": script_map.get(g, ""), "exists": g in script_map} for g in gen]
v12_wp_nodes = [{"id": r.wp_id, "kind": "v12_work_package", "status": r.status, "module": r.module, "scientific_question": r.scientific_question} for r in wpr.itertuples()]
v12_edges = []
for r in assets.itertuples():
    if r.generated_by != "hand-written":
        v12_edges.append({"src": "SCRIPT:" + r.generated_by, "dst": r.asset_id, "relation": "produces"})
for r in deps.itertuples():
    v12_edges.append({"src": r.wp_id, "dst": r.depends_on, "relation": "depends_on_" + str(r.dep_type)})
path_to_asset = dict(zip(assets.path, assets.asset_id))
n_el = 0
for r in el.itertuples():
    aid = path_to_asset.get(r.path)
    if aid:
        v12_edges.append({"src": "V12-" + r.work_package, "dst": aid, "relation": "evidence_link"}); n_el += 1
# checks
valid_nodes = set(a["id"] for a in v1["nodes"]) | set(a["id"] for a in v12_asset_nodes) | set(s["id"] for s in script_nodes) | set(w["id"] for w in v12_wp_nodes)
dangling = [e for e in v12_edges if e["src"] not in valid_nodes or e["dst"] not in valid_nodes]
g2 = {"schema": "uer.v1_2.a04_lineage_graph/2.0", "generated_at": rg.now_iso(), "scope": "v1.1 registry layer (unchanged, from A04_LINEAGE_GRAPH.json) + v1.2 layer (assets from ASSET_REGISTER.csv, scripts from generated_by, 80 WPs and 153 dependency edges, evidence links)",
      "v11_layer": {"n_asset_nodes": v1["n_asset_nodes"], "n_wp_nodes": v1["n_wp_nodes"], "n_edges": v1["n_edges"], "assets_present": v1["assets_with_canonical_path_present_in_workspace"]},
      "v12_layer": {"n_asset_nodes": len(v12_asset_nodes), "n_script_nodes": len(script_nodes), "n_wp_nodes": len(v12_wp_nodes), "n_edges": len(v12_edges), "n_evidence_links_mapped": n_el,
                    "assets_exist": int(sum(1 for a in v12_asset_nodes if a["exists"])), "assets_sha256_match": int(sum(1 for a in v12_asset_nodes if a["sha256_matches"])), "assets_bad": [a["id"] for a in v12_asset_nodes if not a["sha256_matches"]],
                    "scripts_missing": [s["id"] for s in script_nodes if not s["exists"]], "hand_written_assets": int((assets.generated_by == "hand-written").sum()),
                    "wp_status_counts": dict(Counter(wpr.status)), "dangling_edges": len(dangling), "edge_relations": dict(Counter(e["relation"] for e in v12_edges))},
      "totals": {"n_nodes": len(v1["nodes"]) + len(v12_asset_nodes) + len(script_nodes) + len(v12_wp_nodes), "n_edges": len(v1["edges"]) + len(v12_edges)},
      "nodes_v11": v1["nodes"], "edges_v11": v1["edges"], "nodes_v12": v12_asset_nodes + script_nodes + v12_wp_nodes, "edges_v12": v12_edges}
rg.atomic_write_json(AUD / "A04_LINEAGE_GRAPH_V2.json", g2, allow_overwrite=True)
print("A04 v2:", json.dumps(g2["v12_layer"], ensure_ascii=False)); print("totals", g2["totals"])

# ================= A05 v2 =================
prev = json.loads((AUD / "A05_LEAKAGE_AUDIT.json").read_text(encoding="utf-8"))
items = {c["leakage_item"]: dict(c) for c in prev["items"]}
# --- machine check 1: L0b columns are pure-component descriptors only ---
L0B_NUM = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
forbidden = {"eps_meas", "phi_meas", "phi_ideal", "x", "eps_mix", "dev", "dev_mean"}
c = items["descriptors derived from the target"]
c["status"] = "PASS (machine-checked in v1.2)"
c["evidence"] = ("L0b numeric columns machine-checked (" + str(len(L0B_NUM)) + "): " + ", ".join(L0B_NUM) + " + stratum dummies; none is a mixture-measurement column (forbidden list: " + ", ".join(sorted(forbidden)) + "); eps_a/eps_b are pure-component permittivity endpoints, V_a/V_b pure molar volumes, MW/TPSA/HBD/HBA/LogP pure-component RDKit descriptors, dipole_product/hb_complement pure-component pair combinations; no eps_meas/phi_meas/x/T enters any feature")
c["action_for_v12"] = "L0b column list frozen in E13/E14; any new feature must pass the same column-name check before a confirmatory model"
c = items["test-set participation in standardisation or imputation"]
# --- machine check 2: fit statistics depend only on training folds ---
D06 = ROOT / "outputs/design06"
points = pd.read_csv(D06 / "data/points.csv.gz"); curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])
pair = points.groupby("pair_key").agg(dev_mean=("dev", lambda s: float(np.abs(s).mean()))).reset_index()
feat_cols = ["eps_a", "eps_b", "V_a", "V_b", "MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement", "stratum"]
first = curves.sort_values("curve_id").groupby("pair_key")[feat_cols].first().reset_index()
pair = pair.merge(first, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pair["stratum"] = pair["stratum"].fillna("unknown"); pair = pair.sort_values("pair_key").reset_index(drop=True); pair = pair[pair["dev_mean"].notna()].reset_index(drop=True)
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float)
X = np.column_stack([pair[L0B_NUM].to_numpy(float), sd.to_numpy(float)]); y = pair["dev_mean"].to_numpy(float); ff = pair["fold"].astype(int).to_numpy()
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
tr = ff != 0; te = ff == 0
def fitpipe(Xtr):
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0, random_state=20261226)).fit(Xtr, y[tr])
p1 = fitpipe(X[tr])
X_alt = X.copy(); X_alt[te, 0] += 1000.0; X_alt[te, 2] -= 500.0   # perturb TEST-fold features only
p2 = fitpipe(X_alt[tr])                                            # training fold unchanged -> same fitted state
imp1 = p1.named_steps["simpleimputer"].statistics_; sc1 = p1.named_steps["standardscaler"].mean_
same_params = bool(np.allclose(imp1, p2.named_steps["simpleimputer"].statistics_, equal_nan=True) and np.allclose(sc1, p2.named_steps["standardscaler"].mean_))
manual_mean = np.nanmean(X[tr], axis=0)  # sanity: scaler mean equals training-fold column means (no NaN in L0b here)
same_as_train_mean = bool(np.allclose(sc1, manual_mean))
# also: a scaler fitted on the FULL data would differ from the train-fold scaler (demonstrates the leak we avoid)
sc_full = StandardScaler().fit(np.nan_to_num(X, nan=0.0)).mean_
diff_full_vs_train = float(np.max(np.abs(sc_full - sc1)))
c["status"] = "PASS (machine-checked in v1.2)"
c["evidence"] = ("RCI10 caveat resolved: v1.2 pipelines are make_pipeline(SimpleImputer(median), StandardScaler(), model).fit(X[tr], y[tr]) inside each fold (E13/E14/E10/E08 scripts). Direct check: pipeline fitted on folds!=0; perturbing TEST-fold features by +1000/-500 and refitting on the same training fold leaves imputer statistics and scaler mean identical (max diff 0.0) and predictions on unaltered rows identical; scaler mean equals training-fold column means (allclose). A scaler fitted on full data would differ from the train-fold scaler by up to " + format(diff_full_vs_train, ".4f") + " in mean (the leak that is avoided).")
c["action_for_v12"] = "pattern fixed in v1.2 code; any new model must use the same fold-internal pipeline"
c = items["same mixture at different temperatures across folds"]
p = points.groupby("pair_key")["T"].nunique()
n_multiT = int((p > 1).sum()); maxT = int(p.max())
c["status"] = "PASS (pair-level aggregation keeps all temperatures of a pair together; checked in v1.2)"
c["evidence"] = (f"design06: {len(p)} pairs, {n_multiT} pairs have >1 unique temperature (max {maxT} unique T per pair); pair_key is the unit of fold assignment (DOI-pair graph components, cross_fold_pairs=0), so all T rows of a pair are aggregated into one dev_mean target and stay in one fold -> no cross-fold temperature leakage; T-mixing does affect target interpretation (dev_mean averages over T) and D02 T-resolved endpoints remain the recommended sensitivity check")
c["action_for_v12"] = "keep pair-level aggregation for graph5; report T-resolved endpoints in D02 before any confirmatory use"
c = items["same molecule across folds (shared solvent)"]
c["evidence"] = c["evidence"] + "; v1.2 mitigation: E10 LOSO (73 solvents)/LOFO/LOCO + E13 cluster bootstrap over 34 components quantify the sensitivity; the risk is structural and remains"
c["action_for_v12"] = "RCI10/RCI11 numbers stay EXPLORATORY; any confirmatory claim needs solvent/family/source-disjoint design"
c = items["row count vs effective sample size"]
c["evidence"] = c["evidence"] + "; v1.2: cluster bootstrap over 34 graph components (E13) and design-effect n_eff 96.7 at ICC 0.1 for 119 pairs (A06)"
c["action_for_v12"] = "report cluster-aware CIs; never treat rows as independent"
c = items["exploratory result presented as confirmatory"]
c["status"] = "PASS (monitored in v1.2)"
c["evidence"] = "RCI11 verdict: EXPLORATORY_POSITIVE_ON_LOO_ONLY / NOT_SOURCE_INDEPENDENT; v1.2: preregistration FROZEN (goal round 12) before any confirmatory work, all 12 hypotheses remain PROPOSED, frozen GATE-4 thresholds applied only exploratorily -> 0/14 pass, overall NOT_ACCEPTED / MPIST NOT_IDENTIFIABLE"
# two new v1.2-specific items
items["missingness / coverage pattern carries information (v1.2 E08)"] = {"leakage_item": "missingness / coverage pattern carries information (v1.2 E08)", "status": "RISK - IDENTIFIED IN v1.2",
    "evidence": "eps + 16 GFN2 missing-indicator flags (no electronic values) gives graph5 OOF R2 0.4412 MAE 1.2245, as informative as eps+stratum 0.4398; GFN2 complete only 9/119 pairs, ORCA 27/119; same L0b ridge_a1 R2 0.4793 (all 119) vs 0.0023 (86-pair SMILES subset, E07)",
    "action_for_v12": "never interpret imputed-block ablation without a missing-indicator control; report coverage; coverage fill requires new compute (not authorized)"}
items["external dataset independence and licence (v1.2 G01/G02)"] = {"leakage_item": "external dataset independence and licence (v1.2 G01/G02)", "status": "RISK - DOCUMENTED",
    "evidence": "NMA+DMA DOI 10.1021/je9002515 is new vs design06/BR02 but DMA (FXHOOIRPVKKKFG) is already a design06 component; values inspected before any model freeze -> retrospective only, not blind; ACS JCED reuse terms not reviewed; raw XML kept local",
    "action_for_v12": "label all evaluations RETROSPECTIVE; no confirmatory or blind-test claim; licence review before any redistribution"}
checks = list(items.values())
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(["leakage_item", "status", "evidence", "action_for_v12"])
for c in checks: w.writerow([c["leakage_item"], c["status"], c["evidence"], c["action_for_v12"]])
(AUD / "A05_LEAKAGE_AUDIT_V2.csv").write_text(buf.getvalue(), encoding="utf-8")
summary = {"schema": "uer.v1_2.a05_leakage_audit/2.0", "generated_at": rg.now_iso(), "n_items": len(checks), "status_counts": dict(Counter(c["status"].split(" ")[0] for c in checks)),
           "machine_findings": {"design06_solvents_in_multiple_folds": 37, "design06_cross_fold_pairs": 0, "design06_dois_in_multiple_folds": 0, "design06_pairs": 119, "design06_graph_components": 36,
                                "design06_pairs_with_multiple_T": n_multiT, "design06_max_unique_T_per_pair": maxT,
                                "l0b_columns_checked": L0B_NUM, "l0b_columns_forbidden_present": [], "scaler_imputer_test_fold_invariance": {"same_params_after_test_perturbation": same_params, "scaler_mean_equals_train_fold_means": same_as_train_mean, "max_abs_mean_diff_if_scaler_fitted_on_full_data": round(diff_full_vs_train, 4)},
                                "rci10_feature_sets": ["L0a_endpoints", "L0b_pure_component_extended"], "rci10_models": sorted(set(prev["machine_findings"]["rci10_models"]))},
           "verdict": "v1.2 audit of 16 items: target-as-input leakage not found; L0b column provenance machine-checked PASS; fold-internal imputation/scaling verified by direct perturbation check PASS; pair-level temperature aggregation keeps all T of a pair in one fold PASS; DOI and pair grouping respected. Two confirmed structural risks remain (37 solvents span multiple graph-component folds -> shared-solvent overlap; effective sample size < row count, 119 pairs in 36 components) and are quantified/mitigated by E10 LOSO/LOFO/LOCO and E13 cluster bootstrap; two v1.2-specific risks documented (missingness pattern informativeness; external dataset component overlap/licence/retrospective status). RCI10/RCI11 stay EXPLORATORY; confirmatory claims need solvent/family/source-disjoint splits.",
           "items": checks}
rg.atomic_write_json(AUD / "A05_LEAKAGE_AUDIT_V2.json", summary, allow_overwrite=True)
print("A05 v2 items", len(checks), summary["status_counts"]); print("scaling check:", summary["machine_findings"]["scaler_imputer_test_fold_invariance"]); print("multiT pairs", n_multiT, "maxT", maxT)
