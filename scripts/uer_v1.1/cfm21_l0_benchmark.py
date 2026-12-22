#!/usr/bin/env python3
"""CFM21 — L0 strong-baseline benchmark on the frozen 100-system static-dielectric panel.

Honest design notes
-------------------
* Target: log10(eps_mean) (dielectric constants span 2..>100; a log target is stated explicitly and
  metrics are reported on the log scale; no inverse-transform cherry-picking).
* Features: (L0a) RDKit structural descriptors computed from SMILES + (L0a-association) the existing
  H-bond donor/acceptor feature block. NO dielectric property is used as a feature (no leakage).
* L0b (isolated-molecule QM dipole/polarizability) is NOT_ESTIMABLE here: no per-molecule QM table
  exists for these 100 systems; recorded as such rather than substituted.
* L0c (pure-liquid experimental properties) cannot be a feature when the target IS the pure-liquid
  dielectric constant; recorded as not applicable for this panel.
* Validation: (i) random 5-fold as reference, (ii) leave-one-FAMILY-out, (iii) leave-one-DOI-out.
  Hyper-parameters are fixed a priori (small grids, no tuning on test) to avoid optimistic bias.
* Outputs: OOF predictions, per-fold metrics, worst-group metrics, and a summary JSON.
"""
from __future__ import annotations
import csv
import json
import math
import warnings
from collections import Counter
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
DOCS = REPO / "docs"
EV = WS / "08_evidence/07_分子间相互作用"
PANEL = WS / "06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv"
IDENT = WS / "06_data/02_标准化数据/molecular_identity/molecule_identity_normalized_v1.csv"
OBS = WS / "06_data/02_标准化数据/thermoml/dielectric_observations_normalized_v1.csv"
FBLOCK = WS / "07_runs/00_作业索引/ML/probes/artifacts/dielectric_association_features_feature_block.csv"

SEED = 20261222


def norm(k: str) -> str:
    return (k or "").strip().replace("-", "").upper()


def load():
    panel = {norm(r["inchikey"]): r for r in csv.DictReader(open(PANEL, encoding="utf-8"))}
    ident = {norm(r["standard_inchikey"]): r for r in csv.DictReader(open(IDENT, encoding="utf-8"))}
    obs = list(csv.DictReader(open(OBS, encoding="utf-8")))
    fb = {}
    for r in csv.DictReader(open(FBLOCK, encoding="utf-8")):
        k = norm(r["inchikey"])
        if k not in fb:
            fb[k] = r
    # modal DOI per system
    doi = {}
    for r in obs:
        k = norm(r["inchikey"])
        doi.setdefault(k, Counter())[r.get("original_doi") or "NA"] += 1
    doi = {k: c.most_common(1)[0][0] for k, c in doi.items()}
    return panel, ident, fb, doi


def rdkit_feats(smiles):
    from rdkit import Chem
    from rdkit.Chem import Descriptors, Crippen, rdMolDescriptors
    m = Chem.MolFromSmiles(smiles) if smiles else None
    if m is None:
        return None
    return {
        "mw": Descriptors.MolWt(m), "heavy": m.GetNumHeavyAtoms(),
        "nO": sum(1 for a in m.GetAtoms() if a.GetSymbol() == "O"),
        "nN": sum(1 for a in m.GetAtoms() if a.GetSymbol() == "N"),
        "nF": sum(1 for a in m.GetAtoms() if a.GetSymbol() == "F"),
        "nS": sum(1 for a in m.GetAtoms() if a.GetSymbol() == "S"),
        "n_arom_rings": rdMolDescriptors.CalcNumAromaticRings(m),
        "n_rings": rdMolDescriptors.CalcNumRings(m),
        "rot_bonds": rdMolDescriptors.CalcNumRotatableBonds(m),
        "tpsa": rdMolDescriptors.CalcTPSA(m),
        "clogp": Crippen.MolLogP(m),
        "frac_csp3": rdMolDescriptors.CalcFractionCSP3(m),
        "hbd": rdMolDescriptors.CalcNumHBD(m), "hba": rdMolDescriptors.CalcNumHBA(m),
        "formal_charge": Chem.GetFormalCharge(m),
    }


