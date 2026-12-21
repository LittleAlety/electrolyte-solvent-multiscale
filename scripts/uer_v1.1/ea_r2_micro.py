#!/usr/bin/env python3
"""EA12 R2 (explicit microsolvation, preliminary): analyse vertical electron attachment to neutral dimers.

Systems (all r2SCAN-3c, gas phase, no SMD, single point at the neutral r2SCAN-3c gas-phase optimized geometry):
  dme2  : (DME)2, 32 atoms, atoms 0-15 / 16-31
  andme : AN-DME, 22 atoms, atoms 0-5 AN / 6-21 DME
  an2   : (AN)2, 12 atoms, atoms 0-5 / 6-11 (neutral geometry from ea_r2_an2_neutral_opt, anion SP pending)

EA_vertical = E(neutral) - E(anion) at the same (neutral-optimized) geometry. Positive = anion lower.
Microsolvation shift = EA(dimer) - EA(monomer gas, r2SCAN-3c from U11_EA_GAS_R0.json).
"""
from __future__ import annotations
import json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
HARTREE_EV = 27.211386245988

# monomer gas-phase r2SCAN-3c vertical EAs (U11_EA_GAS_R0.json)
MONO = {"acetonitrile": -1.6054, "dme": -3.3432}

SPECS = {
    "dme2": {"formula": "(DME)2", "job_id": {"neutral": 5252361, "anion": 5252362},
             "fragments": {"dme_A": (0, 16), "dme_B": (16, 32)}, "monomers": ["dme"]},
    "andme": {"formula": "AN-DME", "job_id": {"neutral": 5252363, "anion": 5252364},
              "fragments": {"AN": (0, 6), "DME": (6, 22)}, "monomers": ["acetonitrile", "dme"]},
    "an2": {"formula": "(AN)2", "job_id": {"neutral": 5252571, "anion": 5252573},
            "fragments": {"AN_A": (0, 6), "AN_B": (6, 12)}, "monomers": ["acetonitrile"]},
}


