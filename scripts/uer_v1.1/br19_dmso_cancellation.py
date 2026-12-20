#!/usr/bin/env python3
"""BR19: is the DMSO 600 ps epsilon agreement genuine or error cancellation?
Use Kirkwood-Froehlich: eps relates to g via (eps-1)(2eps+1)/eps * Vm/... ; the ratio
r = [(eps-1)(2eps+1)/eps] is proportional to g*mu^2/Vm. Compare simulation g with the g
that would be needed to reproduce eps_exp using the SAME mu and density."""
from __future__ import annotations
import json, math
from pathlib import Path
EV=Path(__file__).resolve().parents[4]/"08_evidence/07_分子间相互作用"
d=json.loads((EV/"U11_D04_600PS_LEDGER.json").read_text(encoding="utf-8"))
r={x["solvent"]:x for x in d["rows"]}
eps_sim=r["dmso"]["eps_600ps"]; g_sim=r["dmso"]["g_K"]; eps_exp=46.7
def R(e): return (e-1)*(2*e+1)/e
g_needed = g_sim * R(eps_exp)/R(eps_sim)
# also what eps the sim would give if g were the "true" liquid value implied by exp with same mu/rho
out={"schema":"uer.u11_br19_dmso_cancellation/1.0","solvent":"dmso",
 "eps_sim_600ps":eps_sim,"eps_exp":eps_exp,"g_sim":g_sim,
 "R_eps_sim":round(R(eps_sim),4),"R_eps_exp":round(R(eps_exp),4),
 "g_needed_for_eps_exp_same_mu_rho":round(g_needed,3),
 "interpretation":("If g_needed ~ g_sim, the eps agreement is genuine at the simulated g; if g_needed "
   "differs a lot from g_sim, the eps agreement relies on compensating errors (mu/rho vs g)."),
 "g_ratio_needed_over_sim":round(g_needed/g_sim,3),
 "note":"Kirkwood-Froehlich proportionality; mu and rho held at the simulated values."}
(EV/"U11_BR19_DMSO_CANCELLATION.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(out,indent=1))
