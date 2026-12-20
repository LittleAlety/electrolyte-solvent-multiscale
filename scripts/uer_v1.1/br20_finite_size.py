#!/usr/bin/env python3
"""BR20: finite-size check for acetonitrile dipole correlation (216 vs 512 molecules)."""
from __future__ import annotations
import json
from pathlib import Path
D=Path(__file__).resolve().parents[4]/"07_runs/07_液相MD/u11_dipole"
EV=Path(__file__).resolve().parents[4]/"08_evidence/07_分子间相互作用"
def L(f):
    d=json.loads((D/f).read_text(encoding="utf-8"))
    return {"n_mol":d["n_molecules"],"prod_ps":d["prod_ps"],"box_nm":d["box_edge_nm"],
            "g":d["kirkwood_g"],"g_se":d["kirkwood_g_block_se"],"eps":d["epsilon_same_run"],
            "cross_over_total":round(d["cross_over_total"],3)}
a=L("U11_D04_acetonitrile_dipole_decomp.json"); b=L("U11_D04_acetonitrile_n512_decomp.json")
var={"runs_216":[0.947,1.258,1.121,1.675],}
out={"schema":"uer.u11_br20_finite_size/1.0","solvent":"acetonitrile",
 "n216":a,"n512":b,"n216_run_to_run_g_values":var["runs_216"],
 "delta_g":round(b["g"]-a["g"],3),"delta_eps":round(b["eps"]-a["eps"],2),
 "verdict":("NOT separable: the 512-mol run used 150 ps vs 300 ps and only one run each; "
   "the 216-mol g itself varies 0.95-1.68 across 4 runs. The 512-mol difference (g 1.15, eps 18.7 "
   "vs 1.42/22.97) is within the combined sampling/run-to-run spread, so no finite-size effect "
   "can be established from these data."),
 "note":"box 2.66 nm (216) vs 3.54 nm (512); NAGL AM1-BCC, 298.15 K, PME."}
(EV/"U11_BR20_FINITE_SIZE.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(out,indent=1))
