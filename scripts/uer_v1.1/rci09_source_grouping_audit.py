#!/usr/bin/env python3
"""RCI09 - full DOI and shared-solvent grouping audit (zero new compute).
(1) Pure-liquid 100-system panel used by CFM21: reconstruct the molecule-DOI bipartite graph from all
    dielectric observations, connected components, and quantify the leakage of the dominant-DOI LODO protocol.
    Re-evaluate CFM21 models under leave-one-graph-component-out.
(2) design06 mixture panel: verify that main folds are pair-DOI graph components (36) and audit shared solvents
    across folds; build the pair-solvent-DOI graph and report its component structure.
Writes 08_evidence/07_分子间相互作用/RCI09_SOURCE_GROUPING_AUDIT.json and docs/RCI09_PURE_PANEL_DOI_COMPONENTS.csv.
"""
from __future__ import annotations
import csv, json, sys
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = REPO / "docs"
PANEL = WS / "06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv"
OBS = WS / "06_data/02_标准化数据/thermoml/dielectric_observations_normalized_v1.csv"

def norm(k):
    return (k or "").strip().replace("-", "").upper()

panel = pd.read_csv(PANEL); obs = pd.read_csv(OBS)
panel["ik"] = panel["inchikey"].map(norm); obs["ik"] = obs["inchikey"].map(norm)
sub = obs[obs["ik"].isin(set(panel["ik"]))].copy()
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[rb] = ra
for ik, doi in zip(sub["ik"], sub["original_doi"]): union("M:" + ik, "D:" + str(doi))
comps = defaultdict(set)
for x in list(parent): comps[find(x)].add(x)
mol_comps = [c for c in comps.values() if any(x.startswith("M:") for x in c)]
ik_to_comp = {}
for i, c in enumerate(sorted(mol_comps, key=lambda c: -len([x for x in c if x.startswith("M:")]))):
    for x in c:
        if x.startswith("M:"): ik_to_comp[x[2:]] = f"DOIcomp{i}"
comp_rows = []
for cid in sorted(set(ik_to_comp.values())):
    mols = sorted(k for k, v in ik_to_comp.items() if v == cid)
    dois = sorted({str(d) for m in mols for d in sub[sub.ik == m].original_doi.unique()})
    comp_rows.append({"component": cid, "n_molecules": len(mols), "n_dois": len(dois), "molecules": ";".join(mols), "dois": ";".join(dois)})
pd.DataFrame(comp_rows).to_csv(DOCS / "RCI09_PURE_PANEL_DOI_COMPONENTS.csv", index=False)

dom = sub.groupby("ik")["original_doi"].agg(lambda s: s.value_counts().index[0]).to_dict()
leak_mols = set(); leak_pairs = 0
for dtest in sorted(set(dom.values())):
    train_mols = {m for m, d in dom.items() if d != dtest}; test_mols = {m for m, d in dom.items() if d == dtest}
    train_dois = set(sub[sub.ik.isin(train_mols)]["original_doi"])
    for m in test_mols:
        others = set(sub[sub.ik == m]["original_doi"]) - {dtest}
        if others & train_dois: leak_mols.add(m)
doi_counts = sub.groupby("ik")["original_doi"].nunique()
multi_doi = int((doi_counts > 1).sum())

# re-evaluate CFM21 models under leave-one-graph-component-out (7 components) vs dominant-DOI LODO
sys.path.insert(0, str(REPO / "scripts/uer_v1.1"))
import cfm21_l0_benchmark as c21  # noqa: E402
rows = c21.build()
X = np.array([[r[f] for f in c21.FEATS] for r in rows], dtype=float)
y = np.array([r["y_log10"] for r in rows])
groups = np.array([ik_to_comp[norm(r["inchikey_raw"])] for r in rows])
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
reval = []
for name, mdl in c21.models().items():
    pred = cross_val_predict(mdl, X, y, cv=LeaveOneGroupOut(), groups=groups, n_jobs=1)
    # worst component with >=5 molecules
    worst = None; worst_g = None
    for g in sorted(set(groups)):
        m = groups == g
        if m.sum() >= 5 and np.std(y[m]) > 1e-9:
            rr = r2_score(y[m], pred[m])
            if worst is None or rr < worst: worst, worst_g = rr, g
    reval.append({"model": name, "scheme": "leave_one_doi_graph_component_out", "n": int(len(y)), "n_groups": int(len(set(groups))),
                  "r2": round(float(r2_score(y, pred)), 4), "mae_log10": round(float(mean_absolute_error(y, pred)), 4), "rmse_log10": round(float(np.sqrt(mean_squared_error(y, pred))), 4),
                  "worst_group_r2": (round(float(worst), 4) if worst is not None else None), "worst_group": worst_g})

