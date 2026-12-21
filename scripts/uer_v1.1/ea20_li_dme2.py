#!/usr/bin/env python3
"""EA20 coordination-number boundary, n=2 first candidate [Li(DME)2]+ (two DME molecules,
coordination number determined from the final optimized geometry). All reference energies and
previous n=1 values are read from frozen evidence files (no hard-coded energies/EA/spins).
Adds geometry-consistency (cation final geometry vs radical SP input) and QC checks.
Writes U11_EA20_LI_DME2.json. Vertical SP only unless a radical Opt output exists (reported)."""
from __future__ import annotations
import importlib.util, json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"
JOBS = RUN / "orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
_spec = importlib.util.spec_from_file_location("ea_state_acceptance", Path(__file__).with_name("ea_state_acceptance.py"))
acc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(acc)


def load(name):
    return json.loads((EV / name).read_text(encoding="utf-8"))


def parse_pop(text, header):
    idx = text.rfind(header)
    if idx < 0 and header.endswith(" AND SPIN POPULATIONS"):
        idx = text.rfind(header[:-len(" AND SPIN POPULATIONS")])
    if idx < 0:
        return None
    hdr = header if text.rfind(header) >= 0 else header[:-len(" AND SPIN POPULATIONS")]
    atoms = []
    for line in text[idx + len(hdr):].splitlines()[:200]:
        if line.strip().startswith("Sum of atomic charges"):
            break
        m = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)(?:\s+(-?\d+\.\d+))?", line)
        if m:
            atoms.append((m.group(2), float(m.group(3)), float(m.group(4)) if m.group(4) is not None else 0.0))
    if not atoms:
        return None
    return {"q_li": sum(q for el, q, s in atoms if el == "Li"), "q_solv": sum(q for el, q, s in atoms if el != "Li"),
            "spin_li": sum(s for el, q, s in atoms if el == "Li"), "spin_solv": sum(s for el, q, s in atoms if el != "Li"),
            "sum_spin": sum(s for el, q, s in atoms), "n_atoms": len(atoms)}


def parse_out(path, opt=False):
    if not path.exists():
        return {"exists": False}
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    rec = {"exists": True, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
           "terminated": "ORCA TERMINATED NORMALLY" in t, "scf_converged": "SCF CONVERGED AFTER" in t,
           "mulliken": parse_pop(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"),
           "loewdin": parse_pop(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}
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
        n_imag = sum(1 for f in vib if f < -0.5)
        rec.update({"n_vibrational_modes": len(vib), "n_imaginary": n_imag, "lowest_five_vibrations_cm-1": vib[:5],
                    "frequency_verified": bool(rec["terminated"] and rec.get("opt_converged") and n_imag == 0)})
        mz = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
        rec["ZPE_Eh"] = float(mz.group(1)) if mz else None
    ms = re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+\-]+)\s+indicates that the wavefunction is\s+(stable|unstable)", t)
    if ms:
        rec["stab_lowest_eigenvalue"] = float(ms.group(1)); rec["wavefunction_stable"] = (ms.group(2) == "stable")
    return rec


