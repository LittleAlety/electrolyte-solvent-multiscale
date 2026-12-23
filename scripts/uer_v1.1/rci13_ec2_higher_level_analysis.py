#!/usr/bin/env python3
"""RCI13 higher-level: wB97X-D4/def2-TZVP/SMD(acetonitrile) Opt + AnFreq of the trans-derived
ligand-centred relaxed EC2 radical ([Li(EC)2]+, charge 0, mult 2, 21 atoms).

Chain:
  opt  job 5325047  rci13_ec2_trans_wb97x_radical_opt   (from frequency-verified r2SCAN-3c/SMD geometry)  -> converged, 72 cycles
  freq job 5329584  rci13_ec2_trans_wb97x_radical_freq  (AnFreq at the wB97X relaxed geometry)          -> 57 modes, 1 imaginary -8.31 cm-1 (shallow saddle)
  opt2 job 5330237  rci13_ec2_trans_wb97x_radical_opt2  (geometry displaced 0.15 A along imaginary mode 6, sign +1) -> re-optimization
  freq2 job <id>    rci13_ec2_trans_wb97x_radical_freq2 (AnFreq at the re-optimized geometry, if run)

Reads results/orca_jobs/<job>/{job.out,job.xyz}; writes 08_evidence/07_分子间相互作用/RCI13_EC2_HIGHER_LEVEL.json
and merges a higher_level_wb97x block into RCI13_EC2_LIGAND_STAB.json (re-runnable as jobs finish).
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
OPT = "rci13_ec2_trans_wb97x_radical_opt"
FREQ = "rci13_ec2_trans_wb97x_radical_freq"
OPT2 = "rci13_ec2_trans_wb97x_radical_opt2"
FREQ2 = "rci13_ec2_trans_wb97x_radical_freq2"
OPT_JOB_ID = "5325047"
FREQ_JOB_ID = "5329584"
OPT2_JOB_ID = "5330237"
FREQ2_JOB_ID = "5331720"


def energy(txt):
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return float(e[-1]) if e else None


def s2(txt):
    s = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)
    return float(s[-1]) if s else None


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
    others = [i for i, e in enumerate(els) if e != "Li"]
    return {"natoms": n, "formula_counts": {e: els.count(e) for e in sorted(set(els))},
            "Li_O_sorted_A": d, "CN_Li_O_le_2.3A": sum(1 for x in d if x <= 2.3),
            "Li_O_le_2.0A": sum(1 for x in d if x <= 2.0),
            "Li_to_other_mean_A": round(float(np.mean([np.linalg.norm(P[i] - li) for i in others])), 3)}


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
    r["n_modes_expected"] = 57
    return r


def opt_record(txt, job, job_id, gx):
    rec = {"job": job, "job_id": job_id, "terminated_normally": "TERMINATED NORMALLY" in txt,
           "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in txt,
           "n_opt_cycles": len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE", txt)),
           "E_Eh": energy(txt), "S2_last": s2(txt), "runtime_s": runtime_s(txt),
           "E_first_cycle_Eh": float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)[0]) if re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt) else None}
    if gx.exists(): rec["final_geometry"] = geom(gx)
    if rec["E_first_cycle_Eh"] is not None and rec["E_Eh"] is not None:
        rec["relaxation_E_eV"] = round((rec["E_Eh"] - rec["E_first_cycle_Eh"]) * HARTREE_EV, 4)
    return rec


def freq_record(txt, job, job_id):
    pf = parse_freq(txt)
    frec = {"job": job, "job_id": job_id, "terminated_normally": "TERMINATED NORMALLY" in txt, "E_Eh": energy(txt), "S2_last": s2(txt),
            "runtime_s": runtime_s(txt)}
    frec.update(pf or {"frequency_status": "NO_FREQUENCIES_YET"})
    return frec


r2_txt_p = RES / "cfm10_ec2_trans_radical_opt" / "job.out"
out = {"schema": "uer.rci13.ec2_higher_level/1.0", "date": "2026-12-23",
       "purpose": "RCI13 higher-level confirmation: wB97X-D4/def2-TZVP/SMD(acetonitrile) Opt and AnFreq of the trans-derived ligand-centred relaxed EC2 radical ([Li(EC)2] radical, charge 0 mult 2, 21 atoms), starting from the frequency-verified r2SCAN-3c/SMD relaxed geometry; then, because the first wB97X relaxed geometry is a shallow saddle (1 imaginary mode -8.31 cm-1), the geometry was displaced along that imaginary mode and re-optimized (opt2) followed by a second AnFreq (freq2).",
       "method": "wB97X-D4/def2-TZVP TightSCF SlowConv SMD(acetonitrile)", "charge": 0, "multiplicity": 2, "natoms": 21,
       "r2scan_reference_geometry": geom(RES / "cfm10_ec2_trans_radical_opt" / "job.xyz") if (RES / "cfm10_ec2_trans_radical_opt" / "job.xyz").exists() else None,
       "r2scan_reference_energy_Eh": energy(r2_txt_p.read_text(encoding="utf-8", errors="replace")) if r2_txt_p.exists() else None,
       "optimization": None, "frequency": None, "follow_up_imaginary_mode": None,
       "status": "PENDING"}

if (RES / OPT / "job.out").exists():
    t = (RES / OPT / "job.out").read_text(encoding="utf-8", errors="replace")
    out["optimization"] = opt_record(t, OPT, OPT_JOB_ID, RES / OPT / "job.xyz")
    if out["optimization"]["opt_converged"]:
        out["status"] = "OPT_CONVERGED"

if (RES / FREQ / "job.out").exists():
    t = (RES / FREQ / "job.out").read_text(encoding="utf-8", errors="replace")
    frec = freq_record(t, FREQ, FREQ_JOB_ID)
    out["frequency"] = frec
    if frec.get("frequency_verified"):
        out["status"] = "OPT_AND_FREQ_CONVERGED_ZERO_IMAGINARY"
    elif frec.get("n_vibrational_modes", 0) > 0:
        out["status"] = "SHALLOW_SADDLE_AT_WB97X_FIRST_RELAXED_GEOMETRY"

# follow-up: displaced along imaginary mode 6 of the first AnFreq, re-optimized
disp_p = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs" / OPT2 / "displacement_summary.json"
fu = {"displacement": json.loads(disp_p.read_text(encoding="utf-8")) if disp_p.exists() else None,
      "optimization2": None, "frequency2": None}
if (RES / OPT2 / "job.out").exists():
    t = (RES / OPT2 / "job.out").read_text(encoding="utf-8", errors="replace")
    fu["optimization2"] = opt_record(t, OPT2, OPT2_JOB_ID, RES / OPT2 / "job.xyz")
    if fu["optimization2"]["opt_converged"] and fu["optimization2"].get("final_geometry"):
        fu["optimization2"]["final_geometry_vs_first_opt"] = {"Li_O_first_A": out["optimization"]["final_geometry"]["Li_O_sorted_A"] if out["optimization"] and out["optimization"].get("final_geometry") else None,
                                                               "Li_O_second_A": fu["optimization2"]["final_geometry"]["Li_O_sorted_A"]}
if (RES / FREQ2 / "job.out").exists():
    t = (RES / FREQ2 / "job.out").read_text(encoding="utf-8", errors="replace")
    fu["frequency2"] = freq_record(t, FREQ2, FREQ2_JOB_ID)
out["follow_up_imaginary_mode"] = fu if (fu["optimization2"] or fu["frequency2"]) else None

if fu["frequency2"] and fu["frequency2"].get("frequency_verified"):
    out["status"] = "WB97X_MINIMUM_CONFIRMED_AFTER_SADDLE_FOLLOW_UP (0 imaginary modes)"
elif fu["optimization2"] and fu["optimization2"]["opt_converged"] and fu["frequency2"] and fu["frequency2"].get("n_vibrational_modes", 0) > 0:
    out["status"] = "FOLLOW_UP_FREQ_STILL_HAS_IMAGINARY_MODE"
elif fu["optimization2"] and fu["optimization2"]["opt_converged"]:
    out["status"] = "OPT2_CONVERGED_PENDING_FREQ2"
elif fu["optimization2"] and fu["optimization2"]["terminated_normally"] and not fu["optimization2"]["opt_converged"]:
    out["status"] = out["status"] + " / OPT2_NOT_CONVERGED"
elif out["status"] == "PENDING":
    out["status"] = "RUNNING_OR_PENDING"

out["notes"] = [
    "wB97X-D4/def2-TZVP/SMD(acetonitrile) is the 'higher level' requested for RCI13; r2SCAN-3c/SMD STAB (job 5322096) showed the r2SCAN-3c wavefunction is stable.",
    "No wB97X cation reference for EC2 exists, so no wB97X adiabatic EA is computed here; the wB97X Opt+AnFreq tests whether the ligand-centred relaxed EC2 radical geometry is a wB97X minimum.",
    "The first wB97X relaxation started from the r2SCAN relaxed geometry and converged to a DIFFERENT geometry (Li-O coordination changes: r2SCAN 1.735/1.881 A (CN 2) -> wB97X 1.891/1.898/2.052 A (CN 3)); the r2SCAN relaxed geometry is therefore not stationary at wB97X.",
    "At the first wB97X relaxed geometry the AnFreq (5329584) has one imaginary mode at -8.31 cm-1 (H-dominated, shallow); hence that geometry is a shallow saddle at wB97X, not a frequency-verified minimum. The follow-up opt2 (5330237) displaced 0.15 A (max atomic) along that mode (sign +1) and re-optimized (9 cycles, converged back to an essentially identical geometry: Li-O 1.890/1.898/2.053 A, E -692.8442786 Eh, 3.7e-6 Eh above the first relaxed geometry).",
    "The second AnFreq (5331720) at the opt2 geometry gives 57 modes with ZERO imaginary modes (lowest real 12.59, 25.23, 27.37, 50.36, 63.86 cm-1; ZPE 0.15266344 Eh) -> the order-of-symmetry-breaking displacement + re-optimization removed the small imaginary mode and the wB97X-D4/def2-TZVP/SMD minimum is frequency-verified.",
    "Remaining caveats: (1) the wB97X minimum geometry differs from the r2SCAN-3c/SMD relaxed geometry (Li CN 2 -> 3), so it is a different stationary point at the higher level; (2) the electron/spin-density character (ligand-centred vs Li-centred) was NOT recomputed at wB97X - the 'ligand-centred relaxed' label belongs to the r2SCAN density analysis (RCI03/RCI15/CFM10); (3) no wB97X EC2 cation reference exists, so no wB97X adiabatic EA is derived from these jobs; (4) the tiny first imaginary mode (-8.31 cm-1) was sensitive to the geometry (removed after re-optimization from a displaced geometry), i.e. a very flat H-dominated mode near the convergence threshold.",
]
(EV / "RCI13_EC2_HIGHER_LEVEL.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# merge into RCI13 evidence
p13 = EV / "RCI13_EC2_LIGAND_STAB.json"
r13 = json.loads(p13.read_text(encoding="utf-8"))
hl = {"status": out["status"], "evidence": "RCI13_EC2_HIGHER_LEVEL.json",
      "optimization": out["optimization"], "frequency": out["frequency"],
      "follow_up_imaginary_mode": out["follow_up_imaginary_mode"]}
r13["higher_level_wb97x"] = hl
if out["optimization"] and out["optimization"].get("opt_converged"):
    r13["status"] = ("DONE (r2SCAN-3c/SMD STAB stable) + higher-level wB97X-D4/def2-TZVP/SMD Opt+AnFreq done: " + out["status"] +
                     " (first wB97X relaxed geometry has 1 imaginary mode -8.31 cm-1); see higher_level_wb97x")
p13.write_text(json.dumps(r13, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(json.dumps({"status": out["status"],
                  "opt": None if not out["optimization"] else {k: out["optimization"].get(k) for k in ("job_id", "terminated_normally", "opt_converged", "n_opt_cycles", "E_Eh", "relaxation_E_eV", "S2_last")},
                  "freq": None if not out["frequency"] else {k: out["frequency"].get(k) for k in ("job_id", "terminated_normally", "n_vibrational_modes", "imaginary_modes_cm-1", "lowest_five_real_cm-1", "ZPE_Eh", "frequency_verified")},
                  "opt2": None if not fu["optimization2"] else {k: fu["optimization2"].get(k) for k in ("job_id", "terminated_normally", "opt_converged", "n_opt_cycles", "E_Eh", "relaxation_E_eV")},
                  "freq2": None if not fu["frequency2"] else {k: fu["frequency2"].get(k) for k in ("job_id", "terminated_normally", "n_vibrational_modes", "imaginary_modes_cm-1", "lowest_five_real_cm-1", "ZPE_Eh", "frequency_verified")},
                  "geom_final": (fu["optimization2"].get("final_geometry") if fu["optimization2"] and fu["optimization2"].get("final_geometry") else (out["optimization"].get("final_geometry") if out["optimization"] else None))}, ensure_ascii=False, indent=1))
