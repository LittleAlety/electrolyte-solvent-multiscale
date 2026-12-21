#!/usr/bin/env python3
"""EA13/EA16 shared acceptance logic for reduced Li+-solvent complexes.

Pure functions: every scientific label is computed from parsed numbers, never hard-coded.
Three levels are kept separate:
  1. calculation completion (job terminated, SCF converged, geometry converged, frequencies present),
  2. electronic-structure diagnostics (spin purity, population availability, electron localization),
  3. scientific eligibility of the target state (adds STAB verdict, geometry match, EA sign, reference integrity).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HARTREE_TO_EV = 27.211386245988
IDEAL_DOUBLET_S2 = 0.75
S2_TOL = 0.05
SPIN_SUM_TOL = 0.05
GEOM_TOL_A = 1e-3
DEFAULT_THRESHOLDS = (0.60, 0.70, 0.75, 0.80, 0.90)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def coords_sha256(atoms) -> str:
    """Hash of element symbols + coordinates rounded to 1e-6 A (order preserved)."""
    payload = [[str(el), round(float(x), 6), round(float(y), 6), round(float(z), 6)] for el, x, y, z in atoms]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def compare_geometries(a, b) -> dict:
    """Compare two atom lists [(el,x,y,z),...]."""
    out = {"n_atoms_a": len(a), "n_atoms_b": len(b), "hash_a": coords_sha256(a) if a else None,
           "hash_b": coords_sha256(b) if b else None}
    if not a or not b or len(a) != len(b):
        out.update({"same_atoms": False, "max_displacement_A": None, "rms_displacement_A": None, "hash_equal": False, "match": False})
        return out
    same = all(str(pa[0]) == str(pb[0]) for pa, pb in zip(a, b))
    disps = [sum((float(pa[k]) - float(pb[k])) ** 2 for k in (1, 2, 3)) ** 0.5 for pa, pb in zip(a, b)]
    mx = max(disps) if disps else 0.0
    rms = (sum(d * d for d in disps) / len(disps)) ** 0.5 if disps else 0.0
    out.update({"same_atoms": same, "max_displacement_A": mx, "rms_displacement_A": rms,
                "hash_equal": out["hash_a"] == out["hash_b"], "match": bool(same and mx <= GEOM_TOL_A)})
    return out


def _method_label(fraction_li: float, threshold: float) -> str:
    if fraction_li >= threshold:
        return "LI_CENTERED"
    if fraction_li <= 1.0 - threshold:
        return "SOLVENT_CENTERED"
    return "MIXED"


def classify_localization(spin_li_mulliken, spin_li_loewdin, sum_spin_mulliken, sum_spin_loewdin,
                          thresholds=DEFAULT_THRESHOLDS, spin_target=1.0, tol=SPIN_SUM_TOL) -> dict:
    """Two independent population criteria (Mulliken and Loewdin) + threshold sensitivity.

    Fractions are spin on Li divided by target total spin. A label is returned only if the two
    population schemes agree at the default threshold 0.75 and total spin is conserved; otherwise
    UNRESOLVED with an explicit reason. No single-charge rule is used.
    """
    out = {"population_available": False, "spin_conserved": False, "method_conflict": False,
           "threshold_sensitive": False, "default_threshold": 0.75, "thresholds": list(thresholds),
           "mulliken_label": None, "loewdin_label": None, "labels_by_threshold": {},
           "electron_localization": "UNRESOLVED", "reason": None}
    vals = (spin_li_mulliken, spin_li_loewdin, sum_spin_mulliken, sum_spin_loewdin)
    if any(v is None for v in vals):
        out["reason"] = "POPULATION_MISSING"
        return out
    out["population_available"] = True
    fm = float(spin_li_mulliken) / spin_target
    fl = float(spin_li_loewdin) / spin_target
    out["mulliken_li_fraction"] = round(fm, 4)
    out["loewdin_li_fraction"] = round(fl, 4)
    cons_m = abs(float(sum_spin_mulliken) - spin_target) <= tol
    cons_l = abs(float(sum_spin_loewdin) - spin_target) <= tol
    out["spin_conserved"] = bool(cons_m and cons_l)
    out["mulliken_sum_spin"] = float(sum_spin_mulliken)
    out["loewdin_sum_spin"] = float(sum_spin_loewdin)
    if not out["spin_conserved"]:
        out["reason"] = "TOTAL_SPIN_NOT_CONSERVED"
        return out
    labels_by = {}
    for t in thresholds:
        lm, ll = _method_label(fm, t), _method_label(fl, t)
        labels_by[str(t)] = {"mulliken": lm, "loewdin": ll}
    out["labels_by_threshold"] = labels_by
    out["mulliken_label"] = labels_by.get("0.75", {}).get("mulliken") or _method_label(fm, 0.75)
    out["loewdin_label"] = labels_by.get("0.75", {}).get("loewdin") or _method_label(fl, 0.75)
    default_set = set()
    for v in labels_by.values():
        default_set.add(v["mulliken"]); default_set.add(v["loewdin"])
    out["threshold_sensitive"] = len(default_set) > 1
    out["possible_labels_over_thresholds"] = sorted(default_set)
    if out["mulliken_label"] != out["loewdin_label"]:
        out["method_conflict"] = True
        out["reason"] = "MULLIKEN_LOEWDIN_CONFLICT"
        out["electron_localization"] = "UNRESOLVED"
        return out
    out["electron_localization"] = out["mulliken_label"]
    return out


def assess_record(rec: dict, thresholds=DEFAULT_THRESHOLDS) -> dict:
    """Apply the EA13 gates to one solvent record (cation + radical) and return diagnostics.

    rec keys (missing -> treated as failed/None, never as pass):
      solvent
      cation: {job_terminated, scf_converged, geometry_converged, E_Eh}
      radical: {job_terminated, scf_converged, geometry_converged (bool|None), frequency_verified,
                stable (True/False/None), E_Eh, S2_last,
                mulliken_spin_li, mulliken_spin_solvent, mulliken_sum_spin, mulliken_charge_li,
                loewdin_spin_li, loewdin_spin_solvent, loewdin_sum_spin}
      geometry_match: {match, max_displacement_A, hash_a, hash_b}
      EA_eV: computed vertical EA (cation - radical)
      reference_ok: bool (default True)
    """
    cat = rec.get("cation") or {}
    rad = rec.get("radical") or {}
    gm = rec.get("geometry_match") or {}
    reasons = []

    job_terminated = bool(cat.get("job_terminated")) and bool(rad.get("job_terminated"))
    scf_converged = bool(cat.get("scf_converged")) and bool(rad.get("scf_converged"))

    # geometry convergence: use radical's own if it is an optimisation; an SP inherits the cation geometry
    # convergence only when the geometries match.
    if rad.get("geometry_converged") is not None:
        geometry_converged = bool(rad.get("geometry_converged"))
        geom_source = "radical_opt"
    else:
        geometry_converged = bool(cat.get("geometry_converged")) and bool(gm.get("match"))
        geom_source = "cation_opt_geometry_used_by_sp"

    # frequency verification belongs to the radical state being assessed
    rad_freq = rad.get("frequency_verified")
    frequency_verified = bool(rad_freq) if rad_freq is not None else False

    # wavefunction stability of the radical state: True only if explicitly stable
    stable_raw = rad.get("stable")
    if stable_raw is True:
        wavefunction_stable = True; stab_status = "STABLE"
    elif stable_raw is False:
        wavefunction_stable = False; stab_status = "UNSTABLE"
    else:
        wavefunction_stable = False; stab_status = "NOT_ASSESSED"

    # spin purity: S2 close to ideal doublet AND total spin conserved in both schemes
    s2 = rad.get("S2_last")
    loc = classify_localization(rad.get("mulliken_spin_li"), rad.get("loewdin_spin_li"),
                                rad.get("mulliken_sum_spin"), rad.get("loewdin_sum_spin"), thresholds)
    s2_ok = (s2 is not None and abs(float(s2) - IDEAL_DOUBLET_S2) <= S2_TOL)
    spin_purity = bool(s2_ok and loc["spin_conserved"])
    population_available = bool(loc["population_available"])
    electron_localization = loc["electron_localization"]

    geom_ok = bool(gm.get("match"))
    ea = rec.get("EA_eV")
    ea_sign_ok = ea is not None and float(ea) > 0.0
    reference_ok = bool(rec.get("reference_ok", True))

    calc_complete = bool(job_terminated and scf_converged and cat.get("E_Eh") is not None and rad.get("E_Eh") is not None)

    # eligibility: every scientific gate must pass; NOT_ASSESSED stability is not a pass
    target_state_eligible = bool(
        job_terminated and scf_converged and geometry_converged and frequency_verified and wavefunction_stable
        and spin_purity and population_available and electron_localization in ("LI_CENTERED", "SOLVENT_CENTERED", "MIXED")
        and geom_ok and ea_sign_ok and reference_ok
    )

    # dynamic scientific verdict text
    if not reference_ok:
        sv = "REFERENCE_VERSION_MISMATCH_BLOCKED"
    elif not calc_complete:
        sv = "CALCULATION_INCOMPLETE"
    elif not scf_converged:
        sv = "SCF_NOT_CONVERGED"
    elif not geom_ok:
        sv = "UNRESOLVED_GEOMETRY_MISMATCH"
    elif not population_available:
        sv = "UNRESOLVED_POPULATION_MISSING"
    elif loc.get("method_conflict"):
        sv = "UNRESOLVED_METHOD_CONFLICT"
    elif not loc.get("spin_conserved"):
        sv = "UNRESOLVED_TOTAL_SPIN_NOT_CONSERVED"
    elif electron_localization == "UNRESOLVED":
        sv = "UNRESOLVED"
    elif not ea_sign_ok:
        sv = f"{electron_localization}_EA_SIGN_INVERSION_REVIEW"
    elif not geometry_converged:
        sv = "GEOMETRY_NOT_CONVERGED"
    elif not frequency_verified:
        sv = f"{electron_localization}_NO_FREQUENCY_VERIFICATION"
    elif not wavefunction_stable:
        sv = f"{electron_localization}_PROVISIONAL_STAB_{stab_status}"
        if stab_status == "UNSTABLE":
            sv = f"{electron_localization}_STAB_UNSTABLE_NOT_ELIGIBLE"
    elif not s2_ok:
        sv = "SPIN_PURITY_FAILED"
    elif target_state_eligible:
        sv = f"{electron_localization}_ACCEPTED"
    else:
        sv = f"{electron_localization}_NOT_ELIGIBLE"

    return {
        "solvent": rec.get("solvent"),
        "job_terminated": job_terminated,
        "scf_converged": scf_converged,
        "geometry_converged": geometry_converged,
        "geometry_converged_source": geom_source,
        "frequency_verified": frequency_verified,
        "wavefunction_stable": wavefunction_stable,
        "stab_status": stab_status,
        "spin_purity": spin_purity,
        "population_available": population_available,
        "electron_localization": electron_localization,
        "target_state_eligible": target_state_eligible,
        "scientific_verdict": sv,
        "calculation_complete": calc_complete,
        "evaluable_for_EA": bool(job_terminated and scf_converged and cat.get("E_Eh") is not None and rad.get("E_Eh") is not None),
        "EA_eV": ea,
        "ea_sign_ok": ea_sign_ok,
        "S2_last": s2,
        "s2_ok": s2_ok,
        "population_diagnostics": loc,
        "geometry_match": gm,
        "reference_ok": reference_ok,
        "missing_for_eligibility": [name for name, ok in (
            ("job_terminated", job_terminated), ("scf_converged", scf_converged),
            ("geometry_converged", geometry_converged), ("frequency_verified", frequency_verified),
            ("wavefunction_stable", wavefunction_stable), ("spin_purity", spin_purity),
            ("population_available", population_available),
            ("localization_resolved", electron_localization != "UNRESOLVED"),
            ("geometry_match", geom_ok), ("ea_sign_ok", ea_sign_ok), ("reference_ok", reference_ok)) if not ok],
    }


def aggregate_verdict(assessed: list, expected_n: int = 4, reference_ok: bool = True) -> dict:
    """Aggregate per-solvent assessments into a scientific conclusion without hard-coded outcomes."""
    n = len(assessed)
    if not reference_ok:
        return {"scientific_conclusion": "REFERENCE_VERSION_MISMATCH_BLOCKED", "n_records": n,
                "eligible_solvents": [], "reasons": ["bare reference file hash/version differs from frozen baseline"]}
    complete = [r for r in assessed if r.get("calculation_complete")]
    if n < expected_n or len(complete) < expected_n:
        return {"scientific_conclusion": f"INCOMPLETE_{len(complete)}_OF_{expected_n}", "n_records": n,
                "eligible_solvents": [r["solvent"] for r in complete], "reasons": ["not all expected calculations completed"]}
    geom_bad = [r for r in complete if not (r.get("geometry_match") or {}).get("match")]
    if geom_bad:
        return {"scientific_conclusion": "UNRESOLVED_GEOMETRY_MISMATCH", "n_records": n,
                "eligible_solvents": [], "reasons": [f"{r['solvent']}: geometry mismatch" for r in geom_bad]}
    locs = [r["electron_localization"] for r in complete]
    unresolved = [r for r in complete if r["electron_localization"] == "UNRESOLVED"]
    if unresolved:
        reasons = sorted({r["population_diagnostics"].get("reason") or "UNRESOLVED" for r in unresolved})
        return {"scientific_conclusion": "UNRESOLVED_" + "_AND_".join(reasons), "n_records": n,
                "eligible_solvents": [], "reasons": [f"{r['solvent']}: {r['population_diagnostics'].get('reason')}" for r in unresolved]}
    unique = sorted(set(locs))
    if len(unique) > 1:
        return {"scientific_conclusion": "HETEROGENEOUS_" + "_".join(unique), "n_records": n,
                "eligible_solvents": [r["solvent"] for r in complete if r.get("target_state_eligible")],
                "reasons": [f"{r['solvent']}: {r['electron_localization']}" for r in complete]}
    loc = unique[0]
    eligible = [r for r in complete if r.get("target_state_eligible")]
    if len(eligible) == len(complete):
        return {"scientific_conclusion": f"UNIFIED_{loc}_ACCEPTED", "n_records": n,
                "eligible_solvents": [r["solvent"] for r in complete], "reasons": []}
    missing = sorted({m for r in complete for m in r.get("missing_for_eligibility", [])})
    return {"scientific_conclusion": f"PROVISIONAL_UNIFIED_{loc}:MISSING_{'+'.join(missing)}", "n_records": n,
            "eligible_solvents": [r["solvent"] for r in eligible], "reasons": missing}


def reference_status(path: Path, expected_sha256: str | None) -> dict:
    """Check a reference evidence file against a frozen sha256 baseline."""
    p = Path(path)
    if not p.exists():
        return {"ok": False, "reason": "REFERENCE_FILE_MISSING", "path": str(p), "actual_sha256": None, "expected_sha256": expected_sha256}
    actual = sha256_file(p)
    if expected_sha256 is None:
        return {"ok": True, "reason": "NO_BASELINE_YET", "path": str(p), "actual_sha256": actual, "expected_sha256": None}
    ok = actual == expected_sha256
    return {"ok": ok, "reason": "OK" if ok else "REFERENCE_VERSION_CHANGED", "path": str(p),
            "actual_sha256": actual, "expected_sha256": expected_sha256}

if __name__ == "__main__":
    print("ea_state_acceptance: pure module; see ea_r3_li.py for the driver")
