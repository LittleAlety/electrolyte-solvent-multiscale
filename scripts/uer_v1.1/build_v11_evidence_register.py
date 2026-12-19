#!/usr/bin/env python3
"""Register every UER v1.1 evidence file (domain 07_分子间相互作用) with a sha256."""
from __future__ import annotations
import csv, hashlib, json
from datetime import date
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
E=WS/"08_evidence/07_分子间相互作用"
OUT=E/"EVIDENCE_REGISTER_v1.1.csv"

# rough map file stem -> WP ids (extendable)
def wps_for(name: str) -> str:
    n=name.lower()
    if "three_body" in n or "trimer" in n or "frequency" in n or "interaction" in n or "dimer" in n: return "U11-C09"
    if "synergy" in n or "permutation" in n: return "U11-C09;U11-C10"
    if "info_gain" in n or "h01" in n: return "U11-E05;U11-C09"
    if "l0_" in n or "exp01" in n: return "U11-E05;U11-E07"
    if "ea_" in n or "electron_affinity" in n: return "U11-C07"
    if "dielectric" in n or "bias" in n or "dipole" in n: return "U11-D03;U11-D04"
    if "cost" in n or "exp18" in n: return "U11-E06;U11-F03"
    if "panel24" in n or "exp07" in n: return "U11-C09;U11-E05"
    if "snapshot" in n: return "U11-E05;U11-F01"
    if "independent" in n: return "U11-E01;U11-E02"
    return "U11-E05"

def main() -> int:
    rows=[]
    files=sorted(p for p in E.iterdir() if p.is_file() and p.name!="EVIDENCE_REGISTER_v1.1.csv")
    for i,p in enumerate(files,1):
        h=hashlib.sha256(p.read_bytes()).hexdigest()
        rows.append({"evidence_id":f"U11-EV-{i:03d}","file":p.name,"sha256":h,
                     "bytes":p.stat().st_size,"wp_ids":wps_for(p.name),"created_at":str(date.today())})
    with OUT.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["evidence_id","file","sha256","bytes","wp_ids","created_at"])
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} evidence files registered -> {OUT}")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
