#!/usr/bin/env python3
"""Collect the single-run g_K / cross-over-total values for all solvents."""
from __future__ import annotations
import json
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
D=WS/"07_runs/07_液相MD/u11_dipole"
E=WS/"08_evidence/07_分子间相互作用"
EXP={"acetonitrile":35.9,"dmso":46.7,"dmf":36.7,"methanol":32.7,"ethanol":24.3,
     "ethylene_glycol":37.0,"formamide":109.5}

def main() -> int:
    rows=[]
    for s in ["acetonitrile","dmso","dmf","methanol","ethanol","ethylene_glycol","formamide"]:
        f=D/f"U11_D04_{s}_dipole_decomp.json"
        if not f.exists(): continue
        d=json.loads(f.read_text(encoding="utf-8"))
        rows.append({"solvent":s,"kirkwood_g":d["kirkwood_g"],"g_se":d["kirkwood_g_block_se"],
                     "cross_over_total":round(d["cross_over_total"],3),
                     "eps_md_same_run":d["epsilon_same_run"],"eps_exp_298K":EXP.get(s),
                     "dev_pct":round(100*(d["epsilon_same_run"]/EXP[s]-1),1) if s in EXP else None,
                     "prod_ps":d["prod_ps"],"n_molecules":d["n_molecules"]})
    out={"schema":"uer.u11_l3_gk_ledger/1.0","n_solvents":len(rows),"rows":rows,
         "note":"single 200-300 ps trajectory per solvent, openff-2.1.0 + NAGL AM1-BCC; not converged; descriptive only. exp eps at 298 K approximate."}
    (E/"U11_L3_GK_LEDGER.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    for r in rows: print(f"{r['solvent']:16s} g={r['kirkwood_g']:6.3f}+-{r['g_se']:.2f} cross={r['cross_over_total']:.2f} epsMD={r['eps_md_same_run']:7.2f} exp={r['eps_exp_298K']} dev%={r['dev_pct']}")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
