#!/usr/bin/env python3
"""EA12 R3 supplementary analysis: gas-phase Li(0)-solvent binding energy at the SMD-optimized
reduced-complex geometries (r2SCAN-3c, no SMD). D_e = E(Li atom) + E(solvent fragment) - E(adduct).
Positive D_e = binding. Electronic only; no BSSE correction; geometry not re-optimized in gas."""
from __future__ import annotations
import json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
JOBS = {
    "acetonitrile": (5261262, 5261266),
    "dme": (5261263, 5261268),
    "ec": (5261264, 5261269),
    "dmc": (5261265, 5261270),
}


def parse(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    return {"exists": True, "E_Eh": float(e[-1]) if e else None, "S2_last": float(s2[-1]) if s2 else None,
            "terminated_normally": "ORCA TERMINATED NORMALLY" in t}


def main() -> None:
    li = parse(RES / "ea_r3_gas_li_atom_sp/job.out")
    out = {"schema": "uer.u11_ea_r3_gas_binding/1.0",
           "purpose": "Gas-phase stability of the reduced Li(0)-solvent adducts at the r2SCAN-3c/SMD-optimized reduced-complex geometries (r2SCAN-3c SP, no SMD)",
           "method": "r2SCAN-3c TightSCF SlowConv gas-phase SP: adduct (charge 0, mult 2), solvent fragment (0,1), Li atom (0,2)",
           "definition": "D_e = E(Li atom) + E(solvent fragment) - E(adduct); positive = Li(0)-solvent binding",
           "hartree_to_eV": H, "li_atom": li, "rows": []}
    for sol, (jad, jsol) in JOBS.items():
        a = parse(RES / f"ea_r3_gas_adduct_{sol}_sp/job.out")
        s = parse(RES / f"ea_r3_gas_solvent_{sol}_sp/job.out")
        row = {"solvent": sol, "adduct": {**a, "job_id": jad}, "solvent_fragment": {**s, "job_id": jsol}}
        if a.get("E_Eh") is not None and s.get("E_Eh") is not None and li.get("E_Eh") is not None:
            de = li["E_Eh"] + s["E_Eh"] - a["E_Eh"]
            row["D_e_Eh"] = de
            row["D_e_eV"] = round(de * H, 4)
            row["li_atom_lower"] = de > 0
            row["adduct_S2"] = a.get("S2_last")
            row["status"] = "COMPLETE" if (a.get("terminated_normally") and s.get("terminated_normally") and li.get("terminated_normally")) else "INCOMPLETE"
        else:
            row["status"] = "INCOMPLETE"
        out["rows"].append(row)
    comp = [r for r in out["rows"] if r["status"] == "COMPLETE"]
    out["n_complete"] = len(comp)
    out["summary_D_e_eV"] = {r["solvent"]: r["D_e_eV"] for r in comp}
    out["caveats"] = [
        "Electronic energy only; no ZPE/thermal correction, no counterpoise (BSSE) correction.",
        "Geometries are the r2SCAN-3c/SMD-optimized reduced-complex geometries, not gas-phase re-optimized.",
        "r2SCAN-3c gas-phase SP; Li atom reference is a single Li atom (0,2) in the same basis/method.",
        "Positive D_e means the adduct is lower in energy than separated Li atom + solvent fragment at this geometry.",
    ]
    (EV / "U11_EA_R3_GAS_BINDING.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        print(r["solvent"], r["status"], "D_e", r.get("D_e_eV"), "eV", "S2(adduct)", r.get("adduct_S2"))


if __name__ == "__main__":
    main()
