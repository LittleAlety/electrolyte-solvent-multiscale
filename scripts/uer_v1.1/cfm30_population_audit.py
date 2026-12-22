#!/usr/bin/env python3
"""CFM30 part 2 - independent re-parse of Mulliken and Loewdin atomic spin populations
from raw ORCA job.out files (separate implementation; does not import any EA/CFM parser).

For each radical job the LAST occurrence of the blocks
  MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS
  LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS
is parsed (lines "idx El : charge spin"); the Li spin is summed and the solvent part is
total minus Li. Writes 08_evidence/07_分子间相互作用/CFM30_POPULATION_AUDIT.json."""
from __future__ import annotations
import json
import re
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"

# label, radical job, reported Mulliken Li spin, reported Loewdin Li spin, reported source
STATES = [
    # CORRIGENDUM 2026-12-22: the n=1 vertical populations belong to the EA19 radical SP at the cation geometry;
    # the cfm04 n1 density cube is at the RELAXED geometry and must be compared with EA19 radical_opt, not with EA13 monodentate or vertical values.
    ("n=1 CN=2 bidentate vertical (EA19 radical SP at cation geometry)", "ea19_dme_bidentate_radical_sp", 0.9913, 0.9354, "U11_EA19_DME_BIDENTATE.json radical_vertical_sp (0.991278/0.935413)"),
    ("n=1 CN=2 bidentate relaxed (EA19 radical Opt at relaxed geometry)", "ea19_dme_bidentate_radical_opt", 0.9930, 0.9391, "U11_EA19_DME_BIDENTATE.json radical_opt (0.993042/0.939068)"),
    ("n=1 CN=2 bidentate relaxed re-run (cfm04 n1 density job, same relaxed geometry)", "cfm04_n1cn2_radical_dens", 0.9930, 0.9391, "must equal EA19 radical_opt because the cube geometry is the relaxed one (see CFM30_GEOMETRY_PROVENANCE.json)"),
    ("n=2 CN=2 two-monodentate vertical (r2SCAN-3c/SMD)", "ea20_li_dme2_2mono_radical_sp", 1.1242, 0.7563, "U11_EA20_LI_DME2_CONTROLS.json row A"),
    ("n=2 CN=3 bidentate+monodentate vertical (r2SCAN-3c/SMD)", "cfm04_cn3_radical_dens", 1.1533, 0.7888, "U11_EA20_LI_DME2.json / cross-validation CSV"),
    ("n=2 CN=4 two-bidentate vertical (r2SCAN-3c/SMD)", "cfm04_cn4_radical_dens", 1.1987, 0.6623, "U11_EA20_LI_DME2_CONTROLS.json row B / cross-validation CSV"),
    ("n=2 CN=3 bidentate+monodentate relaxed (r2SCAN-3c/SMD)", "ea20_li_dme2_radical_opt", 1.0752, 0.8679, "U11_EA20_LI_DME2.json relaxed_*"),
    ("n=2 CN=4 two-bidentate relaxed (r2SCAN-3c/SMD)", "ea20_li_dme2_2bi_radical_opt", 1.088, 0.8297, "U11_EA20_LI_DME2_CONTROLS.json row B relaxed_*"),
    ("n=2 CN=2 two-monodentate relaxed [SADDLE geometry] (r2SCAN-3c/SMD)", "cfm03_cn2_radical_opt", None, None, "not previously tabulated (saddle state)"),
]

LINE = re.compile(r"^\s*\d+\s+([A-Z][a-z]?)\s*:?\s*:?\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$")


def parse_block(txt, header):
    idx = txt.rfind(header)
    if idx < 0:
        return None
    rows = []
    for line in txt[idx + len(header):].splitlines()[1:]:
        s = line.strip()
        if not s:
            if rows:
                break
            continue
        if s.startswith("Sum of atomic"):
            break
        # format A: "   0 C :   -0.294027   -0.032883" ; format B: "  16 Li:   -0.425124    1.198655"
        m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
        if not m:
            m2 = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
            m = m2
        if m:
            rows.append((int(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4))))
        elif rows:
            break
    return rows


