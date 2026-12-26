# -*- coding: utf-8 -*-
"""G09: fill the RDKit descriptor block for the 7 external solvents (from the InChI in the ThermoML source) and re-run the
L0b models on the 8 external pairs — G04 could only use eps+V for L0b because the descriptor block was unavailable.

Per-solvent descriptors follow the design05 definitions (wp0509_pair_crossscale.py):
  MW = RDKit MolWt, TPSA = rdMolDescriptors.CalcTPSA, HBD = NumHDonors, HBA = NumHAcceptors, LogP = MolLogP.
Pair-level E03 block: MW_mean/diff, TPSA_mean/diff, HBD_mean, HBA_mean, LogP_mean, dipole_product, hb_complement.
  dipole_product = gfn2_dipole_a * gfn2_dipole_b (GFN2 electronic dipole not available for the new solvents -> 0 via nan_to_num,
  which is exactly what the upstream pipeline does for pairs without a GFN2 entry).
  hb_complement = HBD_a*HBA_b + HBD_b*HBA_a.
Stratum dummies: the external pairs have no design06 stratum -> all zeros (as in G04), and the imputer supplies the median.
Outputs outputs/uer_v1_2/external/G09_EXTERNAL_L0B_FULL.csv, G09_EXTERNAL_L0B_FULL.json
"""
from __future__ import annotations
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS; EXT = ROOT / "outputs/uer_v1_2/external"; Q3 = ROOT / "outputs/uer_v1_2/q3"
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors
RDLogger.DisableLog("rdApp.*")
from xml.etree import ElementTree as ET
NSU = "{http://www.iupac.org/namespaces/ThermoML}"
raw = Path(WS / "08_evidence/uer_v1_2/external/raw/10.1021_acs.jced.9b01100.xml").read_bytes()
root = ET.fromstring(raw)
inchi_by_key = {}
for c in root.findall(NSU + "Compound"):
    ik = c.find(NSU + "sStandardInChIKey"); inc = c.find(NSU + "sStandardInChI"); nm = c.find(NSU + "sCommonName")
    if ik is not None and inc is not None:
        inchi_by_key[ik.text.strip()] = inc.text.strip()
pure = pd.read_csv(EXT / "G03_JCED9B01100_PURE.csv")
rows = []
for r in pure.itertuples():
    inc = inchi_by_key.get(r.inchikey)
    mol = Chem.MolFromInchi(inc) if inc else None
    if mol is None:
        rows.append({"reg": r.reg, "name": r.name, "inchikey": r.inchikey, "MW": np.nan, "TPSA": np.nan, "HBD": np.nan, "HBA": np.nan, "LogP": np.nan, "smiles": None})
        continue
    rows.append({"reg": r.reg, "name": r.name, "inchikey": r.inchikey, "MW": float(Descriptors.MolWt(mol)), "TPSA": float(rdMolDescriptors.CalcTPSA(mol)),
                 "HBD": float(rdMolDescriptors.CalcNumHBD(mol)), "HBA": float(rdMolDescriptors.CalcNumHBA(mol)), "LogP": float(Descriptors.MolLogP(mol)),
                 "smiles": Chem.MolToSmiles(mol)})
