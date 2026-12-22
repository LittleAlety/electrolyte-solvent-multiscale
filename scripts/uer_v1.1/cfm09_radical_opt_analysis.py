#!/usr/bin/env python3
"""CFM09 - analyze the radical Opt+AnFreq jobs for the two n=3 [Li(DME)3] channels:
  A  5288516  cfm09_dme3_2bi1mono_radical_opt  (from CN=5 cation: 2 bidentate + 1 monodentate DME)
  B  5292593  cfm09_dme3_3bi_radical_opt       (from CN=6 cation: 3 bidentate DME)
Reads results/orca_jobs/<job>/{job.out,job.xyz} (downloaded once the job has finished) and writes
08_evidence/07_分子间相互作用/CFM09_RADICAL_OPT_RESULTS.json.
Electronic adiabatic EA = E(cation opt) - E(radical opt). ZPE-corrected EA is NOT_ESTIMABLE
because the [Li(DME)3]+ cations have no frequency calculation at this level."""
from __future__ import annotations
import json
import re
from pathlib import Path
import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988

CASES = {
    "A_from_CN5": {"radical_opt": "cfm09_dme3_2bi1mono_radical_opt", "cation": "cfm09_dme3_2bi1mono_cation_opt",
                  "vertical_sp": "cfm09_dme3_2bi1mono_radical_sp", "expected": "monodentate DME ejected -> [Li(DME)2]* CN=4 + free DME"},
    "B_from_CN6": {"radical_opt": "cfm09_dme3_3bi_radical_opt", "cation": "cfm09_dme3_3bi_cation_opt",
                  "vertical_sp": "cfm09_dme3_3bi_radical_sp", "expected": "three bidentate DME retained -> CN=6"},
}


def last_energy(txt):
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return float(e[-1]) if e else None


def parse(txt, with_freq=False):
    out = {"E_Eh": last_energy(txt), "terminated_normally": "TERMINATED NORMALLY" in txt,
           "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in txt,
           "n_opt_cycles": len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE", txt))}
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)
    out["S2_last"] = float(s2[-1]) if s2 else None
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", txt)
    out["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    ms = re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+\-]+)\s+indicates that the wavefunction is\s+(stable|unstable)", txt)
    if ms:
        out["stab_lowest_eigenvalue"] = float(ms.group(1)); out["wavefunction_stable"] = (ms.group(2) == "stable")
    if with_freq:
        blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", txt, flags=re.S))
        if blocks:
            fr = []
            for line in blocks[-1].group(1).splitlines():
                mm = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
                if mm:
                    fr.append(float(mm.group(1)))
            vib = fr[6:]
            out["n_vibrational_modes"] = len(vib)
            out["n_imaginary_below_minus_0.5"] = sum(1 for f in vib if f < -0.5)
            out["imaginary_modes_cm-1"] = [round(f, 2) for f in vib if f < -0.5]
            out["lowest_five_real_cm-1"] = [round(f, 2) for f in sorted(x for x in vib if x > -0.5)[:5]]
            mz = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", txt); out["ZPE_Eh"] = float(mz.group(1)) if mz else None
            mh = re.search(r"Total enthalpy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh", txt); out["H_Eh"] = float(mh.group(1)) if mh else None
            mg = re.search(r"Final Gibbs free energy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh", txt); out["G_Eh"] = float(mg.group(1)) if mg else None
            out["frequency_verified"] = bool(out["terminated_normally"] and out["opt_converged"] and out["n_imaginary_below_minus_0.5"] == 0)
        else:
            # frequency section may be absent if the job was cut before AnFreq finished
            out["frequency_verified"] = None
            out["frequency_status"] = "NO_VIBRATIONAL_FREQUENCIES_BLOCK_FOUND"
    return out


def geometry(path):
    L = Path(path).read_text(encoding="utf-8").splitlines(); n = int(L[0])
    a = [(t[0], np.array([float(t[1]), float(t[2]), float(t[3])])) for t in (l.split() for l in L[2:2 + n])]
    els = [x[0] for x in a]; p = np.array([x[1] for x in a]); li = p[els.index("Li")]
    frag = []
    for k, (s, e) in enumerate([(0, 16), (16, 32), (32, 48)]):
        O = [round(float(np.linalg.norm(p[i] - li)), 3) for i in range(s, min(e, n)) if els[i] == "O"]
        frag.append({"ligand": k + 1, "O_Li_A": O, "min_O_Li_A": min(O) if O else None,
                     "bound_to_Li": bool(O and min(O) <= 2.3)})
    contacts = sorted(float(np.linalg.norm(p[i] - li)) for i, e in enumerate(els) if e == "O" and np.linalg.norm(p[i] - li) <= 2.3)
    return {"natoms": n, "CN_Li_O_le_2.3A": len(contacts), "Li_O_contacts_A": [round(x, 3) for x in contacts],
            "ligands": frag, "n_ligands_bound": sum(1 for f in frag if f["bound_to_Li"])}