def read_xyz(path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(L[0].strip())
    return [(t[0], *[float(x) for x in t[1:4]]) for t in (l.split() for l in L[2:2 + n])]


def main():
    # ---- frozen references (nothing hard-coded) ----
    uni = load("U11_EA_UNIFIED_R2SCAN3C.json")
    e_m = [r for r in uni["rows"] if r["solvent"] == "dme"][0]["E_neutral_Eh"]
    r3 = load("U11_EA_R3_LI.json")
    mono = [r for r in r3["rows"] if r["solvent"] == "dme"][0]
    e_c1_mono = mono["cation_opt"]["E_Eh"]; e_r1_mono = mono["radical_sp"]["E_Eh"]; ea1_mono = mono["EA_vertical_Li_complex_eV"]
    ea19 = load("U11_EA19_DME_BIDENTATE.json")["bidentate"]
    e_c1_bi = ea19["cation_opt"]["E_Eh"]; e_r1_bi = ea19["radical_vertical_sp"]["E_Eh"]; ea1_bi = ea19["EA_vertical_eV"]
    cat = parse_out(RES / "ea20_li_dme2_cation_opt/job.out", opt=True)
    rad = parse_out(RES / "ea20_li_dme2_radical_sp/job.out")
    ropt = parse_out(RES / "ea20_li_dme2_radical_opt/job.out", opt=True) if (RES / "ea20_li_dme2_radical_opt/job.out").exists() else {"exists": False}
    stab_path = RES / "ea20_li_dme2_radical_stab/job.out"
    stab = parse_out(stab_path) if stab_path.exists() else {"exists": False}
    stab_v_path = RES / "ea20_li_dme2_radical_sp_stab/job.out"
    stab_v = parse_out(stab_v_path) if stab_v_path.exists() else {"exists": False}
    # geometry of radical Opt input vs cation final geometry
    g_ropt_in = JOBS / "ea20_li_dme2_radical_opt/job.xyz"
    gm_ropt = acc.compare_geometries(read_xyz(RES / "ea20_li_dme2_cation_opt/job.xyz"), read_xyz(g_ropt_in)) if g_ropt_in.exists() else None
    # QC: geometry consistency cation final vs radical SP input
    g_cat = RES / "ea20_li_dme2_cation_opt/job.xyz"; g_rad_in = JOBS / "ea20_li_dme2_radical_sp/job.xyz"
    gm = acc.compare_geometries(read_xyz(g_cat), read_xyz(g_rad_in)) if g_cat.exists() and g_rad_in.exists() else None
    # QC: input method lines
    def inp_text(job):
        p = JOBS / job / "job.inp"
        return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    def inp_line(job):
        txt = inp_text(job)
        return txt.splitlines()[0].strip() if txt else None
    inp_cat = inp_line("ea20_li_dme2_cation_opt"); inp_rad = inp_line("ea20_li_dme2_radical_sp")
    inp_cat_full = inp_text("ea20_li_dme2_cation_opt"); inp_rad_full = inp_text("ea20_li_dme2_radical_sp")
    geom_cat = read_xyz(g_cat)
    li = [a for a in geom_cat if a[0] == "Li"][0]
    ds = sorted((math.dist(li[1:], a[1:]), a[0], i) for i, a in enumerate(geom_cat) if a[0] != "Li")
    o_contacts = [(round(d, 3), i) for d, el, i in ds if el == "O" and d <= 2.3]
    m, l = rad.get("mulliken") or {}, rad.get("loewdin") or {}
    loc = acc.classify_localization(m.get("spin_li"), l.get("spin_li"), m.get("sum_spin"), l.get("sum_spin"))
    ea = (cat["E_Eh"] - rad["E_Eh"]) * H if cat.get("E_Eh") is not None and rad.get("E_Eh") is not None else None
    dn_li_m = (cat["mulliken"]["q_li"] - m["q_li"]) if cat.get("mulliken") and m else None
    dn_li_l = (cat["loewdin"]["q_li"] - l["q_li"]) if cat.get("loewdin") and l else None
    # relaxed reduced-complex diagnostics
    ea_ad = (cat["E_Eh"] - ropt["E_Eh"]) * H if (ropt.get("exists") and ropt.get("E_Eh") is not None and cat.get("E_Eh") is not None) else None
    mr, lr = ropt.get("mulliken") or {}, ropt.get("loewdin") or {}
    loc_r = acc.classify_localization(mr.get("spin_li"), lr.get("spin_li"), mr.get("sum_spin"), lr.get("sum_spin")) if mr and lr else {"electron_localization": "UNRESOLVED"}
    dn_li_rm = (cat["mulliken"]["q_li"] - mr["q_li"]) if cat.get("mulliken") and mr else None
    dn_li_rl = (cat["loewdin"]["q_li"] - lr["q_li"]) if cat.get("loewdin") and lr else None
    r_opt_qc = bool(ropt.get("exists") and ropt.get("opt_converged") and ropt.get("terminated") and ropt.get("frequency_verified") and stab.get("terminated") and stab.get("wavefunction_stable")
                    and stab.get("E_Eh") is not None and ropt.get("E_Eh") is not None and abs(stab["E_Eh"] - ropt["E_Eh"]) < 1e-4 and gm_ropt and gm_ropt.get("match"))
    qc_extra = {"radical_opt_exists": bool(ropt.get("exists")), "radical_opt_converged": ropt.get("opt_converged"), "radical_opt_terminated": ropt.get("terminated"),
                "radical_opt_frequency_verified": ropt.get("frequency_verified"), "radical_opt_n_imaginary": ropt.get("n_imaginary"),
                "radical_opt_n_vibrational_modes": ropt.get("n_vibrational_modes"), "radical_opt_S2": ropt.get("S2_last"),
                "radical_opt_E_Eh": ropt.get("E_Eh"), "radical_opt_ZPE_Eh": ropt.get("ZPE_Eh"),
                "stab_exists": bool(stab.get("exists")), "stab_terminated": stab.get("terminated"), "stab_converged": "lowest_eigenvalue" in stab if isinstance(stab, dict) else False,
                "wavefunction_stable": stab.get("wavefunction_stable"), "stab_lowest_eigenvalue": stab.get("stab_lowest_eigenvalue"), "stab_E_Eh": stab.get("E_Eh"),
                "geometry_match_cation_final_vs_radical_opt_input": gm_ropt,
                "radical_opt_qc_pass": r_opt_qc,
                "vertical_sp_stab_exists": bool(stab_v.get("exists")), "vertical_sp_stab_terminated": stab_v.get("terminated"),
                "vertical_sp_wavefunction_stable": stab_v.get("wavefunction_stable"), "vertical_sp_stab_lowest_eigenvalue": stab_v.get("stab_lowest_eigenvalue"),
                "vertical_sp_stab_E_Eh": stab_v.get("E_Eh"),
                "vertical_sp_stab_energy_matches_sp": bool(stab_v.get("E_Eh") is not None and rad.get("E_Eh") is not None and abs(stab_v["E_Eh"] - rad["E_Eh"]) < 1e-4)}
    qc = {
        "atom_count_equal_cation_vs_radical_sp": bool(cat.get("mulliken") and m and cat["mulliken"]["n_atoms"] == m["n_atoms"]),
        "n_atoms": m.get("n_atoms"),
        "cation_total_charge_sum_Mulliken": round(cat["mulliken"]["q_li"] + cat["mulliken"]["q_solv"], 6) if cat.get("mulliken") else None,
        "radical_total_charge_sum_Mulliken": round(m.get("q_li", 0) + m.get("q_solv", 0), 6) if m else None,
        "cation_charge_is_plus1": bool(cat.get("mulliken") and abs(cat["mulliken"]["q_li"] + cat["mulliken"]["q_solv"] - 1.0) < 1e-3),
        "radical_charge_is_zero": bool(m and abs(m.get("q_li", 0) + m.get("q_solv", 0)) < 1e-3),
        "radical_total_spin_Mulliken": m.get("sum_spin"), "radical_total_spin_Loewdin": l.get("sum_spin"),
        "spin_conserved": bool(m and l and abs(m["sum_spin"] - 1.0) <= 0.05 and abs(l["sum_spin"] - 1.0) <= 0.05),
        "S2_doublet_ok": bool(rad.get("S2_last") is not None and abs(rad["S2_last"] - 0.75) <= 0.05),
        "method_cation_inp": inp_cat, "method_radical_inp": inp_rad,
        "method_contains_r2SCAN3c_and_SMD_MeCN": bool(inp_cat and inp_rad and "r2SCAN-3c" in inp_cat and "r2SCAN-3c" in inp_rad and "SMD(acetonitrile)" in inp_cat and "SMD(acetonitrile)" in inp_rad),
        "charge_mult_cation_inp": bool("xyzfile 1 1" in inp_cat_full), "charge_mult_radical_inp": bool("xyzfile 0 2" in inp_rad_full),
        "cation_scf_converged": cat.get("scf_converged"), "radical_scf_converged": rad.get("scf_converged"),
        "cation_terminated": cat.get("terminated"), "radical_terminated": rad.get("terminated"),
        "cation_opt_converged": cat.get("opt_converged"), "cation_opt_cycles": cat.get("opt_cycles"),
        "geometry_match_cation_final_vs_radical_SP_input": gm,
    }
    qc["all_qc_pass"] = bool(qc["atom_count_equal_cation_vs_radical_sp"] and qc["cation_charge_is_plus1"] and qc["radical_charge_is_zero"] and qc["spin_conserved"] and qc["S2_doublet_ok"]
                            and qc["method_contains_r2SCAN3c_and_SMD_MeCN"] and qc["charge_mult_cation_inp"] and qc["charge_mult_radical_inp"]
                            and qc["cation_scf_converged"] and qc["radical_scf_converged"] and qc["cation_terminated"] and qc["radical_terminated"]
                            and qc["cation_opt_converged"] and bool(gm and gm.get("match")))
    qc["radical_opt"] = qc_extra
    out = {"schema": "uer.u11_ea20_li_dme2/1.1",
           "purpose": "EA20 coordination-environment candidate [Li(DME)2]+: two DME molecules; CN determined from final optimized geometry; r2SCAN-3c/SMD(acetonitrile)",
           "job_ids": {"cation_opt": 5265998, "radical_vertical_sp": 5266748},
           "frozen_references": {"neutral_DME_E_Eh": e_m, "source_neutral": "U11_EA_UNIFIED_R2SCAN3C.json (dme E_neutral_Eh)",
                                 "monodentate_n1": {"cation_E_Eh": e_c1_mono, "radical_vertical_E_Eh": e_r1_mono, "EA_vertical_eV": ea1_mono, "source": "U11_EA_R3_LI.json"},
                                 "bidentate_n1": {"cation_E_Eh": e_c1_bi, "radical_vertical_E_Eh": e_r1_bi, "EA_vertical_eV": ea1_bi, "source": "U11_EA19_DME_BIDENTATE.json"}},
           "cation_opt": cat, "radical_vertical_sp": rad, "radical_vertical_sp_stab": stab_v, "radical_opt": ropt, "radical_stab": stab, "qc": qc,
           "EA_adiabatic_eV": round(ea_ad, 4) if ea_ad is not None else None,
           "relaxation_gain_eV": round(ea_ad - ea, 4) if (ea_ad is not None and ea is not None) else None,
           "relaxed_spin_fraction_on_Li_mulliken": loc_r.get("mulliken_li_fraction"), "relaxed_spin_fraction_on_Li_loewdin": loc_r.get("loewdin_li_fraction"),
           "relaxed_spin_on_solvent_mulliken": round(mr.get("spin_solv"), 4) if mr.get("spin_solv") is not None else None,
           "relaxed_spin_on_solvent_loewdin": round(lr.get("spin_solv"), 4) if lr.get("spin_solv") is not None else None,
           "electron_localization_default_relaxed": loc_r.get("electron_localization"), "threshold_sensitive_relaxed": loc_r.get("threshold_sensitive"),
           "labels_by_threshold_relaxed": loc_r.get("labels_by_threshold"),
           "relaxed_attachment_fraction_on_Li_mulliken": round(dn_li_rm, 4) if dn_li_rm is not None else None,
           "relaxed_attachment_fraction_on_Li_loewdin": round(dn_li_rl, 4) if dn_li_rl is not None else None,
           "relaxed_coordination_Li_O_contacts": (lambda ds2: [(round(d, 3), i) for d, el, i in ds2 if el == "O" and d <= 2.3])(sorted((math.dist([a for a in read_xyz(RES / "ea20_li_dme2_radical_opt/job.xyz") if a[0] == "Li"][0][1:], a[1:]), a[0], i) for i, a in enumerate(read_xyz(RES / "ea20_li_dme2_radical_opt/job.xyz")) if a[0] != "Li")) if (RES / "ea20_li_dme2_radical_opt/job.xyz").exists() else None,
           "composition": {"n_solvent": 2, "n_DME_molecules": 2, "O_contacts_within_2.3A": o_contacts, "Li_coordination_number_from_final_geometry": len(o_contacts),
                           "Li_nearest": [{"element": el, "index": i, "distance_A": round(d, 3)} for d, el, i in ds[:6]],
                           "candidate_label": "two DME molecules; first DME bidentate + second DME monodentate (starting guess); final CN from geometry"},
           "EA_vertical_eV": round(ea, 4) if ea is not None else None,
           "spin_fraction_on_Li_mulliken": loc.get("mulliken_li_fraction"), "spin_fraction_on_Li_loewdin": loc.get("loewdin_li_fraction"),
           "spin_on_solvent_mulliken": round(m.get("spin_solv"), 4) if m.get("spin_solv") is not None else None,
           "spin_on_solvent_loewdin": round(l.get("spin_solv"), 4) if l.get("spin_solv") is not None else None,
           "electron_localization_default": loc["electron_localization"], "population_reason": loc.get("reason"),
           "threshold_sensitive": loc.get("threshold_sensitive"), "labels_by_threshold": loc.get("labels_by_threshold"),
           "attachment_fraction_on_Li_mulliken": round(dn_li_m, 4) if dn_li_m is not None else None,
           "attachment_fraction_on_Li_loewdin": round(dn_li_l, 4) if dn_li_l is not None else None,
           "comparison_with_n1": {"monodentate_O1_vertical_EA_eV": ea1_mono, "bidentate_n1_vertical_EA_eV": ea1_bi,
                                  "n2_vertical_EA_eV": round(ea, 4) if ea is not None else None,
                                  "delta_vs_bidentate_n1_eV": round(ea - ea1_bi, 4) if ea is not None else None,
                                  "delta_vs_monodentate_n1_eV": round(ea - ea1_mono, 4) if ea is not None else None},
           "second_DME_binding_electronic_eV_vs_bidentate": round((cat["E_Eh"] - (e_c1_bi + e_m)) * H, 4) if cat.get("E_Eh") is not None else None,
           "status": ("QC_FAIL_REVIEW" if not qc["all_qc_pass"] else ("ACCEPTED_UNDER_EA13_GATES_FOR_RELAXED_REDUCED_COMPLEX_AND_QC_PASS" if r_opt_qc else ("PROVISIONAL_SP_ONLY_QC_PASS" if not ropt.get("exists") else "RADICAL_OPT_PRESENT_PENDING_QC_OR_STAB"))),
           "caveats": ["Only ONE n=2 candidate (two DME molecules; final CN read from geometry; starting guess bidentate+monodentate). Other n=2 candidates (CN=2, CN=4) and n=3,4 NOT computed.",
                       "Reduced radical currently vertical SP only (no radical Opt/frequency/STAB) -> PROVISIONAL; charge-change attachment fractions are NOT probabilities of the excess electron (contain density rearrangement).",
                       "r2SCAN-3c/SMD(acetonitrile), electronic energies only; no conformer/Boltzmann/free-energy weighting; no counter-anion/second shell.",
                       "Mulliken spin >1 is a signed partition value (can include spin polarization/basis artifacts), not a probability; it is not truncated or renormalized."]}
    (EV / "U11_EA20_LI_DME2.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"qc_all": qc["all_qc_pass"], "cycles": qc["cation_opt_cycles"], "EA": out["EA_vertical_eV"], "delta_vs_bi": out["comparison_with_n1"]["delta_vs_bidentate_n1_eV"],
                      "spin_Li_M": out["spin_fraction_on_Li_mulliken"], "spin_Li_L": out["spin_fraction_on_Li_loewdin"], "loc": out["electron_localization_default"], "thr_sens": out["threshold_sensitive"],
                      "attach_Li_M": out["attachment_fraction_on_Li_mulliken"], "attach_Li_L": out["attachment_fraction_on_Li_loewdin"], "status": out["status"], "gm_max": gm.get("max_displacement_A") if gm else None}, indent=1))


if __name__ == "__main__":
    main()
