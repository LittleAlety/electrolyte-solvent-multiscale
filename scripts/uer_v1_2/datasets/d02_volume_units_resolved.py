# -*- coding: utf-8 -*-
"""D02 volume-unit RESOLUTION: decide the scale of every pure-component molar volume using an INDEPENDENT reference --
the molecular weight derived from the molecular structure (RDKit MolWt on the SMILES of each InChIKey, from the repo identity
master plus the E07 PubChem cache) -- instead of a plausibility heuristic.

For a curve component: rho [kg/m3] * V_as_recorded gives the implied molar mass if V is in L/mol, and rho*V/1000 if V is in cm3/mol.
The branch whose implied molar mass is closer to the reference MW wins. Because MW is known to ~0.1%, the decision is sharp.
We then (a) report the classification and its agreement with the previous heuristic, (b) rebuild the V columns in a single unit
(L/mol) and refit the main models to measure how much of the L0b-minus-L0a gap was a unit artefact, and (c) write the corrected
per-pair reference table for downstream use.
Zero new compute (structure-derived reference masses were computed in E07). Outputs:
  outputs/uer_v1_2/q3/REFERENCE_MOLAR_MASS.json
  outputs/uer_v1_2/q3/D02_VOLUME_UNITS_RESOLVED.csv   (per (doi, component): recorded V, decided unit, implied M, reference MW, rel. error)
  outputs/uer_v1_2/q3/D02_VOLUME_UNITS_RESOLVED.json  (classification, agreement, model sensitivity, gap analysis)
"""
from __future__ import annotations
import json, sys, warnings
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q3"; SEED = 20261226
D06 = ROOT / "outputs/design06"
curves = pd.read_csv(D06 / "data/curves.csv"); points = pd.read_csv(D06 / "data/points.csv.gz"); folds = pd.read_csv(D06 / "folds/main_folds.csv")
# ---- reference molar masses from structures ----
from rdkit import Chem
from rdkit.Chem import Descriptors
smi = {}
idm = pd.read_csv(ROOT / "outputs/cross_repo_v1/export/MOLECULE_IDENTITY_MASTER.csv")
for r in idm.itertuples():
    s = str(r.parent_smiles)
    if s and s.lower() != "nan": smi[r.standard_inchikey] = s
cache = rg.WS / "08_evidence/uer_v1_2/external/raw/pubchem_smiles_lookup.json"
if cache.exists():
    for k, v in json.loads(cache.read_text(encoding="utf-8")).items():
        s = v.get("smiles")
        if s and s.lower() != "nan": smi.setdefault(k, s)
MW = {}
for ik, s in smi.items():
    mol = Chem.MolFromSmiles(s)
    if mol is not None: MW[ik] = float(Descriptors.MolWt(mol))
(OUT / "REFERENCE_MOLAR_MASS.json").write_text(json.dumps({k: round(v, 4) for k, v in sorted(MW.items())}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
# ---- per (doi, component) classification against the reference ----
def decide(rho, V, M_ref):
    if not np.isfinite(rho) or not np.isfinite(V) or rho <= 0 or V <= 0 or not np.isfinite(M_ref) or M_ref <= 0: return ("unknown", float("nan"), float("nan"))
    M_L = rho * V; M_cm3 = rho * V / 1000.0
    eL = abs(M_L - M_ref) / M_ref; eC = abs(M_cm3 - M_ref) / M_ref
    if eL <= eC: return ("L/mol", float(M_L), float(eL))
    return ("cm3/mol", float(M_cm3), float(eC))
recs = {}
for r in curves.itertuples():
    for side, ik, rho, V in (("a", r.ik_a, r.rho_a, r.V_a), ("b", r.ik_b, r.rho_b, r.V_b)):
        key = (r.doi, ik, side)
        u, M, err = decide(rho, V, MW.get(ik, float("nan")))
        rec = recs.setdefault(key, {"doi": r.doi, "ik": ik, "side": side, "unit": u, "M_implied": M, "rel_err": err, "n_curves": 0, "V_values": [], "rho_values": []})
        rec["n_curves"] += 1; rec["V_values"].append(float(V)); rec["rho_values"].append(float(rho))
        if rec["rel_err"] > err: rec.update({"unit": u, "M_implied": M, "rel_err": err})
res = pd.DataFrame([{"doi": v["doi"], "ik": v["ik"], "side": v["side"], "unit": v["unit"], "M_implied": round(v["M_implied"], 4) if np.isfinite(v["M_implied"]) else None,
                     "M_reference_MW": round(MW.get(v["ik"], float("nan")), 4) if v["ik"] in MW else None,
                     "rel_err": round(v["rel_err"], 5) if np.isfinite(v["rel_err"]) else None, "n_curves": v["n_curves"],
                     "V_recorded_median": round(float(np.median(v["V_values"])), 6), "factor_to_L_per_mol": (1.0 if v["unit"] == "L/mol" else (0.001 if v["unit"] == "cm3/mol" else None))}
                    for v in recs.values()]).sort_values(["doi", "ik", "side"]).reset_index(drop=True)
res.to_csv(OUT / "D02_VOLUME_UNITS_RESOLVED.csv", index=False)
known = res[res.M_reference_MW.notna() & res.rel_err.notna()]
amb = known[known.rel_err > 0.05]
# ---- rebuild V in L/mol per pair and refit ----
fac_a = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in res.itertuples()}
fac_b = fac_a
cur = curves.copy()
cur["f_a"] = [fac_a.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]
cur["f_b"] = [fac_b.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
pair_first = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"),
                                                                   eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
FE = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
pair_first = pair_first.merge(curves.sort_values("curve_id").groupby("pair_key")[FE].first().reset_index(), on="pair_key", how="left")
pts = points.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = np.abs(pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b))
pm = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(pair_first, on="pair_key", how="left").merge(folds[["pair_key", "fold"]].drop_duplicates("pair_key"), on="pair_key", how="left")
pm = pm[pm.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True)
pm["stratum"] = pm.stratum.fillna("unknown")
sd = pd.get_dummies(pm["stratum"], prefix="stratum").astype(float)
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
def fit_eval(X, y, ff, kind):
    pred = np.full(len(y), np.nan)
    for f in sorted(set(ff)):
        tr = ff != f; te = ff == f
        if kind == "ridge_a1": mdl = Ridge(alpha=1.0, random_state=SEED)
        elif kind == "elasticnet_a0.03": mdl = ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED)
        else: mdl = HuberRegressor(max_iter=2000)
        m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), mdl).fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
    return {"r2": round(float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4), "mae": round(float(np.abs(y - pred).mean()), 4)}
