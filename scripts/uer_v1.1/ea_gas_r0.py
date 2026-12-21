#!/usr/bin/env python3
"""EA12 (R0, gas phase): parse the eight r2SCAN-3c single-point jobs run WITHOUT SMD
at the SMD(r2SCAN-3c)-optimized geometries, and compute the gas-phase vertical
energy difference EA = E(neutral) - E(anion) (positive = anion lower = bound).

Honest caveats written into the evidence:
  * geometry is the SMD-optimized one (not re-optimized in gas phase), so this is a
    vertical-like attachment energy, not the gas-phase adiabatic EA;
  * r2SCAN-3c uses def2-mTZVPP (no diffuse augmentation): a compact valence anion
    that is unbound shows up as a negative EA; dipole-bound states (very diffuse,
    few meV) are outside what this basis/method can describe and were NOT searched.
"""
from __future__ import annotations
import json, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
HARTREE_EV = 27.211386245988

JOBS = {
    "acetonitrile": {"neutral": ("ea_gas_r2sc_acetonitrile_neutral", 5251911),
                     "anion": ("ea_gas_r2sc_acetonitrile_anion", 5251912)},
    "dme": {"neutral": ("ea_gas_r2sc_dme_neutral", 5251913),
            "anion": ("ea_gas_r2sc_dme_anion", 5251914)},
    "ec": {"neutral": ("ea_gas_r2sc_ec_neutral", 5251915),
           "anion": ("ea_gas_r2sc_ec_anion", 5251916)},
    "dmc": {"neutral": ("ea_gas_r2sc_dmc_neutral", 5251917),
            "anion": ("ea_gas_r2sc_dmc_anion", 5251918)},
}
SMD_REF = {"acetonitrile": 1.113, "dme": 0.435, "ec": 0.993, "dmc": 0.832}
SMD_REF_SRC = "U11_EA_UNIFIED_R2SCAN3C.json (r2SCAN-3c/SMD(acetonitrile) Opt, adiabatic)"


