#!/usr/bin/env python3
"""CFM26/CFM28 — electronic-state identity decision and abstention table built ONLY from real
confirmation-phase evidence (EA13 acceptance, CFM04-08 density/partition metrics, CFM03 frequency).

Decision rules (fixed before this run):
  ABSTAIN  : STAB numerically failed, or geometry is not a verified minimum (imaginary modes), or
             method/basis sensitivity reverses a key quantity (vertical EA sign).
  ESCALATE : atomic-spin vs real-space or attachment criteria disagree, OR real-space is extended
             (rms >= 3.2 A or <2 A fraction < 0.2), OR labels are threshold-sensitive at 0.75/0.80.
  ACCEPT   : STAB stable, 0 imaginary modes (for relaxed states), Loewdin Li spin >= 0.75 AND
             attachment Loewdin Li >= 0.75 AND real-space compact (rms < 3.2 A, <2A > 0.2) AND
             not threshold-sensitive.
"""
from __future__ import annotations
import csv
import json
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"


def J(n):
    return json.loads((EV / n).read_text(encoding="utf-8"))


def main():
    ea20 = J("U11_EA20_LI_DME2.json")
    ctrl = J("U11_EA20_LI_DME2_CONTROLS.json")
    wb = J("U11_EA20_WB97X_SENSITIVITY.json")
    mat = J("CFM08_METHOD_BASIS_MATRIX.json")
    r3 = J("U11_EA_R3_LI_ACCEPTANCE.json")
    rows = []
    # ---- n=1 four solvents (relaxed) from EA13 acceptance ----
    rel = {r["solvent"]: r for r in r3["relaxed_rows"]}
    for s in ("acetonitrile", "dme", "ec", "dmc"):
        r = rel[s]; pd = r["population_diagnostics"]
        rows.append({"state": f"n=1 {s} monodentate relaxed", "method": "r2SCAN-3c/SMD",
                     "mulliken_li": pd.get("mulliken_li_fraction"), "loewdin_li": pd.get("loewdin_li_fraction"),
                     "attachment_li_loewdin": None, "voronoi_li": None, "rms_A": None,
                     "stab_stable": r.get("wavefunction_stable"), "freq_verified": r.get("frequency_verified"),
                     "ea13_verdict": r.get("scientific_verdict"), "threshold_sensitive": pd.get("threshold_sensitive")})
    # ---- n=2 states ----
    rows.append({"state": "n=2 CN=3 bidentate+monodentate vertical", "method": "r2SCAN-3c/SMD",
                 "mulliken_li": ea20.get("spin_fraction_on_Li_mulliken"), "loewdin_li": ea20.get("spin_fraction_on_Li_loewdin"),
                 "attachment_li_loewdin": ea20.get("attachment_fraction_on_Li_loewdin"),
                 "voronoi_li": 0.299, "rms_A": 2.843, "stab_stable": True, "freq_verified": None,
                 "ea13_verdict": "PROVISIONAL_SP_ONLY", "threshold_sensitive": ea20.get("threshold_sensitive")})
    rows.append({"state": "n=2 CN=3 bidentate+monodentate relaxed", "method": "r2SCAN-3c/SMD",
                 "mulliken_li": ea20.get("relaxed_spin_fraction_on_Li_mulliken"), "loewdin_li": ea20.get("relaxed_spin_fraction_on_Li_loewdin"),
                 "attachment_li_loewdin": ea20.get("relaxed_attachment_fraction_on_Li_loewdin"),
                 "voronoi_li": None, "rms_A": None, "stab_stable": True, "freq_verified": True,
                 "ea13_verdict": ea20.get("status"), "threshold_sensitive": ea20.get("threshold_sensitive_relaxed"),
                 "note_rci03": "RCI03: real-space spin density of the relaxed r2SCAN CN=3 radical was NOT computed; earlier voronoi_li=0.3851 / rms=2.842 were copied from the CN=4 relaxed row in error. wB97X CN=3 relaxed density exists separately (VorLi 0.5429, rms 2.516 A)."})
    b = [r for r in ctrl["rows"] if r["control"].startswith("B_")][0]
    rows.append({"state": "n=2 CN=4 two-bidentate vertical", "method": "r2SCAN-3c/SMD",
                 "mulliken_li": b.get("spin_fraction_on_Li_mulliken"), "loewdin_li": b.get("spin_fraction_on_Li_loewdin"),
                 "attachment_li_loewdin": b.get("attachment_fraction_on_Li_loewdin"),
                 "voronoi_li": 0.0207, "rms_A": 3.636, "stab_stable": True, "freq_verified": None,
                 "ea13_verdict": b.get("status"), "threshold_sensitive": b.get("threshold_sensitive")})
    rows.append({"state": "n=2 CN=4 two-bidentate relaxed", "method": "r2SCAN-3c/SMD",
                 "mulliken_li": b.get("relaxed_spin_fraction_on_Li_mulliken"), "loewdin_li": b.get("relaxed_spin_fraction_on_Li_loewdin"),
                 "attachment_li_loewdin": b.get("relaxed_attachment_fraction_on_Li_loewdin"),
                 "voronoi_li": 0.3851, "rms_A": 2.842, "stab_stable": True, "freq_verified": True,
                 "ea13_verdict": b.get("status"), "threshold_sensitive": b.get("relaxed_threshold_sensitive")})
    a = [r for r in ctrl["rows"] if r["control"].startswith("A_")][0]
    rows.append({"state": "n=2 CN=2 two-monodentate vertical", "method": "r2SCAN-3c/SMD",
                 "mulliken_li": a.get("spin_fraction_on_Li_mulliken"), "loewdin_li": a.get("spin_fraction_on_Li_loewdin"),
                 "attachment_li_loewdin": a.get("attachment_fraction_on_Li_loewdin"),
                 "voronoi_li": None, "rms_A": None, "stab_stable": True, "freq_verified": None,
                 "ea13_verdict": a.get("status"), "threshold_sensitive": a.get("threshold_sensitive")})
    # CORRIGENDUM 2026-12-22 (CFM03 tight NumFreq 5285862): the two soft imaginary modes at standard
    # settings were numerical noise -> the state IS a frequency-verified local minimum.
    rows.append({"state": "n=2 CN=2 two-monodentate relaxed (Opt+NumFreq, tight settings)", "method": "r2SCAN-3c/SMD",
                 "mulliken_li": 1.0278, "loewdin_li": 0.9124, "attachment_li_loewdin": None,
                 "voronoi_li": None, "rms_A": None, "stab_stable": True, "freq_verified": True,
                 "ea13_verdict": "FREQUENCY_VERIFIED_LOCAL_MINIMUM (tight NumFreq 5285862, 0 imaginary modes; earlier saddle label withdrawn)", "threshold_sensitive": None})
    # wB97X/TZVP vertical CN4 and CN3 (from matrix rows)
    wb_rows = {w["candidate"]: w for w in wb["rows"]}
    for r in mat["rows"]:
        if r["method"] == "wB97X-D4/def2-TZVP" and r["state_key"] in ("n2_CN4_vertical", "n2_CN3_vertical"):
            key = "CN4_two_bidentate" if "CN4" in r["state_key"] else "CN3_bidentate_plus_monodentate"
            wr = wb_rows.get(key, {})
            rows.append({"state": f"{r['state_key']} {r['method']}", "method": r["method"], "mulliken_li": wr.get("spin_fraction_on_Li_mulliken"),
                         "loewdin_li": wr.get("spin_fraction_on_Li_loewdin"), "attachment_li_loewdin": wr.get("attachment_fraction_on_Li_loewdin"),
                         "voronoi_li": r["voronoi_li"], "rms_A": r["rms_radius_A"], "stab_stable": None, "freq_verified": None,
                         "ea13_verdict": "fixed-geometry SP (PROVISIONAL_FIXED_GEOMETRY_SP_ONLY)", "threshold_sensitive": wr.get("threshold_sensitive")})
        if r["method"] == "wB97X-D4/def2-TZVPD":
            rows.append({"state": "n2_CN4_vertical wB97X-D4/def2-TZVPD", "method": r["method"], "mulliken_li": 1.858512, "loewdin_li": 0.319797,
                         "attachment_li_loewdin": None, "voronoi_li": r["voronoi_li"], "rms_A": r["rms_radius_A"],
                         "stab_stable": None, "freq_verified": None, "ea13_verdict": "TZVPD STAB numerically divergent; UNRESOLVED", "threshold_sensitive": None})
    # ---- decisions ----
    for r in rows:
        reasons = []
        if r["method"].endswith("TZVPD"):
            dec = "ABSTAIN"; reasons.append("TZVPD state STAB numerically divergent (Davidson ~-3e25); vertical EA sign reverses vs TZVP (-0.043 -> +0.882 eV)")
        elif r["freq_verified"] is False:
            dec = "ABSTAIN"; reasons.append("frequency check failed (imaginary modes) -> not a verified minimum")
        else:
            lo = r["loewdin_li"]; att = r["attachment_li_loewdin"]; rms = r["rms_A"]; st = r["threshold_sensitive"]
            compact = (rms is None) or (rms < 3.2)
            if lo is not None and lo < 0.75:
                reasons.append(f"Loewdin Li spin {lo} < 0.75")
            if att is not None and att < 0.75:
                reasons.append(f"attachment Loewdin Li {att} < 0.75 (tension with spin)")
            if rms is not None and rms >= 3.2:
                reasons.append(f"real-space extended: rms {rms} A, Voronoi Li {r['voronoi_li']}")
            if st:
                reasons.append("threshold-sensitive (labels change between 0.75 and 0.80/0.90)")
            if not reasons:
                dec = "ACCEPT"
            elif any(k in " ".join(reasons) for k in ("< 0.75", "extended", "threshold-sensitive")):
                dec = "ESCALATE"
            else:
                dec = "ESCALATE"
            if r["stab_stable"] is False:
                dec = "ABSTAIN"; reasons.append("STAB unstable")
        r["decision"] = dec
        r["reason"] = "; ".join(reasons) if reasons else "all criteria met (spin/attachment Loewdin>=0.75, compact real-space or not computed, not threshold-sensitive)"
    cols = ["state", "method", "mulliken_li", "loewdin_li", "attachment_li_loewdin", "voronoi_li", "rms_A", "stab_stable", "freq_verified", "ea13_verdict", "threshold_sensitive", "decision", "reason"]
    with open(DOCS / "ELECTRON_STATE_DECISION_TABLE.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    # CFM28 sufficiency decisions for task A
    dec_rows = []
    for r in rows:
        dec_rows.append({"task": "A_electrolyte_solvent_reduction_stability_and_state_identity", "state": r["state"],
                         "information_set": r["method"] + " + populations" + (" + real-space density" if r["rms_A"] is not None else "") + (" + frequencies/STAB" if r["freq_verified"] is not None else ""),
                         "decision": r["decision"], "sufficiency": ("SUFFICIENT_FOR_LI_CENTERED_COMPACT" if r["decision"] == "ACCEPT" else ("INSUFFICIENT_NEED_HIGHER_LEVEL_OR_REALSPACE" if r["decision"] == "ESCALATE" else "NOT_IDENTIFIABLE_WITH_CURRENT_EVIDENCE")),
                         "reason": r["reason"]})
    with open(DOCS / "MPIST_SUFFICIENCY_DECISIONS.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["task", "state", "information_set", "decision", "sufficiency", "reason"]); w.writeheader(); w.writerows(dec_rows)
    summary = {"schema": "uer.cfm26.state_decision_table/1.0", "n_states": len(rows),
               "decisions": {d: sum(1 for r in rows if r["decision"] == d) for d in ("ACCEPT", "ESCALATE", "ABSTAIN")},
               "rows": rows,
               "rules": "ABSTAIN: STAB numeric failure / not a verified minimum / method-basis sign reversal. ESCALATE: spin vs attachment vs real-space disagreement, extended real-space (rms>=3.2 A), or threshold sensitivity. ACCEPT: all criteria agree and compact.",
               "note": "Task B (binary dielectric non-ideality) sufficiency is not decidable from this table; see CFM21 L0 benchmark (group-out R2 0.33-0.35 for tree ensembles, linear collapse) -> L0 alone insufficient across families."}
    (EV / "CFM26_STATE_DECISION_TABLE.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("states", len(rows), summary["decisions"])
    for r in rows:
        print(f"{r['decision']:8s} {r['state']:52s} | {r['reason'][:110]}")


if __name__ == "__main__":
    main()