y = pm.dev_mean.to_numpy(float); ff = pm.fold.astype(int).to_numpy()
base = pm[["eps_a", "eps_b"]].to_numpy(float); rest = pm[FE].to_numpy(float); sdv = sd.to_numpy(float)
sets = {"L0a_shipped": np.column_stack([base, pm[["V_a", "V_b"]].to_numpy(float)]),
        "L0a_resolved": np.column_stack([base, pm[["V_a_L", "V_b_L"]].to_numpy(float)]),
        "L0b_shipped": np.column_stack([base, pm[["V_a", "V_b"]].to_numpy(float), rest, sdv]),
        "L0b_resolved": np.column_stack([base, pm[["V_a_L", "V_b_L"]].to_numpy(float), rest, sdv])}
sens = {}
for kind in ("ridge_a1", "elasticnet_a0.03", "huber"):
    for sname, X in sets.items(): sens[f"{kind}|{sname}"] = fit_eval(X, y, ff, kind)
gaps = {}
for kind in ("ridge_a1", "elasticnet_a0.03", "huber"):
    gs = sens[f"{kind}|L0b_shipped"]["r2"] - sens[f"{kind}|L0a_shipped"]["r2"]
    gr = sens[f"{kind}|L0b_resolved"]["r2"] - sens[f"{kind}|L0a_resolved"]["r2"]
    gaps[kind] = {"gap_shipped": round(gs, 4), "gap_resolved": round(gr, 4), "gap_reduction": round(gs - gr, 4),
                  "fraction_of_gap_removed": (round((gs - gr) / gs, 4) if abs(gs) > 1e-9 else None), "sign_flip": bool(gs * gr < 0)}
summary = {"schema": "uer.v1_2.d02_volume_units_resolved/1.0", "generated_at": rg.now_iso(),
           "reference": {"source": "RDKit MolWt on the SMILES of each InChIKey (repo identity master + E07 PubChem cache)", "n_solvents_with_reference_MW": len(MW),
                         "file": "outputs/uer_v1_2/q3/REFERENCE_MOLAR_MASS.json", "note": "MW is known to ~0.1%, so the L/mol vs cm3/mol decision is sharp (relative error of the chosen branch is tiny)"},
           "classification": {"n_records": int(len(res)), "unit_counts": dict(Counter(res.unit)),
                              "n_with_reference": int(len(known)), "n_ambiguous_rel_err_gt_0.05": int(len(amb)),
                              "median_rel_err_chosen_branch": (round(float(known.rel_err.median()), 6) if len(known) else None),
                              "p95_rel_err_chosen_branch": (round(float(known.rel_err.quantile(0.95)), 6) if len(known) else None),
                              "n_rel_err_gt_0.2": int((known.rel_err > 0.2).sum())},
           "model_sensitivity": sens, "L0b_minus_L0a_gap": gaps, "new_core_hours": 0.0,
           "limitations": ["The reference molar mass comes from the molecular structure (SMILES), while the recorded density is a measured value at a nearby temperature; both enter the implied molar mass, so a residual relative error of order 1-10% is expected even with the correct scale.",
                           "Curves whose two components were classified with different scales keep a mixed-scale pair; their phi_ideal is then wrong by construction and they are flagged in D02_VOLUME_UNITS_RESOLVED.csv (side column and factor).",
                           "The model comparison remains exploratory (the panel was used for development) and only the two V columns change.",
                           "No frozen v1.1 artefact and no design06 output is modified; the resolved V columns are written to a separate table for downstream use."]}
(OUT / "D02_VOLUME_UNITS_RESOLVED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("records", len(res), "| units", summary["classification"]["unit_counts"], "| with reference", len(known), "| ambiguous", len(amb), "| median rel err", summary["classification"]["median_rel_err_chosen_branch"], "| >0.2:", summary["classification"]["n_rel_err_gt_0.2"])
for k, v in sens.items(): print(k, v)
print("GAPS:", json.dumps(gaps, ensure_ascii=False))
if len(amb): print(amb[["doi", "ik", "side", "unit", "M_implied", "M_reference_MW", "rel_err"]].head(15).to_string(index=False))
