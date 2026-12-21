#!/usr/bin/env python3
"""EA16 complementary criterion: electron attachment density integrated per fragment, obtained
from the change in Mulliken and Loewdin atomic charges on going from the Li+-solvent cation
(charge +1) to the one-electron-reduced neutral complex (charge 0) at the SAME geometry.
Delta N_Li = q_Li(cation) - q_Li(radical)  (positive = electron density gained on Li);
Delta N_solvent = 1 - Delta N_Li. This is distinct from the spin-density distribution."""
from __future__ import annotations
import csv, json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"


def parse_charges(text: str, header: str):
    # RHF/closed-shell outputs print "MULLIKEN ATOMIC CHARGES" (charge only); UHF prints
    # "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS" (charge + spin). Accept both.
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
            atoms.append((int(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4)) if m.group(4) is not None else 0.0))
    if not atoms:
        return None
    q_li = sum(q for i, el, q, s in atoms if el == "Li")
    q_solv = sum(q for i, el, q, s in atoms if el != "Li")
    s_li = sum(s for i, el, q, s in atoms if el == "Li")
    total_q = sum(q for i, el, q, s in atoms)
    return {"q_li": q_li, "q_solv": q_solv, "total_q": total_q, "spin_li": s_li, "spin_solv": sum(s for i, el, q, s in atoms if el != "Li"), "n_atoms": len(atoms)}


def parse_file(path: Path):
    if not path.exists():
        return None
    t = path.read_text(encoding="utf-8", errors="replace")
    return {"mulliken": parse_charges(t, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), "loewdin": parse_charges(t, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")}


def label(fraction_li, t):
    if fraction_li >= t:
        return "LI_CENTERED"
    if fraction_li <= 1 - t:
        return "SOLVENT_CENTERED"
    return "MIXED"


def classify(fm, fl, ths=(0.60, 0.70, 0.75, 0.80, 0.90)):
    lm, ll = label(fm, 0.75), label(fl, 0.75)
    by = {t: (label(fm, t), label(fl, t)) for t in ths}
    sens = len({x for pair in by.values() for x in pair}) > 1
    conflict = lm != ll
    return ("UNRESOLVED" if conflict else lm), conflict, sens, by


def main() -> None:
    pairs = []
    for sol in ("acetonitrile", "dme", "ec", "dmc"):
        pairs.append((sol, "r2SCAN-3c/SMD", "vertical_SP_at_cation_geometry", f"ea_r3_li_{sol}_cation_opt/job.out", f"ea_r3_li_{sol}_radical_sp/job.out"))
        pairs.append((sol, "r2SCAN-3c/SMD", "relaxed_reduced_complex_Opt", f"ea_r3_li_{sol}_cation_opt/job.out", f"ea_r3_li_{sol}_radical_opt/job.out"))
    for sol in ("ec", "dme", "acetonitrile", "dmc"):
        for basis in ("def2-tzvp", "def2-tzvpd"):
            pairs.append((sol, f"wB97X-D4/{basis}", "vertical_SP_fixed_r2scan_geometry", f"ea17_{sol}_{basis}_cation_sp/job.out", f"ea17_{sol}_{basis}_radical_sp/job.out"))
    rows = []; out = {"schema": "uer.u11_ea_attachment_density/1.0",
                      "purpose": "EA16: electron attachment density integrated per fragment from charge changes cation(+1) -> reduced neutral radical(0) at the same geometry (Mulliken and Loewdin); distinct from spin density",
                      "definition": "Delta N_Li = q_Li(cation) - q_Li(radical); Delta N_solvent = 1 - Delta N_Li", "rows": []}
    for sol, method, state, cat_rel, rad_rel in pairs:
        c = parse_file(RES / cat_rel); r = parse_file(RES / rad_rel)
        if not c or not r or not c["mulliken"] or not r["mulliken"]:
            continue
        row = {"solvent": sol, "method": method, "state": state, "cation_file": cat_rel, "radical_file": rad_rel}
        for scheme in ("mulliken", "loewdin"):
            if c.get(scheme) and r.get(scheme):
                dn_li = c[scheme]["q_li"] - r[scheme]["q_li"]
                dn_solv = c[scheme]["q_solv"] - r[scheme]["q_solv"]
                row[f"{scheme}_q_li_cation"] = round(c[scheme]["q_li"], 6)
                row[f"{scheme}_q_li_radical"] = round(r[scheme]["q_li"], 6)
                row[f"{scheme}_deltaN_li"] = round(dn_li, 6)
                row[f"{scheme}_deltaN_solvent"] = round(dn_solv, 6)
                row[f"{scheme}_attachment_fraction_li"] = round(dn_li / (dn_li + dn_solv), 4) if abs(dn_li + dn_solv) > 1e-6 else None
                row[f"{scheme}_spin_fraction_li_radical"] = round(r[scheme]["spin_li"], 4)
        if row.get("mulliken_attachment_fraction_li") is not None and row.get("loewdin_attachment_fraction_li") is not None:
            loc, conflict, sens, by = classify(row["mulliken_attachment_fraction_li"], row["loewdin_attachment_fraction_li"])
            spin_loc, s_conflict, s_sens, _ = classify(row["mulliken_spin_fraction_li_radical"], row["loewdin_spin_fraction_li_radical"])
            row.update({"attachment_loc_default": loc, "attachment_method_conflict": conflict, "attachment_threshold_sensitive": sens,
                        "attachment_threshold_labels": ";".join(f"{t}:{by[t][0]}/{by[t][1]}" for t in sorted(by)),
                        "spin_loc_default": spin_loc, "spin_method_conflict": s_conflict,
                        "spin_vs_attachment_same_default_label": bool(loc == spin_loc)})
        rows.append(row); out["rows"].append(row)
    (EV / "U11_EA_ATTACHMENT_DENSITY.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    cols = ["solvent", "method", "state", "mulliken_deltaN_li", "mulliken_deltaN_solvent", "mulliken_attachment_fraction_li", "mulliken_spin_fraction_li_radical",
            "loewdin_deltaN_li", "loewdin_deltaN_solvent", "loewdin_attachment_fraction_li", "loewdin_spin_fraction_li_radical",
            "attachment_loc_default", "attachment_method_conflict", "attachment_threshold_sensitive", "attachment_threshold_labels",
            "spin_loc_default", "spin_method_conflict", "spin_vs_attachment_same_default_label"]
    with open(DOCS / "EA_ATTACHMENT_DENSITY.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r["solvent"], r["method"], r["state"], "| dN_Li M/L", r.get("mulliken_deltaN_li"), r.get("loewdin_deltaN_li"), "| attach frac M/L", r.get("mulliken_attachment_fraction_li"), r.get("loewdin_attachment_fraction_li"), "| attach loc", r.get("attachment_loc_default"), "| spin loc", r.get("spin_loc_default"), "| same", r.get("spin_vs_attachment_same_default_label"))


if __name__ == "__main__":
    main()
