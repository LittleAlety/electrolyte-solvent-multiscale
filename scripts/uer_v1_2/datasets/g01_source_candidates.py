# -*- coding: utf-8 -*-
"""G01 (first step): record candidate external data sources found by a web search on 2026-12-26.
IMPORTANT: these are SEARCH CANDIDATES only - none has been downloaded, parsed, licence-checked or frozen yet.
Snippet values are NOT registered as data. Zero new compute."""
from __future__ import annotations
import csv, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/external"
OUT.mkdir(parents=True, exist_ok=True)
C = [
 ("G01-C01", "NIST ThermoML XML (TRC)", "Relative permittivity of a binary liquid mixture vs mole fraction at 303.15 K and 313.15 K (search snippet shows x2 and eps_r values with uncertainties)", "https://trc.nist.gov/ThermoML/10.1021/je9002515.xml", "10.1021/je9002515", "303.15;313.15", "mole fraction", "static relative permittivity", "candidate_unverified", "HIGH", "NIST ThermoML is a primary evaluated source; must check which solvent pair and whether it overlaps design06 DOIs"),
 ("G01-C02", "NIST ThermoML XML (TRC)", "Relative permittivity of a binary liquid mixture vs mole fraction at 298.2 K and 308.2 K (search snippet)", "https://trc.nist.gov/ThermoML/10.1016/j.jct.2011.07.021.xml", "10.1016/j.jct.2011.07.021", "298.2;308.2", "mole fraction", "static relative permittivity", "candidate_unverified", "HIGH", "check identity of the two components and design06 overlap"),
 ("G01-C03", "ThermoML Converter dataset view (UNF TRC)", "Dataset 097187: relative permittivity vs mole fraction at T=298.2 K, P=101.325 kPa, f=0.1 MHz with uncertainties", "https://www.stuchalk.domains.unf.edu/trc/datasets/view/097187", "unknown (view id 097187)", "298.2", "mole fraction", "static relative permittivity", "candidate_unverified", "MEDIUM", "converter view of a ThermoML file; locate the underlying DOI/XML before use"),
 ("G01-C04", "ThermoML Converter dataset view (UNF TRC)", "Dataset 116911: relative permittivity vs mole fraction at T=298.15 K, P=101.3 kPa, f=0.01 MHz with uncertainties", "https://www.trc.stuchalk.domains.unf.edu/datasets/view/116911", "unknown (view id 116911)", "298.15", "mole fraction", "static relative permittivity", "candidate_unverified", "MEDIUM", "locate underlying DOI/XML before use"),
 ("G01-C05", "Figshare supplementary (via NIAID Data Discovery Portal record)", "Prediction of Dielectric Constants of Binary Solvents at Various Temperatures - supplementary dataset (Jouyban-Acree + Abraham model training data; compiled literature)", "https://data-staging.niaid.nih.gov/resources?id=figshare_2731678", "10.1021/je1000632.s001", "various", "mole fraction", "static relative permittivity (compilation)", "candidate_unverified", "LOW-MEDIUM", "likely a COMPILATION -> not an independent source; use only after provenance/overlap audit"),
 ("G01-C06", "ACS J. Chem. Eng. Data article", "Systematic study of physicochemical and excess properties of binary systems of cyclic ketones and alkanediols (C2-C5) - permittivity, refractive index etc. reported in abstract", "https://pubs.acs.org/jceaax/article-abstract/65/4/1886/1468980/", "10.1021/acs.jced.9b01100", "not extracted", "mole fraction", "permittivity / excess properties", "candidate_unverified", "MEDIUM", "paywalled; check open supplementary availability and licence"),
 ("G01-C07", "RepOD (ICM Poland) dataset", "Pre-critical and giant post-freezing/pre-melting dielectric effects in a binary mixture of limited miscibility (nitrobenzene-decane)", "https://repod.icm.edu.pl/dataset.xhtml?persistentId=doi:10.18150/VVFAEP", "10.18150/VVFAEP", "not extracted", "not extracted", "real part of dielectric permittivity (critical mixture)", "candidate_unverified", "LOW", "limited-miscibility critical mixture: likely outside the homogeneous-liquid applicability domain of mixing rules"),
 ("G01-C08", "Zenodo dataset", "Dielectric measurements of binary mixtures (water + Triton X-100 / NaCl / sodium deoxycholate / N-lauroylsarcosine) and tissue-mimicking phantoms", "https://zenodo.org/records/24820249", "unknown", "not extracted", "not extracted", "dielectric measurements (frequency dependent, phantom context)", "candidate_unverified", "LOW", "surfactant/phantom systems, not electrolyte solvents; probably out of scope"),
 ("G01-C09", "Zenodo dataset", "Dielectric measurements of NaCl/water ice mixtures", "https://zenodo.org/records/22299143", "unknown", "not extracted", "not extracted", "complex permittivity of doped ice", "candidate_unverified", "NOT_RELEVANT", "solid ice mixtures; out of scope for liquid electrolyte solvents"),
 ("G01-C10", "EPFL infoscience dataset", "Recipes and permittivity measurements for tissue phantoms and cell-culture salt solutions", "https://infoscience.epfl.ch/entities/product/bb2c36b4-5574-4013-8108-68cdb6033bf3", "unknown", "9;21;37", "recipes", "permittivity (salt solutions/phantoms)", "candidate_unverified", "NOT_RELEVANT", "salt solutions/phantoms, not binary solvent mixtures"),
]
fields = ["candidate_id", "source_type", "description_from_search", "url", "doi_or_id", "temperature_K", "composition_variable", "property", "status", "priority", "next_step"]
with open(OUT / "G01_SOURCE_CANDIDATES.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(fields)
    for c in C:
        w.writerow([c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8], c[9], c[10]])
summary = {"schema": "uer.v1_2.g01_source_candidates/1.0", "generated_at": rg.now_iso(), "search_date": "2026-12-26", "n_candidates": len(C),
           "status_all": "candidate_unverified - NO data downloaded, parsed, licence-checked or frozen",
           "priority_counts": {p: sum(1 for c in C if c[9] == p) for p in sorted({c[9] for c in C})},
           "candidates_for_first_retrieval": ["G01-C01", "G01-C02", "G01-C03", "G01-C04"],
           "independence_rule": "A candidate counts as independent only after: (a) the DOI is not among the 37 design06 DOIs or BR02 DOI, (b) the underlying measurements are not a secondary compilation of design06 sources, (c) licence permits reuse, (d) data are parsed to a frozen file with sha256 and unit/composition checks.",
           "new_core_hours": 0.0}
(OUT / "G01_SOURCE_CANDIDATES.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("G01 candidates", len(C), summary["priority_counts"])
