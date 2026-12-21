#!/usr/bin/env python3
"""EA17 method/basis sensitivity analysis for EC and DME at frozen r2SCAN-3c/SMD cation geometry.
Compares r2SCAN-3c/SMD (existing), wB97X-D4/def2-TZVP and wB97X-D4/def2-TZVPD: vertical EA at the
fixed geometry and electronic localization from Mulliken + Loewdin spin populations."""
from __future__ import annotations
import csv, importlib.util, json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"
H = 27.211386245988
_spec = importlib.util.spec_from_file_location("ea_state_acceptance", Path(__file__).with_name("ea_state_acceptance.py"))
acc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(acc)


def pop(text, header):
    idx = text.rfind(header)
    if idx < 0:
        return None
    atoms = []
    for line in text[idx + len(header):].splitlines()[:200]:
        if line.strip().startswith("Sum of atomic charges"):
            break
        m = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
        if m:
            atoms.append((m.group(2), float(m.group(3)), float(m.group(4))))
    if not atoms:
        return None
    return {"spin_li": sum(s for el, c, s in atoms if el == "Li"), "spin_solvent": sum(s for el, c, s in atoms if el != "Li"),
            "sum_spin": sum(s for el, c, s in atoms), "charge_li": sum(c for el, c, s in atoms if el == "Li"), "n_atoms": len(atoms)}


def parse(path: Path):
    if not path.exists():
        return {"exists": False}
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    m = re.search(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", t)
    return {"exists": True, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
            "scf_cycles": int(m.group(1)) if m else None, "scf_converged": "SCF CONVERGED AFTER" in t,
            "job_terminated": "ORCA TERMINATED NORMALLY" in t,
            "mulliken": pop(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), "loewdin": pop(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}


def main() -> None:
    ref = json.loads((EV / "U11_EA_R3_LI_ACCEPTANCE.json").read_text(encoding="utf-8"))
    ref_rows = {r["solvent"]: r for r in ref["rows"]}
    rows = []; out = {"schema": "uer.u11_ea_method_sensitivity/1.0",
                      "purpose": "EA17 frozen-geometry method/basis sensitivity for EC and DME: wB97X-D4/def2-TZVP and wB97X-D4/def2-TZVPD vs r2SCAN-3c, all SMD(acetonitrile), same r2SCAN-3c/SMD-optimized cation geometry",
                      "rows": []}
    for sol in ("ec", "dme", "acetonitrile", "dmc"):
        r3 = ref_rows[sol]
        mull = r3["population_diagnostics"]
        # reference r2SCAN-3c vertical at fixed geometry (from accepted vertical-SP assessment)
        rows.append({"system": sol, "method": "r2SCAN-3c", "basis": "def2-mTZVPP (r2SCAN-3c)", "state_type": "vertical_SP_at_cation_geometry",
                     "EA_vertical_eV": r3["EA_eV"], "S2_radical": r3["S2_last"], "li_spin_mulliken": mull.get("mulliken_li_fraction"), "li_spin_loewdin": mull.get("loewdin_li_fraction"),
                     "solvent_spin_mulliken": None, "solvent_spin_loewdin": None, "electron_localization": r3["electron_localization"],
                     "threshold_labels": "mulliken:" + ";".join(f"{t}:{v['mulliken']}" for t, v in sorted(mull.get("labels_by_threshold", {}).items(), key=lambda x: float(x[0]))),
                     "status": "REFERENCE_AVAILABLE", "note": r3["scientific_verdict"]})
        for basis in ("def2-tzvp", "def2-tzvpd"):
            c = parse(RES / f"ea17_{sol}_{basis}_cation_sp/job.out")
            r = parse(RES / f"ea17_{sol}_{basis}_radical_sp/job.out")
            row = {"system": sol, "method": "wB97X-D4", "basis": basis, "state_type": "vertical_SP_at_frozen_r2scan_geometry"}
            if c.get("E_Eh") is not None and r.get("E_Eh") is not None:
                ea = (c["E_Eh"] - r["E_Eh"]) * H
                m = r.get("mulliken") or {}; l = r.get("loewdin") or {}
                loc = acc.classify_localization(m.get("spin_li"), l.get("spin_li"), m.get("sum_spin"), l.get("sum_spin"))
                row.update({"EA_vertical_eV": round(ea, 4), "S2_radical": r.get("S2_last"), "li_spin_mulliken": round(m.get("spin_li"), 4), "li_spin_loewdin": round(l.get("spin_li"), 4),
                            "solvent_spin_mulliken": round(m.get("spin_solvent"), 4), "solvent_spin_loewdin": round(l.get("spin_solvent"), 4),
                            "li_charge_mulliken": round(m.get("charge_li"), 4), "li_charge_loewdin": round(l.get("charge_li"), 4),
                            "electron_localization": loc["electron_localization"], "population_reason": loc.get("reason"),
                            "li_fraction_mulliken": loc.get("mulliken_li_fraction"), "li_fraction_loewdin": loc.get("loewdin_li_fraction"),
                            "threshold_sensitive": loc.get("threshold_sensitive"), "threshold_labels": ";".join(f"{t}:{v['mulliken']}/{v['loewdin']}" for t, v in sorted(loc.get("labels_by_threshold", {}).items(), key=lambda x: float(x[0]))),
                            "cation_E_Eh": c["E_Eh"], "radical_E_Eh": r["E_Eh"], "cation_scf_cycles": c.get("scf_cycles"), "radical_scf_cycles": r.get("scf_cycles"),
                            "cation_terminated": c.get("job_terminated"), "radical_terminated": r.get("job_terminated"), "scf_converged": bool(c.get("scf_converged") and r.get("scf_converged")),
                            "stab_status": "NOT_RUN_for_fixed-geometry_SP", "frequency_status": "NOT_RUN_for_SP",
                            "status": "COMPLETE_PROVISIONAL" if (c.get("job_terminated") and r.get("job_terminated") and c.get("scf_converged") and r.get("scf_converged")) else "INCOMPLETE",
                            "note": "fixed geometry SP; no STAB/frequency; localization from Mulliken+Loewdin populations with threshold sensitivity"})
            else:
                row.update({"status": "NOT_AVAILABLE_YET", "EA_vertical_eV": None})
            rows.append(row)
    out["rows"] = rows
    (EV / "U11_EA_METHOD_SENSITIVITY.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    cols = ["system", "method", "basis", "state_type", "EA_vertical_eV", "S2_radical", "li_spin_mulliken", "li_spin_loewdin", "solvent_spin_mulliken", "solvent_spin_loewdin",
            "li_charge_mulliken", "li_charge_loewdin", "electron_localization", "population_reason", "threshold_sensitive", "threshold_labels", "status", "note"]
    with open(DOCS / "EA_METHOD_SENSITIVITY.csv", "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        for r in rows:
            w.writerow(r)
    # clean, self-consistent EA17 table (same columns) written both to the canonical deliverable and the EA17 copy
    for fname in ("EA_METHOD_SENSITIVITY.csv", "EA_METHOD_SENSITIVITY_EA17.csv"):
        with open(DOCS / fname, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
            for r in rows:
                w.writerow(r)
    for r in rows:
        print(r["system"], r["method"], r["basis"], "EA", r.get("EA_vertical_eV"), "S2", r.get("S2_radical"), "Li M/L", r.get("li_spin_mulliken"), r.get("li_spin_loewdin"), "solv M/L", r.get("solvent_spin_mulliken"), r.get("solvent_spin_loewdin"), "loc", r.get("electron_localization"), r.get("status"))


if __name__ == "__main__":
    main()
