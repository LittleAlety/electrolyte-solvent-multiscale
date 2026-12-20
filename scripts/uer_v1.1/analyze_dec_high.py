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
    imag=[x for x in freqs if x<-10]
    zpe=None
    m=re.search(r"Zero point energy\s+\.\.\.\s+(-?\d+\.\d+)\s+Eh",t)
    if m: zpe=float(m.group(1))
    return {"job":job,"exists":True,"terminated_normally":"ORCA TERMINATED NORMALLY" in t,
            "converged_opt":"THE OPTIMIZATION HAS CONVERGED" in t or "HURRAY" in t,
            "final_energy_Eh":float(e[-1]) if e else None,"n_frequencies":len(freqs),
            "imaginary_frequencies_cm1":imag,"n_imaginary":len(imag),
            "lowest_frequencies_cm1":freqs[:8],"zpe_Eh":zpe}

def main() -> int:
    out={"schema":"uer.u11_c07_dec_high/1.0","level":"wB97X-D4 def2-TZVPD TightSCF SlowConv Opt AnFreq SMD(acetonitrile), charge +1","jobs":[]}
    for j in ["dec_candidate_high","dec_saddle_high"]:
        r=parse(j); out["jobs"].append(r)
        print(json.dumps(r)[:500])
    (EVID/"U11_C07_DEC_HIGH_LEVEL.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
