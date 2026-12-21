#!/usr/bin/env python3
"""EA16 complementary orbital-character criterion: decompose the total spin density of the
one-electron-reduced Li+-solvent complexes into atomic s/p/d contributions (ORCA MULLIKEN and
LOEWDIN REDUCED ORBITAL CHARGES AND SPIN POPULATIONS). This is an orbital-angular-momentum
characterization of the spin density, not a single-SOMO isosurface analysis."""
from __future__ import annotations
import csv, json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"


def parse_reduced(text: str, header: str):
    idx = text.rfind(header)
    if idx < 0:
        return None
    tail = text[idx + len(header):]
    m = re.search(r"\n\s*SPIN\s*\n", tail)
    if not m:
        # Loewdin block may not have SPIN section in some outputs; then no spin decomposition
        return None
    lines = tail[m.end():].splitlines()
    atoms = {}
    cur = None
    for line in lines:
        if re.match(r"^\s*\*\*\*|^\s*-{5,}|^LOEWDIN|^MULLIKEN|^CHARGE", line):
            break
        am = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*s\s*:\s*(-?\d+\.\d+)", line)
        if am:
            cur = int(am.group(1)); el = am.group(2)
            atoms[cur] = {"element": el, "s": float(am.group(3)), "p": 0.0, "d": 0.0}
            continue
        if cur is None:
            continue
        pm = re.search(r"\bp\s*:\s*(-?\d+\.\d+)", line)
        if pm:
            atoms[cur]["p"] = float(pm.group(1)); continue
        dm = re.search(r"\bd\s*:\s*(-?\d+\.\d+)", line)
        if dm:
            atoms[cur]["d"] = float(dm.group(1)); continue
    if not atoms:
        return None
    li = [a for a in atoms.values() if a["element"] == "Li"]
    solv = [a for a in atoms.values() if a["element"] != "Li"]
    lis = sum(a["s"] for a in li); lip = sum(a["p"] for a in li); lid = sum(a["d"] for a in li)
    return {"li_s": round(lis, 6), "li_p": round(lip, 6), "li_d": round(lid, 6), "li_total": round(lis + lip + lid, 6),
            "li_s_fraction_of_li": round(lis / (lis + lip + lid), 4) if (lis + lip + lid) != 0 else None,
            "solvent_s": round(sum(a["s"] for a in solv), 6), "solvent_p": round(sum(a["p"] for a in solv), 6),
            "solvent_d": round(sum(a["d"] for a in solv), 6),
            "total_spin_s": round(lis + sum(a["s"] for a in solv), 6), "total_spin_p": round(lip + sum(a["p"] for a in solv), 6),
            "total_spin_d": round(lid + sum(a["d"] for a in solv), 6), "n_atoms": len(atoms)}


