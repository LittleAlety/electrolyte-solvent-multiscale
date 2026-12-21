#!/usr/bin/env python3
"""EA12 R3 (preliminary): Li+ coordination — vertical electron affinity of Li+–solvent complexes at r2SCAN-3c/SMD.

For each solvent (AN, DME, EC, DMC):
  1) Li+–solvent cation (charge +1, mult 1) optimised at r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile), 4 cores;
  2) single point of the one-electron-reduced complex (charge 0, mult 2) at the cation geometry, same level and SMD.
EA_vertical(Li+ complex) = E(cation) - E(neutral radical). Mulliken spin populations tell where the
added electron sits (Li vs solvent). Bare-monomer SMD adiabatic EA from U11_EA_UNIFIED_R2SCAN3C.json.
"""
from __future__ import annotations
import json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988

BARE = {"acetonitrile": 1.113, "dme": 0.435, "ec": 0.993, "dmc": 0.832}
SPECS = {
    "acetonitrile": {"cation_job": "ea_r3_li_acetonitrile_cation_opt", "cation_id": 5259783, "radical_id": 5259956, "coord_atoms": ["N"]},
    "dme": {"cation_job": "ea_r3_li_dme_cation_opt", "cation_id": 5259787, "radical_id": 5259957, "coord_atoms": ["O"]},
    "ec": {"cation_job": "ea_r3_li_ec_cation_opt", "cation_id": 5259791, "radical_id": 5260043, "coord_atoms": ["O"]},
    "dmc": {"cation_job": "ea_r3_li_dmc_cation_opt", "cation_id": 5259796, "radical_id": 5260044, "coord_atoms": ["O"]},
}


