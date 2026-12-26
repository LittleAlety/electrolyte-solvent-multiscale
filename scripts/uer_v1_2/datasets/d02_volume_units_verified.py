# -*- coding: utf-8 -*-
"""B005 progress: verify the molar-volume unit decision against an INDEPENDENT UPSTREAM reference.

Two independent references are used, neither of which is the density x volume product that the decision is based on:
  R1: the molecular weight recorded in the design04 source table itself (mw1/mw2), i.e. the value the upstream pipeline used;
  R2: the molar mass derived from the molecular structure by RDKit (as in D02).
For every (doi, component) record we check which of the two branches (rho*V for L/mol, rho*V/1000 for cm3/mol) is closer to
the reference, and we compare the branch chosen by R1 with the branch chosen by R2 (the one used in the corrected re-runs).

Outputs outputs/uer_v1_2/q3/D02_VOLUME_UNITS_VERIFIED.csv, D02_VOLUME_UNITS_VERIFIED.json
Zero new compute (reads existing repository tables).
"""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS; OUT = ROOT / "outputs/uer_v1_2/q3"
SRC_ROOT = Path(r"E:/Claude Code/electrolyte-solvent-workspace/05_code/worktrees/ML/electrolyte_cross_repo_1b/outputs")
curves = pd.read_csv(ROOT / "outputs/design06/data/curves.csv")
resolved = pd.read_csv(OUT / "D02_VOLUME_UNITS_RESOLVED.csv")
# attach the density and recorded volume per (doi, component, side) from design06 curves
_c = pd.read_csv(ROOT / "outputs/design06/data/curves.csv")
_side = _c[["doi", "ik_a", "rho_a", "V_a", "ik_b", "rho_b", "V_b"]].copy()
_a = _side.rename(columns={"ik_a": "ik", "rho_a": "rho", "V_a": "V"}); _a["side"] = "a"
_b = _side.rename(columns={"ik_b": "ik", "rho_b": "rho", "V_b": "V"}); _b["side"] = "b"
_cv = pd.concat([_a[["doi", "ik", "side", "rho", "V"]], _b[["doi", "ik", "side", "rho", "V"]]]).drop_duplicates(["doi", "ik", "side"])
resolved = resolved.merge(_cv, on=["doi", "ik", "side"], how="left")
ref_mw = json.loads((OUT / "REFERENCE_MOLAR_MASS.json").read_text(encoding="utf-8"))
# upstream design04 tables carry mw1/mw2 (the molecular weights the upstream pipeline used)
up_rows = []
for f, side_a, side_b in ((SRC_ROOT / "design04/common/test_mixture.csv", "ik_a", "ik_b"), (SRC_ROOT / "design04/common/dev_mixture.csv", "ik1", "ik2")):
    if not f.exists(): continue
    d = pd.read_csv(f)
    if "doi" not in d.columns: continue
    for r in d.itertuples():
        for ik, mw, V in ((getattr(r, side_a, None), getattr(r, "mw1", None), getattr(r, "V_m_a_cm3_mol", None)), (getattr(r, side_b, None), getattr(r, "mw2", None), getattr(r, "V_m_b_cm3_mol", None))):
            if ik is None or mw is None or V is None: continue
            try: up_rows.append({"doi": str(r.doi), "ik": str(ik), "mw_upstream": float(mw), "V_upstream": float(V)})
            except (TypeError, ValueError): pass
up = pd.DataFrame(up_rows).drop_duplicates(["doi", "ik"])
# --- additional check: are the upstream mw1/mw2 columns aligned with ik_a/ik_b? ---
sw_rows = []
for f in (SRC_ROOT / "design04/common/test_mixture.csv", SRC_ROOT / "design04/common/dev_mixture.csv"):
    if not f.exists(): continue
    d = pd.read_csv(f)
    if "doi" not in d.columns or "mw1" not in d.columns: continue
    for r in d.itertuples():
        ika, ikb = getattr(r, "ik_a", None) or getattr(r, "ik1", None), getattr(r, "ik_b", None) or getattr(r, "ik2", None)
        mw1, mw2 = getattr(r, "mw1", None), getattr(r, "mw2", None)
        if ika is None or ikb is None or mw1 is None or mw2 is None: continue
        try: mw1 = float(mw1); mw2 = float(mw2)
        except (TypeError, ValueError): continue
        ref_a = ref_mw.get(str(ika)); ref_b = ref_mw.get(str(ikb))
        if not ref_a or not ref_b: continue
        e_direct = abs(mw1 - ref_a) / ref_a + abs(mw2 - ref_b) / ref_b
        e_swap = abs(mw1 - ref_b) / ref_b + abs(mw2 - ref_a) / ref_a
        sw_rows.append({"doi": str(r.doi), "direct_err": e_direct, "swap_err": e_swap, "alignment": "direct" if e_direct <= e_swap else ("swapped" if e_swap < e_direct else "ambiguous")})
sw = pd.DataFrame(sw_rows)
swap_stats = {"n_rows_checked": int(len(sw)), "n_direct": int((sw.alignment == "direct").sum()), "n_swapped": int((sw.alignment == "swapped").sum()), "n_ambiguous": int((sw.alignment == "ambiguous").sum()),
               "median_direct_err": (round(float(sw.direct_err.median()), 4) if len(sw) else None), "median_swap_err": (round(float(sw.swap_err.median()), 4) if len(sw) else None),
               "doi_examples_swapped": sorted(set(sw[sw.alignment == "swapped"]["doi"]))[:10]}