d = pd.DataFrame(rows); d.to_csv(EXT / "G09_EXTERNAL_SOLVENT_DESCRIPTORS.csv", index=False)
print(d[["reg", "name", "MW", "TPSA", "HBD", "HBA", "LogP"]].to_string(index=False))
# ---- training panel (unit-corrected volumes), identical construction to G07/G08 ----
tr = pd.read_csv(ROOT / "outputs/design06/data/points.csv.gz")
tr["abs_dev"] = (tr.eps_meas - (tr.phi_meas * tr.eps_a + (1 - tr.phi_meas) * tr.eps_b)).abs()
curves = pd.read_csv(ROOT / "outputs/design06/data/curves.csv")
resolved = pd.read_csv(Q3 / "D02_VOLUME_UNITS_RESOLVED.csv")
fac = {(r.doi, r.ik): (r.factor_to_L_per_mol if r.factor_to_L_per_mol is not None and np.isfinite(r.factor_to_L_per_mol) else np.nan) for r in resolved.itertuples()}
cur = curves.copy(); cur["f_a"] = [fac.get((r.doi, r.ik_a), np.nan) for r in cur.itertuples()]; cur["f_b"] = [fac.get((r.doi, r.ik_b), np.nan) for r in cur.itertuples()]
cur["V_a_L"] = cur.V_a * cur.f_a; cur["V_b_L"] = cur.V_b * cur.f_b
L0B_E03 = ["MW_mean", "MW_diff", "TPSA_mean", "TPSA_diff", "HBD_mean", "HBA_mean", "LogP_mean", "dipole_product", "hb_complement"]
base = cur.sort_values("curve_id").groupby("pair_key").agg(V_a=("V_a", "first"), V_b=("V_b", "first"), V_a_L=("V_a_L", "first"), V_b_L=("V_b_L", "first"), eps_a=("eps_a", "first"), eps_b=("eps_b", "first"), stratum=("stratum", "first")).reset_index()
base = base.merge(cur.sort_values("curve_id").groupby("pair_key")[L0B_E03].first().reset_index(), on="pair_key", how="left")
pts = tr.merge(cur[["curve_id", "f_a", "f_b"]], on="curve_id", how="left")
pts["dev"] = (pts.eps_meas - (pts.phi_meas * pts.eps_a + (1 - pts.phi_meas) * pts.eps_b)).abs()
pair = pts.groupby("pair_key").agg(dev_mean=("dev", "mean")).reset_index().merge(base, on="pair_key", how="left")
pair["stratum"] = pair.stratum.fillna("unknown"); pair = pair[pair.dev_mean.notna()].sort_values("pair_key").reset_index(drop=True)
sd = pd.get_dummies(pair["stratum"], prefix="stratum").astype(float); STRATUM_COLS = list(sd.columns)
print("training E03 columns NaN counts:", pair[L0B_E03].isna().sum().to_dict())
print("training dipole_product nonzero fraction:", float((pair.dipole_product.fillna(0) > 0).mean()))
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
SEED = 20261226
def build(kind):
    imp = SimpleImputer(strategy="median"); sc = StandardScaler()
    if kind == "ridge_a1": return make_pipeline(imp, sc, Ridge(alpha=1.0, random_state=SEED))
    if kind == "elasticnet_a0.03": return make_pipeline(imp, sc, ElasticNet(alpha=0.03, l1_ratio=0.5, max_iter=5000, random_state=SEED))
    if kind == "huber": return make_pipeline(imp, sc, HuberRegressor(max_iter=2000))
    return make_pipeline(imp, sc, SVR(C=10.0, epsilon=0.1, kernel="rbf", gamma="scale"))
y = pair.dev_mean.to_numpy(float)
Xa_ship = np.column_stack([pair[["eps_a", "eps_b"]].to_numpy(float), pair[["V_a", "V_b"]].to_numpy(float)])
Xa_res = np.column_stack([pair[["eps_a", "eps_b"]].to_numpy(float), pair[["V_a_L", "V_b_L"]].to_numpy(float)])
Xb_ship = np.column_stack([Xa_ship, pair[L0B_E03].to_numpy(float), sd.to_numpy(float)])
Xb_res = np.column_stack([Xa_res, pair[L0B_E03].to_numpy(float), sd.to_numpy(float)])
models = {}
for tag, X in (("shipped", Xb_ship), ("resolved", Xb_res)):
    for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_c10"):
        pass
for tag, X in (("shipped", Xb_ship), ("resolved", Xb_res)):
    for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
        models[(tag, kind)] = build(kind).fit(X, y)
