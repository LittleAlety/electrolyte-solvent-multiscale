#!/usr/bin/env python3
"""U11-S12: three-body polarizability non-additivity from ORCA Polar tensors.

Δα = α_ABC − (α_AB + α_AC + α_BC) + (α_A + α_B + α_C)   (3x3, a.u.)
Reports isotropic part (trace/3) and anisotropy.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EVID=WS/"08_evidence/07_分子间相互作用"
NUM=r"(-?\d+\.\d+)"

def parse(path: Path):
    if not path.exists(): return None
    t=path.read_text(encoding="utf-8",errors="replace")
    if "ORCA TERMINATED NORMALLY" not in t: return None
    m=re.search(r"The raw Cartesian tensor \(atomic units\):\s*\n\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM+r"\s*\n\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM+r"\s*\n\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM, t)
    if not m: return None
    T=np.array([float(x) for x in m.groups()]).reshape(3,3)
    iso=float(np.trace(T)/3)
    # anisotropy: sqrt(1/2[(a1-a2)^2+(a2-a3)^2+(a3-a1)^2]) with principal values (eigenvalues)
    ev=np.linalg.eigvalsh((T+T.T)/2)
    aniso=float(np.sqrt(0.5*((ev[0]-ev[1])**2+(ev[1]-ev[2])**2+(ev[2]-ev[0])**2)))
    return T,iso,aniso

def main() -> int:
    systems=sys.argv[1:] or ["dmso__water"]
    rows=[]
    for arg in systems:
        s, comp = (arg.split(":") + ["AAB"])[:2] if ":" in arg else (arg, "AAB")
        base=f"polar_{s}__{comp}"
        t=parse(RES/base/"job.out")
        fr={tag:parse(RES/f"{base}__{tag}"/"job.out") for tag in ["f0","f1","f2","f0f1","f0f2","f1f2"]}
        if t is None or any(v is None for v in fr.values()):
            rows.append({"system":s,"composition":comp,"status":"missing"}); continue
        T,iso,aniso=t
        D=T-(fr["f0f1"][0]+fr["f0f2"][0]+fr["f1f2"][0])+(fr["f0"][0]+fr["f1"][0]+fr["f2"][0])
        isoD=float(np.trace(D)/3); evD=np.linalg.eigvalsh((D+D.T)/2)
        anisoD=float(np.sqrt(0.5*((evD[0]-evD[1])**2+(evD[1]-evD[2])**2+(evD[2]-evD[0])**2)))
        rows.append({"system":s,"composition":comp,"status":"ok",
            "alpha_iso_ABC":round(iso,3),"alpha_iso_sum_fragments_naive":round(sum(fr[k][1] for k in ["f0","f1","f2"]),3),
            "dalpha_iso":round(isoD,4),"dalpha_anisotropy":round(anisoD,4),
            "dalpha_tensor":[[round(float(x),3) for x in row] for row in D],
            "alpha_iso_fragments":{k:round(fr[k][1],3) for k in fr}})
    out={"schema":"uer.u11_s12_polarizability/1.0","level":"r2SCAN-3c static polarizability (Polar), rigid fragments same geometry",
         "definition":"Delta-alpha = alpha_ABC - (alpha_AB+alpha_AC+alpha_BC) + (alpha_A+alpha_B+alpha_C)","rows":rows}
    (EVID/"U11_S12_THREE_BODY_POLARIZABILITY.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    for r in rows:
        print(r["system"], r.get("status"), r.get("dalpha_iso"), r.get("dalpha_anisotropy"), r.get("alpha_iso_ABC"))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
