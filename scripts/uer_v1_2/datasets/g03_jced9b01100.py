# -*- coding: utf-8 -*-
"""G03 rebuild: parse the new NIST ThermoML source 10.1021/acs.jced.9b01100 with CORRECT per-element navigation
(the earlier version resolved every Component/Variable through a subtree lookup, which always returned the first element's
RegNum and mislabelled the mixture components).

Produces a frozen external dataset:
  * pure-component eps, density -> molar volume V (M from the molecular formula, rho from the paper)
  * per binary pair: the mixture eps vs mole-fraction grid and the mixture density vs the same grid
Outputs outputs/uer_v1_2/external/G03_JCED9B01100_PAIRS.csv, G03_JCED9B01100_PURE.csv, G03_JCED9B01100_MIXTURE.csv
"""
from __future__ import annotations
import csv, hashlib, json, sys
from collections import defaultdict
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
    import urllib.request
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (UER v1.2 external data retrieval)"})
    with urllib.request.urlopen(req, timeout=90) as r: raw_path.write_bytes(r.read())
raw = raw_path.read_bytes(); sha = hashlib.sha256(raw).hexdigest()
from xml.etree import ElementTree as ET
NSU = "{http://www.iupac.org/namespaces/ThermoML}"
root = ET.fromstring(raw)
def text_of(el):
    return (el.text or "").strip() if el is not None and el.text else None
def child_val(el, tag):
    return text_of(el.find(NSU + tag)) if el is not None else None
# compounds
compounds = {}
for c in root.findall(NSU + "Compound"):
    reg = int(child_val(c.find(NSU + "RegNum"), "nOrgNum"))
    compounds[reg] = {"reg": reg, "name": child_val(c, "sCommonName"), "formula": child_val(c, "sFormulaMolec"), "inchikey": child_val(c, "sStandardInChIKey")}
MOLAR_MASS = {"C6H10O": 98.145, "C9H14O": 138.211, "C2H6O2": 62.068, "C3H8O2": 76.095, "C4H10O2": 90.121, "C5H12O2": 104.149, "C6H12": 84.162}
for v in compounds.values(): v["M_g_per_mol"] = MOLAR_MASS.get(v["formula"])
# per PureOrMixtureData: components, property, constraints, variables (with their own RegNum), values
blocks = []
for pd_ in root.findall(NSU + "PureOrMixtureData"):
    n = int(child_val(pd_.find(NSU + "nPureOrMixtureDataNumber"), "nOrgNum") or 0)
    regs = []
    for comp in pd_.findall(NSU + "Component"):
        rn = comp.find(NSU + "RegNum")
        if rn is not None and rn.find(NSU + "nOrgNum") is not None:
            regs.append(int(rn.find(NSU + "nOrgNum").text))
    prop = method = None
    prop_el = pd_.find(NSU + "Property")
    if prop_el is not None:
        for el in prop_el.iter():
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "ePropName" and prop is None: prop = (el.text or "").strip()
            if tag == "eMethodName" and method is None: method = (el.text or "").strip()
    T = P = None
    for con in pd_.findall(NSU + "Constraint"):
        cid = con.find(NSU + "ConstraintID")
        ctype = None
        if cid is not None:
            for el in cid.iter():
                if el.tag.rsplit("}", 1)[-1].startswith("e"): ctype = (el.text or "").strip(); break
        val = con.find(NSU + "nConstraintValue")
        v = float(val.text) if val is not None and val.text else None
        if ctype and "Temperature" in ctype: T = v
        if ctype and "Pressure" in ctype: P = v
    # variables: each may carry its own RegNum (the component whose mole fraction it is)
    varlist = []
    for v in pd_.findall(NSU + "Variable"):
        vid = v.find(NSU + "VariableID")
        vtype = None; vreg = None
        if vid is not None:
            # the component of a composition variable is given by VariableID/RegNum/nOrgNum (a direct child of VariableID)
            rn = vid.find(NSU + "RegNum")
            if rn is not None and rn.find(NSU + "nOrgNum") is not None:
                vreg = int(rn.find(NSU + "nOrgNum").text)
            for el in vid.iter():
                tag = el.tag.rsplit("}", 1)[-1]
                if tag == "eComponentComposition":
                    # tag says it is a component composition; the TEXT is the composition variable name ("Mole fraction")
                    vtype = "ComponentComposition:" + (el.text or "").strip()
        varlist.append({"type": vtype, "reg": vreg})
    vals = []
    for nv in pd_.findall(NSU + "NumValues"):
        xv = None; pv = None; unc = None
        for vv in nv.findall(NSU + "VariableValue"):
            if int(child_val(vv, "nVarNumber") or 0) == 1: xv = float(child_val(vv, "nVarValue"))
        for pvv in nv.findall(NSU + "PropertyValue"):
            pv = float(child_val(pvv, "nPropValue"))
            u = pvv.find(NSU + "CombinedUncertainty")
            if u is not None and u.find(NSU + "nCombExpandUncertValue") is not None:
                unc = float(u.find(NSU + "nCombExpandUncertValue").text)
        vals.append((xv, pv, unc))
    blocks.append({"n": n, "regs": regs, "prop": prop, "method": method, "T": T, "P": P, "vars": varlist, "vals": vals})
print("blocks", len(blocks))
# pure component properties
pure = {}
for b in blocks:
    if len(b["regs"]) != 1: continue
    reg = b["regs"][0]
    for (xv, pv, unc) in b["vals"]:
        pure.setdefault(reg, {"T": b["T"], "P": b["P"], "props": {}})["props"].setdefault(b["prop"], []).append({"value": pv, "unc": unc})
