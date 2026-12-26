# -*- coding: utf-8 -*-
"""G01 round 41: fetch and parse a NEW NIST ThermoML source that contains BOTH permittivity AND mass density:
10.1021/acs.jced.9b01100 (Gilani & Dafrazi, J. Chem. Eng. Data 2020, 65, 1886-1899; cyclic ketones + alkanediols, 298.15 K).

Two purposes:
 (1) a new external dataset (new DOI) that ALSO carries pure-component and mixture densities -> pure-component molar volumes
     V = M/rho are computable, which unlocks the full L0a/L0b pair models for an external evaluation (the NMA+DMA file had no
     density -> BLOCKER B004);
 (2) an INDEPENDENT check of the recorded molar volumes of the shared pure components (V_check = M_formula / rho_kg_m3),
     which is the first per-component verification of the unit question that does NOT come from the repository's own mw1/mw2 columns
     (those are order-corrupted) and does NOT come from the density x volume product (the thing being checked).

Outputs outputs/uer_v1_2/external/G03_JCED9B01100_*.csv/.json ; raw XML in the workspace evidence area (not in git).
"""
from __future__ import annotations
import csv, hashlib, json, re, sys, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS; EXT = ROOT / "outputs/uer_v1_2/external"; RAW = WS / "08_evidence/uer_v1_2/external/raw"; RAW.mkdir(parents=True, exist_ok=True)
DOI = "10.1021/acs.jced.9b01100"; URL = f"https://trc.nist.gov/ThermoML/{DOI}.xml"; FN = "10.1021_acs.jced.9b01100.xml"
raw_path = RAW / FN
if not raw_path.exists():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (UER v1.2 external data retrieval)"})
    with urllib.request.urlopen(req, timeout=90) as r: data = r.read()
    raw_path.write_bytes(data)
raw = raw_path.read_bytes(); sha = hashlib.sha256(raw).hexdigest()
print("raw bytes", len(raw), "sha256", sha[:16])
from xml.etree import ElementTree as ET
NS = {"t": "http://www.iupac.org/namespaces/ThermoML"}
root = ET.fromstring(raw)
def txt(node, path): 
    e = node.find(path, NS); return e.text.strip() if e is not None and e.text else None
# compounds
compounds = []
for c in root.findall("t:Compound", NS):
    compounds.append({"reg": int(txt(c, "t:RegNum/t:nOrgNum")), "name": txt(c, "t:sCommonName"), "formula": txt(c, "t:sFormulaMolec"),
                      "inchikey": txt(c, "t:sStandardInChIKey"), "inchi": txt(c, "t:sStandardInChI")})
for c in compounds: print(c["reg"], c["name"], c["formula"], c["inchikey"])
MOLAR_MASS = {"C6H10O": 98.145, "C9H14O": 138.211, "C2H6O2": 62.068, "C3H8O2": 76.095, "C4H10O2": 90.121, "C5H12O2": 104.149, "C6H12": 84.162}
rows = []
for pd_ in root.findall("t:PureOrMixtureData", NS):
    n = int(txt(pd_, "t:nPureOrMixtureDataNumber"))
    comps = [int(txt(pd_, f"t:Component/t:RegNum/t:nOrgNum")) for _ in pd_.findall("t:Component", NS)]
    pg = pd_.find("t:Property/t:Property-MethodID/t:PropertyGroup", NS)
    prop = None; method = None
    if pg is not None:
        for el in pg.iter():                      # ePropName/eMethodName sit inside a wrapper (e.g. <VolumetricProp>)
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "ePropName" and prop is None: prop = (el.text or "").strip()
            if tag == "eMethodName" and method is None: method = (el.text or "").strip()
    T = None; P = None
    for con in pd_.findall("t:Constraint", NS):
        if "Temperature" in (txt(con, "t:ConstraintID/t:ConstraintType/*") or ""): T = float(txt(con, "t:nConstraintValue"))
        if "Pressure" in (txt(con, "t:ConstraintID/t:ConstraintType/*") or ""): P = float(txt(con, "t:nConstraintValue"))
    xreg = None; xname = None
    for v in pd_.findall("t:Variable", NS):
        vt = txt(v, "t:VariableID/t:VariableType/*")
        if vt and "ComponentComposition" in vt:
            xreg = txt(v, "t:VariableID/t:RegNum/t:nOrgNum"); xname = txt(v, "t:VariableID/t:eComponentComposition")
    vals = []
    for nv in pd_.findall("t:NumValues", NS):
        xv = None; pv = None; unc = None
        for vv in nv.findall("t:VariableValue", NS):
            if int(txt(vv, "t:nVarNumber")) == 1: xv = float(txt(vv, "t:nVarValue"))
        for pv_ in nv.findall("t:PropertyValue", NS):
            pv = float(txt(pv_, "t:nPropValue"))
            unc = txt(pv_, "t:CombinedUncertainty/t:nCombExpandUncertValue")
        vals.append((xv, pv, unc))
    for (xv, pv, unc) in vals:
        rows.append({"pure_or_mixture_data_number": n, "n_components": len(comps), "component_regs": ";".join(map(str, comps)),
                     "property": prop, "method": method, "temperature_K": T, "pressure_kPa": P, "x_reg": xreg, "x_name": xname, "x": xv, "value": pv, "expanded_uncertainty": unc})
