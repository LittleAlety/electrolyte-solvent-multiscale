#!/usr/bin/env python3
"""EA20 n=2 controls (two DME molecules): A) two monodentate DME (target CN=2), B) two bidentate
DME (target CN=4). CN is determined from the final cation-optimized geometry (Li-O <= 2.3 A).
Parses cation Opt and radical vertical SP; all references from frozen evidence; writes
U11_EA20_LI_DME2_CONTROLS.json."""
from __future__ import annotations
import importlib.util, json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
JOBS = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
_spec = importlib.util.spec_from_file_location("ea_state_acceptance", Path(__file__).with_name("ea_state_acceptance.py"))
acc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(acc)

CONTROLS = {
    "A_two_monodentate_target_CN2": {"cation_job": "ea20_li_dme2_2mono_cation_opt", "radical_job": "ea20_li_dme2_2mono_radical_sp", "cation_id": 5267647, "radical_id": 5267924, "label": "two monodentate DME (one O each)"},
    "B_two_bidentate_target_CN4": {"cation_job": "ea20_li_dme2_2bi_cation_opt", "radical_job": "ea20_li_dme2_2bi_radical_sp", "cation_id": 5267662, "radical_id": None, "label": "two bidentate DME (two O each)"},
}


def load(n): return json.loads((EV / n).read_text(encoding="utf-8"))


def pop(text, header):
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
            "spin_li": sum(s for el, q, s in atoms if el == "Li"), "spin_solv": sum(s for el, q, s in atoms if el != "Li"), "sum_spin": sum(s for el, q, s in atoms), "n_atoms": len(atoms)}


def parse(path, opt=False):
    if not path.exists():
        return {"exists": False}
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t); s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    rec = {"exists": True, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None, "terminated": "ORCA TERMINATED NORMALLY" in t,
           "scf_converged": "SCF CONVERGED AFTER" in t, "mulliken": pop(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), "loewdin": pop(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}
    if opt:
        rec["opt_converged"] = "THE OPTIMIZATION HAS CONVERGED" in t
        c = re.findall(r"GEOMETRY OPTIMIZATION CYCLE\s+(\d+)", t); rec["opt_cycles"] = max(int(x) for x in c) if c else None
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    ms = re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+\-]+)\s+indicates that the wavefunction is\s+(stable|unstable)", t)
    if ms:
        rec["stab_lowest_eigenvalue"] = float(ms.group(1)); rec["wavefunction_stable"] = (ms.group(2) == "stable")
    bl = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", t, flags=re.S))
    if bl:
        fr = []
        for line in bl[-1].group(1).splitlines():
            mm = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
            if mm:
                fr.append(float(mm.group(1)))
        vib = fr[6:]; n_imag = sum(1 for f in vib if f < -0.5)
        rec.update({"n_vibrational_modes": len(vib), "n_imaginary": n_imag, "lowest_five_vibrations_cm-1": vib[:5],
                    "frequency_verified": bool(rec["terminated"] and rec.get("opt_converged") and n_imag == 0)})
        mz = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
        rec["ZPE_Eh"] = float(mz.group(1)) if mz else None
    return rec


