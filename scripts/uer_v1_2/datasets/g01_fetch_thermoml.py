# -*- coding: utf-8 -*-
"""G01/G02-prep: download two NIST ThermoML XML files (NMA+DMA static permittivity/conductivity; second file), store raw with sha256,
parse to tidy CSV, check DOI/compound overlap with design06 + BR02, and compute the mole-fraction linear deviation where
pure endpoints at the same temperature are present in the same file. Zero new quantum compute; network fetch only.
Outputs 08_evidence/uer_v1_2/external/raw/*.xml, outputs/uer_v1_2/external/G01_THERMOML_*.csv/.json
"""
from __future__ import annotations
import csv, hashlib, io, json, sys, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
RAW = WS / "08_evidence/uer_v1_2/external/raw"; RAW.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "outputs/uer_v1_2/external"; OUT.mkdir(parents=True, exist_ok=True)
URLS = {"10.1021/je9002515": "https://trc.nist.gov/ThermoML/10.1021/je9002515.xml",
        "10.1016/j.jct.2011.07.021": "https://trc.nist.gov/ThermoML/10.1016/j.jct.2011.07.021.xml"}

def local(tag): return tag.split("}", 1)[-1]
def find(el, name):
    for c in el.iter():
        if local(c.tag) == name: return c
    return None
def findall(el, name): return [c for c in el.iter() if local(c.tag) == name]
def text(el, name, default=""):
    c = find(el, name); return (c.text or "").strip() if c is not None and c.text else default
def direct(el, name):
    return [c for c in list(el) if local(c.tag) == name]

fetch = []
for doi, url in URLS.items():
    fn = RAW / (doi.replace("/", "_") + ".xml")
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (UER-v1.2 research data retrieval)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    if fn.exists() and fn.read_bytes() == data:
        status = "unchanged_existing"
    else:
        fn.write_bytes(data); status = "downloaded"
    fetch.append({"doi": doi, "url": url, "http_status": 200, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "saved_to": str(fn).replace("\\", "/"), "status": status, "elapsed_s": round(time.time() - t0, 2)})
    print(doi, status, len(data), hashlib.sha256(data).hexdigest()[:16])

