#!/usr/bin/env python3
"""EA19 DME coordination conformers: bidentate chelate Li+-(DME) at r2SCAN-3c/SMD(acetonitrile)
vs the existing monodentate O1 complex. Parses cation Opt, radical vertical SP, radical Opt AnFreq
and STAB outputs; writes U11_EA19_DME_BIDENTATE.json."""
from __future__ import annotations
import json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
JOBS = {"cation_opt": 5265337, "radical_sp": 5265561, "radical_opt": 5265618, "stab": 5265941}


def parse(path, opt=False):
    if not path.exists():
        return {"exists": False}
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    pop = {}
    for scheme, hdr in (("mulliken", "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), ("loewdin", "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")):
        idx = t.rfind(hdr)
        if idx < 0 and hdr.endswith(" AND SPIN POPULATIONS"):
            idx = t.rfind(hdr[:-len(" AND SPIN POPULATIONS")])
        if idx < 0:
            continue
        atoms = []
        h_used = hdr if t.rfind(hdr) >= 0 else hdr[:-len(" AND SPIN POPULATIONS")]
        for line in t[idx + len(h_used):].splitlines()[:200]:
            if line.strip().startswith("Sum of atomic charges"):
                break
            m = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)(?:\s+(-?\d+\.\d+))?", line)
            if m:
                atoms.append((m.group(2), float(m.group(3)), float(m.group(4)) if m.group(4) is not None else 0.0))
        if atoms:
            pop[scheme] = {"q_li": sum(q for el, q, s in atoms if el == "Li"), "q_solv": sum(q for el, q, s in atoms if el != "Li"),
                           "spin_li": sum(s for el, q, s in atoms if el == "Li"), "spin_solv": sum(s for el, q, s in atoms if el != "Li"), "sum_spin": sum(s for el, q, s in atoms)}
    rec = {"E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None, "terminated": "ORCA TERMINATED NORMALLY" in t, "populations": pop}
    if opt:
        rec["opt_converged"] = "THE OPTIMIZATION HAS CONVERGED" in t
        c = re.findall(r"GEOMETRY OPTIMIZATION CYCLE\s+(\d+)", t)
        rec["opt_cycles"] = max(int(x) for x in c) if c else None
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    bl = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", t, flags=re.S))
    if bl:
        fr = []
        for line in bl[-1].group(1).splitlines():
            mm = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
            if mm:
                fr.append(float(mm.group(1)))
        vib = fr[6:]
        rec["n_vibrational_modes"] = len(vib); rec["n_imaginary"] = sum(1 for f in vib if f < -0.5)
        rec["lowest_five_vibrations_cm-1"] = vib[:5]; rec["frequency_verified"] = bool(rec["terminated"] and rec.get("opt_converged") and rec["n_imaginary"] == 0)
        mz = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
        rec["ZPE_Eh"] = float(mz.group(1)) if mz else None
    ms = re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+\-]+)\s+indicates that the wavefunction is\s+(stable|unstable)", t)
    if ms:
        rec["stab_lowest_eigenvalue"] = float(ms.group(1)); rec["wavefunction_stable"] = ms.group(2) == "stable"
    return rec


