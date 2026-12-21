#!/usr/bin/env python3
"""EA20 coordination-number boundary, first n=2 candidate [Li(DME)2]+ (first DME bidentate,
second DME monodentate; Li coordination number 3). Parses cation Opt (5265998) and reduced
radical vertical SP (5266748) at r2SCAN-3c/SMD(acetonitrile): vertical EA, spin/attachment
localization (Mulliken and Loewdin, threshold sensitivity). SP only -> PROVISIONAL."""
from __future__ import annotations
import importlib.util, json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
_spec = importlib.util.spec_from_file_location("ea_state_acceptance", Path(__file__).with_name("ea_state_acceptance.py"))
acc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(acc)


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
            "spin_li": sum(s for el, q, s in atoms if el == "Li"), "spin_solv": sum(s for el, q, s in atoms if el != "Li"), "sum_spin": sum(s for el, q, s in atoms), "n_atoms": len(atoms)}


def parse(path, opt=False):
    if not path.exists():
        return {"exists": False}
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    rec = {"E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None, "terminated": "ORCA TERMINATED NORMALLY" in t,
           "scf_converged": "SCF CONVERGED AFTER" in t, "mulliken": parse_pop(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"),
           "loewdin": parse_pop(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}
    if opt:
        rec["opt_converged"] = "THE OPTIMIZATION HAS CONVERGED" in t
        c = re.findall(r"GEOMETRY OPTIMIZATION CYCLE\s+(\d+)", t)
        rec["opt_cycles"] = max(int(x) for x in c) if c else None
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    return rec


def main():
    cat = parse(RES / "ea20_li_dme2_cation_opt/job.out", opt=True)
    rad = parse(RES / "ea20_li_dme2_radical_sp/job.out")
    L = (RES / "ea20_li_dme2_cation_opt/job.xyz").read_text(encoding="utf-8").splitlines()
    n = int(L[0].strip()); atoms = [(t[0], *[float(x) for x in t[1:4]]) for t in (l.split() for l in L[2:2 + n])]
    li = [a for a in atoms if a[0] == "Li"][0]
    ds = sorted((math.dist(li[1:], a[1:]), a[0], i) for i, a in enumerate(atoms) if a[0] != "Li")
    o_contacts = [(round(d, 3), i) for d, el, i in ds if el == "O" and d <= 2.3]
    m, l = rad.get("mulliken") or {}, rad.get("loewdin") or {}
    loc = acc.classify_localization(m.get("spin_li"), l.get("spin_li"), m.get("sum_spin"), l.get("sum_spin"))
    dn_li_m = (cat["mulliken"]["q_li"] - m["q_li"]) if cat.get("mulliken") and m else None
    dn_li_l = (cat["loewdin"]["q_li"] - l["q_li"]) if cat.get("loewdin") and l else None
    ea = (cat["E_Eh"] - rad["E_Eh"]) * H if cat.get("E_Eh") and rad.get("E_Eh") else None
    out = {"schema": "uer.u11_ea20_li_dme2/1.0",
           "purpose": "EA20 coordination-number boundary, first n=2 candidate: [Li(DME)2]+ (bidentate first DME + monodentate second DME; Li coordination number 3) at r2SCAN-3c/SMD(acetonitrile)",
           "job_ids": {"cation_opt": 5265998, "radical_vertical_sp": 5266748},
           "cation_opt": cat, "radical_vertical_sp": rad,
           "Li_coordination": {"n_DME_molecules": 2, "O_contacts_within_2.3A": o_contacts, "coordination_number_from_geometry": len(o_contacts),
                               "Li_nearest": [{"element": el, "index": i, "distance_A": round(d, 3)} for d, el, i in ds[:6]]},
           "EA_vertical_eV": round(ea, 4) if ea is not None else None,
           "spin_fraction_on_Li_mulliken": loc.get("mulliken_li_fraction"), "spin_fraction_on_Li_loewdin": loc.get("loewdin_li_fraction"),
           "spin_on_solvent_mulliken": round(m.get("spin_solv"), 4) if m.get("spin_solv") is not None else None,
           "spin_on_solvent_loewdin": round(l.get("spin_solv"), 4) if l.get("spin_solv") is not None else None,
           "electron_localization": loc["electron_localization"], "population_reason": loc.get("reason"),
           "threshold_sensitive": loc.get("threshold_sensitive"), "labels_by_threshold": loc.get("labels_by_threshold"),
           "attachment_fraction_on_Li_mulliken": round(dn_li_m, 4) if dn_li_m is not None else None,
           "attachment_fraction_on_Li_loewdin": round(dn_li_l, 4) if dn_li_l is not None else None,
           "status": "PROVISIONAL_SP_ONLY: cation Opt converged; radical only vertical SP at cation geometry; no radical Opt/frequency/STAB; no attachment-density classification beyond charge changes",
           "comparison_with_n1": {"monodentate_O1_vertical_EA_eV": 1.4874, "bidentate_n1_vertical_EA_eV": 1.3253,
                                  "n2_vertical_EA_eV": round(ea, 4) if ea is not None else None,
                                  "note": "n=2 candidate differs from n=1 complexes in both number of DME molecules and coordination number; this is the first n=2 data point only"},
           "second_DME_binding_electronic_eV_approx": round((cat["E_Eh"] - (-316.253032217847 + -308.786706453441)) * H, 4) if cat.get("E_Eh") else None,
           "caveats": ["Only ONE n=2 candidate structure (first DME bidentate + second DME monodentate, CN=3); other n=2 coordination modes (both monodentate CN=2, both bidentate CN=4, second DME bidentate) NOT computed; n=3,4 NOT_RUN.",
                       "Cation Opt only; reduced radical is a vertical SP at the cation geometry (no radical relaxation/frequency/STAB) -> PROVISIONAL; attachment density classification uses charge changes only, no density-difference grid.",
                       "r2SCAN-3c/SMD(acetonitrile), electronic energies only; no conformer search/Boltzmann weighting; no counter-anion/second shell.",
                       "No critical coordination number can be claimed or refuted from one n=2 candidate."]}
    (EV / "U11_EA20_LI_DME2.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("EA_vertical_eV", "spin_fraction_on_Li_mulliken", "spin_fraction_on_Li_loewdin", "spin_on_solvent_mulliken", "spin_on_solvent_loewdin", "electron_localization", "threshold_sensitive", "labels_by_threshold", "attachment_fraction_on_Li_mulliken", "attachment_fraction_on_Li_loewdin", "second_DME_binding_electronic_eV_approx", "status")}, indent=1, ensure_ascii=False))
    print("cation", {k: cat.get(k) for k in ("E_Eh", "terminated", "opt_converged", "opt_cycles", "runtime_s")}, "radical", {k: rad.get(k) for k in ("E_Eh", "S2_last", "terminated", "runtime_s")}, "Li coord", out["Li_coordination"])


if __name__ == "__main__":
    main()
