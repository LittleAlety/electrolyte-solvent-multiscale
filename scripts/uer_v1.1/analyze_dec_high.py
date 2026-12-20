#!/usr/bin/env python3
"""U11-C07/C08: parse the DEC high-level (wB97X-D4/def2-TZVPD) Opt AnFreq jobs.

Reports termination, final energy, vibrational frequencies, number of imaginary
modes, ZPE. Writes U11_C07_DEC_HIGH_LEVEL.json into 08_evidence/07_*.
"""
from __future__ import annotations
import json, re
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EVID=next((WS/"08_evidence").glob("07_*"))

def parse(job):
    f=RES/job/"job.out"
    if not f.exists(): return {"job":job,"exists":False}
    t=f.read_text(encoding="utf-8",errors="replace")
    e=re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)",t)
    # last frequency block
    freqs=[]
    for m in re.finditer(r"VIBRATIONAL FREQUENCIES",t):
        blk=t[m.end():m.end()+4000]
        fq=[float(x) for x in re.findall(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1",blk,re.M)]
        if fq: freqs=fq
    # exclude the 6 near-zero translations/rotations (|f|<20) when counting imaginary
    imag_all=[x for x in freqs if x<-0.5]   # any negative (exclude numerical ~0)
    imag=[x for x in freqs if x<-10]        # "significant" imaginary (common threshold)
    zpe=None
    m=re.search(r"Zero point energy\s+\.\.\.\s+(-?\d+\.\d+)\s+Eh",t)
    if m: zpe=float(m.group(1))
    return {"job":job,"exists":True,"terminated_normally":"ORCA TERMINATED NORMALLY" in t,
            "converged_opt":"THE OPTIMIZATION HAS CONVERGED" in t or "HURRAY" in t,
            "final_energy_Eh":float(e[-1]) if e else None,"n_frequencies":len(freqs),
            "negative_frequencies_all_cm1":imag_all,"n_negative_all":len(imag_all),
            "imaginary_frequencies_cm1":imag,"n_imaginary_below_minus10":len(imag),
            "lowest_frequencies_cm1":freqs[:8],"zpe_Eh":zpe}

def main() -> int:
    out={"schema":"uer.u11_c07_dec_high/1.0","level":"wB97X-D4 def2-TZVPD TightSCF SlowConv Opt AnFreq SMD(acetonitrile), charge +1","jobs":[]}
    for j in ["dec_candidate_high","dec_saddle_high"]:
        r=parse(j); out["jobs"].append(r)
        print(json.dumps({k:r.get(k) for k in ("job","terminated_normally","converged_opt","final_energy_Eh","negative_frequencies_all_cm1","n_imaginary_below_minus10")}))
    es={r["job"]:r.get("final_energy_Eh") for r in out["jobs"] if r.get("final_energy_Eh")}
    if len(es)==2:
        H2K=627.5094740631
        out["energy_difference_kcal"]=round((es["dec_candidate_high"]-es["dec_saddle_high"])*H2K,4)
        out["energy_difference_eV"]=round((es["dec_candidate_high"]-es["dec_saddle_high"])*27.211386245988,5)
    (EVID/"U11_C07_DEC_HIGH_LEVEL.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
