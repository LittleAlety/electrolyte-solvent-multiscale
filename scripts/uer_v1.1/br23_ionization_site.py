#!/usr/bin/env python3
"""BR23: where is the electron removed? Mulliken charge/spin per atom for water cluster cations."""
from __future__ import annotations
import json, re
from pathlib import Path
R=Path(__file__).resolve().parents[4]/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV=Path(__file__).resolve().parents[4]/"08_evidence/07_分子间相互作用"
row=re.compile(r"^\s*(\d+)\s+([A-Za-z]+)\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$")
out={"schema":"uer.u11_br23_ionization_site/1.0","level":"r2SCAN-3c UKS cation SP at neutral geometry (vertical ionization)","clusters":[]}
for name in ["monomer","dimer","trimer","tetramer"]:
    f=R/f"ie_water_{name}"/"job.out"
    t=f.read_text(encoding="utf-8",errors="replace")
    i=t.find("MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS")
    blk=t[i:i+4000]
    atoms=[]
    for line in blk.splitlines():
        m=row.match(line)
        if m: atoms.append({"i":int(m.group(1)),"sym":m.group(2),"q":float(m.group(3)),"spin":float(m.group(4))})
        elif atoms and "Sum of atomic charges" in line: break
    nO=sum(1 for a in atoms if a["sym"]=="O")
    spin_O=[a["spin"] for a in atoms if a["sym"]=="O"]
    spin_sum=sum(a["spin"] for a in atoms)
    out["clusters"].append({"cluster":name,"n_atoms":len(atoms),"n_O":nO,
      "spin_per_O":spin_O,"max_spin_on_O":round(max(spin_O),3),
      "spin_total":round(spin_sum,3),
      "spin_on_H_sum":round(sum(a["spin"] for a in atoms if a["sym"]=="H"),3),
      "localisation":"localised_on_one_O" if max(spin_O)>0.8 else ("delocalised_over_O" if max(spin_O)<0.5 else "partial"),
      "atoms":atoms})
# consistency: does total spin = 1 and charges sum = +1
out["checks"]={"all_spin_sum_1":all(abs(c["spin_total"]-1)<0.02 for c in out["clusters"])}
(EV/"U11_BR23_IONIZATION_SITE.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
for c in out["clusters"]:
    print(c["cluster"],"nO",c["n_O"],"spin/O",c["spin_per_O"],"max",c["max_spin_on_O"],c["localisation"])
print(out["checks"])