df = pd.DataFrame(rows)
print("rows", len(df)); print(df.property.value_counts().to_dict())
df.to_csv(EXT / "G03_JCED9B01100_RAW_TIDY.csv", index=False)
# ---- pure-component densities -> molar volumes (independent of the repository's mw1/mw2) ----
pure_rows = []
for c in compounds:
    M = MOLAR_MASS.get(c["formula"])
    for prop in ["Mass density, kg/m3"]:
        sub = df[(df.n_components == 1) & (df.component_regs == str(c["reg"])) & (df.property == prop)]
        for r in sub.itertuples():
            rho = float(r.value); unc = float(r.expanded_uncertainty) if r.expanded_uncertainty else float("nan")
            V_L = (M / rho) if (M and rho > 0) else float("nan")     # m3/kg * kg/mol -> L/mol
            V_cm3 = 1000.0 * V_L
            pure_rows.append({"reg": c["reg"], "name": c["name"], "formula": c["formula"], "inchikey": c["inchikey"], "M_g_per_mol": M, "temperature_K": r.temperature_K,
                              "density_kg_m3": rho, "density_expanded_unc": unc, "V_L_per_mol": round(V_L, 6) if np.isfinite(V_L) else None,
                              "V_cm3_per_mol": round(V_cm3, 4) if np.isfinite(V_cm3) else None, "source": DOI})
pure = pd.DataFrame(pure_rows)
if len(pure): pure = pure.drop_duplicates(["inchikey", "temperature_K"]).sort_values(["reg", "temperature_K"])
pure.to_csv(EXT / "G03_JCED9B01100_PURE_DENSITY.csv", index=False)
print(pure.to_string(index=False))
# ---- mixture permittivity + density rows for the external dataset ----
mix = df[(df.n_components == 2)].copy()
mix.to_csv(EXT / "G03_JCED9B01100_MIXTURE_ROWS.csv", index=False)
summary = {"schema": "uer.v1_2.g03_jced9b01100/1.0", "generated_at": rg.now_iso(), "doi": DOI, "url": URL, "raw_file": str(raw_path).replace("\\", "/"),
           "raw_bytes": len(raw), "raw_sha256": sha, "citation": {"authors": "Gilani, A. G.; Dafrazi, A. A.", "journal": "J. Chem. Eng. Data", "year": 2020, "volume": 65, "pages": "1886-1899",
                                                               "title": "Systematic Study on Physicochemical and Related Excess Properties of Several Binary Systems of Cyclic Ketones and Alkanediols (C2-C5)"},
           "compounds": compounds, "n_raw_rows": int(len(df)), "property_counts": df.property.value_counts().to_dict(),
           "n_mixture_rows": int(len(mix)), "pure_density_rows": int(len(pure)),
           "molar_volumes_from_density": pure[["name", "formula", "M_g_per_mol", "density_kg_m3", "V_L_per_mol", "V_cm3_per_mol"]].to_dict("records"),
           "value": "the only retrieved external source so far that carries BOTH permittivity and mass density -> pure-component molar volumes are computable, which removes the V-missing blocker (B004) for an external evaluation of the full L0a/L0b models, and gives an INDEPENDENT per-component molar-volume reference (M from the molecular formula, rho from this paper) that is not derived from the repository's own mw1/mw2 columns (order-corrupted) nor from the density x volume product being checked",
           "licence": {"status": "not_formally_cleared", "note": "the file is publicly served by NIST TRC; the ACS JCED reuse terms were not reviewed; the raw XML is kept in the local workspace evidence area and is not redistributed or committed"},
           "new_core_hours": 0.0}
(EXT / "G03_JCED9B01100_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: summary[k] for k in ("n_raw_rows", "n_mixture_rows", "pure_density_rows", "property_counts")}, ensure_ascii=False))