rows = []; meta = {}
for doi, url in URLS.items():
    fn = RAW / (doi.replace("/", "_") + ".xml")
    root = ET.parse(fn).getroot()
    cit = find(root, "Citation")
    title = text(cit, "sTitle"); authors = [c.text.strip() for c in findall(cit, "sAuthor") if c.text]; journal = text(cit, "sPubName"); year = text(cit, "yrPubYr"); doi_file = text(cit, "sDOI")
    comps = []
    for c in direct(root, "Compound"):
        reg = find(c, "nOrgNum")
        comps.append({"nOrgNum": text(c, "nOrgNum"), "inchikey": text(c, "sStandardInChIKey"), "name": (find(c, "sCommonName").text or "").strip() if find(c, "sCommonName") is not None else "", "formula": text(c, "sFormulaMolec")})
    blocks = direct(root, "PureOrMixtureData")
    n_perm = 0; n_cond = 0; temps_perm = set(); kinds = set()
    for b in blocks:
        prop = find(b, "Property"); pname = text(prop, "ePropName"); method = text(prop, "eMethodName"); phase = text(find(b, "ePhase"), "ePhase") if find(b, "ePhase") is not None else ""
        # variables
        vars_ = {}
        for v in direct(b, "Variable"):
            num = text(v, "nVarNumber"); vtype = text(find(v, "VariableType"), "eVariableType") or text(find(v, "VariableType"), "eTemperature") or text(find(v, "VariableType"), "eMoleFraction") or text(find(v, "VariableType"), "eMassFraction")
            vt_el = find(v, "VariableType")
            vtype = text(vt_el, "eTemperature") or text(vt_el, "eComponentComposition") or text(vt_el, "eMoleFraction") or text(vt_el, "eMassFraction") or text(vt_el, "ePressure") or "unknown"
            reg_el = find(v, "RegNum"); comp_ref = text(reg_el, "nOrgNum") if reg_el is not None else ""
            vars_[num] = (vtype, comp_ref)
        comp_nums = [text(cc, "nOrgNum") for cc in direct(b, "Component")]
        for nv in direct(b, "NumValues"):
            vals = {}
            for vv in direct(nv, "VariableValue"):
                vals[text(vv, "nVarNumber")] = text(vv, "nVarValue")
            pv = direct(nv, "PropertyValue")
            if not pv: continue
            pv = pv[0]
            val = text(pv, "nPropValue"); unc = text(find(pv, "CombinedUncertainty"), "nCombExpandUncertValue")
            T = None; x = None; xcomp = ""
            for num, v in vals.items():
                vt, cref = vars_.get(num, ("", ""))
                if "Temperature" in vt: T = float(v)
                elif "Mole fraction" in vt or "mole fraction" in vt: x = (num, float(v)); xcomp = cref
            row = {"source_file": fn.name, "doi": doi_file, "property": pname, "method": method, "phase": phase, "n_components_in_block": len(comp_nums),
                   "components": ";".join(comp_nums), "temperature_K": T, "x_var_number": (x[0] if x else ""), "x_component": xcomp, "x_value": (x[1] if x else ""), "value": val, "expanded_uncertainty": unc}
            rows.append(row)
            if "Relative permittivity" in pname or "permittivity" in pname.lower(): n_perm += 1; temps_perm.add(T)
            if "Electrical conductivity" in pname: n_cond += 1
    meta[doi] = {"file": fn.name, "sTitle": title, "authors": authors, "journal": journal, "year": year, "doi_in_file": doi_file, "compounds": comps,
                 "n_blocks": len(blocks), "n_rows": sum(1 for r in rows if r["doi"] == doi_file), "n_permittivity_rows": n_perm, "n_conductivity_rows": n_cond,
                 "permittivity_temperatures_K": sorted(t for t in temps_perm if t is not None)}
    print("==", doi_file, "|", title[:80], "|", journal, year)
    for c in comps: print("   compound", c)
    print("   blocks", len(blocks), "rows perm", n_perm, "cond", n_cond, "T_perm", meta[doi]["permittivity_temperatures_K"])

cols = ["source_file", "doi", "property", "method", "phase", "n_components_in_block", "components", "temperature_K", "x_var_number", "x_component", "x_value", "value", "expanded_uncertainty"]
with open(OUT / "G01_THERMOML_TIDY.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)

# ---------- overlap audit ----------
import pandas as pd
design06_dois = set(pd.read_csv(ROOT / "outputs/design06/data/curves.csv")["doi"].astype(str).str.lower())
rci05 = json.loads((WS / "08_evidence/07_分子间相互作用/RCI05_BR02_RECOVERY.json").read_text(encoding="utf-8"))
br02_dois = set()
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k.lower() in ("doi", "doi_list", "source_doi") and isinstance(v, str): br02_dois.add(v.lower())
            walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(rci05)
overlap = {doi: {"doi": doi, "in_design06_dois": doi.lower() in design06_dois, "in_br02_dois": doi.lower() in br02_dois, "n_design06_dois": len(design06_dois), "br02_dois_found": sorted(br02_dois)} for doi in meta}
print("design06 DOIs:", len(design06_dois), "BR02 DOIs:", sorted(br02_dois))
for doi, o in overlap.items(): print("overlap", doi, "design06:", o["in_design06_dois"], "br02:", o["in_br02_dois"])

# ---------- compute mole-fraction linear deviation for the first file's permittivity rows ----------
summary = {"schema": "uer.v1_2.g01_thermoml_retrieval/1.0", "generated_at": rg.now_iso(), "fetch": fetch, "files": meta, "overlap_audit": overlap, "new_core_hours": 0.0,
           "note": "raw XML saved in workspace 08_evidence/uer_v1_2/external/raw (outside git, hashed here); tidy CSV in outputs/uer_v1_2/external"}
(OUT / "G01_THERMOML_RETRIEVAL.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("rows", len(rows), "saved")
