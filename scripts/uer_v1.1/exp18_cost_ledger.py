#!/usr/bin/env python3
"""EXP18: actual compute cost ledger from slurm sacct (2026-12-19).

Only this session's UER jobs are counted (the u405_mseed* jobs belong to a
different session and are excluded).  Reported in core-hours = elapsed * alloc_cpus.
"""
from __future__ import annotations
import collections, json
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
RUN=WS/"07_runs/06_分子间相互作用/u11_interaction_energies"
EVID=WS/"08_evidence/07_分子间相互作用"
SACCT=RUN/"sacct_20261219.txt"

def hours(s: str) -> float:
    d=0
    if "-" in s: d,rest=s.split("-"); s=rest; d=int(d)
    h,m,sec=[int(x) for x in s.split(":")]
    return d*24+h+m/60+sec/3600

def main() -> int:
    rows=[]; kinds=collections.defaultdict(lambda:[0,0.0]); excl=0.0
    for line in SACCT.read_text(encoding="utf-8",errors="replace").splitlines():
        if "|" not in line: continue
        p=line.split("|")
        if len(p)<5 or "." in p[0]: continue
        jid,name,el,cpu,state=p[0],p[1],p[2],p[3],p[4]
        try: ch=hours(el)*int(cpu)
        except Exception: continue
        if name.startswith("u405_mseed"):
            excl+=ch; continue          # not this session
        if name.startswith("dimer_"): k="dimer_opt"
        elif name.startswith("monomer_"): k="monomer_opt"
        elif name.startswith("freq_"): k="freq"
        elif name.startswith("ea_"): k="ea"
        elif name.startswith("tri_"): k="trimer"
        elif name=="uer_water_test": k="smoke"
        else: k="other:"+name
        kinds[k][0]+=1; kinds[k][1]+=ch
        rows.append({"job_id":jid,"name":name,"elapsed":el,"cpus":int(cpu),
                     "state":state,"core_hours":round(ch,3)})
    total=sum(v[1] for v in kinds.values())
    out={"schema":"uer.u11_exp18_cost_ledger/1.0","date":"2026-12-19",
      "cluster":"WHU HPC hpxg","source":"slurm sacct","excluded_other_session_core_hours":round(excl,2),
      "by_kind":{k:{"n":v[0],"core_hours":round(v[1],3)} for k,v in sorted(kinds.items(),key=lambda x:-x[1][1])},
      "total_core_hours_this_session":round(total,2),
      "mean_dimer_opt_core_hours":round(kinds["dimer_opt"][1]/max(1,kinds["dimer_opt"][0]),3),
      "cost_notes":{
        "L0":"reuses frozen design06 data; incremental compute cost = 0",
        "L1":"~1.47 core-h per dimer r2SCAN-3c Opt; a full pair dE_ex needs AB+AA+BB",
        "freq":"~3.85 core-h total for the completed set (cheap)",
        "value_per_cost":"eta = V/C is order-of-magnitude only: V=Delta R2 0.485 over "
                         "n=9 pairs from a ~36 core-h campaign; not a fair comparison to L0 "
                         "because L0 costs 0 incremental."},
      "jobs":rows}
    (EVID/"U11_EXP18_COST_LEDGER.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k!="jobs"},indent=2,ensure_ascii=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