def read_xyz(path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines(); n = int(L[0].strip())
    return [(t[0], *[float(x) for x in t[1:4]]) for t in (l.split() for l in L[2:2 + n])]


def main():
    cat = parse(RES / "ea19_dme_bidentate_cation_opt/job.out", opt=True)
    vsp = parse(RES / "ea19_dme_bidentate_radical_sp/job.out")
    ropt = parse(RES / "ea19_dme_bidentate_radical_opt/job.out", opt=True)
    stab = parse(RES / "ea19_dme_bidentate_radical_stab/job.out")
    # cation geometry Li-O distances
    atoms = read_xyz(RES / "ea19_dme_bidentate_cation_opt/job.xyz")
    li = [a for a in atoms if a[0] == "Li"][0]
    o_d = sorted(round(math.dist(li[1:], a[1:]), 3) for a in atoms if a[0] == "O")
    # monodentate reference from existing acceptance file
    acc = json.loads((EV / "U11_EA_R3_LI_ACCEPTANCE.json").read_text(encoding="utf-8"))
    mono_acc = {r["solvent"]: r for r in acc["rows"]}["dme"]
    mono_rel = {r["solvent"]: r for r in acc["relaxed_rows"]}["dme"]
    mono_cat_E = -316.231601290729  # DME monodentate cation Opt (job 5259787), recorded in U11_EA_R3_LI.json
    out = {"schema": "uer.u11_ea19_dme_bidentate/1.0",
           "purpose": "EA19 DME coordination conformer comparison: bidentate chelate Li+-(DME) (gauche, C2-C3 rotated; Li between O1/O4) vs existing monodentate O1 complex; r2SCAN-3c/SMD(acetonitrile)",
           "method": "r2SCAN-3c TightSCF SlowConv SMD(acetonitrile): cation Opt (charge +1, mult 1); radical SP/opt/STAB (charge 0, mult 2); 4 cores",
           "job_ids": JOBS,
           "bidentate": {"cation_opt": cat, "radical_vertical_sp": vsp, "radical_opt": ropt, "radical_stab": stab,
                         "cation_Li_O_distances_A": o_d, "cation_Li_coordination_number_within_2.3A": sum(1 for d in o_d if d <= 2.3)},
           "monodentate_reference": {"cation_E_Eh": mono_cat_E, "cation_Li_O_shortest_A": 1.873, "EA_vertical_eV": mono_acc["EA_eV"],
                                     "EA_adiabatic_eV": mono_rel["EA_eV"], "Li_spin_mulliken_vertical": mono_acc["population_diagnostics"]["mulliken_li_fraction"],
                                     "Li_spin_loewdin_vertical": mono_acc["population_diagnostics"]["loewdin_li_fraction"]}}
    if cat.get("E_Eh") and vsp.get("E_Eh"):
        out["bidentate"]["EA_vertical_eV"] = round((cat["E_Eh"] - vsp["E_Eh"]) * H, 4)
    if cat.get("E_Eh") and ropt.get("E_Eh"):
        out["bidentate"]["EA_adiabatic_eV"] = round((cat["E_Eh"] - ropt["E_Eh"]) * H, 4)
        if out["bidentate"].get("EA_vertical_eV") is not None:
            out["bidentate"]["relaxation_gain_eV"] = round(out["bidentate"]["EA_adiabatic_eV"] - out["bidentate"]["EA_vertical_eV"], 4)
        out["bidentate"]["cation_energy_difference_bidentate_minus_monodentate_Eh"] = round(cat["E_Eh"] - mono_cat_E, 6)
        out["bidentate"]["cation_energy_difference_bidentate_minus_monodentate_eV"] = round((cat["E_Eh"] - mono_cat_E) * H, 4)
    out["bidentate"]["accepted_under_EA13_gates"] = bool(cat.get("opt_converged") and ropt.get("opt_converged") and ropt.get("terminated") and ropt.get("frequency_verified") and stab.get("wavefunction_stable") and stab.get("terminated") and ropt.get("populations", {}).get("mulliken", {}).get("spin_li", 0) >= 0.75 and ropt.get("populations", {}).get("loewdin", {}).get("spin_li", 0) >= 0.75)
    out["caveats"] = [
        "Only one bidentate conformer (gauche, C2-C3 rotated 180 deg from the trans neutral geometry) vs the existing monodentate O1 conformer; O2 monodentate and other backbone dihedral conformers were NOT computed separately.",
        "r2SCAN-3c/SMD(acetonitrile) only; electronic energies; frequencies/STAB only for the relaxed reduced complex; cation ZPE not computed.",
        "The monodentate O1 and O2 sites are symmetry-equivalent in isolated DME but the complex was not checked for equivalence; no conformational free energy or Boltzmann weighting is reported.",
    ]
    (EV / "U11_EA19_DME_BIDENTATE.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in out["bidentate"].items() if k in ("EA_vertical_eV", "EA_adiabatic_eV", "relaxation_gain_eV", "cation_energy_difference_bidentate_minus_monodentate_eV", "cation_Li_O_distances_A", "cation_Li_coordination_number_within_2.3A", "accepted_under_EA13_gates")}, indent=1))
    print("ropt", {k: ropt.get(k) for k in ("E_Eh", "S2_last", "opt_cycles", "runtime_s", "n_vibrational_modes", "n_imaginary", "lowest_five_vibrations_cm-1", "ZPE_Eh")})
    print("vsp", {k: vsp.get(k) for k in ("E_Eh", "S2_last", "runtime_s")}, "pop", vsp.get("populations"))
    print("stab", {k: stab.get(k) for k in ("stab_lowest_eigenvalue", "wavefunction_stable", "terminated", "runtime_s")})


if __name__ == "__main__":
    main()
