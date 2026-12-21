#!/usr/bin/env python3
"""EA12 follow-up: gas-phase high-level single points (no SMD) at the high-level SMD-optimized geometries.

For each solvent the functional/basis mirrors its high-level SMD reference:
  acetonitrile, dme : wB97X-D4/def2-TZVPD
  ec, dmc           : wB97X-D4/def2-TZVP
Outputs U11_EA_GAS_HL.json with EA_gas, EA_SMD (recomputed from raw SMD job.out), the
solvation energies of neutral and anion, and the SMD shift EA_SMD - EA_gas.
"""
from __future__ import annotations
import json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
RES = RUN / "results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
HARTREE_EV = 27.211386245988

SPECS = {
    "acetonitrile": {"basis": "def2-TZVPD", "job_id": {"neutral": 5251984, "anion": 5251985},
                     "smd": {"neutral": "ea_acetonitrile_neutral", "anion": "ea_acetonitrile_anion"}},
    "dme": {"basis": "def2-TZVPD", "job_id": {"neutral": 5251987, "anion": 5251991},
            "smd": {"neutral": "ea_dme_neutral", "anion": "ea_dme_anion"}},
    "ec": {"basis": "def2-TZVP", "job_id": {"neutral": 5251992, "anion": 5251993},
           "smd": {"neutral": "ea_ec_tzvp_neutral", "anion": "ea_ec_tzvp_anion"}},
    "dmc": {"basis": "def2-TZVP", "job_id": {"neutral": 5251996, "anion": 5252001},
            "smd": {"neutral": "ea_dmc_tzvp_neutral", "anion": "ea_dmc_tzvp_anion"}},
}


def parse_out(path: Path) -> dict:
    rec = {"exists": path.exists()}
    if not path.exists():
        return rec
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    m = re.search(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", t)
    rec.update({
        "E_Eh": float(e[-1]) if e else None,
        "S2": float(s2[-1]) if s2 else None,
        "scf_converged_cycles": int(m.group(1)) if m else None,
        "terminated_normally": "ORCA TERMINATED NORMALLY" in t,
    })
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    rec["complete"] = bool(rec["terminated_normally"] and rec["E_Eh"] is not None)
    return rec


def main() -> None:
    out = {
        "schema": "uer.u11_ea_gas_hl/1.0",
        "purpose": "EA12 R0-high-level: does the positive EA survive removal of SMD at the same high-level method? Gas-phase single points at the SMD-optimized geometries.",
        "method": "wB97X-D4/def2-TZVPD (acetonitrile, dme) or wB97X-D4/def2-TZVP (ec, dmc), TightSCF SlowConv single point, NO SMD keyword",
        "geometry_source": "respective high-level SMD(acetonitrile)-optimized neutral and anion geometries (results/orca_jobs/<smd job>/job.xyz)",
        "sign_convention": "EA = E(neutral) - E(anion); positive = anion lower (bound); negative = anion higher (not bound at this level)",
        "hartree_to_eV": HARTREE_EV,
        "solvation_energy_definition": "dE_solv(X) = E_SMD(X) - E_gas(X) at the SMD-optimized geometry; negative = stabilised by the solvent",
        "rows": [],
    }
    for sol, sp in SPECS.items():
        n = parse_out(RES / f"ea_gas_hl_{sol}_neutral" / "job.out")
        a = parse_out(RES / f"ea_gas_hl_{sol}_anion" / "job.out")
        n["job_id"] = sp["job_id"]["neutral"]
        a["job_id"] = sp["job_id"]["anion"]
        row = {"solvent": sol, "functional": "wB97X-D4", "basis": sp["basis"], "neutral_gas": n, "anion_gas": a}
        if n.get("complete") and a.get("complete"):
            de = n["E_Eh"] - a["E_Eh"]
            row["EA_gas_eV"] = round(de * HARTREE_EV, 4)
            row["dE_gas_Eh"] = de
            row["anion_S2"] = a["S2"]
            row["anion_spin_ok"] = (a["S2"] is not None and abs(a["S2"] - 0.75) < 0.05)
            row["anion_lower_in_gas_phase"] = row["EA_gas_eV"] > 0
            # SMD reference from raw outputs
            sn = parse_out(RES / sp["smd"]["neutral"] / "job.out")
            sa = parse_out(RES / sp["smd"]["anion"] / "job.out")
            row["smd_reference"] = {"neutral_job": sp["smd"]["neutral"], "anion_job": sp["smd"]["anion"],
                                    "E_neutral_Eh": sn.get("E_Eh"), "E_anion_Eh": sa.get("E_Eh")}
            if sn.get("E_Eh") is not None and sa.get("E_Eh") is not None:
                ea_smd = (sn["E_Eh"] - sa["E_Eh"]) * HARTREE_EV
                dsolv_n = (sn["E_Eh"] - n["E_Eh"]) * HARTREE_EV
                dsolv_a = (sa["E_Eh"] - a["E_Eh"]) * HARTREE_EV
                row.update({
                    "EA_smd_eV": round(ea_smd, 4),
                    "dE_solv_neutral_eV": round(dsolv_n, 4),
                    "dE_solv_anion_eV": round(dsolv_a, 4),
                    "smd_shift_EA_smd_minus_gas_eV": round(ea_smd - row["EA_gas_eV"], 4),
                    "self_consistent": abs((ea_smd - row["EA_gas_eV"]) - (dsolv_n - dsolv_a)) < 1e-3,
                })
            row["status"] = "COMPLETE"
        else:
            row["status"] = "INCOMPLETE"
            row["note"] = "high-level gas SP pair not yet both complete"
        out["rows"].append(row)

    rows = [r for r in out["rows"] if r["status"] == "COMPLETE"]
    out["n_complete_pairs"] = len(rows)
    out["all_complete"] = len(rows) == len(SPECS)
    out["summary_gas_eV"] = {r["solvent"]: r["EA_gas_eV"] for r in rows}
    out["summary_smd_eV"] = {r["solvent"]: r.get("EA_smd_eV") for r in rows}
    out["summary_smd_shift_eV"] = {r["solvent"]: r.get("smd_shift_EA_smd_minus_gas_eV") for r in rows}
    out["caveats"] = [
        "Geometries are the SMD-optimized ones (neutral and anion each at their own SMD-optimized geometry); no gas-phase re-optimization. Gas-phase values are therefore vertical-like attachment energies at solvent-relaxed geometries, not gas-phase adiabatic EAs.",
        "Single-point energies, no ZPE/thermal corrections.",
        "def2-TZVP(D) does contain diffuse functions on heavy atoms, but not the full diffuse augmentation needed to describe very diffuse dipole-bound states; a negative EA here means the compact valence anion is not bound at this level, not that no dipole-bound state exists.",
        "For ec and dmc the high-level SMD reference is def2-TZVP (def2-TZVPD collapsed for these anions, see EA08/EA09); the gas SP uses the same basis as the reference so that the gas-vs-SMD comparison is like-for-like.",
    ]
    (EV / "U11_EA_GAS_HL.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        if r["status"] == "COMPLETE":
            print(f"{r['solvent']:13s} gas EA {r['EA_gas_eV']:+.4f} eV | SMD EA {r['EA_smd_eV']:+.4f} eV | shift {r['smd_shift_EA_smd_minus_gas_eV']:+.4f} eV | dSolv(N) {r['dE_solv_neutral_eV']:+.4f} dSolv(A) {r['dE_solv_anion_eV']:+.4f} | S2 {r['anion_S2']}")
        else:
            print(f"{r['solvent']:13s} INCOMPLETE")


if __name__ == "__main__":
    main()
