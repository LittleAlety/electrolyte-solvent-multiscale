#!/usr/bin/env python3
"""EA05: summarize ORCA wavefunction stability analysis (STAB) outputs for the anions."""
from __future__ import annotations
import json, re
from pathlib import Path
WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV=WS/"08_evidence/07_分子间相互作用"
jobs={"acetonitrile":"ea_stab_acetonitrile_anion","dme":"ea_stab_dme_anion","ec":"ea_stab_ec_anion","dmc":"ea_stab_dmc_anion"}
out={"schema":"uer.u11_ea_stab/1.0","level":"same high level as each anion (wB97X-D4/def2-TZVPD for AN,DME; def2-TZVP for EC,DMC), SMD(acetonitrile)",
     "method":"%scf STABPerform true STABRestartUHFifUnstable false STABMaxIter 500; UHF/UKS stability analysis in UHF/UKS space",
     "rows":[]}
for sol,job in jobs.items():
    f=RES/job/"job.out"
    if not f.exists(): out["rows"].append({"solvent":sol,"job":job,"exists":False}); continue
    t=f.read_text(encoding="utf-8",errors="replace")
    m=re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+-]+)\s+indicates that the wavefunction is\s+(\w+)",t)
    e=re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)",t)
    s2=re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)",t)
    out["rows"].append({"solvent":sol,"job":job,"exists":True,"terminated":"ORCA TERMINATED NORMALLY" in t,
        "lowest_stability_eigenvalue":float(m.group(1)) if m else None,
        "wavefunction_stable":(m.group(2)=="stable") if m else None,
        "E_Eh":float(e[-1]) if e else None,"S2_last":float(s2[-1]) if s2 else None})
(EV/"U11_EA_STAB.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
# ---- DME high-level retries (round 168): parse the two failed high-level attempts ----
RETRY = {"ea_stab_dme_anion_retry": {"job_id": "5251369", "state": "COMPLETED slab but ORCA error termination", "elapsed": "00:19:15"},
         "ea_stab_dme_anion_retry2": {"job_id": "5252156", "state": "COMPLETED slab but ORCA error termination", "elapsed": "00:11:07"}}
for job, meta in RETRY.items():
    f = RES / job / "job.out"
    if not f.exists():
        continue
    t = f.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"lowest eigenvalue of the stability matrix of\s+([0-9.eE+-]+)\s+indicates that the wavefunction is\s+(\w+)", t)
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t)
    lows = [float(x) for x in re.findall(r"Lowest Energy\s*:\s*(-?[0-9.]+)", t)]
    rec = {"job": job, **meta, "exists": True,
           "terminated_normally": "ORCA TERMINATED NORMALLY" in t,
           "lean_scf_convergence_failure": "Convergence failure" in t,
           "lowest_stability_eigenvalue": float(m.group(1)) if m else None,
           "wavefunction_stable": (m.group(2) == "stable") if m else None,
           "stability_analysis_converged": bool(m),
           "first_davidson_lowest_energy": lows[0] if lows else None,
           "min_davidson_lowest_energy": min(lows) if lows else None,
           "n_davidson_lowest_energy_lines": len(lows),
           "E_Eh_last": float(e[-1]) if e else None}
    if job == "ea_stab_dme_anion_retry":
        rec["failure"] = "ORCA_LEANSCF Convergence failure (SCF did not converge)"
        rec["note"] = "retry with STABNRoots 1 / looser tol also failed -> high-level DME STAB still inconclusive"
        for r in out["rows"]:
            if r["solvent"] == "dme":
                r.setdefault("high_level", {}).setdefault("retry", rec)
    else:
        rec["note"] = ("third attempt: MOREAD from converged high-level SMD-Opt orbitals (job.gbw of ea_dme_anion), STABNRoots 1, STABMaxDim 25, STABMaxIter 300, tol 1e-4. "
                       "SCF converged in 3 cycles to a metastable solution (-309.117776 Eh, 0.019 Eh above the Opt final). Each Davidson restart began with a small positive lowest energy (~+0.0686) "
                       "then diverged to ~-6e8 (residual norms exploding, expansion space rebuilt) and the job ended with ORCA_LEANSCF Convergence failure -> INCONCLUSIVE, not stable.")
        for r in out["rows"]:
            if r["solvent"] == "dme":
                r.setdefault("high_level", {})["retry2"] = rec
                r["high_level"]["note"] = "wB97X-D4/def2-TZVPD: three attempts (5251061 Davidson divergence; 5251369 LEANSCF failure; 5252156 MOREAD+Davidson divergence -> LEANSCF failure) all failed to produce a converged stability eigenvalue; high-level DME anion STAB remains INCONCLUSIVE. Only r2SCAN-3c STAB (+0.0040) converged."
(EV/"U11_EA_STAB.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
for r in out["rows"]: print({k: v for k, v in r.items() if k not in ("high_level", "r2scan3c")})
