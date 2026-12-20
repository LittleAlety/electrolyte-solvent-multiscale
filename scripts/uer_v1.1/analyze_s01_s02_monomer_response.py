#!/usr/bin/env python3
"""U11-S01/S02: monomer polarizability tensor principal values/anisotropy and
angle between the molecular dipole and the polarizability principal axes.

Data: existing ORCA `Polar` outputs of rigid fragments (pure molecules at the
trimer geometry).
"""
from __future__ import annotations
import json, re
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EVID=next((WS/"08_evidence").glob("07_*"))
NUM=r"(-?\d+\.\d+)"
TENSOR=re.compile(r"The raw Cartesian tensor \(atomic units\):\s*\n\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM+r"\s*\n\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM+r"\s*\n\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM)
DIP=re.compile(r"Total Dipole Moment\s*:\s*"+NUM+r"\s+"+NUM+r"\s+"+NUM)

SOURCES={
 "water":"polar_dmso__water__AAB__f2",
 "dmso":"polar_dmso__water__AAB__f0",
 "ethanol":"polar_ethanol__formamide__AAB__f0",
 "formamide":"polar_ethanol__formamide__AAB__f2",
 "ethylene_glycol":"polar_ethylene_glycol__formamide__AAB__f0",
 "dmf":"polar_formamide__dmf__AAB__f2",
}

def main() -> int:
    rows=[]
    for name,d in SOURCES.items():
        t=(RES/d/"job.out").read_text(encoding="utf-8",errors="replace")
        m=TENSOR.search(t); a=np.array([float(x) for x in m.groups()]).reshape(3,3)
        a=(a+a.T)/2
        ev,evec=np.linalg.eigh(a)             # ascending
        iso=float(np.trace(a)/3)
        aniso=float(np.sqrt(0.5*((ev[0]-ev[1])**2+(ev[1]-ev[2])**2+(ev[2]-ev[0])**2)))
        dm=DIP.search(t); mu_raw=np.array([float(x) for x in dm.groups()]) if dm else None
        ang=None
        if mu_raw is not None and np.linalg.norm(mu_raw)>0:
            mu=mu_raw/np.linalg.norm(mu_raw)
            cos=np.abs(evec.T@mu); ang=[round(float(np.degrees(np.arccos(min(1,c)))),1) for c in cos]
        rows.append({"monomer":name,"source_job":d,"alpha_principal_au":[round(float(v),3) for v in ev],
                     "alpha_iso_au":round(iso,3),"alpha_anisotropy_au":round(aniso,3),
                     "mu_au":None if mu_raw is None else [round(float(x),4) for x in mu_raw],
                     "mu_D":None if mu_raw is None else round(float(np.linalg.norm(mu_raw)*2.541746473),3),
                     "angle_mu_to_principal_axes_deg":ang})
    out={"schema":"uer.u11_s01_s02_monomer_response/1.0","rows":rows,
         "note":"pure-molecule tensors taken from rigid-fragment Polar outputs at trimer geometries; angles are unsigned (0-90 deg) to each principal axis"}
    (EVID/"U11_S01_S02_MONOMER_RESPONSE.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    for r in rows: print(r["monomer"],r["alpha_iso_au"],r["alpha_anisotropy_au"],r["alpha_principal_au"],r["mu_D"],r["angle_mu_to_principal_axes_deg"])
    return 0

if __name__=="__main__":
    raise SystemExit(main())