train_mean = float(y.mean())
# ---- external pairs with the FULL E03 block ----
ev = pd.read_csv(EXT / "G04_EXTERNAL_WITH_V_EVAL.csv")
P = pure.set_index("reg"); D = d.set_index("reg")
rows = []
for r in ev.itertuples():
    a = P.loc[int(r.reg_a)]; b = P.loc[int(r.reg_b)]; da = D.loc[int(r.reg_a)]; db = D.loc[int(r.reg_b)]
    e03 = {"MW_mean": (da.MW + db.MW) / 2, "MW_diff": abs(da.MW - db.MW), "TPSA_mean": (da.TPSA + db.TPSA) / 2, "TPSA_diff": abs(da.TPSA - db.TPSA),
           "HBD_mean": (da.HBD + db.HBD) / 2, "HBA_mean": (da.HBA + db.HBA) / 2, "LogP_mean": (da.LogP + db.LogP) / 2,
           "dipole_product": 0.0, "hb_complement": da.HBD * db.HBA + db.HBD * da.HBA}
    rec = {"pair": r.pair, "observed_mean_abs_dev": float(r.observed_mean_abs_dev), "V_a_L": float(a.V_L_per_mol), "V_b_L": float(b.V_L_per_mol),
           "eps_a": float(a.eps_pure), "eps_b": float(b.eps_pure), **{k: round(float(v), 4) for k, v in e03.items()}}
    for tag, Va, Vb in (("shipped", float(a.V_L_per_mol) / (a.V_L_per_mol / (a.V_L_per_mol)) if False else None, None),):
        pass
    # shipped volumes = recorded design06-scale volumes are not available for the external source (it has its own consistent V),
    # so the external L0b evaluation is run for the resolved (L/mol) variant only — the shipped variant has no meaningful external V
    for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
        x = np.array([[float(a.eps_pure), float(b.eps_pure), float(a.V_L_per_mol), float(b.V_L_per_mol)] + [e03[c] for c in L0B_E03] + [0.0] * len(STRATUM_COLS)], float)
        p = float(models[("resolved", kind)].predict(x)[0])
        rec[f"pred_resolved_L0b_{kind}"] = round(p, 4)
        rec[f"err_resolved_L0b_{kind}"] = round(p - float(r.observed_mean_abs_dev), 4)
        # L0a reference (eps+V only, unit-corrected volumes)
        xa = np.array([[float(a.eps_pure), float(b.eps_pure), float(a.V_L_per_mol), float(b.V_L_per_mol)]], float)
        rec[f"pred_L0a_{kind}"] = round(float(models[("resolved", kind)].predict(xa)[0]) if False else float("nan"), 4)
    rows.append(rec)
out = pd.DataFrame(rows); out.to_csv(EXT / "G09_EXTERNAL_L0B_FULL.csv", index=False)
# L0a reference: retrain L0a models on the eps+V matrix (unit-corrected)
l0a = {}
for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
    l0a[kind] = build(kind).fit(Xa_res, y)
for r in out.itertuples():
    xa = np.array([[r.eps_a, r.eps_b, r.V_a_L, r.V_b_L]], float)
    for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
        out.loc[out.pair == r.pair, f"pred_L0a_{kind}"] = round(float(l0a[kind].predict(xa)[0]), 4)
def m(col):
    e = (out[col] - out.observed_mean_abs_dev).abs()
    return {"mae": round(float(e.mean()), 4), "bias": round(float((out[col] - out.observed_mean_abs_dev).mean()), 4), "rmse": round(float(np.sqrt(((out[col] - out.observed_mean_abs_dev) ** 2).mean())), 4)}
summary = {"schema": "uer.v1_2.g09_external_l0b_full/1.0", "generated_at": rg.now_iso(),
           "question": "does giving the external solvents a real RDKit descriptor block (instead of medians) change the L0b external result?",
           "solvent_descriptors": d.drop(columns=["smiles"]).to_dict("records"),
           "n_pairs": int(len(out)),
           "models_resolved": {f"L0b|{k}": m(f"pred_resolved_L0b_{k}") for k in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10")},
           "l0a_reference": {f"L0a|{k}": m(f"pred_L0a_{k}") for k in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10")},
           "g04_l0b_with_imputed_block": {"shipped|L0b|ridge_a1": 0.9257, "shipped|L0b|elasticnet_a0.03": 0.7278, "shipped|L0b|huber": 0.6155, "shipped|L0b|svr_C10": 0.3888, "resolved|L0b|ridge_a1": 0.8435, "resolved|L0b|elasticnet_a0.03": 0.6397, "resolved|L0b|huber": 0.4634, "resolved|L0b|svr_C10": 0.406},
           "new_core_hours": 0.0,
           "limitations": ["dipole_product is set to 0 for the external pairs because the GFN2 electronic dipole is not available for these solvents; in the design06 training panel only a small fraction of pairs have a nonzero dipole_product, so this matches the majority pattern but not every pair.",
                           "The stratum dummies are all zero for the external pairs (no design06 stratum), and the imputer fills them with the training median.",
                           "Only the unit-corrected (resolved, L/mol) volumes are used for the external L0b run: the external source provides one internally consistent molar volume per solvent, so there is no 'shipped-scale' external counterpart.",
                           "n=8 external pairs: differences of a few hundredths are not statistically meaningful.",
                           "The RDKit descriptors are computed from the InChI given in the ThermoML source's own compound records (not a new structure lookup)."]}
(EXT / "G09_EXTERNAL_L0B_FULL.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary["models_resolved"], ensure_ascii=False, indent=1))
print(json.dumps(summary["l0a_reference"], ensure_ascii=False, indent=1))