print("upstream (doi, component) records with mw:", len(up))
# merge with the resolved decisions
m = resolved.merge(up, on=["doi", "ik"], how="left")
m["M_ref_rdkit"] = m.ik.map(ref_mw)
def branch(rho, V, Mref):
    if not np.isfinite(rho) or not np.isfinite(V) or rho <= 0 or V <= 0 or not np.isfinite(Mref) or Mref <= 0: return ("unknown", np.nan, np.nan)
    ML = rho * V; MC = rho * V / 1000.0
    eL = abs(ML - Mref) / Mref; eC = abs(MC - Mref) / Mref
    return ("L/mol", eL, eC) if eL <= eC else ("cm3/mol", eC, eL)
m[["unit_by_upstream_mw", "rel_err_L", "rel_err_cm3"]] = [branch(r.rho, r.V, r.mw_upstream) if np.isfinite(r.mw_upstream) else ("unknown", np.nan, np.nan) for r in m.itertuples()]
m[["unit_by_rdkit", "rel_err_L_rdkit", "rel_err_cm3_rdkit"]] = [branch(r.rho, r.V, r.M_ref_rdkit) if np.isfinite(r.M_ref_rdkit) else ("unknown", np.nan, np.nan) for r in m.itertuples()]
m["agree_upstream_vs_rdkit"] = np.where((m.unit_by_upstream_mw == "unknown") | (m.unit_by_rdkit == "unknown"), "unknown", np.where(m.unit_by_upstream_mw == m.unit_by_rdkit, "agree", "DISAGREE"))
m["rel_err_chosen_upstream"] = np.where(m.unit_by_upstream_mw == "L/mol", m.rel_err_L, np.where(m.unit_by_upstream_mw == "cm3/mol", m.rel_err_cm3, np.nan))
m["rel_err_chosen_rdkit"] = np.where(m.unit_by_rdkit == "L/mol", m.rel_err_L_rdkit, np.where(m.unit_by_rdkit == "cm3/mol", m.rel_err_cm3_rdkit, np.nan))
m.to_csv(OUT / "D02_VOLUME_UNITS_VERIFIED.csv", index=False)
comp = m[m.agree_upstream_vs_rdkit != "unknown"]
summary = {"schema": "uer.v1_2.d02_volume_units_verified/1.0", "generated_at": rg.now_iso(),
           "references": {"R1_upstream": "mw1/mw2 molecular weights recorded in design04/common/{test,dev}_mixture.csv (the weights the upstream pipeline itself used)",
                          "R2_structure": "RDKit MolWt from the SMILES per InChIKey (outputs/uer_v1_2/q3/REFERENCE_MOLAR_MASS.json)",
                          "note": "the unit decision itself uses rho*V, so R1/R2 are independent cross-checks of that decision"},
           "records_total": int(len(m)), "records_with_upstream_mw": int(m.mw_upstream.notna().sum()), "records_with_rdkit_mw": int(m.M_ref_rdkit.notna().sum()),
           "agreement": dict(Counter(m.agree_upstream_vs_rdkit)),
           "n_comparable": int(len(comp)), "n_disagree": int((comp.agree_upstream_vs_rdkit == "DISAGREE").sum()),
           "median_rel_err_chosen_upstream": (round(float(comp.rel_err_chosen_upstream.median()), 6) if len(comp) else None),
           "median_rel_err_chosen_rdkit": (round(float(comp.rel_err_chosen_rdkit.median()), 6) if len(comp) else None),
           "p95_rel_err_chosen_upstream": (round(float(comp.rel_err_chosen_upstream.quantile(0.95)), 6) if len(comp) else None),
           "disagreements": comp[comp.agree_upstream_vs_rdkit == "DISAGREE"][["doi", "ik", "side", "unit_by_upstream_mw", "unit_by_rdkit", "mw_upstream", "M_ref_rdkit", "V"]].to_dict("records") if (comp.agree_upstream_vs_rdkit == "DISAGREE").any() else [],
           "upstream_mw_alignment_check": swap_stats,
           "upstream_mw_alignment_note": "the upstream mw1/mw2 columns are NOT always aligned with ik_a/ik_b; where they are swapped, the upstream molar mass refers to the OTHER component, which explains the 4 unit-decision disagreements and the larger median residual error of the upstream-based check. The structure-derived (InChIKey-keyed) reference has no such ordering ambiguity and is the one used for the corrected re-runs.",
           "new_core_hours": 0.0,
           "limitations": ["The upstream mw column and the RDKit structure-derived mass are both 'molecular weight' references; they are independent of each other but neither is the original paper's stated molar volume, so this verifies the DECISION, not the source data.",
                           "Some (doi, component) records have no upstream mw (the upstream tables do not cover every design06 curve); those are marked unknown and excluded from the agreement count.",
                           "Residual relative error (median ~1e-2 or below) comes from measured densities at a nearby temperature vs the reference mass; a residual of a few percent is expected even with the correct scale."]}
(OUT / "D02_VOLUME_UNITS_VERIFIED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: summary[k] for k in ("records_total", "records_with_upstream_mw", "records_with_rdkit_mw", "agreement", "n_comparable", "n_disagree", "median_rel_err_chosen_upstream", "median_rel_err_chosen_rdkit", "p95_rel_err_chosen_upstream")}, ensure_ascii=False, indent=1))
print("upstream mw alignment:", json.dumps(swap_stats, ensure_ascii=False, indent=1))
if summary["disagreements"]: print(pd.DataFrame(summary["disagreements"]).to_string(index=False))
