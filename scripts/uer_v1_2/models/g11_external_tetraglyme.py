# -*- coding: utf-8 -*-
"""G11: external evaluation on a NEW carbonate/glyme source: 10.1016/j.jct.2007.05.006
(Rivas & Iglesias 2007, JCT 39, 1546-1556) — tetraglyme + dimethyl carbonate and tetraglyme + diethyl carbonate,
5 temperatures (288.15-328.15 K), 10 points per pair per T, permittivity AND mass density.

IMPORTANT checks done first:
  * 10.1016/j.jct.2008.02.015 (triglyme) is ALREADY IN design06 -> NOT used (would be leakage);
  * 10.1016/j.jct.2003.11.007 (DMC/DEC + dodecane) has density only (no permittivity) -> cannot be evaluated for the eps target;
  * the 2007 permittivity is reported at Frequency = 1 MHz (ThermoML constraint), not zero frequency -> documented limitation;
  * all three components (tetraglyme, DMC, DEC) ARE in design06, but the two pairs (tetraglyme+DMC, tetraglyme+DEC) are NOT.
Model: frozen design06 models (L0a = eps+V; L0b = eps+V+E03 block+stratum), trained on the 119 design06 pairs, with the
unit-corrected molar volumes; for the external pairs the pure properties come from THIS paper (V = M/rho at the same T).
Outputs outputs/uer_v1_2/external/G11_EXTERNAL_TETRAGLYME_EVAL.csv, G11_EXTERNAL_TETRAGLYME_EVAL.json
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
DOI = "10.1016/j.jct.2007.05.006"; SAFE = "10.1016_j.jct.2007.05.006"
M = {"C8H18O4": 178.226, "C10H22O5": 222.279, "C3H6O3": 90.078, "C5H10O3": 118.131, "C12H26": 170.335}
raw = (WS / "08_evidence/uer_v1_2/external/raw" / (DOI.replace("/", "_") + ".xml")).read_bytes()
root = ET.fromstring(raw)
comp = {}
inchi_of = {}
for c in root.findall(NSU + "Compound"):
    rn = c.find(NSU + "RegNum")
    if rn is None: continue
    reg = int(rn.find(NSU + "nOrgNum").text)
    nm = c.find(NSU + "sCommonName"); fm = c.find(NSU + "sFormulaMolec"); ik = c.find(NSU + "sStandardInChIKey"); inc = c.find(NSU + "sStandardInChI")
    comp[reg] = {"reg": reg, "name": nm.text.strip() if nm is not None else None, "formula": fm.text.strip() if fm is not None else None,
                 "inchikey": ik.text.strip() if ik is not None else None, "M_g_per_mol": M.get(fm.text.strip() if fm is not None else "", None)}
    if inc is not None: inchi_of[reg] = inc.text.strip()
pure = pd.read_csv(EXT / f"G10_{SAFE}_PURE.csv"); mix = pd.read_csv(EXT / f"G10_{SAFE}_MIXTURE.csv")
eps_mix = mix[mix.property.str.contains("permittivity")]
dens_mix = mix[mix.property == "Mass density, kg/m3"]
# pure eps & density per (reg, T)
pe = pure[pure.property.str.contains("permittivity")].set_index(["reg", "temperature_K"])["value"]
pdens = pure[pure.property == "Mass density, kg/m3"].set_index(["reg", "temperature_K"])["value"]
print("pure eps rows:", len(pe), "pure density rows:", len(pdens)); print("mixture eps rows:", len(eps_mix), "mixture density rows:", len(dens_mix))
# descriptors of the 3 components
desc = {}
for reg in comp:
    inc = inchi_of.get(reg); mol = Chem.MolFromInchi(inc) if inc else None
    if mol is None: desc[reg] = {k: np.nan for k in ("MW", "TPSA", "HBD", "HBA", "LogP")}; continue
    desc[reg] = {"MW": float(Descriptors.MolWt(mol)), "TPSA": float(rdMolDescriptors.CalcTPSA(mol)), "HBD": float(rdMolDescriptors.CalcNumHBD(mol)),
                 "HBA": float(rdMolDescriptors.CalcNumHBA(mol)), "LogP": float(Descriptors.MolLogP(mol))}
print(pd.DataFrame(desc).T.round(2).to_string())
# ---- training panel (same construction as G07-G09) ----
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
Xa = np.column_stack([pair[["eps_a", "eps_b"]].to_numpy(float), pair[["V_a_L", "V_b_L"]].to_numpy(float)])
Xb = np.column_stack([Xa, pair[L0B_E03].to_numpy(float), sd.to_numpy(float)])
models = {}
for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
    models[("L0a", kind)] = build(kind).fit(Xa, y)
    models[("L0b", kind)] = build(kind).fit(Xb, y)
train_mean = float(y.mean())
# ---- external evaluation ----
rows = []
for (ra, rb), g in eps_mix.groupby(["reg_a", "reg_b"]):
    for T, gt in g.groupby("temperature_K"):
        a = comp[ra]; b = comp[rb]; da = desc[ra]; db = desc[rb]
        ea = float(pe.get((ra, T), np.nan)); eb = float(pe.get((rb, T), np.nan))
        rhoa = float(pdens.get((ra, T), np.nan)); rhob = float(pdens.get((rb, T), np.nan))
        Va = a["M_g_per_mol"] / rhoa; Vb = b["M_g_per_mol"] / rhob
        xreg = gt.x_reg.dropna().unique(); xreg = int(xreg[0]) if len(xreg) else None
        devs = []; n=0
        for r in gt.itertuples():
            if r.x is None or not np.isfinite(r.x): continue
            x_A = float(r.x) if xreg == ra else 1.0 - float(r.x)
            phi = x_A * Va / (x_A * Va + (1 - x_A) * Vb)
            ref = phi * ea + (1 - phi) * eb
            devs.append(float(r.value) - ref); n+=1
        if n < 3: continue
        obs = float(np.mean(np.abs(devs)))
        e03 = {"MW_mean": (da["MW"] + db["MW"]) / 2, "MW_diff": abs(da["MW"] - db["MW"]), "TPSA_mean": (da["TPSA"] + db["TPSA"]) / 2, "TPSA_diff": abs(da["TPSA"] - db["TPSA"]),
               "HBD_mean": (da["HBD"] + db["HBD"]) / 2, "HBA_mean": (da["HBA"] + db["HBA"]) / 2, "LogP_mean": (da["LogP"] + db["LogP"]) / 2,
               "dipole_product": 0.0, "hb_complement": da["HBD"] * db["HBA"] + db["HBD"] * da["HBA"]}
        rec = {"pair": f"{a['name']} + {b['name']}", "reg_a": int(ra), "reg_b": int(rb), "temperature_K": float(T), "n_points": n,
               "eps_a": round(ea, 4), "eps_b": round(eb, 4), "V_a_L": round(Va, 6), "V_b_L": round(Vb, 6),
               "observed_mean_abs_dev": round(obs, 4), "observed_mean_signed_dev": round(float(np.mean(devs)), 4),
               "observed_max_abs_dev": round(float(np.max(np.abs(devs))), 4), "baseline_zero": 0.0, "baseline_training_mean": round(train_mean, 4)}
        for kind in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10"):
            xa = np.array([[ea, eb, Va, Vb]], float)
            xb = np.column_stack([xa, np.array([[e03[c] for c in L0B_E03]]), np.zeros((1, len(STRATUM_COLS)))])
            pa = float(models[("L0a", kind)].predict(xa)[0]); pb = float(models[("L0b", kind)].predict(xb)[0])
            rec[f"pred_L0a_{kind}"] = round(pa, 4); rec[f"pred_L0b_{kind}"] = round(pb, 4)
        rows.append(rec)
ev = pd.DataFrame(rows); ev.to_csv(EXT / "G11_EXTERNAL_TETRAGLYME_EVAL.csv", index=False)
def met(col):
    e = (ev[col] - ev.observed_mean_abs_dev).abs()
    return {"mae": round(float(e.mean()), 4), "bias": round(float((ev[col] - ev.observed_mean_abs_dev).mean()), 4), "rmse": round(float(np.sqrt(((ev[col] - ev.observed_mean_abs_dev) ** 2).mean())), 4), "n": int(len(ev))}
summary = {"schema": "uer.v1_2.g11_external_tetraglyme/1.0", "generated_at": rg.now_iso(), "doi": DOI,
           "title": "On permittivity and density of the systems (tetraglyme + dimethyl or diethyl carbonate)",
           "evaluation_type": "RETROSPECTIVE (source first seen in round 48); pairs NOT in design06; all three components ARE in design06",
           "new_pairs": ["tetraglyme + dimethyl carbonate", "tetraglyme + diethyl carbonate"],
           "n_conditions": int(len(ev)), "temperatures_K": sorted(set(ev.temperature_K.tolist())),
           "observed_mean_abs_dev_range": [round(float(ev.observed_mean_abs_dev.min()), 4), round(float(ev.observed_mean_abs_dev.max()), 4)],
           "observed_mean_signed_dev_range": [round(float(ev.observed_mean_signed_dev.min()), 4), round(float(ev.observed_mean_signed_dev.max()), 4)],
           "baselines": {"zero_deviation": met("baseline_zero"), "training_mean": met("baseline_training_mean")},
           "models": {f"{fs}|{k}": met(f"pred_{fs}_{k}") for fs in ("L0a", "L0b") for k in ("ridge_a1", "elasticnet_a0.03", "huber", "svr_C10")},
           "other_sources_checked": {"10.1016/j.jct.2008.02.015": "ALREADY IN design06 (training data) -> excluded, would be leakage",
                                      "10.1016/j.jct.2003.11.007": "density only (no permittivity) -> cannot be evaluated for the eps target"},
           "new_core_hours": 0.0,
           "limitations": ["The permittivity in this source is reported at Frequency = 1 MHz (ThermoML constraint), not at zero frequency: for these low-loss liquids the 1 MHz value is close to but not identical to the static permittivity used in design06.",
                           "All three components occur in design06 (from other pairs), so this is a new PAIR test, not a new-component test.",
                           "9 points per (pair,T) grid; 2 pairs x 5 temperatures = 10 conditions.",
                           "The external V comes from this paper's own density at the same T (V = M/rho), so there is no unit ambiguity for the external side.",
                           "n=10 conditions: differences of a few hundredths are not statistically meaningful."]}
(EXT / "G11_EXTERNAL_TETRAGLYME_EVAL.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(ev[["pair", "temperature_K", "n_points", "observed_mean_abs_dev", "observed_mean_signed_dev"]].to_string(index=False))
print("baselines:", {k: v["mae"] for k, v in summary["baselines"].items()})
for k, v in summary["models"].items(): print(f"{k:26s} MAE {v['mae']:7.4f} bias {v['bias']:+7.4f}")
