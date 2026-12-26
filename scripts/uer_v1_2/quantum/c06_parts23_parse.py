# -*- coding: utf-8 -*-
"""Parse the C06 part-2 (SCF stability, job 5407055 ROKS + 5407123 StabPerform) and part-3 (DME def2-TZVPD, job 5407234)
ORCA outputs into one evidence file, and build a consolidated quantum-evidence table (C02/C05/C06) with the
functional and basis sensitivity of the vertical attachment energy.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "work"
OUT = ROOT / "outputs/uer_v1_2/q2"
HA = 27.211386245988


def read_out(p: Path):
    t = p.read_text(encoding="utf-8", errors="replace")
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    stable = None
    m = re.search(r"(The lowest eigenvalue of the stability matrix[^\n]*wavefunction is stable[^\n]*)", t)
    if m: stable = m.group(1).strip()
    else:
        m = re.search(r"(\*\s*The wavefunction in try\s*\d+/\s*\d+ is unstable[^\n]*)", t)
        if m: stable = m.group(1).strip()
        else:
            m = re.search(r"(Unfortunately, the present wavefunction seems to be still unstable)", t)
            if m: stable = m.group(1).strip()
    neg = re.findall(r"negative eigenvalue[s]?\s*[:=]?\s*([-\d.,eE+]+)", t, re.I)
    return {"energy_Eh": float(e[-1]) if e else None, "terminated": "ORCA TERMINATED NORMALLY" in t,
            "stable_line": stable, "neg_eig": neg[:5], "n_lines": len(t.splitlines())}


rows = []
# ---- part 2: stability (StabPerform) ----
STAB = {"trans_cat_stab": "cat", "trans_rad_stab": "rad", "cis_cat_stab": "cat", "cis_rad_stab": "rad"}
for name, sp in STAB.items():
    for tag, dirname in (("stab_job_5407123", WORK / "c06b_orca/results" / name),):
        p = dirname / f"{name}.out"
        if not p.exists(): continue
        r = read_out(p)
        rows.append({"family": "c06b_stability", "job": tag, "name": name, "state": name.split("_")[0], "species": sp,
                     "level": "wB97X-D4/def2-TZVP/SMD", "energy_Eh": r["energy_Eh"], "terminated": r["terminated"],
                     "stable_line": r["stable_line"], "neg_eigenvalues": ";".join(r["neg_eig"]) if r["neg_eig"] else ""})
# ---- part 2b: ROKS alternative root ----
for state in ("trans", "cis"):
    name = f"{state}_rad_roks"
    p = WORK / "c06b_orca/results_5407055" / name / f"{name}.out"
    if p.exists():
        r = read_out(p)
        rows.append({"family": "c06b_roks", "job": "5407055", "name": name, "state": state, "species": "rad",
                     "level": "wB97X-D4/def2-TZVP/SMD (ROKS)", "energy_Eh": r["energy_Eh"], "terminated": r["terminated"],
                     "stable_line": r["stable_line"], "neg_eigenvalues": ""})
# ---- part 3: DME def2-TZVPD ----
for st in ("dme_cn4_relaxed", "dme_cn4_vertical"):
    for label in ("cat", "rad"):
        name = f"{st}_{label}"
        p = WORK / "c06c_orca/results" / name / f"{name}.out"
        if p.exists():
            r = read_out(p)
            rows.append({"family": "c06c_dme_tzvpd", "job": "5407234", "name": name, "state": st, "species": label,
                         "level": "wB97X-D4/def2-TZVPD/SMD", "energy_Eh": r["energy_Eh"], "terminated": r["terminated"],
                         "stable_line": "", "neg_eigenvalues": ""})
df = pd.DataFrame(rows)
df.to_csv(OUT / "C06_PARTS23_RAW.csv", index=False)

# ---- derived quantities ----
def E(fam, name):
    s = df[(df.family == fam) & (df.name == name)]
    return float(s.energy_Eh.iloc[0]) if len(s) and pd.notna(s.energy_Eh.iloc[0]) else None

derived = {}
# ROKS vs UKS (UKS values from the C06 basis audit, def2-TZVP)
UKS_RAD = {"trans": -692.817053198238, "cis": -692.818335040122}
for state in ("trans", "cis"):
    e_roks = E("c06b_roks", f"{state}_rad_roks")
    if e_roks:
        derived.setdefault("roks_vs_uks_radical", {})[state] = {
            "E_roks_Eh": e_roks, "E_uks_Eh": UKS_RAD[state], "delta_meV": round((e_roks - UKS_RAD[state]) * HA * 1000, 3)}
# stability summary
stab = {}
for name in ("trans_cat_stab", "trans_rad_stab", "cis_cat_stab", "cis_rad_stab"):
    s = df[(df.family == "c06b_stability") & (df.name == name) & (df.job == "stab_job_5407123")]
    if len(s):
        stab[name] = {"terminated": bool(s.terminated.iloc[0]), "stable_line": s.stable_line.iloc[0],
                      "neg_eigenvalues": s.neg_eigenvalues.iloc[0], "energy_Eh": s.energy_Eh.iloc[0]}
derived["scf_stability"] = stab
# DME TZVPD vs TZVP (TZVP from RCI15_NDO_DME_WB97X.json)
TZVP = {"dme_cn4_relaxed": {"rad": -625.74537200796, "cat": -625.712150271005},
        "dme_cn4_vertical": {"rad": -625.72176763526, "cat": -625.723266651146}}
dme = {}
for st in ("dme_cn4_relaxed", "dme_cn4_vertical"):
    er, ec = E("c06c_dme_tzvpd", f"{st}_rad"), E("c06c_dme_tzvpd", f"{st}_cat")
    if er and ec:
        dme[st] = {"E_rad_tzvpd_Eh": er, "E_cat_tzvpd_Eh": ec, "E_diff_tzvpd_eV": round((er - ec) * HA, 5)}
        tz = TZVP.get(st)
        if tz:
            tz_diff = (tz["rad"] - tz["cat"]) * HA
            dme[st]["E_diff_tzvp_eV"] = round(tz_diff, 5)
            dme[st]["basis_shift_eV"] = round((er - ec) * HA - tz_diff, 5)
derived["dme_cn4_basis_shift"] = dme
summary = {"schema": "uer.v1_2.c06_parts23/1.0", "jobs": {"stability": "5407123 (StabPerform, def2-TZVP)", "roks": "5407055 (ROKS, def2-TZVP)", "dme_tzvpd": "5407234"},
           "derived": derived, "n_rows": int(len(df))}
(OUT / "C06_PARTS23.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(derived, ensure_ascii=False, indent=1))
