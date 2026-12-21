#!/usr/bin/env python3
"""EA12 R3 (preliminary, repaired in EA13): Li+ coordination vertical electron affinity and
dynamic state acceptance. Round 173 original output (U11_EA_R3_LI.json) is retained; this
script writes a separate acceptance record U11_EA_R3_LI_ACCEPTANCE.json and
docs/EA_STATE_ACCEPTANCE.csv. No verdict/EA/spin number is hard-coded: every label is computed
from parsed ORCA outputs and from the frozen bare-solvent reference file.
"""
from __future__ import annotations
import csv, importlib.util, json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"
H = 27.211386245988

# load pure acceptance module from same directory
_spec = importlib.util.spec_from_file_location("ea_state_acceptance", Path(__file__).with_name("ea_state_acceptance.py"))
acc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(acc)

BARE_REF = EV / "U11_EA_UNIFIED_R2SCAN3C.json"
FREEZE = EV / "U11_EA_BARE_REFERENCE_FREEZE.json"
SPECS = {
    "acetonitrile": {"cation_job": "ea_r3_li_acetonitrile_cation_opt", "cation_id": 5259783, "radical_dir": "ea_r3_li_acetonitrile_radical_sp", "radical_id": 5259956},
    "dme": {"cation_job": "ea_r3_li_dme_cation_opt", "cation_id": 5259787, "radical_dir": "ea_r3_li_dme_radical_sp", "radical_id": 5259957},
    "ec": {"cation_job": "ea_r3_li_ec_cation_opt", "cation_id": 5259791, "radical_dir": "ea_r3_li_ec_radical_sp", "radical_id": 5260043},
    "dmc": {"cation_job": "ea_r3_li_dmc_cation_opt", "cation_id": 5259796, "radical_dir": "ea_r3_li_dmc_radical_sp", "radical_id": 5260044},
}


