#!/usr/bin/env python3
"""U11-C09 3-body: compute the many-body interaction energy E(3) for AAB trimers.

E(3) = E_ABC - (E_AB + E_AC + E_BC) + (E_A + E_B + E_C)

All energies come from the SAME optimised trimer geometry: the trimer from
tri_*__job.out, the fragments from rigid cuts (tri_*__f0 etc single points).
"""
from __future__ import annotations
import json, re
from pathlib import Path
import pandas as pd

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EVID=WS/"08_evidence/07_分子间相互作用"
H2K=627.5094740631
FIN=re.compile(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)")

def energy(d: Path):
    f=d/"job.out"
    if not f.exists(): return None
    t=f.read_text(encoding="utf-8",errors="replace")
    fins=FIN.findall(t)
    return {"E":float(fins[-1]) if fins else None,
            "terminated":"ORCA TERMINATED NORMALLY" in t} if fins else None

def main() -> int:
    rows=[]; missing=[]
    jobs=[(c,d) for c in ["AAA","AAB","ABB","BBB"] for d in sorted(RES.glob(f"tri_*__{c}"))]
    for comp,d in jobs:
        name=d.name[len("tri_"):-len(f"__{comp}")]  # e.g. dmso__water
        base=RES/f"tri_{name}__{comp}"
        tr=energy(base)
        if not tr or not tr["terminated"]: missing.append(str(base)); continue
        frags={tag:energy(RES/f"tri_{name}__{comp}__{tag}") for tag in ["f0f1","f0f2","f1f2","f0","f1","f2"]}
        if any(v is None for v in frags.values()): missing.append(name+"__"+comp); continue
        e3=tr["E"] - (frags["f0f1"]["E"]+frags["f0f2"]["E"]+frags["f1f2"]["E"]) + (frags["f0"]["E"]+frags["f1"]["E"]+frags["f2"]["E"])
        de01=frags["f0f1"]["E"]-frags["f0"]["E"]-frags["f1"]["E"]
        de02=frags["f0f2"]["E"]-frags["f0"]["E"]-frags["f2"]["E"]
        de12=frags["f1f2"]["E"]-frags["f1"]["E"]-frags["f2"]["E"]
        rows.append({"dE_f0f1_kcal":de01*H2K,"dE_f0f2_kcal":de02*H2K,"dE_f1f2_kcal":de12*H2K,
                     "sum_pairs_kcal":(de01+de02+de12)*H2K,
                     "ratio_E3_over_pairs": e3/(de01+de02+de12) if (de01+de02+de12)!=0 else None,
                     "composition":comp,"system":name,"E_ABC_Eh":tr["E"],"E_f0f1":frags["f0f1"]["E"],"E_f0f2":frags["f0f2"]["E"],
                     "E_f1f2":frags["f1f2"]["E"],"E_f0":frags["f0"]["E"],"E_f1":frags["f1"]["E"],"E_f2":frags["f2"]["E"],
                     "E3_Eh":e3,"E3_kcal":e3*H2K,"E3_kJ":e3*H2K*4.184,
                     "all_terminated":all(v["terminated"] for v in [tr]+list(frags.values()))})
    df=pd.DataFrame(rows)
    if len(df): df.to_csv(EVID/"U11_C09_THREE_BODY_E3.csv",index=False)
    out={"schema":"uer.u11_c09_three_body/1.0","level":"r2SCAN-3c rigid fragments from the SAME optimised trimer",
         "definition":"E3 = E_ABC - E_AB - E_AC - E_BC + E_A + E_B + E_C",
         "n_done":len(df),"missing":missing,
         "rows":df.to_dict("records"),
         "note":("positive E3 = anti-cooperative three-body term; all fragments are rigid cuts, so "
                  "relaxation energy is NOT mixed into E3. Does not include dipole/polarizability "
                  "non-additivity (U11-C09 extension, still to do).")}
    (EVID/"U11_C09_THREE_BODY_E3.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out,indent=2,ensure_ascii=False)[:2000])
    return 0

if __name__=="__main__":
    raise SystemExit(main())
