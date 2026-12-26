# -*- coding: utf-8 -*-
"""Repair the v1.2 asset register: re-register outputs that exist on disk but were never registered
(the registrations were lost when the reporting builder was recovered from git in round 33), and add a permanent
completeness guard so this cannot happen silently again.

The guard (also used by the test suite) checks that every CSV/JSON/MD artefact under outputs/uer_v1_2 and the hand-written
documents under docs/uer_v1_2 (excluding the builder-generated ones, which are covered by their own entries) is registered.
"""
from __future__ import annotations
import csv, hashlib, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
REG = ROOT / "registry/uer_v1_2/ASSET_REGISTER.csv"
rows = list(csv.DictReader(open(REG, encoding="utf-8-sig")))
registered = {r["path"] for r in rows}
GENERATED_DOCS = {"00_MASTER_PLAN.md", "03_HYPOTHESIS_REGISTER.md", "04_PREREGISTRATION.md", "05_STATISTICAL_ANALYSIS_PLAN.md",
                  "06_RESOURCE_BUDGET.md", "07_DATA_PROVENANCE.md", "08_METHODS.md", "09_NEGATIVE_RESULTS.md",
                  "10_FIRST_BATCH_FINDINGS.md", "13_REPRODUCIBILITY.md", "15_NEXT_RESEARCH.md"}
GENERATOR = {
 "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_VERIFIED.csv": "d02_volume_units_verified.py",
 "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_VERIFIED.json": "d02_volume_units_verified.py",
 "outputs/uer_v1_2/q3/D02_VOLUME_CHECK_INDEPENDENT.csv": "d02_volume_check_independent.py",
 "outputs/uer_v1_2/q3/D02_VOLUME_CHECK_INDEPENDENT.json": "d02_volume_check_independent.py",
 "outputs/uer_v1_2/external/G03_JCED9B01100_SUMMARY.json": "g03_jced9b01100.py",
 "outputs/uer_v1_2/external/G03_JCED9B01100_PURE_DENSITY.csv": "g03_jced9b01100.py",
 "outputs/uer_v1_2/external/G03_JCED9B01100_MIXTURE_ROWS.csv": "g03_jced9b01100.py",
 "outputs/uer_v1_2/external/G03_JCED9B01100_RAW_TIDY.csv": "g03_jced9b01100.py",
 "outputs/uer_v1_2/q2/C01_STATE_TRANSITION_TABLE.json": "c01_state_table.py",
 "outputs/uer_v1_2/q4/E01_SAVED_mean_baseline.json": "e01_model_interface.py",
 "outputs/uer_v1_2/q4/E01_SAVED_ridge_a1.json": "e01_model_interface.py",
 "outputs/uer_v1_2/q4/E01_SAVED_ridge_a10.json": "e01_model_interface.py",
 "outputs/uer_v1_2/q4/E01_SAVED_elasticnet_a0.03.json": "e01_model_interface.py",
 "outputs/uer_v1_2/q4/E01_SAVED_huber.json": "e01_model_interface.py",
 "outputs/uer_v1_2/q4/E01_SAVED_svr_C10.json": "e01_model_interface.py",
}
TITLE = {
 "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_VERIFIED.csv": "D02 unit decision verified against upstream molecular weights",
 "outputs/uer_v1_2/q3/D02_VOLUME_UNITS_VERIFIED.json": "D02 unit verification summary JSON",
 "outputs/uer_v1_2/q3/D02_VOLUME_CHECK_INDEPENDENT.csv": "D02 independent molar-volume check (new external source vs design06)",
 "outputs/uer_v1_2/q3/D02_VOLUME_CHECK_INDEPENDENT.json": "D02 independent volume check summary JSON",
 "outputs/uer_v1_2/external/G03_JCED9B01100_SUMMARY.json": "G03 new external source (density-bearing ThermoML) summary JSON",
 "outputs/uer_v1_2/external/G03_JCED9B01100_PURE_DENSITY.csv": "G03 pure-component densities and molar volumes",
 "outputs/uer_v1_2/external/G03_JCED9B01100_MIXTURE_ROWS.csv": "G03 mixture rows (permittivity + density + refractive index)",
 "outputs/uer_v1_2/external/G03_JCED9B01100_RAW_TIDY.csv": "G03 full parsed property table",
 "outputs/uer_v1_2/q2/C01_STATE_TRANSITION_TABLE.json": "C01 state transition table summary JSON",
 "outputs/uer_v1_2/q4/E01_SAVED_mean_baseline.json": "E01 saved model state (mean_baseline)",
 "outputs/uer_v1_2/q4/E01_SAVED_ridge_a1.json": "E01 saved model state (ridge_a1)",
 "outputs/uer_v1_2/q4/E01_SAVED_ridge_a10.json": "E01 saved model state (ridge_a10)",
 "outputs/uer_v1_2/q4/E01_SAVED_elasticnet_a0.03.json": "E01 saved model state (elasticnet_a0.03)",
 "outputs/uer_v1_2/q4/E01_SAVED_huber.json": "E01 saved model state (huber)",
 "outputs/uer_v1_2/q4/E01_SAVED_svr_C10.json": "E01 saved model state (svr_C10)",
}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit() -> dict:
    present = []
    for pat in ("outputs/uer_v1_2/**/*.csv", "outputs/uer_v1_2/**/*.json", "docs/uer_v1_2/**/*.md"):
        for f in ROOT.glob(pat):
            rel = f.relative_to(ROOT).as_posix()
            if rel.startswith("docs/uer_v1_2/") and f.name in GENERATED_DOCS: continue
            present.append(rel)
    missing = sorted(set(present) - registered)
    return {"n_present": len(present), "n_registered": len(registered), "n_unregistered": len(missing), "unregistered": missing}
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "audit"
    a = audit()
    if mode == "audit":
        print(json.dumps(a, ensure_ascii=False, indent=1)); sys.exit(0 if a["n_unregistered"] == 0 else 1)
    # repair mode: append the missing registrations to the builder source (it is the generator of the register)
    builder = ROOT / "scripts/uer_v1_2/reporting/build_v12_docs.py"
    src = builder.read_text(encoding="utf-8")
    added = 0
    for rel in a["unregistered"]:
        if rel not in GENERATOR: print("SKIP (no generator mapping):", rel); continue
        aid = "V12-" + Path(rel).stem.upper().replace("_", "-")[:48]
        if aid in src: continue
        gen = GENERATOR[rel]; title = TITLE.get(rel, rel)
        kind = Path(rel).suffix.lstrip(".")
        line = f'reg("{aid}", "{title}", "{rel}", "{kind}", "{gen}")\n'
        anchor_line = "reg(\"V12-BASELINE-FREEZE\""
        if anchor_line not in src:
            raise RuntimeError("anchor registration line not found")
        src = src.replace(anchor_line, line + anchor_line, 1)
        added += 1
    builder.write_text(src, encoding="utf-8")
    print("added", added, "registrations to the builder")
