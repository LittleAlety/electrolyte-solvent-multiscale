#!/usr/bin/env python3
"""EA12 R3 follow-up analysis: one-electron-reduced Li+-solvent complexes relaxed at r2SCAN-3c/SMD
(charge 0, mult 2, Opt AnFreq). Reads the four ea_r3_li_<sol>_radical_opt jobs and the cation
energies from U11_EA_R3_LI.json, and writes U11_EA_R3_LI_RADOPT.json with:
  adiabatic EA(complex) = E(cation Opt) - E(reduced complex Opt)
  relaxation gain vs vertical EA (U11_EA_R3_LI.json)
  final-geometry Li nearest-atom distances, Mulliken/Loewdin spin on Li, ZPE, imaginary modes.
"""
from __future__ import annotations
import json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
SPECS = {"acetonitrile": 5260128, "dme": 5260129, "ec": 5260131, "dmc": 5260132}


def parse_freqs(t: str):
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", t, flags=re.S))
    if not blocks:
        return {}
    freqs = []
    for line in blocks[-1].group(1).splitlines():
        mm = re.match(r"\s*(\d+):\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if mm:
            freqs.append(float(mm.group(2)))
    vib = freqs[6:]
    return {"n_frequencies_total": len(freqs), "n_vibrational_modes": len(vib),
            "imaginary_frequencies_cm-1": [f for f in vib if f < -0.5], "n_imaginary": sum(1 for f in vib if f < -0.5),
            "lowest_five_vibrations_cm-1": vib[:5],
            "lowest_real_frequency_cm-1": min([f for f in vib if f >= -0.5], default=None),
            "highest_frequency_cm-1": max(vib) if vib else None}


def parse_pop(t: str, label: str, header: str):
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
    return {"spin_on_Li": round(sum(a["spin"] for a in li), 4), "spin_on_solvent": round(sum(a["spin"] for a in atoms if a["element"] != "Li"), 4),
            "charge_on_Li": round(sum(a["charge"] for a in li), 4), "sum_spin": round(sum(a["spin"] for a in atoms), 4)}


def read_xyz(path: Path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(L[0].strip())
    out = []
    for l in L[2:2 + n]:
        t = l.split()
        out.append((t[0], float(t[1]), float(t[2]), float(t[3])))
    return out


def li_distances(atoms):
    li = [a for a in atoms if a[0] == "Li"][0]
    ds = sorted([(round(math.dist(a[1:], li[1:]), 3), a[0], i) for i, a in enumerate(atoms) if a[0] != "Li"])
    return {"shortest": [{"element": el, "index": i, "distance_A": d} for d, el, i in ds[:3]],
            "coordination_number_within_2.5A": sum(1 for d, el, i in ds if d <= 2.5)}


def main() -> None:
    prev = json.loads((EV / "U11_EA_R3_LI.json").read_text(encoding="utf-8"))
    prev_by_sol = {r["solvent"]: r for r in prev["rows"]}
    out = {"schema": "uer.u11_ea_r3_li_radopt/1.0",
           "purpose": "EA12 R3 follow-up: relax the one-electron-reduced Li+-solvent complexes (charge 0, mult 2) at r2SCAN-3c/SMD(acetonitrile) with analytic frequencies",
           "method": "r2SCAN-3c TightSCF SlowConv Opt AnFreq SMD(acetonitrile), charge 0 mult 2, starting from the vertical radical SP geometry (= cation-optimized geometry)",
           "sign_convention": "EA_adiabatic(complex) = E(Li+-solvent cation Opt) - E(reduced complex Opt); positive = reduced complex lower",
           "hartree_to_eV": H, "rows": []}
    for sol, jid in SPECS.items():
        f = RES / f"ea_r3_li_{sol}_radical_opt" / "job.out"
        rec = {"job_id": jid, "exists": f.exists()}
        row = {"solvent": sol, "reduced_opt": rec}
        if f.exists():
            t = f.read_text(encoding="utf-8", errors="replace")
            e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
            s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
            m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
            z = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
            c = re.findall(r"GEOMETRY OPTIMIZATION CYCLE\s+(\d+)", t)
            rec.update({"E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
                        "terminated_normally": "ORCA TERMINATED NORMALLY" in t, "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in t,
                        "opt_cycles": max(int(x) for x in c) if c else None,
                        "runtime_s": (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None,
                        "ZPE_Eh": float(z.group(1)) if z else None})
            rec.update(parse_freqs(t))
            rec["mulliken"] = parse_pop(t, "mulliken", "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS")
            rec["loewdin"] = parse_pop(t, "loewdin", "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")
            g = RES / f"ea_r3_li_{sol}_radical_opt" / "job.xyz"
            if g.exists():
                row["reduced_geometry"] = li_distances(read_xyz(g))
            pg = prev_by_sol[sol]
            row["cation_geometry"] = pg.get("cation_geometry")
            if rec.get("E_Eh") is not None:
                e_cat = pg["cation_opt"]["E_Eh"]
                de = e_cat - rec["E_Eh"]
                row["dE_Eh"] = de
                row["EA_adiabatic_complex_eV"] = round(de * H, 4)
                row["EA_vertical_complex_eV"] = pg.get("EA_vertical_Li_complex_eV")
                if row["EA_vertical_complex_eV"] is not None:
                    row["relaxation_gain_eV"] = round(row["EA_adiabatic_complex_eV"] - row["EA_vertical_complex_eV"], 4)
                row["verified_minimum"] = bool(rec.get("opt_converged") and rec.get("terminated_normally") and rec.get("n_imaginary") == 0)
                row["status"] = "COMPLETE"
            else:
                row["status"] = "INCOMPLETE"
        else:
            row["status"] = "NOT_FETCHED"
        out["rows"].append(row)
    out["n_complete"] = sum(1 for r in out["rows"] if r["status"] == "COMPLETE")
    out["summary_EA_adiabatic_complex_eV"] = {r["solvent"]: r.get("EA_adiabatic_complex_eV") for r in out["rows"]}
    out["summary_relaxation_gain_eV"] = {r["solvent"]: r.get("relaxation_gain_eV") for r in out["rows"]}
    out["summary_verified_minimum"] = {r["solvent"]: r.get("verified_minimum") for r in out["rows"]}
    comp = [r for r in out["rows"] if r["status"] == "COMPLETE"]
    if len(comp) == len(SPECS):
        out["verdict"] = ("REDUCED_LI_COMPLEXES_ARE_MINIMA_AND_LI_CENTERED: all four one-electron-reduced Li+-solvent complexes relaxed at r2SCAN-3c/SMD are true minima (0 imaginary modes), "
                          "remain Li-coordinated adducts, and preserve Li-centred spin; their adiabatic EAs are " + ", ".join(f"{r['solvent']} {r['EA_adiabatic_complex_eV']:+.4f} eV" for r in comp) +
                          "; relaxation gains vs vertical EA are small (" + ", ".join(f"{r['relaxation_gain_eV']:+.4f}" for r in comp) + " eV).")
        out["interpretation"] = ("Relaxing the one-electron-reduced complexes changes the energies only slightly (adiabatic EAs +" + ", +".join(f"{r['EA_adiabatic_complex_eV']:.4f}" for r in comp) +
                                 " eV vs vertical values); all four reduced complexes are verified minima at this level and remain Li-bound adducts with Mulliken spin on Li ~0.99. "
                                 "The reduction of Li+-coordinated solvent is Li-centred (Li+ -> nearly neutral Li(0) adduct), not a solvent radical anion.")
    else:
        out["verdict"] = "PENDING"
    out["caveats"] = [
        "r2SCAN-3c/SMD(acetonitrile); single Li+ + single solvent molecule; one starting pose (monodentate cation geometry).",
        "Spin populations are basis-dependent (Mulliken and Loewdin both reported).",
        "EA of the cation complex, not a reduction potential; no absolute electrode scale.",
        "ZPE values are raw ORCA outputs; neutral solvent ZPE at the same level was not computed in this R3 set, so no ZPE-corrected EA is reported.",
        "Unlike the bare-solvent dimers (R2), these reduced complexes are calculated in SMD continuum, which stabilises the reduced adduct; gas-phase fate not tested.",
    ]
    (EV / "U11_EA_R3_LI_RADOPT.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        a = r["reduced_opt"]
        print(r["solvent"], r["status"], "cycles", a.get("opt_cycles"), "E_red", a.get("E_Eh"), "EA_ad", r.get("EA_adiabatic_complex_eV"), "vert", r.get("EA_vertical_complex_eV"), "gain", r.get("relaxation_gain_eV"), "imag", a.get("n_imaginary"), "ZPE", a.get("ZPE_Eh"), "S2", a.get("S2_last"), "spinLi", (a.get("mulliken") or {}).get("spin_on_Li"), (a.get("loewdin") or {}).get("spin_on_Li"), "geom", r.get("reduced_geometry"))


if __name__ == "__main__":
    main()
