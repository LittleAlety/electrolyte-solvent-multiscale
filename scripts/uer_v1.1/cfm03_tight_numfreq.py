#!/usr/bin/env python3
"""CFM03 - adjudicate the n=2 CN=2 reduced state with the TIGHT NumFreq result (job 5285862).

Compares the standard NumFreq (5281710) and the tight NumFreq (5285862, TightSCF VeryTightSCF
SlowConv DefGrid3) at the SAME geometry, and states what may and may not be concluded.
Writes 08_evidence/07_分子间相互作用/CFM03_TIGHT_NUMFREQ_ADJUDICATION.json."""
from __future__ import annotations
import json
import re
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988


def parse(path: Path):
    t = path.read_text(encoding="utf-8", errors="replace")
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", t, flags=re.S))
    fr = []
    if blocks:
        for line in blocks[-1].group(1).splitlines():
            m = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
            if m:
                fr.append(float(m.group(1)))
    vib = fr[6:]
    def g(pat):
        m = re.search(pat, t)
        return float(m.group(1)) if m else None
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    return {"job": path.parent.name, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
            "terminated_normally": "TERMINATED NORMALLY" in t, "n_vibrational_modes": len(vib),
            "n_imaginary_below_minus_0.5": sum(1 for f in vib if f < -0.5),
            "imaginary_modes_cm-1": [round(f, 2) for f in vib if f < -0.5],
            "lowest_five_real_cm-1": [round(f, 2) for f in sorted(x for x in vib if x > -0.5)[:5]],
            "n_real_below_30_cm-1": sum(1 for f in vib if 0 < f < 30),
            "ZPE_Eh": g(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh"), "H_Eh": g(r"Total enthalpy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh"),
            "G_Eh": g(r"Final Gibbs free energy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh"),
            "n_displaced_geometries": t.count("displaced geometry")}


std = parse(RES / "cfm03_cn2_numfreq/job.out")
tight = parse(RES / "cfm03_cn2_numfreq_tight/job.out")
disp = parse(RES / "cfm03_cn2_radical_opt/job.out")
cat = parse(RES / "ea20_li_dme2_2mono_cation_opt/job.out")

# adiabatic EA with the tight ZPE on both sides is still NOT_ESTIMABLE (no cation frequency)
EA_electronic = (cat["E_Eh"] - disp["E_Eh"]) * H if cat["E_Eh"] and disp["E_Eh"] else None

out = {
    "schema": "uer.u11_cfm03_tight_numfreq_adjudication/1.0", "date": "2026-12-22",
    "question": "Are the two soft imaginary modes of the n=2 CN=2 reduced state (-43.90, -30.86 cm-1 at standard settings) numerical noise or a real saddle point?",
    "same_geometry": True,
    "standard_numfreq_5281710": {"settings": "r2SCAN-3c TightSCF SlowConv NumFreq SMD(acetonitrile)", **std},
    "tight_numfreq_5285862": {"settings": "r2SCAN-3c TightSCF VeryTightSCF SlowConv DefGrid3 NumFreq SMD(acetonitrile)", "sacct_elapsed": "04:05:31", "core_hours": 16.3707, **tight},
    "radical_opt_reference": disp,
    "cation_opt_reference": {"job": "ea20_li_dme2_2mono_cation_opt", "E_Eh": cat["E_Eh"]},
    "EA_adiabatic_electronic_eV": round(EA_electronic, 4) if EA_electronic else None,
    "adjudication": {
        "standard_setting": "2 imaginary modes (-43.90, -30.86 cm-1) -> NOT_ACCEPTED_SADDLE_POINT (as recorded in CFM03_11).",
        "tight_setting": "0 imaginary modes; lowest real modes 15.06, 27.07, 52.52, 60.78, 67.20 cm-1 (n_real_below_30 = 2) -> the Hessian is positive definite at tight numerical settings, i.e. the geometry is a local minimum of the r2SCAN-3c/SMD potential energy surface under those settings.",
        "reading": "The two soft imaginary modes were NUMERICAL NOISE (finite-difference Hessian evaluated with loose SCF/grid settings), not a genuine saddle point. The tight calculation at the identical geometry removes them.",
        "consequences": ["The earlier NOT_ACCEPTED_SADDLE_POINT label for the n=2 CN=2 reduced state is WITHDRAWN: the state is a verified local minimum (0 imaginary modes) at tight settings.",
                          "The four displaced re-optimizations along the 'imaginary' modes (5285044-5285047) all returned to the same stationary point, which is consistent with these being soft-but-real modes rather than a descent direction; they do not by themselves prove minimum character.",
                          "The adiabatic electronic EA for the n=2 CN=2 state (+1.3221 eV) now stands on a verified minimum geometry instead of a saddle geometry; the value itself is unchanged (same geometry, same method).",
                          "ZPE-corrected adiabatic EA remains NOT_ESTIMABLE: the [Li(DME)2]+ CN=2 cation has no frequency calculation at this level, so the cation ZPE is missing.",
                          "The reported ZPE/H/G of the standard NumFreq are superseded by the tight values (ZPE 0.28311154 Eh, H -624.78816945 Eh, G -624.85506173 Eh)."],
    },
    "limits": ["A finite-difference Hessian at tight settings gives positive curvature at one geometry; it does not exclude a nearby lower minimum separated by a barrier (the displaced re-optimizations did not find one).",
               "The lowest real mode is soft (15.06 cm-1) - the surface is flat in that direction, so small method changes could still reorder close conformers.",
               "No cation frequency at this level: no ZPE-corrected adiabatic EA, no free-energy comparison with other states.",
               "Tight SCF/grid settings change the numerical surface slightly (E -625.091517102563 Eh at tight vs -625.091209825186 Eh at standard, i.e. -0.00838 eV); this is a numerical tightening, not a change of method."],
}
(EV / "CFM03_TIGHT_NUMFREQ_ADJUDICATION.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("standard:", std["n_imaginary_below_minus_0.5"], std["imaginary_modes_cm-1"], "ZPE", std["ZPE_Eh"])
print("tight   :", tight["n_imaginary_below_minus_0.5"], tight["imaginary_modes_cm-1"], "lowest real", tight["lowest_five_real_cm-1"], "ZPE", tight["ZPE_Eh"], "H", tight["H_Eh"], "G", tight["G_Eh"], "S2", tight["S2_last"])
print("EA_adiabatic_electronic_eV:", out["EA_adiabatic_electronic_eV"])