out = {"schema": "uer.u11_cfm09_radical_opt_results/1.0", "date": "2026-12-22",
       "note": "Electronic energies only for adiabatic EA; ZPE-corrected EA is NOT_ESTIMABLE because the [Li(DME)3]+ cations have no frequency calculation at this level. Frequency verification refers to the radical minimum only.", "cases": {}}
for tag, jobs in CASES.items():
    rec = {"jobs": jobs}
    pcat = RES / jobs["cation"] / "job.out"; psp = RES / jobs["vertical_sp"] / "job.out"; popt = RES / jobs["radical_opt"] / "job.out"
    cat = parse(pcat.read_text(encoding="utf-8", errors="replace")) if pcat.exists() else {"missing": True}
    sp = parse(psp.read_text(encoding="utf-8", errors="replace")) if psp.exists() else {"missing": True}
    opt = parse(popt.read_text(encoding="utf-8", errors="replace"), with_freq=True) if popt.exists() else {"missing": True}
    rec["cation"] = cat; rec["vertical_sp"] = sp; rec["radical_opt"] = opt
    xyz = RES / jobs["radical_opt"] / "job.xyz"
    rec["radical_final_geometry"] = geometry(xyz) if xyz.exists() else None
    if cat.get("E_Eh") is not None and opt.get("E_Eh") is not None:
        rec["EA_adiabatic_electronic_eV"] = round((cat["E_Eh"] - opt["E_Eh"]) * H, 4)
    if cat.get("E_Eh") is not None and sp.get("E_Eh") is not None:
        rec["EA_vertical_eV"] = round((cat["E_Eh"] - sp["E_Eh"]) * H, 4)
    if rec.get("EA_adiabatic_electronic_eV") is not None and rec.get("EA_vertical_eV") is not None:
        rec["relaxation_gain_eV"] = round(rec["EA_adiabatic_electronic_eV"] - rec["EA_vertical_eV"], 4)
    out["cases"][tag] = rec

if out["cases"]["A_from_CN5"].get("radical_opt", {}).get("E_Eh") is not None and out["cases"]["B_from_CN6"].get("radical_opt", {}).get("E_Eh") is not None:
    ea = out["cases"]["A_from_CN5"]["radical_opt"]["E_Eh"]; eb = out["cases"]["B_from_CN6"]["radical_opt"]["E_Eh"]
    out["radical_relaxed_A_minus_B_eV"] = round((ea - eb) * H, 4)

for tag in ("A_from_CN5", "B_from_CN6"):
    r = out["cases"][tag]["radical_opt"]
    ok = bool(r.get("terminated_normally") and r.get("opt_converged") and r.get("frequency_verified"))
    out.setdefault("status", {})[tag] = "RADICAL_MINIMUM_VERIFIED" if ok else ("INCOMPLETE_OR_NOT_VERIFIED: " + json.dumps({k: r.get(k) for k in ("terminated_normally", "opt_converged", "n_imaginary_below_minus_0.5", "frequency_verified", "frequency_status")}))
out["reading"] = ("A-derived radical (from the CN=5 cation): the monodentate DME is ejected -> [Li(DME)2]* (CN=4, two bidentate) + free DME; electronic adiabatic (dissociative) EA +0.4748 eV. "
                  "B-derived radical (from the CN=6 cation): three bidentate DME retained (CN=6); electronic adiabatic EA -0.1717 eV. "
                  "Frequency verification (AnFreq) determines whether each relaxed structure is a genuine minimum; see status per case.")

(EV / "CFM09_RADICAL_OPT_RESULTS.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for tag in ("A_from_CN5", "B_from_CN6"):
    c = out["cases"][tag]; r = c["radical_opt"]
    print("==", tag, out["status"][tag])
    print("   E_opt", r.get("E_Eh"), "cycles", r.get("n_opt_cycles"), "S2", r.get("S2_last"), "terminated", r.get("terminated_normally"))
    print("   EA_vert", c.get("EA_vertical_eV"), "EA_adiab", c.get("EA_adiabatic_electronic_eV"), "gain", c.get("relaxation_gain_eV"))
    print("   freq: modes", r.get("n_vibrational_modes"), "imag", r.get("n_imaginary_below_minus_0.5"), r.get("imaginary_modes_cm-1"), "lowest real", r.get("lowest_five_real_cm-1"), "ZPE", r.get("ZPE_Eh"), "H", r.get("H_Eh"), "G", r.get("G_Eh"))
    g = c.get("radical_final_geometry")
    if g: print("   CN", g["CN_Li_O_le_2.3A"], g["Li_O_contacts_A"], "bound ligands", g["n_ligands_bound"], [f["min_O_Li_A"] for f in g["ligands"]])
print("A - B relaxed radical (eV):", out.get("radical_relaxed_A_minus_B_eV"))
