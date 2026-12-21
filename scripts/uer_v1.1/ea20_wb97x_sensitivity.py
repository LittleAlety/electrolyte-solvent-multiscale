#!/usr/bin/env python3
"""EA20 fixed-geometry wB97X-D4/def2-TZVP sensitivity for n=2 CN=3 and CN=4 (r2SCAN geometry):
vertical EA, Mulliken/Loewdin spin localization and threshold sensitivity. Reads raw job.out."""
from __future__ import annotations
import importlib.util, json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
JOBS = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
_spec = importlib.util.spec_from_file_location("ea_state_acceptance", Path(__file__).with_name("ea_state_acceptance.py"))
acc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(acc)

PAIRS = {"CN3_bidentate_plus_monodentate": {"cation": "ea20_li_dme2_wb97x_tzvp_cation_sp", "radical": "ea20_li_dme2_wb97x_tzvp_radical_sp", "r2scan_EA": 0.8150, "r2scan_Li_loewdin": 0.7888},
         "CN4_two_bidentate": {"cation": "ea20_li_dme2_2bi_wb97x_tzvp_cation_sp", "radical": "ea20_li_dme2_2bi_wb97x_tzvp_radical_sp", "r2scan_EA": 0.2968, "r2scan_Li_loewdin": 0.6623}}


def pop(t, header):
    idx = t.rfind(header)
    if idx < 0 and header.endswith(" AND SPIN POPULATIONS"):
        idx = t.rfind(header[:-len(" AND SPIN POPULATIONS")])
    if idx < 0:
        return None
    hdr = header if t.rfind(header) >= 0 else header[:-len(" AND SPIN POPULATIONS")]
    atoms = []
    for line in t[idx + len(hdr):].splitlines()[:200]:
        if line.strip().startswith("Sum of atomic charges"):
            break
        m = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)(?:\s+(-?\d+\.\d+))?", line)
        if m:
            atoms.append((m.group(2), float(m.group(3)), float(m.group(4)) if m.group(4) is not None else 0.0))
    if not atoms:
        return None
    return {"n_atoms": len(atoms), "q_li": sum(q for e, q, s in atoms if e == "Li"), "q_solv": sum(q for e, q, s in atoms if e != "Li"),
            "spin_li": sum(s for e, q, s in atoms if e == "Li"), "spin_solv": sum(s for e, q, s in atoms if e != "Li"), "sum_spin": sum(s for e, q, s in atoms)}


def parse(n):
    p = RES / n / "job.out"
    if not p.exists():
        return {"exists": False}
    t = p.read_text(encoding="utf-8", errors="replace"); e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t); s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    inp = (JOBS / n / "job.inp").read_text(encoding="utf-8", errors="replace") if (JOBS / n / "job.inp").exists() else ""
    return {"exists": True, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None, "terminated": "ORCA TERMINATED NORMALLY" in t, "scf_converged": "SCF CONVERGED AFTER" in t,
            "charge_mult_input": ("1 1" if "xyzfile 1 1" in inp else ("0 2" if "xyzfile 0 2" in inp else None)), "method_line": inp.splitlines()[0].strip() if inp else None,
            "mulliken": pop(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), "loewdin": pop(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}


def main():
    out = {"schema": "uer.u11_ea20_wb97x_sensitivity/1.0", "method": "wB97X-D4/def2-TZVP TightSCF SlowConv SMD(acetonitrile) single points at frozen r2SCAN-3c/SMD optimized cation geometries (fixed geometry)", "hartree_to_eV": H, "rows": []}
    for name, sp in PAIRS.items():
        c = parse(sp["cation"]); r = parse(sp["radical"])
        row = {"candidate": name, "cation_sp": c, "radical_sp": r, "r2scan3c_vertical_EA_eV": sp["r2scan_EA"], "r2scan3c_Li_loewdin_vertical": sp["r2scan_Li_loewdin"]}
        if c.get("exists") and r.get("exists") and c.get("E_Eh") is not None and r.get("E_Eh") is not None:
            ea = (c["E_Eh"] - r["E_Eh"]) * H
            m, l = r.get("mulliken") or {}, r.get("loewdin") or {}
            loc = acc.classify_localization(m.get("spin_li"), l.get("spin_li"), m.get("sum_spin"), l.get("sum_spin"))
            row.update({"EA_vertical_eV": round(ea, 4), "shift_vs_r2scan_eV": round(ea - sp["r2scan_EA"], 4),
                        "radical_S2": r.get("S2_last"), "spin_fraction_on_Li_mulliken": loc.get("mulliken_li_fraction"), "spin_fraction_on_Li_loewdin": loc.get("loewdin_li_fraction"),
                        "spin_on_solvent_mulliken": round(m.get("spin_solv"), 4) if m.get("spin_solv") is not None else None,
                        "spin_on_solvent_loewdin": round(l.get("spin_solv"), 4) if l.get("spin_solv") is not None else None,
                        "attachment_fraction_on_Li_mulliken": round(c["mulliken"]["q_li"] - m.get("q_li"), 4) if c.get("mulliken") and m else None,
                        "attachment_fraction_on_Li_loewdin": round(c["loewdin"]["q_li"] - l.get("q_li"), 4) if c.get("loewdin") and l else None,
                        "electron_localization_default": loc["electron_localization"], "threshold_sensitive": loc.get("threshold_sensitive"), "labels_by_threshold": loc.get("labels_by_threshold"),
                        "QC": {"terminated_both": bool(c.get("terminated") and r.get("terminated")), "scf_converged_both": bool(c.get("scf_converged") and r.get("scf_converged")),
                               "cation_charge_plus1": bool(c.get("mulliken") and abs(c["mulliken"]["q_li"] + c["mulliken"]["q_solv"] - 1.0) < 1e-3),
                               "radical_charge_zero": bool(m and abs(m.get("q_li", 0) + m.get("q_solv", 0)) < 1e-3),
                               "spin_conserved": bool(m and l and abs(m["sum_spin"] - 1.0) <= 0.05 and abs(l["sum_spin"] - 1.0) <= 0.05),
                               "S2_doublet_ok": bool(r.get("S2_last") is not None and abs(r["S2_last"] - 0.75) <= 0.05),
                               "atom_count_equal": bool(c.get("mulliken") and m and c["mulliken"]["n_atoms"] == m.get("n_atoms")),
                               "method_inputs_ok": bool(c.get("method_line") and "wB97X-D4" in c["method_line"] and "def2-TZVP" in c["method_line"] and c.get("charge_mult_input") == "1 1" and r.get("charge_mult_input") == "0 2")},
                        "status": "PROVISIONAL_FIXED_GEOMETRY_SP_ONLY"})
            row["QC"]["all_pass"] = all(bool(v) for v in row["QC"].values())
        out["rows"].append(row)
    (EV / "U11_EA20_WB97X_SENSITIVITY.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        print(r["candidate"], "EA", r.get("EA_vertical_eV"), "shift", r.get("shift_vs_r2scan_eV"), "Li M/L", r.get("spin_fraction_on_Li_mulliken"), r.get("spin_fraction_on_Li_loewdin"),
              "solv M/L", r.get("spin_on_solvent_mulliken"), r.get("spin_on_solvent_loewdin"), "attach M/L", r.get("attachment_fraction_on_Li_mulliken"), r.get("attachment_fraction_on_Li_loewdin"),
              "loc", r.get("electron_localization_default"), "thr", r.get("threshold_sensitive"), "labels", r.get("labels_by_threshold"), "QC", r.get("QC"))


if __name__ == "__main__":
    main()