out_rows = []
for label, job, rep_m, rep_l, src in STATES:
    p = RES / job / "job.out"
    txt = p.read_text(encoding="utf-8", errors="replace")
    mul = parse_block(txt, "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS")
    loe = parse_block(txt, "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)
    rec = {"state": label, "job": job, "S2_last": float(s2[-1]) if s2 else None,
           "terminated_normally": "ORCA TERMINATED NORMALLY" in txt}
    for tag, rows in (("mulliken", mul), ("loewdin", loe)):
        if rows is None:
            rec[tag] = None; continue
        li = [r for r in rows if r[1] == "Li"]
        rec[tag] = {"n_atoms": len(rows), "spin_li": round(sum(r[3] for r in li), 6), "charge_li": round(sum(r[2] for r in li), 6),
                    "spin_solvent": round(sum(r[3] for r in rows if r[1] != "Li"), 6), "spin_total": round(sum(r[3] for r in rows), 6),
                    "charge_total": round(sum(r[2] for r in rows), 6)}
    rec["reported"] = {"mulliken_spin_li": rep_m, "loewdin_spin_li": rep_l, "source": src}
    rec["diff_mulliken"] = None if rep_m is None else round(rec["mulliken"]["spin_li"] - rep_m, 6)
    rec["diff_loewdin"] = None if rep_l is None else round(rec["loewdin"]["spin_li"] - rep_l, 6)
    out_rows.append(rec)

devs_m = [abs(r["diff_mulliken"]) for r in out_rows if r["diff_mulliken"] is not None]
devs_l = [abs(r["diff_loewdin"]) for r in out_rows if r["diff_loewdin"] is not None]
out = {
    "schema": "uer.u11_cfm30_population_audit/1.0",
    "date": "2026-12-22",
    "scope": "independent re-parse of Mulliken/Loewdin atomic spin populations from raw ORCA job.out (last occurrence of each block); separate implementation, no import of original parsers",
    "definition": "spin_li = sum of atomic spin population on Li (element symbol Li) in the named scheme; spin_solvent = sum over all other atoms; spin_total should equal the number of unpaired electrons (~1)",
    "rows": out_rows,
    "summary": {"n_states": len(out_rows), "n_with_reported": len(devs_m), "max_abs_diff_mulliken": max(devs_m), "max_abs_diff_loewdin": max(devs_l),
                "all_spin_total_within_0.02_of_1": all(abs(r["mulliken"]["spin_total"] - 1.0) < 0.02 and abs(r["loewdin"]["spin_total"] - 1.0) < 0.02 for r in out_rows)},
    "caveats": ["Mulliken and Loewdin atomic spin populations are basis-dependent partitioning quantities; their values do not by themselves establish where the spin density resides in real space (see CFM04 real-space Voronoi/sphere metrics).",
                "Attachment-fraction columns in EA20 evidence are derived quantities not re-derived here; only atomic spin populations are audited in this part.",
                "Agreement verifies parsing/arithmetic reproducibility, not the physical validity of the electronic-structure method."],
}
(EV / "CFM30_POPULATION_AUDIT.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for r in out_rows:
    print("%-58s Mull %.4f (rep %s, d %s)  Loew %.4f (rep %s, d %s)  sum %.4f/%.4f  S2 %s" % (
        r["state"][:58], r["mulliken"]["spin_li"], r["reported"]["mulliken_spin_li"], r["diff_mulliken"],
        r["loewdin"]["spin_li"], r["reported"]["loewdin_spin_li"], r["diff_loewdin"], r["mulliken"]["spin_total"], r["loewdin"]["spin_total"], r["S2_last"]))
print(json.dumps(out["summary"], indent=1))
