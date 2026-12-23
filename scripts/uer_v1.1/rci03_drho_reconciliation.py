#!/usr/bin/env python3
"""RCI03 - reconcile Delta-rho estimability records (manifest vs independent audit vs reports).
Zero new compute. Reads:
  docs/ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv
  docs/ELECTRON_STATE_DECISION_TABLE.csv
  08_evidence/07_分子间相互作用/CFM30_INDEPENDENT_AUDIT.json (delta_rho_audit)
  08_evidence/07_分子间相互作用/CFM_N1_VERTICAL_REDO.json (delta_rho_attempt)
Writes 08_evidence/07_分子间相互作用/RCI03_DRHO_ESTIMABILITY_AUDIT.json and docs/RCI03_DRHO_ESTIMABILITY_AUDIT.csv
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
DOCS = REPO / "docs"
EV = WS / "08_evidence/07_分子间相互作用"

manifest = list(csv.DictReader(open(DOCS / "ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv", encoding="utf-8")))
dec = list(csv.DictReader(open(DOCS / "ELECTRON_STATE_DECISION_TABLE.csv", encoding="utf-8")))
audit = json.loads((EV / "CFM30_INDEPENDENT_AUDIT.json").read_text(encoding="utf-8"))
n1redo = json.loads((EV / "CFM_N1_VERTICAL_REDO.json").read_text(encoding="utf-8"))

def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

rows = []
# 1) canonical manifest rows (one per state)
for r in manifest:
    ident = r["cation_radical_grid_identical"].strip().lower() == "true"
    integ = fnum(r["drho_integral_electrons"])
    if integ is not None:
        status = "ESTIMABLE_SAME_GRID"
    elif r["state_key"] == "n1_CN2_vertical":
        status = "NOT_ESTIMABLE_GRID_MISMATCH_REFUSED (old mislabelled relaxed pair; superseded by n1_CN2_vertical_true)"
    else:
        status = "NOT_ESTIMABLE_NO_SAME_GEOMETRY_CATION_CUBE"
    rows.append({"record_type": "manifest_row", "state_key": r["state_key"], "label": r["label"], "geometry": r["geometry"],
                 "cation_radical_grid_identical": ident, "grid_check": r["grid_check"], "drho_integral_electrons": integ,
                 "drho_integral_error": fnum(r["drho_integral_error"]), "drho_voronoi_li_fraction": fnum(r["drho_voronoi_li_fraction"]),
                 "status": status, "source": "docs/ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv"})
# 2) independent audit grid-variant rows
for r in audit["delta_rho_audit"]:
    st = r.get("status") or ("NOT_ESTIMABLE_MISSING_CATION_CUBE" if "TZVPD" in r.get("state", "") else "NOT_ESTIMABLE")
    rows.append({"record_type": "independent_audit_grid_variant", "state_key": r.get("state"), "label": r.get("state"),
                 "geometry": "vertical" if "vertical" in r.get("state", "") else "relaxed",
                 "cation_radical_grid_identical": (r.get("grid_check") or {}).get("same_grid") if isinstance(r.get("grid_check"), dict) else None,
                 "grid_check": r.get("grid_check"), "drho_integral_electrons": r.get("drho_integral"), "drho_integral_error": r.get("drho_error"),
                 "drho_voronoi_li_fraction": None, "status": st, "source": "CFM30_INDEPENDENT_AUDIT.json/delta_rho_audit"})
# 3) n1 true vertical (added after the audit)
d = n1redo["delta_rho_attempt"]
rows.append({"record_type": "n1_true_vertical_redo", "state_key": "n1_CN2_vertical_true", "label": "n=1 CN=2 bidentate (DME), TRUE vertical (cation geometry)",
             "geometry": "cation geometry (vertical)", "cation_radical_grid_identical": bool(d["same_grid"]), "grid_check": {"max_origin_diff_bohr": d["max_origin_diff_bohr"], "max_voxel_vector_diff_bohr": d["max_voxel_vector_diff_bohr"]},
             "drho_integral_electrons": d["drho_integral"], "drho_integral_error": d["drho_error"], "drho_voronoi_li_fraction": d["voronoi_li_fraction_signed"],
             "status": d["status"], "source": "CFM_N1_VERTICAL_REDO.json/delta_rho_attempt"})
# 4) states where Delta-rho was never estimable / never computed (not in manifest)
for key, label, status, why in [
    ("n2_CN3_relaxed_r2SCAN", "n=2 CN=3 relaxed r2SCAN", "NOT_COMPUTED_NO_CUBES", "no relaxed CN=3 r2SCAN cation/radical density cubes were generated; CFM26 row had copied VorLi/rms from CN=4 relaxed (corrected RCI03)"),
    ("n2_CN4_vertical_wB97X_TZVPD_120", "n=2 CN=4 vertical wB97X-D4/def2-TZVPD", "NOT_ESTIMABLE_MISSING_CATION_CUBE", "SP run without %plots; no TZVPD cation cube"),
    ("EC2_trans_relaxed", "n=2 EC2 trans-derived relaxed radical", "NOT_ESTIMABLE_MISSING_CATION_CUBE", "spin density cube exists (5293167) but no same-geometry cation cube"),
    ("EC2_cis_relaxed", "n=2 EC2 cis-derived relaxed radical", "NOT_ESTIMABLE_MISSING_CATION_CUBE", "spin density cube exists (5293168) but no same-geometry cation cube"),
    ("CFM09_A_dissociated", "n=3 A dissociated [Li(DME)2]*+DME relaxed radical", "NOT_ESTIMABLE_MISSING_CATION_CUBE", "spin density cube exists (5298168) but no same-geometry cation cube"),
    ("CFM09_B_retained_CN6", "n=3 B retained CN=6 relaxed radical", "NOT_COMPUTED_NO_CUBES", "no spin density cube for the retained CN=6 radical"),
]:
    rows.append({"record_type": "additional_state", "state_key": key, "label": label, "geometry": "", "cation_radical_grid_identical": None,
                 "grid_check": None, "drho_integral_electrons": None, "drho_integral_error": None, "drho_voronoi_li_fraction": None,
                 "status": status, "source": "RCI03 manual audit", "reason": why})

valid_manifest = [r for r in rows if r["record_type"] == "manifest_row" and r["status"] == "ESTIMABLE_SAME_GRID"]
valid_audit = [r for r in rows if r["record_type"] == "independent_audit_grid_variant" and r["status"] == "ESTIMABLE_SAME_GRID"]
valid_all = [r for r in rows if r["status"] == "ESTIMABLE_SAME_GRID"]

findings = [
 {"id": "C1", "where": "docs/CFM30_20QUESTIONS_ANSWERS.md Q20 NOT_ESTIMABLE list (pre-RCI03)",
  "claim": "n=2 CN=3 relaxed real-space density and Delta-rho listed as NOT_ESTIMABLE",
  "check": "n2_CN3_vertical Delta-rho IS estimable (manifest 0.99965; audit 0.999652); no relaxed r2SCAN CN=3 density cube exists, so relaxed CN=3 real-space density and its Delta-rho are indeed not computed. The statement conflated vertical and relaxed.",
  "resolution": "Delta-rho for n2_CN3_vertical = ESTIMABLE_SAME_GRID; relaxed r2SCAN CN=3 density/Delta-rho = NOT_COMPUTED (not NOT_ESTIMABLE by grid mismatch)."},
 {"id": "C2", "where": "docs/CFM_CONFIRMATION_STAGE_SUMMARY.md NOT_ESTIMABLE list (pre-RCI03)",
  "claim": "n=2 CN=3 Delta-rho and n=2 CN=4 Delta-rho listed as NOT_ESTIMABLE because no same-geometry cation cube",
  "check": "Manifest + CFM30 audit show n2_CN3_vertical 0.99965, n2_CN4_vertical 0.99974, n2_CN4_relaxed 0.99962 all ESTIMABLE_SAME_GRID; 150^3 (0.99954) and wB97X/TZVP 120^3 (0.99957) also valid. Only n2_CN2_relaxed lacks a same-geometry cation cube.",
  "resolution": "Corrected: n=2 CN=3 vertical, CN=4 vertical and CN=4 relaxed Delta-rho are ESTIMABLE; NOT_ESTIMABLE applies to n2_CN2_relaxed (no same-geometry cation cube), TZVPD state (no cation cube), EC2/CFM09-A (no cation cube), and the old mismatched n=1 pair (superseded by true-vertical n=1 Delta-rho 0.998394)."},
 {"id": "C3", "where": "docs/CFM26_STATE_DECISION_TABLE.json / docs/ELECTRON_STATE_DECISION_TABLE.csv row 'n=2 CN=3 bidentate+monodentate relaxed'",
  "claim": "voronoi_li 0.3851, rms_A 2.842 for r2SCAN CN=3 relaxed",
  "check": "No r2SCAN CN=3 relaxed density cube exists; the numbers are identical to the CN=4 relaxed row (0.3851/2.842) -> copy error. The wB97X CN=3 relaxed density exists separately (VorLi 0.5429, rms 2.516 A).",
  "resolution": "CFM26 row set to voronoi_li=None, rms_A=None with note_rci03; decision stays ESCALATE (threshold-sensitive); no other state's decision changed."},
 {"id": "C4", "where": "counts '5 legal Delta-rho' (CFM30 audit) vs 4 valid rows in manifest",
  "claim": "apparent count mismatch",
  "check": "Manifest lists one grid per state: 3 valid n=2 states + 1 valid n=1 true vertical = 4. Audit's '5 legal n=2 Delta-rho' counts grid variants: n2_CN4_vertical 100^3 & 150^3, n2_CN4_vertical wB97X/TZVP 120^3, n2_CN3_vertical 100^3, n2_CN4_relaxed 100^3. Adding n1 true vertical gives 6 valid integrals overall.",
  "resolution": "Both counts are correct in their own units; audit JSON records both (states vs grid variants)."}
]

out = {"schema": "uer.rci03.drho_estimability_audit/1.0", "date": "2026-12-23",
       "purpose": "RCI03: reconcile conflicting Delta-rho estimability records between manifest, independent audit, decision table and reports (zero new compute).",
       "counts": {"manifest_rows": len(manifest), "manifest_valid": len(valid_manifest), "manifest_refused": len(manifest) - len(valid_manifest),
                  "independent_audit_rows": len(audit["delta_rho_audit"]), "independent_audit_valid_n2_grid_variants": len(valid_audit),
                  "all_valid_records_including_n1_and_variants": len(valid_all),
                  "valid_unique_state_grid_pairs": sorted({(r["state_key"], r["geometry"]) for r in valid_all})},
       "rows": rows, "findings": findings,
       "corrected_records": {"CFM30_20QUESTIONS_ANSWERS.md": "Q20 list corrected", "CFM_CONFIRMATION_STAGE_SUMMARY.md": "NOT_ESTIMABLE list corrected",
                             "CFM26 state decision table": "CN=3 relaxed voronoi_li/rms set to None (copy error); decisions unchanged (ACCEPT 5 / ESCALATE 7 / ABSTAIN 1)"},
       "note": "Delta-rho is defined only for the same geometry AND identical grid (dims, origin, voxel axes, atom positions <1e-8 Bohr). The old n=1 pair (cation-geometry cube vs relaxed-radical cube) remains refused; the true-vertical n=1 pair (5286294) is valid (0.998394)."}
(EV / "RCI03_DRHO_ESTIMABILITY_AUDIT.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
cols = ["record_type", "state_key", "label", "geometry", "cation_radical_grid_identical", "drho_integral_electrons", "drho_integral_error", "drho_voronoi_li_fraction", "status", "source"]
with open(DOCS / "RCI03_DRHO_ESTIMABILITY_AUDIT.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
print(json.dumps(out["counts"], ensure_ascii=False, indent=1))
for r in rows:
    if r["status"] == "ESTIMABLE_SAME_GRID":
        print("VALID", r["record_type"], r["state_key"], r["drho_integral_electrons"])