def build():
    panel, ident, fb, doi = load()
    rows = []
    for k, p in panel.items():
        f = fb.get(k, {})
        smi = f.get("smiles") or (ident.get(k, {}) or {}).get("parent_smiles")
        rf = rdkit_feats(smi)
        if rf is None:
            continue
        eps = float(p["eps_mean"])
        if eps <= 0:
            continue
        rec = {"inchikey_raw": p["inchikey"], "n_obs": int(p["n_obs"]), "T_mean": float(p["T_mean"]),
               "eps": eps, "y_log10": math.log10(eps),
               "family": (ident.get(k, {}) or {}).get("family") or "unknown",
               "entity_type": (ident.get(k, {}) or {}).get("entity_type") or "unknown",
               "doi": doi.get(k, "NA")}
        for name, col in (("hb_donor", "hbond_donor_sites"), ("hb_acceptor", "hbond_acceptor_sites"),
                          ("donor_density", "donor_site_density"), ("acceptor_density", "acceptor_site_density"),
                          ("intra_hb", "intramolecular_hbond_competition"), ("da_pair_density", "donor_acceptor_pair_density")):
            v = f.get(col)
            try:
                rec[name] = float(v)
            except (TypeError, ValueError):
                rec[name] = np.nan
        rec.update(rf)
        rows.append(rec)
    return rows


FEATS = ["mw", "heavy", "nO", "nN", "nF", "nS", "n_arom_rings", "n_rings", "rot_bonds", "tpsa", "clogp",
         "frac_csp3", "hbd", "hba", "formal_charge", "hb_donor", "hb_acceptor", "donor_density",
         "acceptor_density", "intra_hb", "da_pair_density"]


def models():
    from sklearn.linear_model import Ridge, ElasticNet
    from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, HistGradientBoostingRegressor
    from sklearn.dummy import DummyRegressor
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.impute import SimpleImputer
    return {
        "mean_baseline": make_pipeline(SimpleImputer(strategy="median"), DummyRegressor(strategy="mean")),
        "ridge": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0, random_state=SEED)),
        "elasticnet": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)),
        "randomforest": make_pipeline(SimpleImputer(strategy="median"), RandomForestRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)),
        "extratrees": make_pipeline(SimpleImputer(strategy="median"), ExtraTreesRegressor(n_estimators=400, min_samples_leaf=2, random_state=SEED, n_jobs=1)),
        "hist_gbr": make_pipeline(SimpleImputer(strategy="median"), HistGradientBoostingRegressor(max_iter=300, learning_rate=0.06, random_state=SEED)),
    }


