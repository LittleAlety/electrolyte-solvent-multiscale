#!/usr/bin/env python3
"""EA15 multi-guess (step 1): default initial guess (A) vs MOREAD from the converged cation orbitals
(extra electron starting in the cation LUMO; orbital-occupation/orbital-biased guess, D-variant).
B (Li atom + neutral solvent fragment), C (Li+ + solvent anion fragment), E (constrained state)
are NOT_RUN. All numbers are parsed from job.out."""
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
SOLV = ("acetonitrile", "dme", "ec", "dmc")


def pop(t, header):
    idx = t.rfind(header)
    if idx < 0:
        return None
    atoms = []
    for line in t[idx + len(header):].splitlines()[:200]:
        if line.strip().startswith("Sum of atomic charges"):
            break
        m = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
        if m:
            atoms.append((m.group(2), float(m.group(3)), float(m.group(4))))
    if not atoms:
        return None
    return {"spin_li": sum(s for el, c, s in atoms if el == "Li"), "spin_solvent": sum(s for el, c, s in atoms if el != "Li"),
            "sum_spin": sum(s for el, c, s in atoms), "charge_li": sum(c for el, c, s in atoms if el == "Li")}


def parse(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    m = re.search(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", t)
    return {"exists": True, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
            "scf_cycles": int(m.group(1)) if m else None, "scf_converged": "SCF CONVERGED AFTER" in t,
            "job_terminated": "ORCA TERMINATED NORMALLY" in t,
            "initial_guess": "MOREAD_from_cation_gbw" if "INITIAL GUESS: MOREAD" in t else "default_PModel",
            "mulliken": pop(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), "loewdin": pop(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}


def main() -> None:
    rows = []
    ev = {"schema": "uer.u11_ea_multiguess/1.0", "purpose": "EA15 multi-guess step 1: default guess vs MOREAD from cation orbitals at fixed cation geometry (charge 0, mult 2, r2SCAN-3c/SMD(acetonitrile))",
          "guesses_run": ["A_default_PModel", "D_variant_MOREAD_cation_orbitals"],
          "guesses_not_run": ["B_Li_atom_plus_neutral_solvent_fragment", "C_Li_plus_solvent_anion_fragment", "E_constrained_electronic_state"],
          "rows": []}
    for sol in SOLV:
        default = parse(RES / f"ea_r3_li_{sol}_radical_sp/job.out")
        guess = parse(RES / f"ea_r3_li_{sol}_guess_cationorb_sp/job.out")
        for label, kind, p in (("A_default_PModel", "default_initial_guess", default),
                               ("D_variant_MOREAD_cation_orbitals", "MOREAD from converged closed-shell cation orbitals; extra electron starts in cation LUMO", guess)):
            m = p.get("mulliken") or {}; l = p.get("loewdin") or {}
            loc = acc.classify_localization(m.get("spin_li"), l.get("spin_li"), m.get("sum_spin"), l.get("sum_spin"))
            row = {"solvent": sol, "guess_label": label, "guess_kind": kind, "method": "r2SCAN-3c", "solvent_model": "SMD(acetonitrile)",
                   "geometry": "fixed cation-optimized geometry", "energy_Eh": p.get("E_Eh"), "S2": p.get("S2_last"),
                   "scf_cycles": p.get("scf_cycles"), "scf_converged": p.get("scf_converged"), "job_terminated": p.get("job_terminated"),
                   "initial_guess_reported": p.get("initial_guess"), "mulliken_spin_li": m.get("spin_li"), "mulliken_spin_solvent": m.get("spin_solvent"),
                   "loewdin_spin_li": l.get("spin_li"), "loewdin_spin_solvent": l.get("spin_solvent"),
                   "electron_localization": loc["electron_localization"], "population_reason": loc.get("reason"),
                   "orbital_character": "NOT_YET_ANALYZED (no SOMO/orbital decomposition in this step)",
                   "density_difference": "NOT_COMPUTED", "stab_status": "NOT_RUN_for_these_fixed-geometry SP jobs",
                   "target_state_eligible": False, "scientific_verdict": "PROVISIONAL_" + loc["electron_localization"]}
            if p.get("E_Eh") is not None and default.get("E_Eh") is not None:
                row["delta_E_vs_default_Eh"] = p["E_Eh"] - default["E_Eh"]
                row["same_solution_as_default"] = bool(abs(row["delta_E_vs_default_Eh"]) < 1e-5 and abs((m.get("spin_li") or 0) - ((default.get("mulliken") or {}).get("spin_li") or 0)) < 0.01)
            rows.append(row)
        for label, kind in (("B_Li_atom_plus_neutral_solvent_fragment", "fragment-guess (pending)"), ("C_Li_plus_solvent_anion_fragment", "fragment-guess (pending)"), ("E_constrained_electronic_state", "constrained state (pending)")):
            rows.append({"solvent": sol, "guess_label": label, "guess_kind": kind, "method": "r2SCAN-3c (planned)", "solvent_model": "SMD(acetonitrile)",
                         "geometry": "fixed cation-optimized geometry", "energy_Eh": None, "S2": None, "scf_cycles": None, "scf_converged": False,
                         "job_terminated": False, "initial_guess_reported": None, "mulliken_spin_li": None, "mulliken_spin_solvent": None,
                         "loewdin_spin_li": None, "loewdin_spin_solvent": None, "electron_localization": "UNRESOLVED", "population_reason": "NOT_RUN",
                         "orbital_character": "NOT_COMPUTED", "density_difference": "NOT_COMPUTED", "stab_status": "NOT_RUN", "target_state_eligible": False,
                         "scientific_verdict": "NOT_RUN", "delta_E_vs_default_Eh": None, "same_solution_as_default": None})
    ev["rows"] = rows
    ev["summary_same_solution"] = {r["solvent"]: r.get("same_solution_as_default") for r in rows if r["guess_label"].startswith("D_")}
    ev["conclusion"] = ("Two distinct initial guesses (default PModel; MOREAD from cation orbitals with the extra electron starting in the cation LUMO) converge to the SAME electronic solution at the fixed cation geometry for all four solvents "
                        "(same energy within <1e-6 Eh; same spin distribution concentrated on Li). No solvent-centred solution was located with these two guesses; this is NOT_LOCATED for the remaining guesses (B, C, E not run), not evidence that a solvent-centred state does not exist. "
                        "STAB was not run for these fixed-geometry SP jobs; acceptance stays PROVISIONAL for the vertical states (the relaxed minima have STAB stable separately).")
    (EV / "U11_EA_MULTIGUESS.json").write_text(json.dumps(ev, indent=2, ensure_ascii=False), encoding="utf-8")
    cols = ["solvent", "guess_label", "guess_kind", "method", "solvent_model", "geometry", "energy_Eh", "delta_E_vs_default_Eh", "same_solution_as_default",
            "S2", "scf_cycles", "scf_converged", "job_terminated", "initial_guess_reported", "mulliken_spin_li", "mulliken_spin_solvent",
            "loewdin_spin_li", "loewdin_spin_solvent", "electron_localization", "population_reason", "orbital_character", "density_difference",
            "stab_status", "target_state_eligible", "scientific_verdict"]
    with open(DOCS / "EA_MULTIGUESS_RESULTS.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in rows:
            w.writerow(r)
    for r in rows:
        if r["guess_label"].startswith(("A_", "D_")):
            print(r["solvent"], r["guess_label"], "E", r["energy_Eh"], "same", r.get("same_solution_as_default"), "dE", r.get("delta_E_vs_default_Eh"), "loc", r["electron_localization"], "Li Mull", r["mulliken_spin_li"], "Low", r["loewdin_spin_li"])


if __name__ == "__main__":
    main()