def main() -> None:
    states = []
    for sol in ("acetonitrile", "dme", "ec", "dmc"):
        states.append((sol, "r2SCAN-3c/SMD", "vertical_radical_SP_at_cation_geometry", f"ea_r3_li_{sol}_radical_sp"))
        states.append((sol, "r2SCAN-3c/SMD", "relaxed_reduced_complex_Opt", f"ea_r3_li_{sol}_radical_opt"))
    for sol in ("ec", "dme", "acetonitrile", "dmc"):
        for basis in ("def2-tzvp", "def2-tzvpd"):
            states.append((sol, f"wB97X-D4/{basis}", "vertical_radical_SP_fixed_r2scan_geometry", f"ea17_{sol}_{basis}_radical_sp"))
    # EA20 n=2 DME candidates (CN=2/3/4) and wB97X-D4/def2-TZVP sensitivity states
    states += [("dme", "r2SCAN-3c/SMD", "n2_CN3_bidentate_monodentate_vertical_radical_SP", "ea20_li_dme2_radical_sp"),
               ("dme", "r2SCAN-3c/SMD", "n2_CN3_bidentate_monodentate_relaxed_radical_opt", "ea20_li_dme2_radical_opt"),
               ("dme", "r2SCAN-3c/SMD", "n2_CN2_two_monodentate_vertical_radical_SP", "ea20_li_dme2_2mono_radical_sp"),
               ("dme", "r2SCAN-3c/SMD", "n2_CN4_two_bidentate_vertical_radical_SP", "ea20_li_dme2_2bi_radical_sp"),
               ("dme", "wB97X-D4/def2-TZVP", "n2_CN3_bidentate_monodentate_vertical_radical_SP_fixed_r2scan_geom", "ea20_li_dme2_wb97x_tzvp_radical_sp"),
               ("dme", "wB97X-D4/def2-TZVP", "n2_CN4_two_bidentate_vertical_radical_SP_fixed_r2scan_geom", "ea20_li_dme2_2bi_wb97x_tzvp_radical_sp")]
    rows = []; ev = {"schema": "uer.u11_ea_orbital_character/1.0",
                     "purpose": "EA16 complementary criterion: total spin density decomposed into atomic s/p/d contributions (Mulliken and Loewdin reduced orbital spin populations)",
                     "note": "This is orbital-angular-momentum decomposition of the total spin density; not a single-SOMO isosurface or attachment-density calculation. Values parsed from job.out.", "rows": []}
    for sol, method, state, job in states:
        f = RES / job / "job.out"
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8", errors="replace")
        mull = parse_reduced(t, "MULLIKEN REDUCED ORBITAL CHARGES AND SPIN POPULATIONS")
        loew = parse_reduced(t, "LOEWDIN REDUCED ORBITAL CHARGES AND SPIN POPULATIONS")
        e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
        s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
        ev["rows"].append({"solvent": sol, "method": method, "state": state, "job": job, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None, "mulliken_reduced_orbital_spin": mull, "loewdin_reduced_orbital_spin": loew})
        for scheme, d in (("Mulliken", mull), ("Loewdin", loew)):
            if d:
                rows.append({"solvent": sol, "method": method, "state": state, "job": job, "scheme": scheme, "criterion": "reduced orbital spin decomposition of total spin density (s/p/d on Li vs solvent)",
                             "li_s": d["li_s"], "li_p": d["li_p"], "li_d": d["li_d"], "li_total": d["li_total"], "li_s_fraction_of_li": d["li_s_fraction_of_li"],
                             "solvent_s": d["solvent_s"], "solvent_p": d["solvent_p"], "solvent_d": d["solvent_d"], "total_s": d["total_spin_s"], "total_p": d["total_spin_p"], "total_d": d["total_spin_d"]})
    ev["summary_li_orbital_character"] = {r["job"]: {"Mulliken": r["mulliken_reduced_orbital_spin"], "Loewdin": r["loewdin_reduced_orbital_spin"]} for r in ev["rows"]}
    (EV / "U11_EA_ORBITAL_CHARACTER.json").write_text(json.dumps(ev, indent=2, ensure_ascii=False), encoding="utf-8")
    cols = ["solvent", "method", "state", "job", "scheme", "criterion", "li_s", "li_p", "li_d", "li_total", "li_s_fraction_of_li", "solvent_s", "solvent_p", "solvent_d", "total_s", "total_p", "total_d"]
    with open(DOCS / "EA_ORBITAL_CHARACTER.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    for r in ev["rows"]:
        mm = r["mulliken_reduced_orbital_spin"]
        if mm:
            print(r["job"], "Mulliken Li s/p/d", mm["li_s"], mm["li_p"], mm["li_d"], "s frac", mm["li_s_fraction_of_li"], "| solvent total", round(mm["solvent_s"] + mm["solvent_p"] + mm["solvent_d"], 4), "| total spin", round(mm["total_spin_s"] + mm["total_spin_p"] + mm["total_spin_d"], 4))


if __name__ == "__main__":
    main()