def run():
    rows = build()
    X = np.array([[r[f] for f in FEATS] for r in rows], dtype=float)
    y = np.array([r["y_log10"] for r in rows])
    fam = np.array([r["family"] for r in rows]); doi = np.array([r["doi"] for r in rows])
    from sklearn.model_selection import KFold, LeaveOneGroupOut, cross_val_predict
    from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
    out_rows = []; oof_rows = []
    schemes = {"random5fold": KFold(n_splits=5, shuffle=True, random_state=SEED),
               "leave_one_family_out": LeaveOneGroupOut(), "leave_one_doi_out": LeaveOneGroupOut()}
    for name, mdl in models().items():
        for sname, cv in schemes.items():
            groups = None if sname == "random5fold" else (fam if "family" in sname else doi)
            n_splits = 5 if groups is None else len(set(groups))
            if groups is not None and n_splits < 3:
                out_rows.append({"model": name, "scheme": sname, "status": "NOT_ESTIMABLE", "n": len(y), "n_groups": n_splits})
                continue
            try:
                pred = cross_val_predict(mdl, X, y, cv=cv, groups=groups, n_jobs=1)
            except Exception as e:  # noqa: BLE001
                out_rows.append({"model": name, "scheme": sname, "status": f"FAILED:{type(e).__name__}", "n": len(y)})
                continue
            r2 = r2_score(y, pred); mae = mean_absolute_error(y, pred); rmse = math.sqrt(mean_squared_error(y, pred))
            # worst-group R2 (groups with >=5 members)
            worst = None; worst_g = None
            if groups is not None:
                for g in sorted(set(groups)):
                    m = groups == g
                    if m.sum() >= 5 and np.std(y[m]) > 1e-9:
                        rr = r2_score(y[m], pred[m])
                        if worst is None or rr < worst:
                            worst, worst_g = rr, g
            out_rows.append({"model": name, "scheme": sname, "status": "OK", "n": len(y), "n_groups": n_splits,
                             "r2": round(r2, 4), "mae_log10": round(mae, 4), "rmse_log10": round(rmse, 4),
                             "worst_group_r2": (round(worst, 4) if worst is not None else None), "worst_group": worst_g})
            if sname == "random5fold":
                for i in range(len(y)):
                    oof_rows.append({"model": name, "inchikey": rows[i]["inchikey_raw"], "y_log10": round(float(y[i]), 5),
                                     "pred_log10": round(float(pred[i]), 5), "family": fam[i], "doi": doi[i]})
    with open(DOCS / "L0_MODEL_BENCHMARK.csv", "w", encoding="utf-8", newline="") as f:
        cols = ["model", "scheme", "status", "n", "n_groups", "r2", "mae_log10", "rmse_log10", "worst_group_r2", "worst_group"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(out_rows)
    with open(DOCS / "L0_GROUPED_VALIDATION.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "scheme", "status", "n", "n_groups", "r2", "mae_log10", "rmse_log10", "worst_group_r2", "worst_group"], extrasaction="ignore")
        w.writeheader()
        for r in out_rows:
            if r["scheme"] != "random5fold":
                w.writerow(r)
    with open(DOCS / "L0_OOF_PREDICTIONS.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "inchikey", "y_log10", "pred_log10", "family", "doi"]); w.writeheader(); w.writerows(oof_rows)
    summary = {"schema": "uer.cfm21.l0_benchmark/1.0", "n_systems": int(len(y)), "target": "log10(eps_mean)",
               "feature_groups": {"L0a_structure": [f for f in FEATS if f in ("mw","heavy","n_arom_rings","n_rings","rot_bonds","tpsa","clogp","frac_csp3","formal_charge")],
                                  "L0a_composition": ["nO","nN","nF","nS","hbd","hba"],
                                  "L0a_association": ["hb_donor","hb_acceptor","donor_density","acceptor_density","intra_hb","da_pair_density"]},
               "not_estimable": {"L0b_isolated_QM": "no per-molecule QM dipole/polarizability table for these systems",
                                 "L0c_pure_liquid_props": "target IS the pure-liquid dielectric constant -> would be leakage"},
               "family_counts": dict(Counter(fam)), "doi_counts_dominant": dict(Counter(doi).most_common(8)),
               "protocol": "fixed hyperparameters (no tuning on test), cross_val_predict OOF; random 5-fold reference; leave-one-family-out; leave-one-DOI-out",
               "results": out_rows}
    (EV / "CFM21_L0_BENCHMARK.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("n", len(y), "families", len(set(fam)), "dois", len(set(doi)))
    for r in out_rows:
        if r["status"] == "OK":
            print(f"{r['model']:15s} {r['scheme']:22s} R2={r['r2']:+.3f} MAE={r['mae_log10']:.3f} RMSE={r['rmse_log10']:.3f} worst={r['worst_group_r2']}")
        else:
            print(f"{r['model']:15s} {r['scheme']:22s} {r['status']}")


if __name__ == "__main__":
    run()
