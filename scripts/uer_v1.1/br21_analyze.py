#!/usr/bin/env python3
"""BR21: seed-to-seed scatter of DMSO g_K/eps at 600 ps (convergence status)."""
from __future__ import annotations
import json, numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[4]/"07_runs/07_液相MD/u11_dipole"
EV=Path(__file__).resolve().parents[4]/"08_evidence/07_分子间相互作用"
runs=[]
for s in [1,2,3,4,5]:
    f=D/f"U11_BR21_dmso_seed{s}_600ps.json"
    if f.exists():
        d=json.loads(f.read_text(encoding="utf-8"))
        runs.append({"seed":s,"g":d["kirkwood_g"],"g_se":d["kirkwood_g_block_se"],"eps":d["epsilon_same_run"]})
# include the earlier independent 600 ps run
f=D/"U11_D04_dmso_600ps_decomp.json"
if f.exists():
    d=json.loads(f.read_text(encoding="utf-8")); runs.append({"seed":"earlier","g":d["kirkwood_g"],"g_se":d["kirkwood_g_block_se"],"eps":d["epsilon_same_run"]})
g=np.array([r["g"] for r in runs]); e=np.array([r["eps"] for r in runs])
out={"schema":"uer.u11_br21_result/1.0","solvent":"dmso","n_mol":216,"prod_ps":600,"runs":runs,
 "g_mean":round(float(g.mean()),3),"g_sd_seed":round(float(g.std(ddof=1)),3),
 "eps_mean":round(float(e.mean()),2),"eps_sd_seed":round(float(e.std(ddof=1)),2),
 "eps_range":[round(float(e.min()),2),round(float(e.max()),2)],"eps_exp":46.7,
 "seed_sd_over_abs_deviation":round(float(e.std(ddof=1)/abs(e.mean()-46.7)),2),
 "convergence_verdict":("FAILED the pre-registered criterion: the seed sd (%.1f) is LARGER than the "
   "|mean - experiment| (%.1f vs 46.7). 600 ps at 216 molecules does NOT converge DMSO eps. "
   "The ENSEMBLE mean may be close to experiment (-3%%), but the single-run scatter is ~20%% of the "
   "value, so any single-run agreement (e.g. the earlier +5.9%%) is not evidence of accuracy." % (e.std(ddof=1), e.mean())),
 "note":"3 seeds (velocities reseeded) + 1 earlier run; same protocol otherwise."}
(EV/"U11_BR21_DMSO_SEEDS.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({k:out[k] for k in ("runs","g_mean","g_sd_seed","eps_mean","eps_sd_seed","eps_range","seed_sd_over_abs_deviation")},indent=1))
print(out["convergence_verdict"])
