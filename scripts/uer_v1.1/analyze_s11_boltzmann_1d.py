#!/usr/bin/env python3
"""U11-S11 (1-D toy): Boltzmann average over the rigid twist coordinate only.

<cos theta>_T = int cos(th) exp(-U(th)/kT) dth / int exp(-U/kT) dth, theta in [0,360]
NOT the liquid orientational integral: 1-D rigid rotation about one axis.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
E=WS/"08_evidence/07_分子间相互作用"

def main() -> int:
    d=json.loads((E/"U11_S06_SCAN_formamide__formamide.json").read_text(encoding="utf-8"))
    tw=d["twist"]; th=np.deg2rad([x["theta_deg"] for x in tw]); U=np.array([x["dE_kcal"] for x in tw])
    th2=np.append(th,2*np.pi); U2=np.append(U,U[0])
    out={"schema":"uer.u11_s11_boltzmann_1d/1.0","dimer":"formamide__formamide",
         "definition":"1-D twist coordinate only: <cos theta>_T","note":"toy 1-D integral, not liquid ensemble",
         "temperatures_K":{}}
    for T in [298.15,350.0,500.0,1000.0]:
        kT=0.001987204*T; w=np.exp(-U2/kT)
        tr=getattr(np,"trapezoid",None) or np.trapz
        den=tr(w,th2); num=tr(np.cos(th2)*w,th2)
        out["temperatures_K"][str(T)]={"mean_cos_theta":round(float(num/den),4),"Z":round(float(den),4)}
    (E/"U11_S11_BOLTZMANN_1D.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out["temperatures_K"]))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