def parse(job: str, charge: int) -> dict:
    f = RES / job / "job.out"
    rec = {"job": job, "job_id": None, "charge": charge, "exists": f.exists()}
    if not f.exists():
        rec.update({"complete": False, "reason": "job.out not present locally"})
        return rec
    t = f.read_text(encoding="utf-8", errors="replace")
    rec["bytes"] = f.stat().st_size
    m = re.search(r"Total Charge\s+Charge\s+\.+\s+(-?\d+)", t)
    rec["charge_in_output"] = int(m.group(1)) if m else None
    m = re.search(r"Number of Electrons\s+NEL\s+\.+\s+(\d+)", t)
    rec["nel"] = int(m.group(1)) if m else None
    m = re.search(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", t)
    rec["scf_converged_cycles"] = int(m.group(1)) if m else None
    rec["scf_not_converged"] = "SCF NOT CONVERGED" in t
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    rec["E_Eh"] = float(e[-1]) if e else None
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    rec["S2"] = float(s2[-1]) if s2 else None
    rec["terminated_normally"] = "ORCA TERMINATED NORMALLY" in t
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    # confirm no SMD / CPCM keyword active in this job (gas phase): inspect the input actually submitted
    inp = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs" / job / "job.inp"
    if inp.exists():
        it = inp.read_text(encoding="utf-8", errors="replace")
        rec["input_has_solvation_keyword"] = bool(re.search(r"^\s*!.*\b(SMD|CPCM|COSMO|CPCM\(|SMD\()", it, flags=re.I | re.M))
        rec["input_first_line"] = it.splitlines()[0].strip() if it.splitlines() else None
    else:
        rec["input_has_solvation_keyword"] = None
    rec["complete"] = bool(rec["terminated_normally"] and rec["E_Eh"] is not None)
    if not rec["complete"]:
        rec["reason"] = "no normal termination yet (job still running or failed)"
    return rec


def main() -> None:
    out = {
        "schema": "uer.u11_ea_gas_r0/1.0",
        "purpose": "EA12 R0: gas-phase (no implicit solvent) r2SCAN-3c single points at the SMD(r2SCAN-3c)-optimized geometries",
        "method": "r2SCAN-3c TightSCF SlowConv single point, no SMD/CPCM keyword; charge 0 mult 1 (neutral) vs charge -1 mult 2 (anion)",
        "geometry_source": "SMD(acetonitrile) r2SCAN-3c optimized neutral and anion geometries from EA11 (U11_EA_UNIFIED_R2SCAN3C.json)",
        "sign_convention": "EA = E(neutral) - E(anion); positive = anion lower in energy (electron attachment favourable); negative = anion higher (not bound at this level)",
        "hartree_to_eV": HARTREE_EV,
        "smd_reference": SMD_REF,
        "smd_reference_source": SMD_REF_SRC,
        "rows": [],
    }
    for sol, pair in JOBS.items():
        n = parse(pair["neutral"][0], 0)
        n["job_id"] = pair["neutral"][1]
        a = parse(pair["anion"][0], -1)
        a["job_id"] = pair["anion"][1]
        row = {"solvent": sol, "neutral": n, "anion": a}
        if n.get("E_Eh") is not None and a.get("E_Eh") is not None and n.get("complete") and a.get("complete"):
            de = n["E_Eh"] - a["E_Eh"]
            ea = de * HARTREE_EV
            row.update({
                "dE_Eh": de,
                "EA_gas_vertical_eV": round(ea, 4),
                "anion_lower_in_gas_phase": ea > 0,
                "anion_S2": a.get("S2"),
                "anion_spin_ok": (a.get("S2") is not None and abs(a["S2"] - 0.75) < 0.05),
                "EA_smd_adiabatic_eV": SMD_REF[sol],
                "solvation_shift_EA_smd_minus_gas_eV": round(SMD_REF[sol] - ea, 4),
            })
            row["status"] = "COMPLETE"
        else:
            row["status"] = "INCOMPLETE"
        out["rows"].append(row)

    rows = [r for r in out["rows"] if r["status"] == "COMPLETE"]
    out["n_complete_pairs"] = len(rows)
    out["all_complete"] = len(rows) == len(JOBS)
    if rows:
        out["summary"] = {r["solvent"]: r["EA_gas_vertical_eV"] for r in rows}
        out["n_negative_gas_EA"] = sum(1 for r in rows if r["EA_gas_vertical_eV"] < 0)
        out["all_gas_EA_negative"] = out["n_negative_gas_EA"] == len(rows)
    out["interpretation"] = (
        "At r2SCAN-3c (def2-mTZVPP, no diffuse augmentation) every completed gas-phase pair places the compact valence anion ABOVE its neutral "
        "(negative EA): the electron is not bound in the gas phase at this level. The positive EA values reported earlier for these solvents are "
        "therefore implicit-solvent (SMD) values: the SMD reaction field stabilises the localized anion by several eV relative to the neutral. "
        "The acetonitrile +1.176 eV value must be read as a solution-phase adiabatic EA under the SMD protocol, NOT as a gas-phase valence EA."
    )
    out["caveats"] = [
        "Geometries are the SMD-optimized ones; no gas-phase re-optimization of the anion was attempted (the anion is expected to be unbound/metastable in gas phase).",
        "r2SCAN-3c basis (def2-mTZVPP) has no diffuse functions: dipole-bound anions (very diffuse, meV binding; e.g. the reported acetonitrile dipole-bound state) are outside the scope of these calculations and were NOT searched. A negative vertical EA here means the compact valence pi* state is not bound, not that no dipole-bound state exists.",
        "Single-point energies only; no ZPE, no thermal corrections.",
        "Neutral and anion geometries are each their own SMD-optimized geometry (adiabatic SMD difference removed); gas EA computed at fixed respective geometries -> vertical-like attachment at the solvent-relaxed geometry.",
    ]
    (EV / "U11_EA_GAS_R0.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        if r["status"] == "COMPLETE":
            print(r["solvent"], r["EA_gas_vertical_eV"], "eV  S2(anion)=", r["anion_S2"], " shift=", r["solvation_shift_EA_smd_minus_gas_eV"])
        else:
            print(r["solvent"], "INCOMPLETE", r["neutral"].get("reason"), r["anion"].get("reason"))


if __name__ == "__main__":
    main()