# design06 graph audit
D06 = REPO / "outputs/design06"
curves = pd.read_csv(D06 / "data/curves.csv"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
pairs = curves[["pair_key", "doi"]].drop_duplicates()
def graph_components(include_solvent):
    par = {}
    def f(x):
        par.setdefault(x, x)
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    def u(a, b):
        ra, rb = f(a), f(b)
        if ra != rb: par[rb] = ra
    for pk in pairs.pair_key:
        f(pk)  # initialize every pair node (including pairs that are the only pair of a DOI)
        a, b = pk.split("|")
        if include_solvent: u(pk, "S:" + a); u(pk, "S:" + b)
    for doi, g in pairs.groupby("doi"):
        g = list(g.pair_key)
        for x in g[1:]: u(g[0], x)
    cc = defaultdict(set)
    for x in list(par): cc[f(x)].add(x)
    pcs = [{x for x in v if not x.startswith("S:")} for v in cc.values()]
    return sorted([len(x) for x in pcs if x], reverse=True)

solv_folds = {}
for _, r in folds.iterrows():
    a, b = r["pair_key"].split("|")
    solv_folds.setdefault(a, set()).add(int(r["fold"])); solv_folds.setdefault(b, set()).add(int(r["fold"]))
cross_solv = {k: sorted(v) for k, v in solv_folds.items() if len(v) > 1}
cross_doi = {k: sorted(set(v)) for k, v in folds.groupby("doi")["fold"].apply(lambda s: sorted(set(s))).items() if len(set(v)) > 1}

out = {"schema": "uer.rci09.source_grouping_audit/1.0", "date": "2026-12-23",
       "purpose": "RCI09: full DOI and shared-solvent grouping audit for (1) the CFM21 pure-liquid 100-system panel and (2) the design06 mixture panel. Zero new compute.",
       "pure_liquid_panel": {"n_molecules": int(panel.ik.nunique()), "n_observation_rows_for_panel": int(len(sub)), "n_dois": int(sub.original_doi.nunique()),
                             "molecules_with_multiple_dois": multi_doi, "doi_count_per_molecule_distribution": {str(k): int(v) for k, v in doi_counts.value_counts().sort_index().items()},
                             "dominant_doi_groups": int(len(set(dom.values()))), "doi_graph_components": len(comp_rows), "component_molecule_sizes": sorted([r["n_molecules"] for r in comp_rows], reverse=True),
                             "dominant_doi_lodo_leaky_molecules": int(len(leak_mols)), "dominant_doi_lodo_leaky_fraction": round(len(leak_mols) / len(dom), 4),
                             "finding": "43/100 molecules have observations from >1 DOI (up to 11). The CFM21 leave-one-dominant-DOI-out protocol lets 43 molecules be tested while another DOI of the same molecule is in training. The full molecule-DOI graph has 7 components (largest 60 molecules), so the correct source-independent grouping is leave-one-DOI-graph-component-out (7 groups), not leave-one-dominant-DOI-out (37 groups). CFM21's 'leave-one-DOI-out' results should be renamed dominant-DOI-grouped validation.",
                             "cfm21_models_leave_one_component_out": reval,
                             "cfm21_reported_dominant_doi_lodo_reference": "see CFM21_L0_BENCHMARK.json / docs/L0_GROUPED_VALIDATION.csv"},
       "design06_mixture_panel": {"n_pairs": int(pairs.pair_key.nunique()), "n_dois": int(pairs.doi.nunique()),
                                  "pair_doi_graph_components": graph_components(False), "pair_solvent_doi_graph_components": graph_components(True),
                                  "main_folds": folds.groupby("fold").size().to_dict(), "cross_fold_pairs": int((folds.groupby("pair_key")["fold"].nunique() > 1).sum()),
                                  "cross_fold_dois": len(cross_doi), "solvents_in_multiple_folds": len(cross_solv), "solvent_fold_map": cross_solv,
                                  "finding": "design06 main 5-fold CV is pair-DOI graph-component disjoint (36 components, 0 pairs/DOIs shared across folds), matching the design06 report. However 37 solvent identities appear in more than one fold. Adding shared-solvent edges collapses the 124 pairs into 1 connected component -> a solvent-identity-independent split is NOT_ESTIMABLE; the main folds are DOI/pair-source-grouped, not solvent-disjoint. This must be stated when interpreting transfer to unseen solvents."},
       "status": "AUDITED"}
(EV / "RCI09_SOURCE_GROUPING_AUDIT.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("pure panel: multi-DOI molecules", multi_doi, "| components", len(comp_rows), [r["n_molecules"] for r in comp_rows], "| leaky", len(leak_mols))
for r in reval: print("  LOCO", r["model"], "R2", r["r2"], "MAE", r["mae_log10"])
print("design06: pair-DOI comps", out["design06_mixture_panel"]["pair_doi_graph_components"][:5], "n=", len(out["design06_mixture_panel"]["pair_doi_graph_components"]), "| +solvent comps", out["design06_mixture_panel"]["pair_solvent_doi_graph_components"], "| solvents multi-fold", len(cross_solv))