def read_xyz(path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines(); n = int(L[0].strip())
    return [(t[0], *[float(x) for x in t[1:4]]) for t in (l.split() for l in L[2:2 + n])]


def main():
    ref = load("U11_EA20_LI_DME2.json")
    out = {"schema": "uer.u11_ea20_li_dme2_controls/1.0",
           "purpose": "EA20 n=2 [Li(DME)2]+ controls separating n_solvent from coordination number CN: A two monodentate (target CN=2), B two bidentate (target CN=4); CN from final optimized geometry",
           "reference_main_n2_CN3": {"EA_vertical_eV": ref.get("EA_vertical_eV"), "EA_adiabatic_eV": ref.get("EA_adiabatic_eV"), "CN": ref.get("composition", {}).get("Li_coordination_number_from_final_geometry"),
                                     "source": "U11_EA20_LI_DME2.json"}, "rows": []}
    for key, sp in CONTROLS.items():
        cat = parse(RES / sp["cation_job"] / "job.out", opt=True)
        rad = parse(RES / sp["radical_job"] / "job.out") if (RES / sp["radical_job"] / "job.out").exists() else {"exists": False}
        stab_v = parse(RES / (sp["radical_job"] + "_stab") / "job.out") if (RES / (sp["radical_job"] + "_stab") / "job.out").exists() else {"exists": False}
        ropt = parse(RES / (sp["radical_job"].replace("_radical_sp", "_radical_opt")) / "job.out", opt=True) if (RES / (sp["radical_job"].replace("_radical_sp", "_radical_opt")) / "job.out").exists() else {"exists": False}
        ropt_job = sp["radical_job"].replace("_radical_sp", "_radical_opt")
        rstab = parse(RES / (sp["radical_job"].replace("_radical_sp", "_radical_stab")) / "job.out") if (RES / (sp["radical_job"].replace("_radical_sp", "_radical_stab")) / "job.out").exists() else {"exists": False}
        row = {"control": key, "label": sp["label"], "job_ids": {"cation_opt": sp["cation_id"], "radical_vertical_sp": sp["radical_id"]}, "cation_opt": cat, "radical_vertical_sp": rad, "radical_vertical_sp_stab": stab_v, "radical_opt": ropt, "radical_relaxed_stab": rstab}
        g = RES / sp["cation_job"] / "job.xyz"
        if g.exists():
            atoms = read_xyz(g); li = [a for a in atoms if a[0] == "Li"][0]
            ds = sorted((math.dist(li[1:], a[1:]), a[0], i) for i, a in enumerate(atoms) if a[0] != "Li")
            o_contacts = [(round(d, 3), i) for d, el, i in ds if el == "O" and d <= 2.3]
            row["final_cation_geometry"] = {"n_atoms": len(atoms), "O_contacts_within_2.3A": o_contacts, "CN": len(o_contacts),
                                            "Li_nearest": [{"element": el, "index": i, "distance_A": round(d, 3)} for d, el, i in ds[:6]]}
            g_in = JOBS / sp["radical_job"] / "job.xyz"
            row["geometry_match_cation_final_vs_radical_SP_input"] = acc.compare_geometries(atoms, read_xyz(g_in)) if g_in.exists() else None
        if rad.get("exists"):
            m, l = rad.get("mulliken") or {}, rad.get("loewdin") or {}
            loc = acc.classify_localization(m.get("spin_li"), l.get("spin_li"), m.get("sum_spin"), l.get("sum_spin"))
            row.update({"EA_vertical_eV": round((cat["E_Eh"] - rad["E_Eh"]) * H, 4) if (cat.get("E_Eh") is not None and rad.get("E_Eh") is not None) else None,
                        "radical_S2": rad.get("S2_last"), "spin_fraction_on_Li_mulliken": loc.get("mulliken_li_fraction"), "spin_fraction_on_Li_loewdin": loc.get("loewdin_li_fraction"),
                        "spin_on_solvent_mulliken": round(m.get("spin_solv"), 4) if m.get("spin_solv") is not None else None,
                        "spin_on_solvent_loewdin": round(l.get("spin_solv"), 4) if l.get("spin_solv") is not None else None,
                        "attachment_fraction_on_Li_mulliken": round(cat["mulliken"]["q_li"] - m.get("q_li"), 4) if cat.get("mulliken") and m else None,
                        "attachment_fraction_on_Li_loewdin": round(cat["loewdin"]["q_li"] - l.get("q_li"), 4) if cat.get("loewdin") and l else None,
                        "electron_localization_default": loc["electron_localization"], "threshold_sensitive": loc.get("threshold_sensitive"), "labels_by_threshold": loc.get("labels_by_threshold"),
                        "QC": {"atom_count_equal": bool(cat.get("mulliken") and m and cat["mulliken"]["n_atoms"] == m["n_atoms"]),
                               "cation_charge_plus1": bool(cat.get("mulliken") and abs(cat["mulliken"]["q_li"] + cat["mulliken"]["q_solv"] - 1.0) < 1e-3),
                               "radical_charge_zero": bool(m and abs(m.get("q_li", 0) + m.get("q_solv", 0)) < 1e-3),
                               "spin_conserved": bool(m and l and abs(m["sum_spin"] - 1.0) <= 0.05 and abs(l["sum_spin"] - 1.0) <= 0.05),
                               "S2_doublet_ok": bool(rad.get("S2_last") is not None and abs(rad["S2_last"] - 0.75) <= 0.05),
                               "cation_terminated": cat.get("terminated"), "cation_opt_converged": cat.get("opt_converged"), "cation_scf_converged": cat.get("scf_converged"),
                               "radical_terminated": rad.get("terminated"), "radical_scf_converged": rad.get("scf_converged"),
                               "geometry_match": bool(row.get("geometry_match_cation_final_vs_radical_SP_input") and row["geometry_match_cation_final_vs_radical_SP_input"].get("match")),
                               "vertical_sp_wavefunction_stable": stab_v.get("wavefunction_stable"), "vertical_sp_stab_terminated": stab_v.get("terminated"),
                               "vertical_sp_stab_lowest_eigenvalue": stab_v.get("stab_lowest_eigenvalue"),
                               "vertical_sp_stab_energy_matches": bool(stab_v.get("E_Eh") is not None and rad.get("E_Eh") is not None and abs(stab_v["E_Eh"] - rad["E_Eh"]) < 1e-4)},
                        "status": "PROVISIONAL_SP_ONLY" if (rad.get("terminated") and rad.get("scf_converged")) else "INCOMPLETE"})
            q = row["QC"]; row["status"] = "PROVISIONAL_SP_ONLY_QC_PASS" if all(q.values()) else "QC_FAIL_REVIEW"
            if ropt.get("exists") and ropt.get("E_Eh") is not None:
                mr, lr = ropt.get("mulliken") or {}, ropt.get("loewdin") or {}
                locr = acc.classify_localization(mr.get("spin_li"), lr.get("spin_li"), mr.get("sum_spin"), lr.get("sum_spin"))
                row.update({"EA_adiabatic_eV": round((cat["E_Eh"] - ropt["E_Eh"]) * H, 4), "relaxation_gain_vs_vertical_eV": round((cat["E_Eh"] - ropt["E_Eh"]) * H - row["EA_vertical_eV"], 4) if row.get("EA_vertical_eV") is not None else None,
                            "radical_opt_E_Eh": ropt.get("E_Eh"), "radical_opt_S2": ropt.get("S2_last"), "radical_opt_opt_converged": ropt.get("opt_converged"), "radical_opt_opt_cycles": ropt.get("opt_cycles"),
                            "radical_opt_terminated": ropt.get("terminated"), "radical_opt_n_imaginary": ropt.get("n_imaginary"), "radical_opt_n_vibrational_modes": ropt.get("n_vibrational_modes"),
                            "radical_opt_frequency_verified": ropt.get("frequency_verified"), "radical_opt_ZPE_Eh": ropt.get("ZPE_Eh"), "radical_opt_lowest_five_vibrations_cm-1": ropt.get("lowest_five_vibrations_cm-1"),
                            "relaxed_spin_fraction_on_Li_mulliken": locr.get("mulliken_li_fraction"), "relaxed_spin_fraction_on_Li_loewdin": locr.get("loewdin_li_fraction"),
                            "relaxed_spin_on_solvent_mulliken": round(mr.get("spin_solv"), 4) if mr.get("spin_solv") is not None else None,
                            "relaxed_spin_on_solvent_loewdin": round(lr.get("spin_solv"), 4) if lr.get("spin_solv") is not None else None,
                            "relaxed_electron_localization_default": locr["electron_localization"], "relaxed_threshold_sensitive": locr.get("threshold_sensitive"), "relaxed_labels_by_threshold": locr.get("labels_by_threshold"),
                            "relaxed_attachment_fraction_on_Li_mulliken": round(cat["mulliken"]["q_li"] - mr.get("q_li"), 4) if cat.get("mulliken") and mr else None,
                            "relaxed_attachment_fraction_on_Li_loewdin": round(cat["loewdin"]["q_li"] - lr.get("q_li"), 4) if cat.get("loewdin") and lr else None,
                            "radical_relaxed_stab_exists": bool(rstab.get("exists")), "radical_relaxed_stab_terminated": rstab.get("terminated"), "radical_relaxed_wavefunction_stable": rstab.get("wavefunction_stable"),
                            "radical_relaxed_stab_lowest_eigenvalue": rstab.get("stab_lowest_eigenvalue"), "radical_relaxed_stab_energy_matches": bool(rstab.get("E_Eh") is not None and ropt.get("E_Eh") is not None and abs(rstab["E_Eh"] - ropt["E_Eh"]) < 1e-4)})
                gopt = RES / ropt_job / "job.xyz"
                if gopt.exists():
                    atoms_o = read_xyz(gopt); lio = [a for a in atoms_o if a[0] == "Li"][0]
                    dso = sorted((math.dist(lio[1:], a[1:]), a[0], i) for i, a in enumerate(atoms_o) if a[0] != "Li")
                    row["relaxed_geometry_O_contacts_within_2.3A"] = [(round(d, 3), i) for d, el, i in dso if el == "O" and d <= 2.3]
                    row["relaxed_geometry_CN"] = len(row["relaxed_geometry_O_contacts_within_2.3A"])
                    row["relaxed_geometry_Li_nearest"] = [{"element": el, "index": i, "distance_A": round(d, 3)} for d, el, i in dso[:6]]
                g_in_opt = JOBS / ropt_job / "job.xyz"
                gam = acc.compare_geometries(read_xyz(g), read_xyz(g_in_opt)) if g.exists() and g_in_opt.exists() else None
                row["geometry_match_cation_final_vs_radical_opt_input"] = gam
                rqc = bool(ropt.get("opt_converged") and ropt.get("terminated") and ropt.get("frequency_verified") and rstab.get("terminated") and rstab.get("wavefunction_stable") and rstab.get("E_Eh") is not None and ropt.get("E_Eh") is not None and abs(rstab["E_Eh"] - ropt["E_Eh"]) < 1e-4 and gam and gam.get("match"))
                row["radical_opt_all_qc_pass"] = rqc
                if rqc:
                    row["status"] = "ACCEPTED_UNDER_EA13_GATES_FOR_RELAXED_REDUCED_COMPLEX_AND_QC_PASS"
                elif ropt.get("opt_converged") and not ropt.get("terminated"):
                    row["status"] = "RADICAL_OPT_CONVERGED_FREQUENCY_RUNNING_OR_INCOMPLETE"
        else:
            row["status"] = "CATION_OPT_RUNNING_OR_NOT_FETCHED; RADICAL_SP_NOT_YET"
        out["rows"].append(row)
    (EV / "U11_EA20_LI_DME2_CONTROLS.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        print(r["control"], r["status"], "CN", r.get("final_cation_geometry", {}).get("CN"), "O", r.get("final_cation_geometry", {}).get("O_contacts_within_2.3A"),
              "Ecat", r["cation_opt"].get("E_Eh"), "cycles", r["cation_opt"].get("opt_cycles"),
              "EA", r.get("EA_vertical_eV"), "LiM/L", r.get("spin_fraction_on_Li_mulliken"), r.get("spin_fraction_on_Li_loewdin"), "solvM/L", r.get("spin_on_solvent_mulliken"), r.get("spin_on_solvent_loewdin"),
              "loc", r.get("electron_localization_default"), "thr", r.get("threshold_sensitive"), "attach", r.get("attachment_fraction_on_Li_mulliken"), r.get("attachment_fraction_on_Li_loewdin"))


if __name__ == "__main__":
    main()
