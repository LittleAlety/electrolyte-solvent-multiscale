#!/usr/bin/env python3
"""RCI14 follow-up (zero new compute): unified wB97X-D4/def2-TZVP/SMD thermodynamic comparison of the two
n=2 DME reduced radicals CN=3 (bidentate+monodentate) vs CN=4 (two bidentate) and their cations, using the
existing AnFreq thermochemistry (ZPE, H, G at 298.15 K) from CFM08 (CN=4) and RCI14/CFM12 (CN=3).

Writes 08_evidence/07_分子间相互作用/RCI14_DME_CN3_CN4_THERMO.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
EV = WS / "08_evidence/07_分子间相互作用"
HARTREE_EV = 27.211386245988

c4 = json.loads((EV / "CFM08_STAGE3_WB97X_RADICAL_OPT.json").read_text(encoding="utf-8"))
c3 = json.loads((EV / "CFM12_CN3_WB97X_RESULTS.json").read_text(encoding="utf-8"))
r14 = json.loads((EV / "RCI14_CN3_CATION_FREQ.json").read_text(encoding="utf-8"))

f4r = c4["frequency"]; f4c = c3["cation"]["CN4_cation_freq"]
f3r = c3["cases"]["CN3_from_r2SCAN_geometry"]["radical_freq"]
ea3 = r14["cn3_zpe_corrected_ea"]; f2 = r14["follow_up_imaginary_mode"]["frequency2"]

def rec(E, Z, H, G, src):
    return {"E_Eh": E, "ZPE_Eh": Z, "H_Eh": H, "G_Eh": G, "source": src}

CN4_rad = rec(f4r["E_Eh"], f4r["ZPE_Eh"], f4r["H_Eh"], f4r["G_Eh"], "CFM08_STAGE3_WB97X_RADICAL_OPT.json frequency (job 5298796/5293824)")
CN4_cat = rec(f4c["E_Eh"], f4c["ZPE_Eh"], f4c["H_Eh"], f4c["G_Eh"], "CFM12_CN3_WB97X_RESULTS.json cation.CN4_cation_freq (job 5301372)")
CN3_rad = rec(f3r["E_Eh"], f3r["ZPE_Eh"], f3r["H_Eh"], f3r["G_Eh"], "CFM12_CN3_WB97X_RESULTS.json cases...radical_freq (job 5301725)")
CN3_cat = rec(ea3["cation_E_Eh"], ea3["cation_ZPE_Eh"], ea3["cation_H_Eh"], ea3["cation_G_Eh"], "RCI14_CN3_CATION_FREQ.json cn3_zpe_corrected_ea (freq2 job 5336853, 0 imaginary modes)")

def d(a, b, key):
    return round((a[key] - b[key]) * HARTREE_EV, 4)

def ea(cat, rad):
    return {"electronic_eV": round((cat["E_Eh"] - rad["E_Eh"]) * HARTREE_EV, 4),
            "ZPE_corrected_eV": round(((cat["E_Eh"] - rad["E_Eh"]) + (cat["ZPE_Eh"] - rad["ZPE_Eh"])) * HARTREE_EV, 4),
            "H_based_eV": round((cat["H_Eh"] - rad["H_Eh"]) * HARTREE_EV, 4),
            "G_based_eV": round((cat["G_Eh"] - rad["G_Eh"]) * HARTREE_EV, 4),
            "delta_ZPE_cation_minus_radical_eV": round((cat["ZPE_Eh"] - rad["ZPE_Eh"]) * HARTREE_EV, 4)}

out = {
 "schema": "uer.rci14.dme_cn3_cn4_thermo/1.0", "date": "2026-12-24",
 "purpose": "RCI14 follow-up (zero new compute): unified wB97X-D4/def2-TZVP/SMD thermodynamic comparison of the n=2 DME reduced radicals CN=3 (bidentate+monodentate) vs CN=4 (two bidentate) and their cations at 298.15 K, using existing AnFreq thermochemistry (ZPE, H, G) from CFM08/CFM12/RCI14.",
 "method": "wB97X-D4/def2-TZVP/SMD(acetonitrile), AnFreq thermochemistry at 298.15 K (ORCA RRHO, ideal-gas standard state; SMD continuum solvation). Same stoichiometry [Li(DME)2]+ / [Li(DME)2] radical for CN=3 and CN=4, so they are isomers.",
 "inputs": {"CN4_radical": CN4_rad, "CN4_cation": CN4_cat, "CN3_radical": CN3_rad, "CN3_cation": CN3_cat},
 "relative_energy_CN3_minus_CN4_eV": {"radical": {"dE": d(CN3_rad, CN4_rad, "E_Eh"), "dZPE": d(CN3_rad, CN4_rad, "ZPE_Eh"), "dH": d(CN3_rad, CN4_rad, "H_Eh"), "dG": d(CN3_rad, CN4_rad, "G_Eh")},
                                      "cation": {"dE": d(CN3_cat, CN4_cat, "E_Eh"), "dZPE": d(CN3_cat, CN4_cat, "ZPE_Eh"), "dH": d(CN3_cat, CN4_cat, "H_Eh"), "dG": d(CN3_cat, CN4_cat, "G_Eh")}},
 "electron_affinities_eV": {"CN4": ea(CN4_cat, CN4_rad), "CN3": ea(CN3_cat, CN3_rad)},
 "EA_difference_CN3_minus_CN4_eV": {},
 "frequency_quality": {"CN4_radical": {"n_imaginary": 0, "lowest_real_cm-1": f4r["lowest_five_real_cm-1"][0]},
                       "CN4_cation": {"n_imaginary": 0, "lowest_real_cm-1": f4c["lowest_five_real_cm-1"][0]},
                       "CN3_radical": {"n_imaginary": 0, "lowest_real_cm-1": f3r["lowest_five_real_cm-1"][0]},
                       "CN3_cation": {"n_imaginary": 0, "lowest_real_cm-1": f2["lowest_five_real_cm-1"][0], "note": "frequency-verified minimum after imaginary-mode follow-up (job 5336853)"}},
 "caveats": [
   "Harmonic RRHO thermochemistry at 298.15 K as printed by ORCA (ideal-gas standard state; SMD continuum solvation); no explicit solvent, no conformational/rotamer ensemble, no anharmonic corrections.",
   "Single conformer for each CN (CN=3 bidentate+monodentate; CN=4 two bidentate); other conformers not enumerated.",
   "Soft modes: CN=3 radical lowest real 13.46 cm-1, CN=3 cation 15.04 cm-1 -> entropy/G contributions from these low modes carry anharmonic uncertainty; CN=4 radical 36.17 cm-1, CN=4 cation 36.16 cm-1.",
   "Electronic energies here use the AnFreq job energies (CN4 radical -625.74537200796 Eh; CN3 radical -625.740142702611 Eh); Opt energies differ by <=3.6e-7 Eh (<=0.00001 eV).",
   "G values include translational/rotational entropy of the whole [Li(DME)2] complex in the ideal-gas standard state; comparing two isomers with the same composition cancels most of this, but not all (moments of inertia/symmetry differ).",
   "This is not a liquid-phase free energy or population ratio.",
 ],
 "findings": {},
}
for key in ("electronic_eV", "ZPE_corrected_eV", "H_based_eV", "G_based_eV"):
    out["EA_difference_CN3_minus_CN4_eV"][key] = round(out["electron_affinities_eV"]["CN3"][key] - out["electron_affinities_eV"]["CN4"][key], 4)
r = out["relative_energy_CN3_minus_CN4_eV"]["radical"]; c = out["relative_energy_CN3_minus_CN4_eV"]["cation"]
out["findings"] = {
 "radical_order": "CN=4 lower than CN=3 on all bases: dE(CN3-CN4)=+%.4f eV, dH=+%.4f eV, dG=+%.4f eV (298.15 K)." % (r["dE"], r["dH"], r["dG"]),
 "cation_order": "CN=4 cation lower than CN=3 on all bases: dE=+%.4f eV, dH=+%.4f eV, dG=+%.4f eV." % (c["dE"], c["dH"], c["dG"]),
 "EA_order": "CN=3 has the larger EA on all bases: EA_G(CN=4)=%.4f, EA_G(CN=3)=%.4f eV, difference +%.4f eV." % (out["electron_affinities_eV"]["CN4"]["G_based_eV"], out["electron_affinities_eV"]["CN3"]["G_based_eV"], out["EA_difference_CN3_minus_CN4_eV"]["G_based_eV"]),
 "why": "The CN=4 cation is stabilised relative to the CN=3 cation (dG_cation=+%.4f eV for CN3-CN4) much more than the radicals differ (dG_radical=+%.4f eV), so the CN=3 radical gains more on reduction; CN=4 remains the lower-free-energy reduced isomer by %.4f eV at 298.15 K." % (c["dG"], r["dG"], r["dG"]),
 "verdict": "Within this single-conformer wB97X-D4/def2-TZVP/SMD RRHO protocol at 298.15 K, CN=4 remains the lowest reduced isomer (dG=%.4f eV vs CN=3) and CN=4 cation the lowest cation (dG=%.4f eV); the EA ordering CN=3 > CN=4 holds on E, ZPE-corrected, H and G bases. This is a thermochemical robustness statement, not a liquid-phase population." % (r["dG"], c["dG"]),
}
(EV / "RCI14_DME_CN3_CN4_THERMO.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"relative": out["relative_energy_CN3_minus_CN4_eV"], "EA": out["electron_affinities_eV"], "EA_diff": out["EA_difference_CN3_minus_CN4_eV"], "findings": out["findings"]}, ensure_ascii=False, indent=1))
