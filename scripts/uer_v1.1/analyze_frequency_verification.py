#!/usr/bin/env python3
"""EXP06: parse ORCA Freq outputs and decide which dimers are true minima.

A dimer counts as a verified local minimum only if the frequency job terminated
normally AND shows zero imaginary modes. Otherwise it is a stationary point of
higher order (saddle) and its dE/DeltaE_ex must be flagged.
"""
from __future__ import annotations
import json, re
from pathlib import Path
import pandas as pd

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EVID=WS/"08_evidence/07_分子间相互作用"
IMAG=re.compile(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", re.M)
ZPE=re.compile(r"Zero point energy\s+\.\.\.\s+(-?\d+\.\d+)\s+Eh")

def main() -> int:
    rows=[]
    for d in sorted(RES.glob("freq_*")):
        f=d/"job.out"
        if not f.exists(): continue
        t=f.read_text(encoding="utf-8",errors="replace")
        freqs=[float(x) for x in IMAG.findall(t)]
        imag=[x for x in freqs if x<0]
        z=ZPE.findall(t)
        rows.append({"dimer":d.name.replace("freq_",""),"terminated":"ORCA TERMINATED NORMALLY" in t,
                     "n_imag":len(imag),"imag_min_cm1":min(imag) if imag else None,
                     "lowest_real_cm1":min([x for x in freqs if x>0],default=None),
                     "zpe_Eh":float(z[-1]) if z else None,
                     "is_verified_minimum":("ORCA TERMINATED NORMALLY" in t) and len(imag)==0})
    df=pd.DataFrame(rows)
    df.to_csv(EVID/"U11_C09_FREQUENCY_VERIFICATION.csv",index=False)
    n=len(df); nmin=int(df.is_verified_minimum.sum())
    bad=df[~df.is_verified_minimum].to_dict("records")
    doc={"schema":"uer.u11_c09_freq_verification/1.0","level":"r2SCAN-3c Freq at each optimised dimer geometry",
         "n_dimer_freq_jobs":n,"n_verified_minimum":nmin,"n_not_minimum":n-nmin,
         "not_minimum":bad,
         "reading":("A dimer is a verified local minimum only with zero imaginary modes. "
                    "Dimers with an imaginary mode have dE/DeltaE_ex values that belong to a "
                    "saddle point and must not be used as equilibrium numbers."),
         "rows":df.to_dict("records")}
    (EVID/"U11_C09_FREQUENCY_VERIFICATION.json").write_text(json.dumps(doc,indent=2,ensure_ascii=False),encoding="utf-8")
    print(df.to_string(index=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
