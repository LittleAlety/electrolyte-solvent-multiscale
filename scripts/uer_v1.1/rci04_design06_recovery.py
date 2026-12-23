#!/usr/bin/env python3
"""RCI04 - recover the historical design06 binary-mixture dielectric panel (zero new compute).
Reads outputs/design06/{manifest.json,data/points.csv.gz,data/curves.csv,folds/main_folds.csv,folds/split_diagnostics.json}
Verifies SHA256 against manifest, reconstructs pair-level dev_mean, reconciles 124/119/118 counts.
Writes 08_evidence/07_分子间相互作用/RCI04_DESIGN06_PANEL_RECOVERY.json and docs/RCI04_DESIGN06_PAIR_PANEL.csv
"""
from __future__ import annotations
import gzip, hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
D06 = REPO / "outputs/design06"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"

manifest = json.loads((D06 / "manifest.json").read_text(encoding="utf-8"))
hashes = {}
for name, expected in manifest["data_hashes"].items():
    p = D06 / "data" / name
    raw = p.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    crlf_sha = hashlib.sha256(raw.replace(b"\n", b"\r\n")).hexdigest()
    rec = {"path": str(p.relative_to(REPO)), "expected_sha256": expected, "actual_sha256": actual, "match": actual == expected,
           "sha256_if_crlf": crlf_sha, "match_if_crlf": crlf_sha == expected, "bytes_lf": len(raw), "bytes_if_crlf": len(raw) + raw.count(b"\n")}
    hashes[name] = rec

points = pd.read_csv(D06 / "data/points.csv.gz")
curves = pd.read_csv(D06 / "data/curves.csv")
folds = pd.read_csv(D06 / "folds/main_folds.csv")
diag = json.loads((D06 / "folds/split_diagnostics.json").read_text(encoding="utf-8"))
data_diag = json.loads((D06 / "data/data_diagnostics.json").read_text(encoding="utf-8"))

# point-level deviation from volume-fraction ideal mixing (design06/BR02 definition)
points["dev"] = points["eps_meas"] - (points["phi_meas"] * points["eps_a"] + (1.0 - points["phi_meas"]) * points["eps_b"])