pure_rows = []
for reg, d in pure.items():
    c = compounds.get(reg, {})
    dens = d["props"].get("Mass density, kg/m3", [])
    eps = d["props"].get("Relative permittivity at zero frequency", [])
    refr = d["props"].get("Refractive index (Na D-line)", [])
    M = c.get("M_g_per_mol")
    rho = float(dens[0]["value"]) if dens else None
    V_L = (M / rho) if (M and rho) else None
    pure_rows.append({"reg": reg, "name": c.get("name"), "formula": c.get("formula"), "inchikey": c.get("inchikey"), "M_g_per_mol": M, "temperature_K": d["T"], "pressure_kPa": d["P"],
                      "eps_pure": float(eps[0]["value"]) if eps else None, "eps_unc": float(eps[0]["unc"]) if eps and eps[0]["unc"] else None,
                      "density_kg_m3": rho, "density_unc": float(dens[0]["unc"]) if dens and dens[0]["unc"] else None,
                      "refractive_index": float(refr[0]["value"]) if refr else None,
                      "V_L_per_mol": round(V_L, 6) if V_L else None, "V_cm3_per_mol": round(1000 * V_L, 4) if V_L else None, "source": DOI})
pure_df = pd.DataFrame(pure_rows).sort_values("reg"); pure_df.to_csv(EXT / "G03_JCED9B01100_PURE.csv", index=False)
print(pure_df[["reg", "name", "formula", "eps_pure", "density_kg_m3", "V_L_per_mol"]].to_string(index=False))
# mixtures
mix_rows = []
for b in blocks:
    if len(b["regs"]) != 2: continue
    reg = None
    for v in b["vars"]:
        if v["type"] and "ComponentComposition" in v["type"]: reg = v["reg"]
    for (xv, pv, unc) in b["vals"]:
        mix_rows.append({"block": b["n"], "reg_a": b["regs"][0], "reg_b": b["regs"][1], "x_reg": reg, "x_is_mole_fraction_of_reg": reg, "x": xv, "property": b["prop"], "value": pv, "expanded_uncertainty": unc,
                         "temperature_K": b["T"], "pressure_kPa": b["P"], "method": b["method"], "source": DOI})
mix_df = pd.DataFrame(mix_rows); mix_df.to_csv(EXT / "G03_JCED9B01100_MIXTURE.csv", index=False)
# pair summary: which pairs, x-grid, eps range, and the mixture density available?
eps_mix = mix_df[mix_df.property == "Relative permittivity at zero frequency"]
dens_mix = mix_df[mix_df.property == "Mass density, kg/m3"]
pairs = []
for (ra, rb), g in eps_mix.groupby(["reg_a", "reg_b"]):
    gd = dens_mix[(dens_mix.reg_a == ra) & (dens_mix.reg_b == rb)]
    pairs.append({"reg_a": ra, "reg_b": rb, "component_a": compounds.get(ra, {}).get("name"), "component_b": compounds.get(rb, {}).get("name"),
                  "n_eps_points": int(g.x.notna().sum()), "n_density_points": int(gd.x.notna().sum()),
                  "x_min": float(g.x.min()), "x_max": float(g.x.max()), "eps_min": float(g.value.min()), "eps_max": float(g.value.max()),
                  "eps_at_x0": float(g.loc[g.x == g.x.min(), "value"].iloc[0]) if g.x.notna().any() else None,
                  "eps_at_x1": float(g.loc[g.x == g.x.max(), "value"].iloc[0]) if g.x.notna().any() else None,
                  "n_pure_densities_available": int(sum(1 for r in (ra, rb) if r in pure_df.reg.tolist())), "source": DOI})
pairs_df = pd.DataFrame(pairs).sort_values(["reg_a", "reg_b"]); pairs_df.to_csv(EXT / "G03_JCED9B01100_PAIRS.csv", index=False)
print(pairs_df.to_string(index=False))
summary = {"schema": "uer.v1_2.g03_jced9b01100/2.0", "generated_at": rg.now_iso(), "doi": DOI, "url": URL, "raw_file": str(raw_path).replace("\\", "/"), "raw_bytes": len(raw), "raw_sha256": sha,
           "citation": {"authors": "Gilani, A. G.; Dafrazi, A. A.", "journal": "J. Chem. Eng. Data", "year": 2020, "volume": 65, "pages": "1886-1899",
                        "title": "Systematic Study on Physicochemical and Related Excess Properties of Several Binary Systems of Cyclic Ketones and Alkanediols (C2-C5)"},
           "compounds": list(compounds.values()), "n_blocks": len(blocks), "n_pure_components": int(len(pure_df)), "n_mixture_rows": int(len(mix_df)),
           "property_counts": mix_df.property.value_counts().to_dict(), "pairs": pairs_df.to_dict("records"),
           "value": "first retrieved external source carrying permittivity AND mass density: pure-component molar volumes V = M/rho are computable, so the full L0a/L0b pair models become applicable to this source (the V-missing blocker B004 is removed for this dataset)",
           "licence": {"status": "not_formally_cleared", "note": "publicly served by NIST TRC; ACS JCED reuse terms not reviewed; raw XML kept in the local workspace evidence area, not committed"},
           "new_core_hours": 0.0}
(EXT / "G03_JCED9B01100_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("pairs", len(pairs_df), "| pure", len(pure_df), "| mix rows", len(mix_df))