def parse(path: Path) -> dict:
    rec = {"exists": path.exists()}
    if not rec["exists"]:
        return rec
    t = path.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    m = re.search(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", t)
    rec.update({"E_Eh": float(e[-1]) if e else None, "S2": float(s2[-1]) if s2 else None,
                "scf_cycles": int(m.group(1)) if m else None,
                "terminated_normally": "ORCA TERMINATED NORMALLY" in t,
                "hurray_opt": "THE OPTIMIZATION HAS CONVERGED" in t})
    rec["complete"] = bool(rec["terminated_normally"] and rec["E_Eh"] is not None)
    # Mulliken spin populations (last block)
    blocks = list(re.finditer(r"MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS\s*\n-+\n(.*?)\n-+\n\s*\n", t, flags=re.S))
    if blocks:
        atoms = []
        for line in blocks[-1].group(1).splitlines():
            mm = re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s*:\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
            if mm:
                atoms.append((int(mm.group(1)), mm.group(2), float(mm.group(3)), float(mm.group(4))))
        rec["mulliken_atoms"] = atoms
    return rec


def main() -> None:
    out = {
        "schema": "uer.u11_ea_r2_micro/1.0",
        "purpose": "EA12 R2 preliminary: explicit microsolvation — vertical electron attachment to neutral solvent dimers in the gas phase (no continuum)",
        "method": "r2SCAN-3c TightSCF SlowConv single points, gas phase (no SMD), at the neutral r2SCAN-3c gas-phase optimized dimer geometry; neutral (0,1) vs anion (-1,2) same geometry",
        "geometry_source": "results/orca_jobs/dimer_dme__dme/job.xyz (E=-617.566616555985), dimer_acetonitrile__dme/job.xyz (E=-441.502664179557); AN2 from ea_r2_an2_neutral_opt",
        "sign_convention": "EA_vertical = E(neutral) - E(anion) at fixed geometry; positive = anion lower = electron attachment favourable; negative = not bound at this level",
        "hartree_to_eV": HARTREE_EV,
        "monomer_gas_reference_eV": MONO,
        "monomer_gas_reference_source": "U11_EA_GAS_R0.json (r2SCAN-3c gas SP at SMD-optimized monomer geometries)",
        "rows": [],
    }
    for sysname, sp in SPECS.items():
        n = parse(RES / f"ea_r2_micro_{sysname}_neutral" / "job.out")
        a = parse(RES / f"ea_r2_micro_{sysname}_anion" / "job.out")
        row = {"system": sysname, "formula": sp["formula"], "neutral": n, "anion": a}
        if n.get("complete") and a.get("complete"):
            de = n["E_Eh"] - a["E_Eh"]
            row["dE_Eh"] = de
            row["EA_vertical_gas_eV"] = round(de * HARTREE_EV, 4)
            row["anion_lower_in_gas_phase"] = row["EA_vertical_gas_eV"] > 0
            row["anion_S2"] = a.get("S2")
            row["anion_spin_ok"] = a.get("S2") is not None and abs(a["S2"] - 0.75) < 0.05
            # fragment spin sums
            if a.get("mulliken_atoms"):
                spin = {idx: spop for idx, el, chg, spop in a["mulliken_atoms"]}
                frag = {}
                for fname, (lo, hi) in sp["fragments"].items():
                    frag[fname] = round(sum(spin.get(i, 0.0) for i in range(lo, hi)), 4)
                row["mulliken_spin_by_fragment"] = frag
                row["mulliken_spin_sum"] = round(sum(spin.values()), 4)
            shifts = {}
            for mono in sp["monomers"]:
                shifts[mono] = round(row["EA_vertical_gas_eV"] - MONO[mono], 4)
            row["microsolvation_shift_vs_monomer_eV"] = shifts
            row["status"] = "COMPLETE"
        else:
            row["status"] = "INCOMPLETE"
        out["rows"].append(row)
    comp = [r for r in out["rows"] if r["status"] == "COMPLETE"]
    out["n_complete"] = len(comp)
    out["summary_EA_vertical_gas_eV"] = {r["system"]: r["EA_vertical_gas_eV"] for r in comp}
    out["all_negative"] = all(r["EA_vertical_gas_eV"] < 0 for r in comp) if comp else None
    out["interpretation"] = (
        "All three neutral dimers give strongly NEGATIVE vertical gas-phase EAs at r2SCAN-3c: (DME)2 -2.8562, AN-DME -2.6449, (AN)2 -2.6659 eV. "
        "Adding one explicit DME lowers the anion by +0.487 eV relative to the DME monomer; adding AN to DME lowers it by +0.698 eV relative to DME; "
        "adding a second AN makes the vertical EA 1.0605 eV MORE negative than the AN monomer (the symmetric (AN)2 dimer delocalises the excess electron equally over both AN molecules, Mulliken spin 0.500/0.500, as does (DME)2; AN-DME has 0.480 AN / 0.520 DME). "
        "One explicit solvent molecule is therefore not sufficient to bind the electron in the gas phase at r2SCAN-3c, and for AN even two molecules in this neutral-dimer geometry are worse than the monomer. "
        "The explicit stabilisation is at most ~0.5-0.7 eV per added DME, far below the 2.46-2.84 eV SMD stabilisation of the anion. "
        "This supports the picture that many solvent molecules / the bulk reaction field are needed; the SMD sign flip is not reproduced by one explicit partner."
    )
    out["caveats"] = [
        "Vertical attachment at the neutral-optimized geometry only; the anion geometry was NOT re-optimized and no frequencies were computed -> no claim about an anion minimum.",
        "Gas phase, no SMD: isolates explicit microsolvation from continuum solvation.",
        "r2SCAN-3c (def2-mTZVPP) has no diffuse augmentation; dipole-bound/very diffuse states are not described.",
        "Only one dimer geometry per composition (the lowest r2SCAN-3c neutral dimer found); other poses not sampled. The neutral-dimer geometry is not necessarily the geometry the anion would adopt; anion relaxation (not attempted) could change the numbers, especially for the symmetric dimers.",
        "All three rows complete: (AN)2 neutral geometry from ea_r2_an2_neutral_opt (job 5252365, converged in 19 cycles, E=-265.441713578026 Eh); SP neutral 5252571, anion 5252573.",
    ]
    (EV / "U11_EA_R2_MICRO.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        if r["status"] == "COMPLETE":
            print(r["system"], r["formula"], "EA_vert", r["EA_vertical_gas_eV"], "eV | S2", r["anion_S2"], "| spin", r.get("mulliken_spin_by_fragment"), "| shift", r["microsolvation_shift_vs_monomer_eV"])
        else:
            print(r["system"], r["formula"], "INCOMPLETE")


if __name__ == "__main__":
    main()