def read_xyz(path: Path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(L[0].strip())
    atoms = []
    for l in L[2:2 + n]:
        t = l.split()
        atoms.append((t[0], float(t[1]), float(t[2]), float(t[3])))
    return atoms


def parse_population(t: str, header: str):
    idx = t.rfind(header)
    if idx < 0:
        return None
    atoms = []
    for line in t[idx + len(header):].splitlines()[:200]:
        if line.strip().startswith("Sum of atomic charges"):
            break
        mm = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
        if mm:
            atoms.append({"index": int(mm.group(1)), "element": mm.group(2), "charge": float(mm.group(3)), "spin": float(mm.group(4))})
    if not atoms:
        return None
    li = [a for a in atoms if a["element"] == "Li"]
    return {"spin_li": sum(a["spin"] for a in li), "spin_solvent": sum(a["spin"] for a in atoms if a["element"] != "Li"),
            "sum_spin": sum(a["spin"] for a in atoms), "charge_li": sum(a["charge"] for a in li), "n_atoms": len(atoms)}


def parse_out(path: Path, is_opt: bool) -> dict:
    rec = {"exists": path.exists()}
    if not rec["exists"]:
        return rec
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    scf_ok = ("SCF CONVERGED AFTER" in t)
    # if the very last SCF status is a failure, or there is no convergence marker, treat as not converged
    last_fail = t.rfind("SCF NOT CONVERGED")
    last_ok = t.rfind("SCF CONVERGED AFTER")
    scf_converged = bool(scf_ok and last_ok > last_fail)
    rec.update({"E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
                "job_terminated": "ORCA TERMINATED NORMALLY" in t, "scf_converged": scf_converged,
                "opt_converged": ("THE OPTIMIZATION HAS CONVERGED" in t) if is_opt else None})
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    # frequencies: present only if a VIBRATIONAL FREQUENCIES block exists
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", t, flags=re.S))
    if blocks:
        freqs = []
        for line in blocks[-1].group(1).splitlines():
            mm = re.match(r"\s*(\d+):\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
            if mm:
                freqs.append(float(mm.group(2)))
        vib = freqs[6:]
        rec["n_vibrational_modes"] = len(vib)
        rec["n_imaginary"] = sum(1 for f in vib if f < -0.5)
        rec["frequency_verified"] = bool(rec["job_terminated"] and rec["opt_converged"] and rec["n_imaginary"] == 0 and len(vib) > 0)
        m = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
        rec["ZPE_Eh"] = float(m.group(1)) if m else None
    else:
        rec["frequency_verified"] = False
    rec["mulliken"] = parse_population(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS")
    rec["loewdin"] = parse_population(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")
    return rec


def parse_stab(path: Path) -> dict:
    rec = {"exists": path.exists(), "stable": None, "converged": False, "lowest_eigenvalue": None, "reason": None}
    if not rec["exists"]:
        rec["reason"] = "STAB_OUTPUT_MISSING"
        return rec
    t = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+\-]+)\s+indicates that the wavefunction is\s+(stable|unstable)", t)
    if m and ("did not converge" not in t.lower()):
        rec.update({"stable": m.group(2) == "stable", "converged": True, "lowest_eigenvalue": float(m.group(1)),
                    "job_terminated": "ORCA TERMINATED NORMALLY" in t})
    else:
        rec["reason"] = "STAB_NOT_CONVERGED"
    return rec


def load_bare_reference() -> dict:
    if not BARE_REF.exists():
        return {"ok": False, "reason": "REFERENCE_FILE_MISSING", "path": str(BARE_REF)}
    raw = json.loads(BARE_REF.read_text(encoding="utf-8"))
    actual = acc.sha256_file(BARE_REF)
    if FREEZE.exists():
        fr = json.loads(FREEZE.read_text(encoding="utf-8"))
        expected = fr.get("sha256")
        ref = acc.reference_status(BARE_REF, expected)
        frozen_values = fr.get("values")
    else:
        ref = {"ok": True, "reason": "NO_BASELINE_YET", "actual_sha256": actual, "expected_sha256": None}
        frozen_values = None
        values = {r["solvent"]: r.get("EA_eV") for r in raw.get("rows", [])}
        FREEZE.write_text(json.dumps({"schema": "uer.u11_ea_bare_reference_freeze/1.0", "source_file": "08_evidence/07_分子间相互作用/U11_EA_UNIFIED_R2SCAN3C.json",
                                      "sha256": actual, "protocol": raw.get("protocol"), "solvation_protocol": "SMD(acetonitrile) implicit continuum",
                                      "level": "r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile), adiabatic electronic EA = E(neutral)-E(anion)",
                                      "geometry": "neutral and anion separately optimized at r2SCAN-3c/SMD(acetonitrile)",
                                      "values": values, "note": raw.get("note")}, indent=2, ensure_ascii=False), encoding="utf-8")
    values = frozen_values if frozen_values is not None else {r["solvent"]: r.get("EA_eV") for r in raw.get("rows", [])}
    return {"ok": bool(ref["ok"]), "reason": ref["reason"], "path": "08_evidence/07_分子间相互作用/U11_EA_UNIFIED_R2SCAN3C.json",
            "sha256": actual, "expected_sha256": ref.get("expected_sha256"), "protocol": raw.get("protocol"),
            "solvation_protocol": "SMD(acetonitrile) implicit continuum", "level": "r2SCAN-3c/SMD(acetonitrile) Opt adiabatic electronic EA",
            "geometry": "neutral and anion separately optimized at r2SCAN-3c/SMD(acetonitrile)", "bare_EA_eV": values}


def main() -> None:
    bare = load_bare_reference()
    rows, assessed = [], []
    for sol, sp in SPECS.items():
        cat = parse_out(RES / sp["cation_job"] / "job.out", is_opt=True)
        rad = parse_out(RES / sp["radical_dir"] / "job.out", is_opt=False)
        # geometry consistency: cation final geometry vs radical SP input geometry
        g_cat = RES / sp["cation_job"] / "job.xyz"
        g_rad_in = JOBS / sp["radical_dir"] / "job.xyz"
        gm = acc.compare_geometries(read_xyz(g_cat) if g_cat.exists() else [], read_xyz(g_rad_in) if g_rad_in.exists() else [])
        ea = None
        if cat.get("E_Eh") is not None and rad.get("E_Eh") is not None:
            ea = (cat["E_Eh"] - rad["E_Eh"]) * H
        mull = rad.get("mulliken") or {}
        loew = rad.get("loewdin") or {}
        rec = {
            "solvent": sol,
            "cation": {"job_terminated": bool(cat.get("job_terminated")), "scf_converged": bool(cat.get("scf_converged")),
                       "geometry_converged": bool(cat.get("opt_converged")), "E_Eh": cat.get("E_Eh"), "job_id": sp["cation_id"]},
            "radical": {"job_terminated": bool(rad.get("job_terminated")), "scf_converged": bool(rad.get("scf_converged")),
                        "geometry_converged": None, "frequency_verified": bool(rad.get("frequency_verified")),
                        "stable": None,  # no STAB job for the Li complexes: NOT_ASSESSED, not a pass
                        "E_Eh": rad.get("E_Eh"), "S2_last": rad.get("S2_last"), "job_id": sp["radical_id"],
                        "mulliken_spin_li": mull.get("spin_li"), "mulliken_spin_solvent": mull.get("spin_solvent"),
                        "mulliken_sum_spin": mull.get("sum_spin"), "mulliken_charge_li": mull.get("charge_li"),
                        "loewdin_spin_li": loew.get("spin_li"), "loewdin_spin_solvent": loew.get("spin_solvent"),
                        "loewdin_sum_spin": loew.get("sum_spin")},
            "geometry_match": gm,
            "EA_eV": round(ea, 4) if ea is not None else None,
            "reference_ok": bool(bare["ok"]),
        }
        a = acc.assess_record(rec)
        a["job_ids"] = {"cation": sp["cation_id"], "radical": sp["radical_id"]}
        a["bare_reference_EA_eV"] = bare.get("bare_EA_eV", {}).get(sol) if bare.get("bare_EA_eV") else None
        # NOTE: bare reference here is adiabatic SMD while this EA is vertical at cation geometry;
        # they are DIFFERENT definitions and must not be subtracted as a coordination gain (EA14).
        a["definition"] = "vertical EA of Li+-complex at cation-optimized geometry, r2SCAN-3c/SMD(acetonitrile), electronic energy only"
        a["geometry_match"] = gm
        assessed.append(a)
        rows.append({**rec, "assessment": a, "raw_cation_out": str((RES / sp["cation_job"] / "job.out").relative_to(WS)),
                     "raw_radical_out": str((RES / sp["radical_dir"] / "job.out").relative_to(WS))})
    agg = acc.aggregate_verdict(assessed, expected_n=4, reference_ok=bool(bare["ok"]))

    # ---- relaxed one-electron-reduced complexes (charge 0, mult 2, Opt AnFreq) + STAB ----
    relaxed_assessed = []
    for sol, sp in SPECS.items():
        cat = parse_out(RES / sp["cation_job"] / "job.out", is_opt=True)
        rad = parse_out(RES / f"ea_r3_li_{sol}_radical_opt" / "job.out", is_opt=True)
        stab = parse_stab(RES / f"ea_r3_li_{sol}_radical_stab" / "job.out")
        g_cat = RES / sp["cation_job"] / "job.xyz"
        g_rad_in = JOBS / f"ea_r3_li_{sol}_radical_opt" / "job.xyz"
        gm = acc.compare_geometries(read_xyz(g_cat) if g_cat.exists() else [], read_xyz(g_rad_in) if g_rad_in.exists() else [])
        ea = None
        if cat.get("E_Eh") is not None and rad.get("E_Eh") is not None:
            ea = (cat["E_Eh"] - rad["E_Eh"]) * H
        mull = rad.get("mulliken") or {}
        loew = rad.get("loewdin") or {}
        stable_val = stab.get("stable") if stab.get("converged") else None
        rec = {
            "solvent": sol,
            "cation": {"job_terminated": bool(cat.get("job_terminated")), "scf_converged": bool(cat.get("scf_converged")),
                       "geometry_converged": bool(cat.get("opt_converged")), "E_Eh": cat.get("E_Eh"), "job_id": sp["cation_id"]},
            "radical": {"job_terminated": bool(rad.get("job_terminated")), "scf_converged": bool(rad.get("scf_converged")),
                        "geometry_converged": bool(rad.get("opt_converged")), "frequency_verified": bool(rad.get("frequency_verified")),
                        "stable": stable_val, "stab_lowest_eigenvalue": stab.get("lowest_eigenvalue"), "stab_converged": stab.get("converged"),
                        "E_Eh": rad.get("E_Eh"), "S2_last": rad.get("S2_last"), "n_imaginary": rad.get("n_imaginary"),
                        "mulliken_spin_li": mull.get("spin_li"), "mulliken_spin_solvent": mull.get("spin_solvent"),
                        "mulliken_sum_spin": mull.get("sum_spin"), "mulliken_charge_li": mull.get("charge_li"),
                        "loewdin_spin_li": loew.get("spin_li"), "loewdin_spin_solvent": loew.get("spin_solvent"),
                        "loewdin_sum_spin": loew.get("sum_spin")},
            "geometry_match": gm,
            "EA_eV": round(ea, 4) if ea is not None else None,
            "reference_ok": bool(bare["ok"]),
        }
        a = acc.assess_record(rec)
        a["state_type"] = "relaxed_reduced_complex_Opt_AnFreq_with_STAB"
        a["stab_lowest_eigenvalue"] = stab.get("lowest_eigenvalue")
        a["geometry_match"] = gm
        relaxed_assessed.append(a)
    agg_relaxed = acc.aggregate_verdict(relaxed_assessed, expected_n=4, reference_ok=bool(bare["ok"]))
    out = {"schema": "uer.u11_ea_r3_li_acceptance/1.0",
           "purpose": "EA13 repaired dynamic acceptance for the vertical Li+-solvent complex records and the relaxed one-electron-reduced complexes (Round 173 data re-audited; original U11_EA_R3_LI.json retained unchanged)",
           "bare_reference": bare, "rows": assessed, "aggregate": agg, "relaxed_rows": relaxed_assessed, "relaxed_aggregate": agg_relaxed,
           "note": "top-level conclusions are produced by aggregate_verdict from the parsed gates; no outcome is hard-coded. Vertical SP records: no frequency verification and STAB was not run on the unrelaxed geometry -> PROVISIONAL. Relaxed records: frequency verification (0 imaginary) and STAB at the relaxed minimum were both parsed from job.out.",
           "corrigendum": "Round 173 U11_EA_R3_LI.json 'delta_vs_bare_eV' compared a vertical complex EA with an adiabatic bare-solvent EA and must not be interpreted as a coordination gain; EA14 definition audit supersedes that interpretation. Original numbers and verdict text retained for history."}
    (EV / "U11_EA_R3_LI_ACCEPTANCE.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    # CSV deliverable: both vertical SP and relaxed reduced-complex records
    cols = ["state_type", "solvent", "job_terminated", "scf_converged", "geometry_converged", "frequency_verified", "wavefunction_stable",
            "spin_purity", "population_available", "electron_localization", "target_state_eligible", "scientific_verdict",
            "calculation_complete", "EA_eV", "S2_last", "geometry_match_max_displacement_A", "geometry_hash_equal",
            "mulliken_li_fraction", "loewdin_li_fraction", "stab_status", "stab_lowest_eigenvalue"]
    with open(DOCS / "EA_STATE_ACCEPTANCE.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for stype, group in (("vertical_radical_SP_at_cation_geometry", assessed), ("relaxed_reduced_complex_Opt_AnFreq_STAB", relaxed_assessed)):
            for a in group:
                pd = a["population_diagnostics"]
                w.writerow({"state_type": stype, "solvent": a["solvent"], "job_terminated": a["job_terminated"], "scf_converged": a["scf_converged"],
                            "geometry_converged": a["geometry_converged"], "frequency_verified": a["frequency_verified"],
                            "wavefunction_stable": a["wavefunction_stable"], "spin_purity": a["spin_purity"],
                            "population_available": a["population_available"], "electron_localization": a["electron_localization"],
                            "target_state_eligible": a["target_state_eligible"], "scientific_verdict": a["scientific_verdict"],
                            "calculation_complete": a["calculation_complete"], "EA_eV": a["EA_eV"], "S2_last": a["S2_last"],
                            "geometry_match_max_displacement_A": a["geometry_match"].get("max_displacement_A"),
                            "geometry_hash_equal": a["geometry_match"].get("hash_equal"),
                            "mulliken_li_fraction": pd.get("mulliken_li_fraction"), "loewdin_li_fraction": pd.get("loewdin_li_fraction"),
                            "stab_status": a["stab_status"], "stab_lowest_eigenvalue": a.get("stab_lowest_eigenvalue")})
    for label, group, aggregate in (("VERTICAL", assessed, agg), ("RELAXED", relaxed_assessed, agg_relaxed)):
        for a in group:
            print(label, a["solvent"], a["scientific_verdict"], "| eligible", a["target_state_eligible"], "| loc", a["electron_localization"], "| EA", a["EA_eV"])
        print(label, "AGGREGATE:", aggregate["scientific_conclusion"])
    print("bare ref:", bare["reason"], bare["sha256"][:16] if bare.get("sha256") else None)


if __name__ == "__main__":
    main()
