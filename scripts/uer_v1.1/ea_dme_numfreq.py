#!/usr/bin/env python3
"""EA10: parse the DME high-level numerical frequency job (wB97X-D4/def2-TZVPD SMD(acetonitrile), NumFreq)
for the high-level SMD-optimized DME anion (job 5251191, dir ea_dme_anion_numfreq).

Writes U11_EA_DME_NUMFREQ.json. If the job output is not yet present/complete the JSON records
status INCOMPLETE with whatever progress can be seen locally. Also parses the r2SCAN-3c SMD AnFreq
DME anion output (ea_r2sc_dme_anion) as a same-solvent reference for ZPE and lowest real frequency.
"""
from __future__ import annotations
import json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
HARTREE_EV = 27.211386245988


def parse_freqs(t: str) -> dict:
    rec = {}
    # last VIBRATIONAL FREQUENCIES block
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", t, flags=re.S))
    if not blocks:
        return rec
    blk = blocks[-1].group(1)
    freqs = []
    for line in blk.splitlines():
        m = re.match(r"\s*(\d+):\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if m:
            freqs.append(float(m.group(2)))
    rec["n_frequencies_total"] = len(freqs)
    # ORCA prints 6 zeros for translations/rotations of a non-linear molecule first
    zeros = [f for f in freqs[:6]]
    rec["first_six_cm-1"] = zeros
    vib = freqs[6:]
    rec["n_vibrational_modes"] = len(vib)
    rec["imaginary_frequencies_cm-1"] = [f for f in vib if f < -0.5]
    rec["n_imaginary"] = len(rec["imaginary_frequencies_cm-1"])
    rec["lowest_five_vibrations_cm-1"] = vib[:5]
    rec["lowest_real_frequency_cm-1"] = min([f for f in vib if f >= -0.5], default=None)
    rec["highest_frequency_cm-1"] = max(vib) if vib else None
    rec["all_frequencies_cm-1"] = freqs
    return rec


def parse_common(t: str) -> dict:
    rec = {}
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    rec["E_Eh"] = float(e[-1]) if e else None
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    rec["S2_last"] = float(s2[-1]) if s2 else None
    rec["terminated_normally"] = "ORCA TERMINATED NORMALLY" in t
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    m = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
    rec["ZPE_Eh"] = float(m.group(1)) if m else None
    m = re.search(r"Total enthalpy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh", t)
    rec["total_enthalpy_Eh"] = float(m.group(1)) if m else None
    m = re.search(r"Final Gibbs free energy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh", t)
    rec["gibbs_free_energy_Eh"] = float(m.group(1)) if m else None
    m = re.search(r"Total number of imaginary perturbations\s+\.\.\.\s+(\d+)", t)
    rec["total_number_of_imaginary_perturbations"] = int(m.group(1)) if m else None
    rec["has_numerical_frequencies_header"] = "NUMERICAL FREQUENCIES" in t
    return rec


def main() -> None:
    out = {
        "schema": "uer.u11_ea_dme_numfreq/1.0",
        "purpose": "EA10: DME high-level numerical frequencies (NumFreq) — can a legitimate frequency verification of the wB97X-D4/def2-TZVPD SMD DME anion be obtained, after the analytic AnFreq CP-SCF crashed?",
        "method": "wB97X-D4 def2-TZVPD TightSCF SlowConv SMD(acetonitrile) NumFreq, charge -1 mult 2, at the high-level SMD-optimized DME anion geometry (E = -309.136632475075 Eh)",
        "job": "ea_dme_anion_numfreq", "job_id": 5251191, "cpus": 4,
        "status": "INCOMPLETE",
        "note": "",
    }
    f = RES / "ea_dme_anion_numfreq" / "job.out"
    if f.exists():
        t = f.read_text(encoding="utf-8", errors="replace")
        out.update(parse_common(t))
        out.update(parse_freqs(t))
        out["output_bytes"] = f.stat().st_size
        if out.get("terminated_normally") and out.get("n_vibrational_modes"):
            out["status"] = "COMPLETE"
            out["verdict"] = ("NO_IMAGINARY_FREQUENCIES" if out.get("n_imaginary") == 0 else "IMAGINARY_FREQUENCIES_PRESENT")
        else:
            out["note"] = "job.out present but no normal termination / no vibrational frequencies block yet"
    else:
        out["note"] = "ea_dme_anion_numfreq/job.out not yet downloaded (job still running or not fetched)"

    # reference: r2SCAN-3c SMD AnFreq DME anion (same solvent, lower level) — validated parser check
    rf = RES / "ea_r2sc_dme_anion" / "job.out"
    if rf.exists():
        rt = rf.read_text(encoding="utf-8", errors="replace")
        ref = {"job": "ea_r2sc_dme_anion", "level": "r2SCAN-3c SMD(acetonitrile) Opt AnFreq"}
        ref.update(parse_common(rt))
        ref.update(parse_freqs(rt))
        ref.pop("all_frequencies_cm-1", None)
        out["reference_r2scan3c_anion"] = ref
    (EV / "U11_EA_DME_NUMFREQ.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("status:", out["status"], "|", out.get("note", ""))
    if out["status"] == "COMPLETE":
        print("n_vib", out["n_vibrational_modes"], "n_imag", out["n_imaginary"], "lowest5", out["lowest_five_vibrations_cm-1"], "ZPE", out["ZPE_Eh"])
    if "reference_r2scan3c_anion" in out:
        r = out["reference_r2scan3c_anion"]
        print("reference r2SCAN-3c:", "n_vib", r.get("n_vibrational_modes"), "n_imag", r.get("n_imaginary"), "lowest5", r.get("lowest_five_vibrations_cm-1"), "ZPE", r.get("ZPE_Eh"))


if __name__ == "__main__":
    main()