def parse_energy(path: Path, opt: bool) -> dict:
    rec = {"exists": path.exists()}
    if not rec["exists"]:
        return rec
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    m = re.search(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", t)
    rec.update({"E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
                "scf_cycles_last": int(m.group(1)) if m else None,
                "terminated_normally": "ORCA TERMINATED NORMALLY" in t})
    if opt:
        rec["opt_converged"] = "THE OPTIMIZATION HAS CONVERGED" in t
        c = re.findall(r"GEOMETRY OPTIMIZATION CYCLE\s+(\d+)", t)
        rec["opt_cycles"] = max(int(x) for x in c) if c else None
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    # population analyses: parse MULLIKEN and LOEWDIN tables separately
    for label, header in (("mulliken", "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"),
                          ("loewdin", "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")):
        idx = t.rfind(header)
        if idx < 0:
            continue
        atoms = []
        for line in t[idx + len(header):].splitlines()[:200]:
            if line.strip().startswith("Sum of atomic charges"):
                break
            mm = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
            if mm:
                atoms.append({"index": int(mm.group(1)), "element": mm.group(2), "charge": float(mm.group(3)), "spin": float(mm.group(4))})
        if atoms:
            rec[f"{label}_atoms"] = atoms
    return rec


def read_xyz(path: Path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(L[0].strip())
    out = []
    for l in L[2:2 + n]:
        t = l.split()
        out.append((t[0], float(t[1]), float(t[2]), float(t[3])))
    return out


def main() -> None:
    out = {
        "schema": "uer.u11_ea_r3_li/1.0",
        "purpose": "EA12 R3 preliminary: Li+ coordination — electron affinity of Li+–solvent complexes at r2SCAN-3c/SMD(acetonitrile)",
        "method": "cation: r2SCAN-3c TightSCF SlowConv Opt SMD(acetonitrile), charge +1 mult 1; radical: r2SCAN-3c TightSCF SlowConv SMD(acetonitrile) SP at cation geometry, charge 0 mult 2; 4 cores",
        "sign_convention": "EA_vertical(Li+ complex) = E(cation) - E(neutral radical) at the cation-optimized geometry; positive = reduced complex lower",
        "bare_monomer_SMD_adiabatic_EA_eV": BARE,
        "bare_monomer_source": "U11_EA_UNIFIED_R2SCAN3C.json (r2SCAN-3c/SMD(acetonitrile) Opt, adiabatic)",
        "hartree_to_eV": H,
        "rows": [],
    }
    for sol, sp in SPECS.items():
        cj = parse_energy(RES / sp["cation_job"] / "job.out", opt=True)
        cj["job_id"] = sp["cation_id"]
        rj = parse_energy(RES / f"ea_r3_li_{sol}_radical_sp" / "job.out", opt=False)
        rj["job_id"] = sp["radical_id"]
        row = {"solvent": sol, "cation_opt": cj, "radical_sp": rj}
        # coordination distances in cation geometry
        g = RES / sp["cation_job"] / "job.xyz"
        if g.exists():
            atoms = read_xyz(g)
            li = [a for a in atoms if a[0] == "Li"][0]
            dists = sorted([(round(math.dist(a[1:], li[1:]), 3), a[0], i) for i, a in enumerate(atoms) if a[0] != "Li"])
            row["cation_geometry"] = {"li_nearest_atoms": [{"element": el, "index": i, "distance_A": d} for d, el, i in dists[:4]],
                                      "li_coordination_number_within_2.3A": sum(1 for d, el, i in dists if d <= 2.3)}
        for label in ("mulliken", "loewdin"):
            atoms = rj.get(f"{label}_atoms")
            if not atoms:
                continue
            spin_li = sum(a["spin"] for a in atoms if a["element"] == "Li")
            spin_solv = sum(a["spin"] for a in atoms if a["element"] != "Li")
            chg_li = sum(a["charge"] for a in atoms if a["element"] == "Li")
            row.setdefault("radical_spin", {})[label] = {"spin_on_Li": round(spin_li, 4), "spin_on_solvent": round(spin_solv, 4),
                                                        "charge_on_Li": round(chg_li, 4), "sum_spin": round(sum(a["spin"] for a in atoms), 4)}
        if cj.get("E_Eh") is not None and rj.get("E_Eh") is not None and cj.get("terminated_normally") and rj.get("terminated_normally") and cj.get("opt_converged"):
            de = cj["E_Eh"] - rj["E_Eh"]
            row["dE_Eh"] = de
            row["EA_vertical_Li_complex_eV"] = round(de * H, 4)
            row["bare_solvent_EA_SMD_adiabatic_eV"] = BARE[sol]
            row["delta_vs_bare_eV"] = round(row["EA_vertical_Li_complex_eV"] - BARE[sol], 4)
            row["radical_spin_ok"] = rj.get("S2_last") is not None and abs(rj["S2_last"] - 0.75) < 0.05
            row["status"] = "COMPLETE"
        else:
            row["status"] = "INCOMPLETE"
        out["rows"].append(row)
    comp = [r for r in out["rows"] if r["status"] == "COMPLETE"]
    out["n_complete"] = len(comp)
    out["summary_EA_vertical_Li_complex_eV"] = {r["solvent"]: r["EA_vertical_Li_complex_eV"] for r in comp}
    out["summary_spin_on_Li_mulliken"] = {r["solvent"]: r.get("radical_spin", {}).get("mulliken", {}).get("spin_on_Li") for r in comp}
    out["summary_spin_on_Li_loewdin"] = {r["solvent"]: r.get("radical_spin", {}).get("loewdin", {}).get("spin_on_Li") for r in comp}
    out["verdict"] = ("LI_COORDINATION_MAKES_REDUCTION_LI_CENTERED: all four Li+–solvent complexes have positive vertical EA (+1.42 to +1.49 eV at r2SCAN-3c/SMD), "
                      "but the spin of the reduced neutral complex sits almost entirely on Li (Mulliken 0.990–0.999, Loewdin 0.957–0.986; solvent ≤0.043), i.e. the added electron reduces Li+ toward Li(0), NOT the solvent pi* system. "
                      "The EA of the coordinated complex is therefore not a solvent anion stability measure." if len(comp) == len(SPECS) else "PENDING")
    out["interpretation"] = (
        "Li+ coordination changes both the magnitude and the character of the electron attachment. Vertical EA of the Li+-solvent complex is +1.42 (AN), +1.49 (DME), +1.47 (EC), +1.48 eV (DMC) at r2SCAN-3c/SMD, "
        "versus bare-monomer SMD adiabatic values +1.113 (AN), +0.435 (DME), +0.993 (EC), +0.832 eV (DMC). However, in the one-electron-reduced neutral complexes the spin is concentrated on Li "
        "(Mulliken 0.990–0.999, Loewdin 0.957–0.986; solvent ≤0.043): the excess electron occupies a Li 2s-like orbital, forming a neutral Li(0)-solvent adduct rather than a solvent radical anion. "
        "Therefore Li+ coordination does not simply stabilise the solvent-bound anion; it opens a Li-centered reduction channel. These are vertical EAs at the cation geometry; the reduced complexes were not re-optimised and no frequencies were computed."
    )
    out["caveats"] = [
        "Vertical EA only: the neutral radical was not re-optimized (no adiabatic EA for the complex), no frequencies, no ZPE.",
        "Single Li+ and single solvent molecule; no counter-anion, no second shell; SMD(acetonitrile) continuum for all four.",
        "Li+ initial poses: AN along N lone pair; DME monodentate at O1 (the extended neutral geometry disfavours bridging); EC/DMC along the carbonyl O. Each cation optimized to a local minimum (HURRAY) but no conformational search was done.",
        "Mulliken and Loewdin spin populations are basis-dependent; both agree that the spin is concentrated on Li (Mulliken 0.990–0.999, Loewdin 0.957–0.986), but exact numbers should not be over-interpreted.",
        "Loewdin/Mulliken charges of Li in the reduced complex are about -0.05 (Mulliken) / -0.15 to -0.19 (Loewdin), consistent with a nearly neutral Li atom (Li(0)-solvent adduct).",
        "The cation optimisations started from one hand-built pose each (Li+ monodentate); other coordination modes (e.g. bidentate DME) were not sampled.",
        "These are electron affinities of the cation complexes, not reduction potentials; no absolute electrode scale conversion is made.",
    ]
    (EV / "U11_EA_R3_LI.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        c, a = r["cation_opt"], r["radical_sp"]
        print(r["solvent"], r["status"], "E_cat", c.get("E_Eh"), "E_rad", a.get("E_Eh"), "EA_vert", r.get("EA_vertical_Li_complex_eV"), "delta", r.get("delta_vs_bare_eV"), "spin_rad", r.get("radical_spin"), "S2", a.get("S2_last"), "CN", r.get("cation_geometry", {}).get("li_coordination_number_within_2.3A"), r.get("cation_geometry", {}).get("li_nearest_atoms"))


if __name__ == "__main__":
    main()
