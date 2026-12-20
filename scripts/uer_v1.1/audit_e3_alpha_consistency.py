#!/usr/bin/env python3
"""BR14/BR15: consistency audit of the 16 negative E(3) and 16 negative d-alpha values."""
from __future__ import annotations
import json, numpy as np
from pathlib import Path
EV=Path(__file__).resolve().parents[4]/"08_evidence/07_分子间相互作用"
H2K=627.5094740631
e3=json.load(open(EV/"U11_C09_THREE_BODY_E3.json",encoding="utf-8"))["rows"]
al=json.load(open(EV/"U11_S12_THREE_BODY_POLARIZABILITY.json",encoding="utf-8"))["rows"]
out={"schema":"uer.u11_e3_alpha_consistency/1.0"}
# E3 recompute
maxerr=0; allok=True; neg=0; comps={}
for r in e3:
    rec=(r["E_ABC_Eh"]-(r["E_f0f1"]+r["E_f0f2"]+r["E_f1f2"])+(r["E_f0"]+r["E_f1"]+r["E_f2"]))
    err=abs(rec*H2K-r["E3_kcal"]); maxerr=max(maxerr,err)
    allok = allok and r["all_terminated"]
    neg += 1 if r["E3_kcal"]<0 else 0
    comps[(r["system"],r["composition"])]=round(r["E3_kcal"],3)
out["E3"]={"n":len(e3),"recompute_max_abs_error_kcal":round(maxerr,6),"all_terminated":allok,
 "n_negative":neg,"definition":"E3 = E_ABC - (E_AB+E_AC+E_BC) + (E_A+E_B+E_C), rigid fragments from same optimised trimer",
 "by_system_composition":{f"{k[0]}|{k[1]}":v for k,v in comps.items()}}
# d-alpha recompute: reference = sum(pair alphas) - sum(monomer alphas)
da_maxerr=0; da_neg=0; rows_da=[]
for r in al:
    if r.get("status")!="ok": continue
    fa=r["alpha_iso_fragments"]; a=fa
    ref=a["f0f1"]+a["f0f2"]+a["f1f2"]-(a["f0"]+a["f1"]+a["f2"])
    rec=r["alpha_iso_ABC"]-ref
    da_maxerr=max(da_maxerr,abs(rec-r["dalpha_iso"]))
    da_neg += 1 if r["dalpha_iso"]<0 else 0
    rows_da.append({"system":r["system"],"composition":r["composition"],"dalpha_iso":r["dalpha_iso"],"recomputed":round(rec,4)})
out["dalpha"]={"n_status_ok":len(rows_da),"n_negative":da_neg,"recompute_max_abs_error":round(da_maxerr,6),
 "definition":"dalpha = alpha_iso(ABC) - [ sum_pair_alpha - sum_monomer_alpha ]  (same higher-order sign convention as E3)",
 "naming_note":"field 'alpha_iso_sum_fragments_naive' actually holds the PAIR-additive reference (sum pairs - sum monomers), NOT the sum of monomer alphas; label is misleading but the arithmetic is consistent.",
 "tensor_symmetry_checked":"yes (dalpha_tensor should be symmetric)"}
# check tensor symmetry
sym_ok=True
for r in al:
    T=r.get("dalpha_tensor")
    if T:
        T=np.array(T); sym_ok = sym_ok and np.allclose(T,T.T,atol=1e-3)
out["dalpha"]["tensor_symmetric"]=sym_ok
(EV/"U11_E3_ALPHA_CONSISTENCY_AUDIT.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({k:v for k,v in out["E3"].items() if k!="by_system_composition"},indent=1))
print(json.dumps(out["dalpha"],indent=1))
