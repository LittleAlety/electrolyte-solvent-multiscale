#!/usr/bin/env python3
"""RCI14 follow-up: wB97X-D4/def2-TZVP/SMD re-optimization of the CN=3 cation from a geometry displaced
along its single imaginary mode (-11.13 cm-1, mode 6), plus a second AnFreq.

Reads results/orca_jobs/rci14_cn3_wb97x_cation_opt2/{job.out,job.xyz} and rci14_cn3_wb97x_cation_freq2/job.out
Updates 08_evidence/07_分子间相互作用/RCI14_CN3_CATION_FREQ.json (adds follow_up_imaginary_mode and, when the
second AnFreq has 0 imaginary modes, revised EA values).
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
HARTREE_EV = 27.211386245988
OPT2 = "rci14_cn3_wb97x_cation_opt2"
FREQ2 = "rci14_cn3_wb97x_cation_freq2"
FREQ = "rci14_cn3_wb97x_cation_freq"
OPT2_JOB_ID = "5334305"
FREQ2_JOB_ID = "5336853"


def energy(txt):
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return float(e[-1]) if e else None


def runtime_s(txt):
    m = re.findall(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds (\d+) msec", txt)
    if not m: return None
    d, h, mi, s, ms = [int(x) for x in m[-1]]
    return d * 86400 + h * 3600 + mi * 60 + s + ms / 1000


def geom(path):
    L = Path(path).read_text(encoding="utf-8").splitlines(); n = int(L[0])
    a = [(t[0], np.array([float(t[1]), float(t[2]), float(t[3])])) for t in (l.split() for l in L[2:2 + n])]
    els = [x[0] for x in a]; P = np.array([x[1] for x in a]); li = P[els.index("Li")]
    d = sorted(round(float(np.linalg.norm(P[i] - li)), 3) for i, e in enumerate(els) if e == "O")
    return {"natoms": n, "formula_counts": {e: els.count(e) for e in sorted(set(els))}, "Li_O_sorted_A": d,
            "CN_Li_O_le_2.3A": sum(1 for x in d if x <= 2.3), "Li_O_le_2.0A": sum(1 for x in d if x <= 2.0)}


def parse_freq(txt):
    r = {}
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", txt, flags=re.S))
    if not blocks: return None
    fr = []
    for line in blocks[-1].group(1).splitlines():
        m = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if m: fr.append(float(m.group(1)))
    vib = fr[6:]
    r["n_vibrational_modes"] = len(vib)
    r["imaginary_modes_cm-1"] = [round(f, 2) for f in vib if f < -0.5]
    r["n_imaginary_below_minus_0.5"] = len(r["imaginary_modes_cm-1"])
    r["lowest_five_real_cm-1"] = [round(f, 2) for f in sorted(x for x in vib if x > -0.5)[:5]]
    for key, pat in (("ZPE_Eh", r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh"), ("H_Eh", r"Total enthalpy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh"), ("G_Eh", r"Final Gibbs free energy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh")):
        m = re.search(pat, txt); r[key] = float(m.group(1)) if m else None
    r["frequency_verified"] = bool("TERMINATED NORMALLY" in txt and r["n_imaginary_below_minus_0.5"] == 0 and r["n_vibrational_modes"] > 0)
    r["n_modes_expected"] = 93
    return r


p14 = EV / "RCI14_CN3_CATION_FREQ.json"
d = json.loads(p14.read_text(encoding="utf-8"))
disp_p = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs" / OPT2 / "displacement_summary.json"
fu = {"displacement": json.loads(disp_p.read_text(encoding="utf-8")) if disp_p.exists() else None, "optimization2": None, "frequency2": None,
      "original_cation_geometry": geom(RES / FREQ / "job.xyz") if (RES / FREQ / "job.xyz").exists() else None}
if (RES / OPT2 / "job.out").exists():
    t = (RES / OPT2 / "job.out").read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    rec = {"job": OPT2, "job_id": OPT2_JOB_ID, "terminated_normally": "TERMINATED NORMALLY" in t,
           "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in t,
           "n_opt_cycles": len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE", t)),
           "E_Eh": energy(t), "E_first_cycle_Eh": float(e[0]) if e else None, "runtime_s": runtime_s(t)}
    if rec["E_Eh"] is not None and rec["E_first_cycle_Eh"] is not None:
        rec["relaxation_E_eV"] = round((rec["E_Eh"] - rec["E_first_cycle_Eh"]) * HARTREE_EV, 4)
    if (RES / OPT2 / "job.xyz").exists():
        rec["final_geometry"] = geom(RES / OPT2 / "job.xyz")
    fu["optimization2"] = rec
if (RES / FREQ2 / "job.out").exists():
    t = (RES / FREQ2 / "job.out").read_text(encoding="utf-8", errors="replace")
    fr = parse_freq(t)
    frec = {"job": FREQ2, "job_id": FREQ2_JOB_ID, "terminated_normally": "TERMINATED NORMALLY" in t, "E_Eh": energy(t), "runtime_s": runtime_s(t)}
    frec.update(fr or {"frequency_status": "NO_FREQUENCIES_YET"})
    fu["frequency2"] = frec
d["follow_up_imaginary_mode"] = fu if (fu["optimization2"] or fu["frequency2"]) else None

# derive revised EA if the second AnFreq is frequency-verified
if fu["frequency2"] and fu["frequency2"].get("frequency_verified"):
    ea = d["cn3_zpe_corrected_ea"]
    Ec = fu["frequency2"]["E_Eh"]; Zc = fu["frequency2"]["ZPE_Eh"]; Hc = fu["frequency2"]["H_Eh"]; Gc = fu["frequency2"]["G_Eh"]
    Er = ea["radical_E_Eh"]; Zr = ea["radical_ZPE_Eh"]; Hr = ea["radical_H_Eh"]; Gr = ea["radical_G_Eh"]
    new = {"EA_electronic_eV": round((Ec - Er) * HARTREE_EV, 4),
           "delta_ZPE_cation_minus_radical_eV": round((Zc - Zr) * HARTREE_EV, 4),
           "EA_ZPE_corrected_eV": round((Ec - Er) * HARTREE_EV + (Zc - Zr) * HARTREE_EV, 4),
           "EA_H_based_eV": round((Hc - Hr) * HARTREE_EV, 4),
           "EA_G_based_eV": round((Gc - Gr) * HARTREE_EV, 4),
           "cation_E_Eh": Ec, "cation_ZPE_Eh": Zc, "cation_H_Eh": Hc, "cation_G_Eh": Gc,
           "radical_E_Eh": Er, "radical_ZPE_Eh": Zr, "radical_H_Eh": Hr, "radical_G_Eh": Gr,
           "previous_provisional_EA_ZPE_corrected_eV": ea["EA_ZPE_corrected_eV"],
           "note": ("EA = E(cat)-E(rad) at wB97X-D4/def2-TZVP/SMD; ZPE-corrected = EA_elec + (ZPE_cat - ZPE_rad). Cation values from the "
                    "frequency-verified minimum found after the imaginary-mode follow-up (opt2 5334305 / freq2); radical values from 5301725 "
                    "AnFreq at the relaxed CN=3 geometry (unchanged)."),
           "status": "UPDATED (cation minimum frequency-verified after follow-up; 0 imaginary modes)"}
    d["cn3_zpe_corrected_ea_before_followup"] = {k: ea[k] for k in ("EA_electronic_eV", "delta_ZPE_cation_minus_radical_eV", "EA_ZPE_corrected_eV", "EA_H_based_eV", "EA_G_based_eV", "status")}
    d["cn3_zpe_corrected_ea"] = new
    d["status"] = ("DONE: CN=3 cation wB97X/TZVP AnFreq had 1 imaginary mode (-11.13 cm-1); imaginary-mode follow-up + re-optimization (opt2) + "
                   "second AnFreq (freq2) gives 0 imaginary modes -> CN=3 cation minimum frequency-verified; ZPE-corrected EA updated to "
                   f"{new['EA_ZPE_corrected_eV']} eV (electronic {new['EA_electronic_eV']} eV).")
    d["key_finding"] = ("The wB97X-D4/def2-TZVP/SMD CN=3 cation geometry from Opt 5301368 had one imaginary mode -11.13 cm-1. Displacing 0.15 A along that mode "
                        "and re-optimizing converged back to essentially the same geometry; the second AnFreq gives 93 modes with 0 imaginary modes "
                        f"({fu['frequency2']['lowest_five_real_cm-1']} cm-1 lowest real). The CN=3 cation is a frequency-verified minimum at wB97X-D4/def2-TZVP/SMD.")
p14.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"follow_up_status": "FREQ2_VERIFIED" if fu["frequency2"] and fu["frequency2"].get("frequency_verified") else ("OPT2_CONVERGED_PENDING_FREQ2" if fu["optimization2"] and fu["optimization2"]["opt_converged"] else "PENDING_OR_RUNNING"),
                  "opt2": None if not fu["optimization2"] else {k: fu["optimization2"].get(k) for k in ("job_id", "terminated_normally", "opt_converged", "n_opt_cycles", "E_Eh", "E_first_cycle_Eh", "relaxation_E_eV")},
                  "freq2": None if not fu["frequency2"] else {k: fu["frequency2"].get(k) for k in ("job_id", "terminated_normally", "n_vibrational_modes", "imaginary_modes_cm-1", "lowest_five_real_cm-1", "ZPE_Eh", "frequency_verified")},
                  "new_ea": d["cn3_zpe_corrected_ea"].get("EA_ZPE_corrected_eV") if "cation_ZPE_Eh" in d["cn3_zpe_corrected_ea"] else None}, ensure_ascii=False, indent=1))
