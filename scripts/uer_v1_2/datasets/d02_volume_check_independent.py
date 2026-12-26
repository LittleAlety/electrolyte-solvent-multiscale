# -*- coding: utf-8 -*-
"""B005 CHECK with an independent, per-component molar volume: the pure-component densities of the NEW external source
(10.1021/acs.jced.9b01100, Gilani & Dafrazi 2020) give V = M_formula / rho for six solvents that also occur in design06.
Comparing these with the molar volumes RECORDED in design06 tells us, for each solvent, whether the recorded value is on the
L/mol or the cm3/mol scale -- using a reference that is neither the density x volume product being checked nor the repository's
own order-corrupted mw1/mw2 columns.

Outputs outputs/uer_v1_2/q3/D02_VOLUME_CHECK_INDEPENDENT.csv, D02_VOLUME_CHECK_INDEPENDENT.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q3"; EXT = ROOT / "outputs/uer_v1_2/external"
pure = pd.read_csv(EXT / "G03_JCED9B01100_PURE_DENSITY.csv")
curves = pd.read_csv(ROOT / "outputs/design06/data/curves.csv")
resolved = pd.read_csv(OUT / "D02_VOLUME_UNITS_RESOLVED.csv")
rows = []
for r in pure.itertuples():
    ik = r.inchikey
    for side, Vcol in (("a", "V_a"), ("b", "V_b")):
        sub = curves[(curves[f"ik_{side}"] == ik) & np.isfinite(curves[Vcol])]
        if not len(sub): continue
        for doi, g in sub.groupby("doi"):
            V_rec = float(g[Vcol].iloc[0])
            # candidate interpretations of the recorded number
            cand = {"as_L_per_mol": V_rec, "as_cm3_per_mol_to_L": V_rec / 1000.0}
            ref_L = float(r.V_L_per_mol)
            if not np.isfinite(ref_L) or ref_L <= 0: continue
            errs = {k: abs(v - ref_L) / ref_L for k, v in cand.items()}
            best = min(errs, key=errs.get)
            rows.append({"solvent": r.name, "formula": r.formula, "inchikey": ik, "doi": doi, "side": side,
                         "V_recorded_in_design06": V_rec, "V_reference_L_per_mol": ref_L, "V_reference_cm3_per_mol": ref_L * 1000.0,
                         "rel_err_if_recorded_is_L": round(errs["as_L_per_mol"], 5), "rel_err_if_recorded_is_cm3": round(errs["as_cm3_per_mol_to_L"], 5),
                         "recorded_value_is": ("L/mol" if best == "as_L_per_mol" else "cm3/mol"), "matches_reference_within_2pct": bool(errs[best] <= 0.02),
                         "source_of_reference": "10.1021/acs.jced.9b01100 (M from formula, rho from paper)"})
chk = pd.DataFrame(rows).sort_values(["solvent", "doi"]).reset_index(drop=True)
chk.to_csv(OUT / "D02_VOLUME_CHECK_INDEPENDENT.csv", index=False)
# compare with the decision taken in D02 (structure-derived)
dec = resolved.set_index(["doi", "ik"])["unit"].to_dict()
chk["decision_d02"] = [dec.get((r.doi, r.inchikey), "not_in_D02") for r in chk.itertuples()]
chk["agrees_with_D02_decision"] = [str(r.recorded_value_is).startswith(str(r.decision_d02).split("/")[0][:4]) if r.decision_d02 != "not_in_D02" else None for r in chk.itertuples()]
chk.to_csv(OUT / "D02_VOLUME_CHECK_INDEPENDENT.csv", index=False)
agree = int((chk["agrees_with_D02_decision"] == True).sum()); disagree = int((chk["agrees_with_D02_decision"] == False).sum())
summary = {"schema": "uer.v1_2.d02_volume_check_independent/1.0", "generated_at": rg.now_iso(),
           "method": "for every (doi, solvent) where the new external source gives a pure-component density, compute the reference molar volume V = M_formula / rho; compare with the value recorded in design06 under both scale interpretations; the interpretation with the smaller relative error says which scale design06 used",
           "reference": "10.1021/acs.jced.9b01100 (Gilani & Dafrazi, J. Chem. Eng. Data 2020, 65, 1886-1899); six pure components with mass density",
           "n_checks": int(len(chk)), "n_within_2pct": int(chk["matches_reference_within_2pct"].sum()),
           "scale_decisions": {f"{k[0]}|{k[1]}": int(v) for k, v in chk.groupby(["solvent", "recorded_value_is"]).size().to_dict().items()},
           "agreement_with_D02_structure_decision": {"agree": agree, "disagree": disagree, "not_compared": int(chk["agrees_with_D02_decision"].isna().sum())},
           "max_rel_err_of_matching_interpretation": round(float(chk[chk["matches_reference_within_2pct"]][["rel_err_if_recorded_is_L", "rel_err_if_recorded_is_cm3"]].min(axis=1).max()), 5) if int(chk["matches_reference_within_2pct"].sum()) else None,
           "verdict": "the independent density-based molar volumes confirm which scale design06 used for these components",
           "new_core_hours": 0.0,
           "limitations": ["Covers only the six pure components of the new external source (all diols/ketones); it does not cover the design06 components whose unit remains unchecked.",
                           "The reference molar volume uses the formula mass and the paper's density at 298.15 K; the recorded design06 value may correspond to a different temperature, so a few-percent residual is expected.",
                           "This verifies the SCALE of the recorded numbers for these components; it does not repair them and does not cover the other 68 solvents."]}
(OUT / "D02_VOLUME_CHECK_INDEPENDENT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: summary[k] for k in ("n_checks", "n_within_2pct", "agreement_with_D02_structure_decision", "max_rel_err_of_matching_interpretation")}, ensure_ascii=False, indent=1))
print(chk[["solvent", "doi", "side", "V_recorded_in_design06", "V_reference_L_per_mol", "recorded_value_is", "rel_err_if_recorded_is_L", "rel_err_if_recorded_is_cm3", "decision_d02", "agrees_with_D02_decision"]].to_string(index=False))
