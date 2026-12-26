# -*- coding: utf-8 -*-
"""G01 analysis: from the parsed ThermoML tidy table compute, for each binary system with pure endpoints at the same T,
the mole-fraction linear deviation dev = eps_mix - [(1-x2) eps1 + x2 eps2] and summarize.
Also cross-check the second file (DOI already in design06) against design06 points for the same pair/T/x.
Outputs outputs/uer_v1_2/external/G01_THERMOML_DEVIATIONS.csv + G01_THERMOML_ANALYSIS.json. Zero new compute."""
from __future__ import annotations
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/external"
df = pd.read_csv(OUT / "G01_THERMOML_TIDY.csv")
ret = json.loads((OUT / "G01_THERMOML_RETRIEVAL.json").read_text(encoding="utf-8"))
perm = df[df["property"].str.contains("ermittivity", case=False, na=False)].copy()
rows = []; systems = {}
for doi, g in perm.groupby("doi"):
    comps = ret["files"][doi]["compounds"]
    # pure endpoints: blocks with one component
    pure = {}
    for cnum in ("1", "2", "3"):
        gg = g[(g["n_components_in_block"] == 1) & (g["components"].astype(str) == cnum)]
        if len(gg): pure[cnum] = {round(float(r.temperature_K), 2): float(r.value) for r in gg.itertuples() if pd.notna(r.temperature_K)}
    # binary mixture blocks: 2 components
    mix = g[g["n_components_in_block"] == 2].copy()
    for cpair, gm in mix.groupby("components"):
        nums = str(cpair).split(";")
        c1, c2 = nums[0], nums[1]
        if c1 not in pure or c2 not in pure: continue
        name1 = next((c["name"] for c in comps if c["nOrgNum"] == c1), c1); name2 = next((c["name"] for c in comps if c["nOrgNum"] == c2), c2)
        Tlist = sorted(set(round(float(t), 2) for t in gm["temperature_K"].dropna()))
        devs = []
        for r in gm.itertuples():
            if pd.isna(r.temperature_K) or pd.isna(r.x_value): continue
            T = round(float(r.temperature_K), 2); xv = float(r.x_value); eps = float(r.value)
            xc = (str(int(float(r.x_component))) if not pd.isna(r.x_component) else c1)
            xother = c2 if xc == c1 else c1
            if T not in pure[c1] or T not in pure[c2]: continue
            dev = eps - (xv * pure[xc][T] + (1 - xv) * pure[xother][T])
            devs.append(dev)
            rows.append({"doi": doi, "component_1": name1, "component_2": name2, "temperature_K": T, "x_component": xc, "x_mole_fraction": xv, "eps_measured": eps,
                         "eps_pure_xcomp_same_T": pure[xc][T], "eps_pure_other_same_T": pure[xother][T], "dev_mole_fraction_linear": round(dev, 5),
                         "is_interior": bool(0 < xv < 1)})
        interior = []
        for r in gm.itertuples():
            if pd.isna(r.temperature_K) or pd.isna(r.x_value): continue
            T = round(float(r.temperature_K), 2); xv = float(r.x_value)
            if T not in pure[c1] or T not in pure[c2]: continue
            if 0 < xv < 1:
                xc = (str(int(float(r.x_component))) if not pd.isna(r.x_component) else c1)
                xother = c2 if xc == c1 else c1
                interior.append(float(r.value) - (xv * pure[xc][T] + (1 - xv) * pure[xother][T]))
        systems[f"{doi}|{name1}+{name2}"] = {"doi": doi, "system": f"{name1} + {name2}", "inchikeys": [next((c["inchikey"] for c in comps if c["nOrgNum"] == c1), ""), next((c["inchikey"] for c in comps if c["nOrgNum"] == c2), "")],
                                             "n_temperatures": len(Tlist), "temperatures_K": Tlist, "n_points_total": int(len(gm)), "n_interior_points": len(interior),
                                             "mean_dev": (round(sum(interior) / len(interior), 4) if interior else None), "mad": (round(sum(abs(d) for d in interior) / len(interior), 4) if interior else None),
                                             "min_dev": (round(min(interior), 4) if interior else None), "max_dev": (round(max(interior), 4) if interior else None),
                                             "all_dev_negative": (bool(all(d < 0 for d in interior)) if interior else None)}
out = pd.DataFrame(rows)
out.to_csv(OUT / "G01_THERMOML_DEVIATIONS.csv", index=False)

# cross-check file 2 against design06 points for the same pair
pts = pd.read_csv(ROOT / "outputs/design06/data/points.csv.gz")
checks = []
for key, s in systems.items():
    k1, k2 = s["inchikeys"]
    if not k1 or not k2: continue
    for pk in (f"{k1}|{k2}", f"{k2}|{k1}"):
        sub = pts[pts["pair_key"] == pk]
        if len(sub) == 0: continue
        m = out[(out["doi"] == s["doi"]) & (out["component_1"] + "|" + out["component_2"]).notna()]
        mm = m[(m["component_1"] == s["system"].split(" + ")[0])]
        matched = 0; maxdiff = 0.0
        for r in mm.itertuples():
            cand = sub[(sub["T"].round(2) == round(r.temperature_K, 2)) & (sub["x"].round(4) == round(r.x_mole_fraction, 4))]
            if len(cand):
                matched += 1
                maxdiff = max(maxdiff, abs(float(cand.iloc[0]["eps_meas"]) - float(r.eps_measured)))
        checks.append({"system": s["system"], "doi": s["doi"], "design06_pair_key": pk, "design06_points_for_pair": int(len(sub)), "matched_T_x_points": matched, "max_abs_eps_diff": round(maxdiff, 5)})
summary = {"schema": "uer.v1_2.g01_thermoml_analysis/1.0", "generated_at": rg.now_iso(), "systems": systems, "design06_crosscheck": checks, "n_deviation_rows": len(out), "new_core_hours": 0.0,
           "independence_verdict": {"10.1021/je9002515": "NEW relative to design06 (DOI not among the 37 design06 DOIs nor BR02 DOI): N-methylacetamide + N,N-dimethylacetamide, static permittivity and conductivity 303.15-393.15 K; NOT frozen as an analysis dataset yet - needs licence/unit/composition review",
                                    "10.1016/j.jct.2011.07.021": "ALREADY in design06 -> NOT independent; used only as a parsing/cross-check"},
           "new_core_hours_note": "network fetch + parsing only; no quantum chemistry"}
(OUT / "G01_THERMOML_ANALYSIS.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for k, s in systems.items():
    print(k, "| T", s["temperatures_K"], "| interior", s["n_interior_points"], "| mean", s["mean_dev"], "| MAD", s["mad"], "| range", s["min_dev"], s["max_dev"], "| all neg", s["all_dev_negative"])
print("crosscheck:", checks)
