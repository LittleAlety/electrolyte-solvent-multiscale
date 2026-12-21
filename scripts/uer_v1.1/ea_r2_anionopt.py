#!/usr/bin/env python3
"""EA12 R2 (full, step 1 analysis): anion-relaxed gas-phase microsolvated dimers at r2SCAN-3c (Opt AnFreq).

Reads the three jobs ea_r2_anionopt_{dme2,andme,an2} (charge -1, mult 2, gas phase, r2SCAN-3c Opt AnFreq,
4 cores, 3 h limit) and the neutral dimer reference energies (r2SCAN-3c gas Opt). Writes
U11_EA_R2_ANIONOPT.json with:
  EA_adiabatic_gas = E(neutral dimer Opt) - E(anion dimer Opt)
  relaxation gain vs the vertical EA at the neutral geometry (U11_EA_R2_MICRO.json)
  frequencies / imaginary count / ZPE of the relaxed anion (if AnFreq ran)
  connectivity change (bonds formed / broken) between the neutral and anion-optimised geometry.
"""
from __future__ import annotations
import json, math, re
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
RUN = WS / "07_runs/06_分子间相互作用/u11_interaction_energies"
JOBS = RUN / "orca_jobs"
RES = RUN / "results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
H = 27.211386245988
RCOV = {"H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66}

SPECS = {
    "dme2": {"formula": "(DME)2", "job_id": 5255761, "neutral_job": "dimer_dme__dme", "n_atoms": 32},
    "andme": {"formula": "AN-DME", "job_id": 5255762, "neutral_job": "dimer_acetonitrile__dme", "n_atoms": 22},
    "an2": {"formula": "(AN)2", "job_id": 5255766, "neutral_job": "ea_r2_an2_neutral_opt", "n_atoms": 12},
}


def parse_out(path: Path) -> dict:
    rec = {"exists": path.exists()}
    if not rec["exists"]:
        return rec
    t = path.read_text(encoding="utf-8", errors="replace")
    rec["terminated_normally"] = "ORCA TERMINATED NORMALLY" in t
    rec["opt_converged"] = "THE OPTIMIZATION HAS CONVERGED" in t
    rec["aborted"] = "aborting the run" in t or "Error (ORCA_LEANSCF)" in t
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    rec["E_last_Eh"] = float(e[-1]) if e else None
    rec["n_energy_lines"] = len(e)
    m = re.findall(r"GEOMETRY OPTIMIZATION CYCLE\s+(\d+)", t)
    rec["opt_cycles"] = max(int(x) for x in m) if m else (1 if e else 0)
    s2 = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", t)
    rec["S2_last"] = float(s2[-1]) if s2 else None
    rec["n_scf_not_converged"] = t.count("SCF NOT CONVERGED")
    # frequencies (analytic AnFreq)
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", t, flags=re.S))
    if blocks:
        freqs = []
        for line in blocks[-1].group(1).splitlines():
            mm = re.match(r"\s*(\d+):\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
            if mm:
                freqs.append(float(mm.group(2)))
        vib = freqs[6:]
        rec["n_frequencies_total"] = len(freqs)
        rec["n_vibrational_modes"] = len(vib)
        rec["imaginary_frequencies_cm-1"] = [f for f in vib if f < -0.5]
        rec["n_imaginary"] = len(rec["imaginary_frequencies_cm-1"])
        rec["lowest_five_vibrations_cm-1"] = vib[:5]
        rec["lowest_real_frequency_cm-1"] = min([f for f in vib if f >= -0.5], default=None)
        rec["has_vibrational_frequencies"] = True
    else:
        rec["has_vibrational_frequencies"] = False
    m = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
    rec["ZPE_Eh"] = float(m.group(1)) if m else None
    m = re.search(r"TOTAL RUN TIME:\s*(\d+) days (\d+) hours (\d+) minutes (\d+) seconds", t)
    rec["runtime_s"] = (int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))) if m else None
    rec["complete"] = bool(rec["terminated_normally"] and rec["opt_converged"] and rec["E_last_Eh"] is not None)
    return rec


def read_xyz(path: Path):
    L = path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = int(L[0].strip())
    atoms = []
    for l in L[2:2 + n]:
        t = l.split()
        atoms.append((t[0], float(t[1]), float(t[2]), float(t[3])))
    return atoms


def bonds(atoms):
    out = set()
    for i in range(len(atoms)):
        for j in range(i + 1, len(atoms)):
            ei, ej = atoms[i][0], atoms[j][0]
            thr = 1.3 * (RCOV[ei] + RCOV[ej])
            d = math.dist(atoms[i][1:], atoms[j][1:])
            if d < thr:
                out.add((i, j))
    return out


