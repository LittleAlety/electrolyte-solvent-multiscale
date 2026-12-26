# -*- coding: utf-8 -*-
"""G10: three NEW external ThermoML sources (carbonate/glyme systems, all with BOTH permittivity and density):
  * 10.1016/j.jct.2008.02.015  Rivas & Iglesias 2008, JCT 40, 1120-1130   {triglyme + (dimethyl or diethyl carbonate)}
  * 10.1016/j.jct.2003.11.007  Rivas et al. 2004,  JCT 36, 183-191       {dimethyl or diethyl carbonate + n-dodecane}
  * 10.1016/j.jct.2007.05.006  Rivas & Iglesias 2007, JCT 39, 1546-1556   {tetraglyme + (dimethyl or diethyl carbonate)}
These involve real battery-electrolyte solvents (DMC, DEC, glymes) rather than the ketone+diol set of G03/G04.
Parses each file generically (same per-element navigation as G03) into pure-component and mixture tables.
Outputs outputs/uer_v1_2/external/G10_<doi-safe>_PURE.csv/_MIXTURE.csv and G10_CARBONATE_SOURCES_SUMMARY.json
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from xml.etree import ElementTree as ET
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS; EXT = ROOT / "outputs/uer_v1_2/external"; RAW = WS / "08_evidence/uer_v1_2/external/raw"
NSU = "{http://www.iupac.org/namespaces/ThermoML}"
DOIS = ["10.1016/j.jct.2008.02.015", "10.1016/j.jct.2003.11.007", "10.1016/j.jct.2007.05.006"]
MOLAR_MASS = {}


def text_of(el):
    return (el.text or "").strip() if el is not None and el.text else None


def parse_file(path: Path):
    raw = path.read_bytes(); sha = hashlib.sha256(raw).hexdigest()
    root = ET.fromstring(raw)
    compounds = {}
    for c in root.findall(NSU + "Compound"):
        rn = c.find(NSU + "RegNum")
        if rn is None: continue
        reg = int(rn.find(NSU + "nOrgNum").text)
        compounds[reg] = {"reg": reg, "name": text_of(c.find(NSU + "sCommonName")), "formula": text_of(c.find(NSU + "sFormulaMolec")),
                          "inchikey": text_of(c.find(NSU + "sStandardInChIKey")), "inchi": text_of(c.find(NSU + "sStandardInChI"))}
    title = text_of(root.find(NSU + "Citation/" + NSU + "sTitle"))
    doi_el = root.find(NSU + "Citation/" + NSU + "sDOI")
    doi = text_of(doi_el)
    blocks = []
    for pd_ in root.findall(NSU + "PureOrMixtureData"):
        n_el = pd_.find(NSU + "nPureOrMixtureDataNumber")
        n = int(n_el.text) if n_el is not None else len(blocks) + 1
        regs = []
        for comp in pd_.findall(NSU + "Component"):
            rn = comp.find(NSU + "RegNum")
            if rn is not None and rn.find(NSU + "nOrgNum") is not None:
                regs.append(int(rn.find(NSU + "nOrgNum").text))
        prop = method = None
        for el in pd_.iter():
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
            v_el = con.find(NSU + "nConstraintValue")
            try: v = float(v_el.text)
            except Exception: v = None
            if ctype and "Temperature" in ctype: T = v
            if ctype and "Pressure" in ctype: P = v
        varlist = []
        for v in pd_.findall(NSU + "Variable"):
            vid = v.find(NSU + "VariableID")
            vtype = None; vreg = None; vno = None
            nvn = v.find(NSU + "nVarNumber")
            if nvn is not None and nvn.text: vno = int(nvn.text)
            if vid is not None:
                rn = vid.find(NSU + "RegNum")
                if rn is not None and rn.find(NSU + "nOrgNum") is not None:
                    vreg = int(rn.find(NSU + "nOrgNum").text)
                for el in vid.iter():
                    tag = el.tag.rsplit("}", 1)[-1]
                    if tag == "eComponentComposition": vtype = "ComponentComposition:" + (el.text or "").strip()
                    if tag == "eTemperature" and vtype is None: vtype = "Temperature"
            varlist.append({"type": vtype, "reg": vreg, "no": vno})
        vals = []
        for nv in pd_.findall(NSU + "NumValues"):
            xv = None; pv = None; unc = None; vd = {}
            for vv in nv.findall(NSU + "VariableValue"):
                nvn = vv.find(NSU + "nVarNumber")
                vv_el = vv.find(NSU + "nVarValue")
                if nvn is not None and vv_el is not None:
                    vd[int(nvn.text)] = float(vv_el.text)
            # x = the composition variable's value (the variable carrying eComponentComposition), whatever its number
            comp_vnos = [v.get("no") for v in varlist if v["type"] and "ComponentComposition" in v["type"]]
            if comp_vnos and comp_vnos[0] in vd: xv = vd[comp_vnos[0]]
            elif 1 in vd: xv = vd[1]
            # T = the temperature variable's value if present (per row!), else the constraint T
            t_vnos = [v.get("no") for v in varlist if v["type"] == "Temperature"]
            T_row = vd[t_vnos[0]] if (t_vnos and t_vnos[0] in vd) else T
            for pvv in nv.findall(NSU + "PropertyValue"):
                pv_el = pvv.find(NSU + "nPropValue")
                if pv_el is not None: pv = float(pv_el.text)
                u = pvv.find(NSU + "CombinedUncertainty")
                if u is not None and u.find(NSU + "nCombExpandUncertValue") is not None:
                    try: unc = float(u.find(NSU + "nCombExpandUncertValue").text)
                    except Exception: unc = None
            vals.append((xv, pv, unc, T_row))
        blocks.append({"n": n, "regs": regs, "prop": prop, "method": method, "T": T, "P": P, "vars": varlist, "vals": vals})
    return {"raw": raw, "sha": sha, "compounds": compounds, "title": title, "doi": doi, "blocks": blocks}


def tidy(parsed, doi):
    comps = parsed["compounds"]
    pure_rows = []; mix_rows = []
    for b in parsed["blocks"]:
        if len(b["regs"]) == 1:
            reg = b["regs"][0]
            for (xv, pv, unc, trow) in b["vals"]:
                pure_rows.append({"reg": reg, "name": comps.get(reg, {}).get("name"), "formula": comps.get(reg, {}).get("formula"),
                                  "inchikey": comps.get(reg, {}).get("inchikey"), "property": b["prop"], "value": pv, "expanded_uncertainty": unc,
                                  "temperature_K": trow, "pressure_kPa": b["P"], "method": b["method"], "source": doi})
        elif len(b["regs"]) == 2:
            xreg = None
            for v in b["vars"]:
                if v["type"] and "ComponentComposition" in v["type"]: xreg = v["reg"]
            for (xv, pv, unc, trow) in b["vals"]:
                mix_rows.append({"block": b["n"], "reg_a": b["regs"][0], "reg_b": b["regs"][1], "x_reg": xreg, "x": xv, "property": b["prop"],
                                 "value": pv, "expanded_uncertainty": unc, "temperature_K": trow, "pressure_kPa": b["P"], "method": b["method"], "source": doi})
    return pd.DataFrame(pure_rows), pd.DataFrame(mix_rows)


summary = {"schema": "uer.v1_2.g10_carbonate_sources/1.0", "generated_at": rg.now_iso(), "sources": [], "new_core_hours": 0.0}
all_pure = []; all_mix = []
for doi in DOIS:
    fn = RAW / (doi.replace("/", "_") + ".xml")
    p = parse_file(fn)
    safe = doi.replace("/", "_")
    pure_df, mix_df = tidy(p, doi)
    pure_df.to_csv(EXT / f"G10_{safe}_PURE.csv", index=False)
    mix_df.to_csv(EXT / f"G10_{safe}_MIXTURE.csv", index=False)
    all_pure.append(pure_df); all_mix.append(mix_df)
    comp_list = [{"reg": c["reg"], "name": c["name"], "formula": c["formula"], "inchikey": c["inchikey"]} for c in p["compounds"].values()]
    props = mix_df.property.value_counts().to_dict() if len(mix_df) else {}
    pure_props = pure_df.property.value_counts().to_dict() if len(pure_df) else {}
    summary["sources"].append({"doi": doi, "raw_bytes": len(p["raw"]), "raw_sha256": p["sha"], "title": p["title"], "compounds": comp_list,
                               "n_blocks": len(p["blocks"]), "n_mixture_rows": int(len(mix_df)), "n_pure_rows": int(len(pure_df)),
                               "mixture_property_counts": props, "pure_property_counts": pure_props})
    print("==", doi, "|", (p["title"] or "")[:70])
    print("   compounds:", [(c["reg"], c["name"], c["formula"]) for c in p["compounds"].values()])
    print("   mix props:", props, "| pure props:", pure_props, "| rows:", len(mix_df), len(pure_df))
pure_all = pd.concat(all_pure, ignore_index=True) if all_pure else pd.DataFrame()
mix_all = pd.concat(all_mix, ignore_index=True) if all_mix else pd.DataFrame()
pure_all.to_csv(EXT / "G10_CARBONATE_PURE_ALL.csv", index=False)
mix_all.to_csv(EXT / "G10_CARBONATE_MIXTURE_ALL.csv", index=False)
# which unique solvents and pairs
if len(mix_all):
    pairs = mix_all.groupby(["source", "reg_a", "reg_b"]).property.value_counts().unstack(fill_value=0).reset_index()
    summary["pairs"] = pairs.astype(str).to_dict("records")
summary["n_sources"] = len(summary["sources"])
summary["n_mixture_rows_total"] = int(len(mix_all)); summary["n_pure_rows_total"] = int(len(pure_all))
(EXT / "G10_CARBONATE_SOURCES_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("TOTAL mixture rows", len(mix_all), "pure rows", len(pure_all))
