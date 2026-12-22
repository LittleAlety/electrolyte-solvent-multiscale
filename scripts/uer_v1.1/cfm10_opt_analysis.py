#!/usr/bin/env python3
"""CFM10 - analyze the radical Opt+AnFreq jobs (trans 5288241, cis 5288244) once finished.

Reads results/orca_jobs/<job>/{job.out,job.xyz} for the two radical Opt AnFreq jobs and the
already available cation Opt / radical vertical SP outputs. Writes
08_evidence/07_分子间相互作用/CFM10_RADICAL_OPT_RESULTS.json.
Electronic adiabatic EA = E(cation) - E(radical, relaxed). ZPE-corrected EA is NOT_ESTIMABLE
because the [Li(EC)2]+ cations have no frequency calculation at this level (only the radicals).
"""
from __future__ import annotations
import json
import re
from pathlib import Path
import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"; EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988

CASES = {
    "trans": {"cation": "cfm10_ec2_trans_cation_opt", "vertical_sp": "cfm10_ec2_trans_radical_sp", "radical_opt": "cfm10_ec2_trans_radical_opt", "stab": "cfm10_ec2_trans_radical_sp_stab"},
    "cis": {"cation": "cfm10_ec2_cis_cation_opt", "vertical_sp": "cfm10_ec2_cis_radical_sp", "radical_opt": "cfm10_ec2_cis_radical_opt", "stab": "cfm10_ec2_cis_radical_sp_stab"},
}


def last_energy(txt):
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return float(e[-1]) if e else None


def parse(txt, with_freq=False):
    out = {"E_Eh": last_energy(txt), "terminated_normally": "TERMINATED NORMALLY" in txt,
           "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in txt,
           "n_opt_cycles": len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE", txt)),
           "S2_last": float(re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)[-1]) if re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt) else None}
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
    return out


def read_xyz(p):
    L = Path(p).read_text(encoding="utf-8").splitlines(); n = int(L[0])
    return [(t[0], np.array([float(t[1]), float(t[2]), float(t[3])])) for t in (l.split() for l in L[2:2 + n])]


def geometry(path):
    a = read_xyz(path); els = [x[0] for x in a]; p = np.array([x[1] for x in a]); li = p[els.index("Li")]
    O = sorted([(i, round(float(np.linalg.norm(p[i] - li)), 3)) for i, e in enumerate(els) if e == "O"], key=lambda x: x[1])
    contacts = [d for _, d in O if d <= 2.3]
    return {"natoms": len(a), "Li_O_all_A": O, "CN_Li_O_le_2.3A": len(contacts), "Li_O_contacts_A": contacts}


out = {"schema": "uer.u11_cfm10_radical_opt_results/1.0", "date": "2026-12-22",
       "note": "Electronic energies only for adiabatic EA; ZPE-corrected EA is NOT_ESTIMABLE because the EC2 cations have no frequency calculation. Frequency verification refers to the radical minimum only.", "cases": {}}
for tag, jobs in CASES.items():
    rec = {"jobs": jobs}
    pcat = RES / jobs["cation"] / "job.out"; psp = RES / jobs["vertical_sp"] / "job.out"; popt = RES / jobs["radical_opt"] / "job.out"
    cat = parse(pcat.read_text(encoding="utf-8", errors="replace")) if pcat.exists() else {"missing": True}
    sp = parse(psp.read_text(encoding="utf-8", errors="replace")) if psp.exists() else {"missing": True}
    opt = parse(popt.read_text(encoding="utf-8", errors="replace"), with_freq=True) if popt.exists() else {"missing": True}
    rec["cation"] = cat; rec["vertical_sp"] = sp; rec["radical_opt"] = opt
    xyz = RES / jobs["radical_opt"] / "job.xyz"
    rec["radical_final_geometry"] = geometry(xyz) if xyz.exists() else None
    cx = RES / jobs["cation"] / "job.xyz"
    rec["cation_geometry"] = geometry(cx) if cx.exists() else None
    if cat.get("E_Eh") is not None and opt.get("E_Eh") is not None:
        rec["EA_adiabatic_electronic_eV"] = round((cat["E_Eh"] - opt["E_Eh"]) * H, 4)
    if cat.get("E_Eh") is not None and sp.get("E_Eh") is not None:
        rec["EA_vertical_eV"] = round((cat["E_Eh"] - sp["E_Eh"]) * H, 4)
    if rec.get("EA_adiabatic_electronic_eV") is not None and rec.get("EA_vertical_eV") is not None:
        rec["relaxation_gain_eV"] = round(rec["EA_adiabatic_electronic_eV"] - rec["EA_vertical_eV"], 4)
    out["cases"][tag] = rec

if out["cases"]["trans"].get("radical_opt", {}).get("E_Eh") is not None and out["cases"]["cis"].get("radical_opt", {}).get("E_Eh") is not None:
    et = out["cases"]["trans"]["radical_opt"]["E_Eh"]; ec = out["cases"]["cis"]["radical_opt"]["E_Eh"]
    out["radical_relaxed_cis_minus_trans_eV"] = round((ec - et) * H, 4)

# status summary
for tag in ("trans", "cis"):
    r = out["cases"][tag]["radical_opt"]
    ok = bool(r.get("terminated_normally") and r.get("opt_converged") and r.get("frequency_verified"))
    out.setdefault("status", {})[tag] = "RADICAL_MINIMUM_VERIFIED" if ok else ("INCOMPLETE_OR_NOT_VERIFIED: " + json.dumps({k: r.get(k) for k in ("terminated_normally", "opt_converged", "n_imaginary_below_minus_0.5", "frequency_verified")}))

(EV / "CFM10_RADICAL_OPT_RESULTS.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for tag in ("trans", "cis"):
    c = out["cases"][tag]
    print("==", tag, out["status"][tag])
    print("   radical opt E", c["radical_opt"].get("E_Eh"), "cycles", c["radical_opt"].get("n_opt_cycles"), "S2", c["radical_opt"].get("S2_last"))
    print("   EA_vert", c.get("EA_vertical_eV"), "EA_adiab(est)", c.get("EA_adiabatic_electronic_eV"), "relax gain", c.get("relaxation_gain_eV"))
    print("   freq: n_modes", c["radical_opt"].get("n_vibrational_modes"), "n_imag", c["radical_opt"].get("n_imaginary_below_minus_0.5"), c["radical_opt"].get("imaginary_modes_cm-1"), "lowest real", c["radical_opt"].get("lowest_five_real_cm-1"))
    print("   ZPE/H/G", c["radical_opt"].get("ZPE_Eh"), c["radical_opt"].get("H_Eh"), c["radical_opt"].get("G_Eh"))
    if c.get("radical_final_geometry"): print("   CN", c["radical_final_geometry"]["CN_Li_O_le_2.3A"], c["radical_final_geometry"]["Li_O_contacts_A"], "all O-Li", [d for _, d in c["radical_final_geometry"]["Li_O_all_A"]])
    if c.get("cation_geometry"): print("   cation CN", c["cation_geometry"]["CN_Li_O_le_2.3A"], c["cation_geometry"]["Li_O_contacts_A"])
print("cis-trans relaxed radical eV:", out.get("radical_relaxed_cis_minus_trans_eV"))