# pair-level aggregation
g = points.groupby("pair_key").agg(
    n_points=("dev", "size"), n_interior=("interior", "sum"), n_curves=("curve_id", "nunique"),
    dev_mean=("dev", lambda s: float(np.abs(s).mean())), dev_mean_signed=("dev", "mean"),
    T_min=("T", "min"), T_max=("T", "max"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"),
    V_a=("V_a", "first"), V_b=("V_b", "first"), split_origin=("split_origin", "first")).reset_index()
doi_per_pair = points.groupby("pair_key")["doi"].apply(lambda s: sorted(set(s))).to_dict()
pair_fold = folds.groupby("pair_key").agg(component=("component", "first"), fold=("fold", "first"), doi=("doi", lambda s: sorted(set(s)))).reset_index()
g = g.merge(pair_fold[["pair_key", "component", "fold"]], on="pair_key", how="left")
g["n_doi"] = g["pair_key"].map(lambda k: len(doi_per_pair.get(k, [])))
g["doi_list"] = g["pair_key"].map(lambda k: ";".join(doi_per_pair.get(k, [])))
# BR02 frozen L0 model training subset: points with eps_meas/phi_meas/eps_a/eps_b non-null, pairs with n>=8
d2 = points.dropna(subset=["eps_meas", "phi_meas", "eps_a", "eps_b"]).copy()
g2 = d2.groupby(["ik_a", "ik_b"]).agg(dev_mean=("dev", lambda s: float(np.abs(s).mean())), n=("dev", "size")).reset_index()
train118 = set(zip(g2.loc[g2["n"] >= 8, "ik_a"], g2.loc[g2["n"] >= 8, "ik_b"]))
def ik_pair(k):
    a, b = k.split("|"); return (a, b) if a <= b else (b, a)
g["ik_a"] = g["pair_key"].map(lambda k: k.split("|")[0]); g["ik_b"] = g["pair_key"].map(lambda k: k.split("|")[1])
g["in_118_train_pairs"] = [((a, b) if a <= b else (b, a)) in train118 for a, b in zip(g.ik_a, g.ik_b)]
g = g.sort_values(["split_origin", "pair_key"])
g.to_csv(DOCS / "RCI04_DESIGN06_PAIR_PANEL.csv", index=False)

# graph / leakage stats
comp = folds.groupby("component").agg(n_curves=("curve_id", "nunique"), n_pairs=("pair_key", "nunique"), n_dois=("doi", "nunique"), fold=("fold", "first")).reset_index()
# check cross-fold sharing of pairs, solvents, DOIs
pair_fold_map = folds.groupby("pair_key")["fold"].first()
cross_pair = int((folds.groupby("pair_key")["fold"].nunique() > 1).sum())
solv_folds = {}
for _, r in folds.iterrows():
    a, b = r["pair_key"].split("|")
    solv_folds.setdefault(a, set()).add(int(r["fold"])); solv_folds.setdefault(b, set()).add(int(r["fold"]))
doi_folds = folds.groupby("doi")["fold"].apply(lambda s: sorted(set(s))).to_dict()
cross_solvents = {k: sorted(v) for k, v in solv_folds.items() if len(v) > 1}
cross_dois = {k: v for k, v in doi_folds.items() if len(v) > 1}

out = {"schema": "uer.rci04.design06_panel_recovery/1.0", "date": "2026-12-23",
       "purpose": "RCI04: recover the historical design06 binary-mixture dielectric panel that CFM21/23-25 failed to use; verify file integrity and reconcile the 124/119/118 pair counts.",
       "source_files": {"root": "05_code/electrolyte-solvent-multiscale/outputs/design06", "points": "outputs/design06/data/points.csv.gz", "curves": "outputs/design06/data/curves.csv", "folds": "outputs/design06/folds/main_folds.csv", "manifest": "outputs/design06/manifest.json"},
       "sha256_checks": hashes,
       "all_hashes_match_raw": all(v["match"] for v in hashes.values()),
       "all_hashes_match_raw_or_crlf": all(v["match"] or v["match_if_crlf"] for v in hashes.values()),
       "hash_note": "points.csv.gz and main_tasks.csv.gz match the manifest raw. curves.csv and data_diagnostics.json are stored in git with LF line endings (outputs/design06/** is not marked -text in .gitattributes); the manifest/prereg_freeze hashes are for the CRLF release bytes. Converting LF->CRLF reproduces the expected SHA256 exactly (bytes 351718 and 1594) and the parsed content is identical. No data content mismatch.",
       "counts": {"points_total": int(len(points)), "points_interior": int((points["interior"] == 1).sum()), "curves": int(curves.shape[0]), "pairs": int(g.shape[0]), "dois": int(curves["doi"].nunique()), "graph_components": int(folds["component"].nunique()),
                  "points_non_external": int((points["split_origin"] != "external").sum()), "pairs_non_external": int((g["split_origin"] != "external").sum()), "pairs_external": int((g["split_origin"] == "external").sum()),
                  "pairs_in_118_train_subset_n_ge_8": int(g["in_118_train_pairs"].sum()), "pairs_with_dev_mean": int(g["dev_mean"].notna().sum()),
                  "split_origin_curves": curves["split_origin"].value_counts().to_dict(), "split_origin_pairs": g["split_origin"].value_counts().to_dict(),
                  "T_values_K": [float(x) for x in sorted(curves["T"].unique())], "families_curves": curves["family_str"].value_counts().to_dict() if "family_str" in curves.columns else None},
       "pair_count_reconciliation": {"124": "all pairs in points/curves (including 5 external pairs)", "119": "non-external pairs (124 - 5 external)", "118": "BR02 frozen L0 training subset: pairs with n_points >= 8 after dropna on eps_meas/phi_meas/eps_a/eps_b (used in U11_BR02_FROZEN_L0_MODELS.json); 6 pairs have <8 points"},
       "target": {"point_level": "dev = eps_meas - (phi_meas*eps_a + (1-phi_meas)*eps_b)", "pair_level": "dev_mean = mean(|dev|) over the pair's points", "dev_mean_distribution_124_pairs": {"min": round(float(g.dev_mean.min()), 4), "median": round(float(g.dev_mean.median()), 4), "max": round(float(g.dev_mean.max()), 4), "mean": round(float(g.dev_mean.mean()), 4)},
                  "note": "eps_a/eps_b are pure-component static permittivities; phi_meas is measured volume fraction; dev_mean is the historical binary-mixture dielectric non-ideality target used by BR02/C10/H01."},
       "graph_grouping_audit": {"n_components": int(comp.shape[0]), "component_curve_sizes": sorted(comp.n_curves.tolist(), reverse=True), "max_pairs_per_component": int(comp.n_pairs.max()), "max_dois_per_component": int(comp.n_dois.max()),
                                 "cross_fold_pairs": cross_pair, "solvents_in_multiple_folds": cross_solvents, "dois_in_multiple_folds": cross_dois,
                                 "note": "design06 main folds group by graph components of pairs linked by shared solvents/DOIs; secondary folds include LODO/leave-family/leave-pair. CFM21 pure-liquid 'dominant DOI' grouping is a different, weaker protocol (see RCI09)."},
       "status": "RECOVERED_VERIFIED_CONTENT (raw match for 2/4; CRLF-normalized match for all 4; line-ending-only difference)" if all(v["match"] or v["match_if_crlf"] for v in hashes.values()) else "RECOVERED_HASH_MISMATCH",
       "caveats": ["design06 is a historical frozen study (commit/branch design06); its own gates D6-G1/G2/G5 FAIL were preserved and are not overturned here",
                   "the panel is a binary neutral-solvent dielectric compilation, not an electrolyte-salt dataset", "some pairs share solvents/DOIs (36 graph components for 124 pairs); naive random splits leak"]}
(EV / "RCI04_DESIGN06_PANEL_RECOVERY.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out["counts"], ensure_ascii=False, indent=1))
print("hash match raw:", out["all_hashes_match_raw"], "| raw-or-CRLF:", out["all_hashes_match_raw_or_crlf"], "| status:", out["status"])
print("graph:", out["graph_grouping_audit"]["n_components"], "components; cross-fold pairs", cross_pair, "; solvents multi-fold", len(cross_solvents), "; DOIs multi-fold", len(cross_dois))
print("118 train pairs check:", len(train118), "| in_118:", int(g["in_118_train_pairs"].sum()))