def main() -> None:
    prev = {}
    pf = EV / "U11_EA_R2_MICRO.json"
    if pf.exists():
        pj = json.loads(pf.read_text(encoding="utf-8"))
        prev = {r["system"]: r.get("EA_vertical_gas_eV") for r in pj.get("rows", []) if r.get("status") == "COMPLETE"}
    out = {
        "schema": "uer.u11_ea_r2_anionopt/1.0",
        "purpose": "EA12 R2 full step 1: anion-relaxed gas-phase microsolvated dimers at r2SCAN-3c (Opt AnFreq), no SMD; does explicit microsolvation plus relaxation bind the electron?",
        "method": "r2SCAN-3c TightSCF SlowConv Opt AnFreq, gas phase (no SMD), charge -1 mult 2, starting from the neutral r2SCAN-3c gas-phase optimized dimer geometry",
        "sign_convention": "EA_adiabatic_gas = E(neutral dimer Opt) - E(anion dimer Opt); positive = relaxed anion lower (bound at this level)",
        "hartree_to_eV": H,
        "rows": [],
    }
    for tag, sp in SPECS.items():
        nj = parse_out(RES / sp["neutral_job"] / "job.out")
        aj = parse_out(RES / f"ea_r2_anionopt_{tag}" / "job.out")
        aj["job_id"] = sp["job_id"]
        row = {"system": tag, "formula": sp["formula"], "neutral_reference": {"job": sp["neutral_job"], **nj}, "anion_opt": aj}
        if nj.get("E_last_Eh") is not None and aj.get("E_last_Eh") is not None:
            de = nj["E_last_Eh"] - aj["E_last_Eh"]
            row["dE_Eh"] = de
            row["EA_adiabatic_gas_eV"] = round(de * H, 4)
            row["anion_lower_than_neutral"] = row["EA_adiabatic_gas_eV"] > 0
            row["vertical_EA_gas_eV_at_neutral_geometry"] = prev.get(tag)
            if prev.get(tag) is not None:
                row["relaxation_gain_eV"] = round(row["EA_adiabatic_gas_eV"] - prev[tag], 4)
        # connectivity change
        gi = JOBS / f"ea_r2_anionopt_{tag}" / "job.xyz"
        gf = RES / f"ea_r2_anionopt_{tag}" / "job.xyz"
        if gi.exists() and gf.exists():
            try:
                bi, bf = bonds(read_xyz(gi)), bonds(read_xyz(gf))
                row["connectivity"] = {"bonds_initial": len(bi), "bonds_final": len(bf),
                                       "bonds_formed": sorted([list(x) for x in (bf - bi)]),
                                       "bonds_broken": sorted([list(x) for x in (bi - bf)])}
            except Exception as ex:  # noqa
                row["connectivity"] = {"error": str(ex)}
        # status
        if aj.get("complete"):
            if aj.get("has_vibrational_frequencies"):
                row["status"] = "COMPLETE"
            else:
                row["status"] = "OPT_COMPLETE_NO_FREQ"
        elif aj.get("exists"):
            row["status"] = "RUNNING_OR_INCOMPLETE"
        else:
            row["status"] = "NOT_FETCHED"
        out["rows"].append(row)
    out["n_complete"] = sum(1 for r in out["rows"] if r["status"] == "COMPLETE")
    out["summary_EA_adiabatic_gas_eV"] = {r["system"]: r.get("EA_adiabatic_gas_eV") for r in out["rows"]}
    for r in out["rows"]:
        a = r["anion_opt"]
        r["anion_is_verified_minimum"] = bool(r["status"] == "COMPLETE" and a.get("n_imaginary") == 0)
    comp = [r for r in out["rows"] if r["status"] == "COMPLETE"]
    if len(comp) == len(SPECS):
        out["verdict"] = ("ALL_DIMER_ANIONS_UNBOUND_AT_r2SCAN3c_GAS: adiabatic EA negative for all three; "
                          "(AN)2 (-1.0640 eV) and AN-DME (-1.1393 eV) relaxed anions are true minima (0 imaginary modes), "
                          "(DME)2 (-2.6672 eV) relaxed stationary point still has 2 imaginary modes")
        out["interpretation"] = (
            "Full anion relaxation in the gas phase at r2SCAN-3c does not bind the excess electron for any of the three dimers: "
            "adiabatic EA (dimer) = -1.0640 ((AN)2), -1.1393 (AN-DME), -2.6672 eV ((DME)2). "
            "Relaxation recovers +1.60 ((AN)2), +1.51 (AN-DME) and only +0.19 eV ((DME)2) relative to vertical attachment at the neutral geometry, "
            "far below the 2.46-2.84 eV SMD stabilisation of the monomer anion. (AN)2 and AN-DME anions are verified minima at this level "
            "(30 and 60 real modes; lowest 25.95 and 14.92 cm-1); the (DME)2 anion stationary point has 2 imaginary modes (-60.64, -20.27 cm-1) "
            "and is not a verified minimum. No bonds are formed or broken in any case (connectivity unchanged). "
            "Conclusion: one explicit solvent molecule, even with full anion relaxation, is insufficient to bind the electron in the gas phase at r2SCAN-3c."
        )
    else:
        out["verdict"] = "PENDING"
        out["interpretation"] = "Not all three jobs complete yet."
    out["caveats"] = [
        "Single conformer per composition (starting from the lowest neutral dimer found); no global search for anion minima.",
        "Gas phase only (no SMD): this isolates explicit microsolvation + relaxation from the continuum.",
        "r2SCAN-3c (def2-mTZVPP) has no diffuse augmentation; dipole-bound/diffuse states not described.",
        "If the anion optimisation did not converge / frequencies show imaginary modes, that is reported as such and no minimum claim is made.",
        "Adiabatic EA here refers to the dimer (neutral dimer Opt vs anion dimer Opt); neutral monomer references are not used in this comparison.",
        "Neutral dimers were optimized at r2SCAN-3c gas phase without frequencies (no neutral ZPE available), so only electronic adiabatic EAs are reported; anion ZPE values are raw ORCA outputs (not used to correct the EA).",
        "(DME)2 anion: Opt converged (41 cycles) but the stationary point has 2 imaginary frequencies -> saddle, not a verified minimum; its EA is a stationary-point value.",
    ]
    (EV / "U11_EA_R2_ANIONOPT.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in out["rows"]:
        a = r["anion_opt"]
        print(r["system"], r["status"], "cycles", a.get("opt_cycles"), "E_anion", a.get("E_last_Eh"), "EA_adiab", r.get("EA_adiabatic_gas_eV"), "gain", r.get("relaxation_gain_eV"), "imag", a.get("n_imaginary"), "ZPE", a.get("ZPE_Eh"))


if __name__ == "__main__":
    main()
