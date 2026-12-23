#!/usr/bin/env python3
"""RCI16 - aggregate the exploratory LiPF6-in-EC MD pilot (seeds 1-4) and write evidence JSON."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
D = WS / "07_runs/07_液相MD/u11_salt_pilot"
E = WS / "08_evidence/07_分子间相互作用"
seeds = {}
for s in ["seed1", "seed2", "seed3", "seed4"]:
    d = json.loads((D / f"RCI16_{s}.json").read_text(encoding="utf-8"))
    seeds[s] = {"seed": d["seed"], "prod_ps": d["prod_ps"], "equil_ps": d["equil_ps"], "n_frames": d["n_frames"], "wall_s": d["wall_s"],
                "li_o_first_peak_nm": d["li_o_rdf"]["first_peak_nm"], "li_o_coordination_0.15_0.30nm": d["li_o_rdf"]["coordination_0.15_0.30nm"],
                "li_f_first_peak_nm": d["li_f_rdf"]["first_peak_nm"], "li_f_coordination_0.15_0.30nm": d["li_f_rdf"]["coordination_0.15_0.30nm"]}
c_o = [v["li_o_coordination_0.15_0.30nm"] for v in seeds.values()]
c_f = [v["li_f_coordination_0.15_0.30nm"] for v in seeds.values()]
out = {"schema": "uer.rci16.salt_md_pilot/1.0", "date": "2026-12-23",
       "purpose": "RCI16 minimal exploratory Li-salt MD pilot: LiPF6 in EC (100 EC + 6 Li+ + 6 PF6-, 1048 atoms, box 2.3458 nm) using workspace OpenFF 2.1.0 + NAGL charges; 3 seeds 10 ps equil + 40 ps prod and 1 seed 20 ps equil + 120 ps prod.",
       "system": {"n_ec": 100, "n_li": 6, "n_pf6": 6, "n_atoms": 1048, "box_edge_nm": 2.3458, "temperature_K": 298.15, "assumed_density_g_cm3": 1.25,
                  "salt_mole_fraction": round(6 / 106, 4), "approx_salt_molality_mol_per_kg_EC": round(6 / (100 * 88.06 / 1000), 3)},
       "force_field": {"openff": "openff-2.1.0.offxml", "charges": "openff-gnn-am1bcc-1.0.0.pt", "li_parameters": "LibraryCharges [#3+1:1] +1 e; vdW [#3+1:1] sigma 1.826342 A, epsilon 0.0279896 kcal/mol",
                       "validation_status": "NOT_VALIDATED - generic SAGE parameters; no experimental validation of Li+/PF6- in workspace"},
       "seeds": seeds,
       "summary": {"li_o_coordination_mean": round(float(np.mean(c_o)), 2), "li_o_coordination_sd": round(float(np.std(c_o, ddof=1)), 2), "li_o_coordination_range": [min(c_o), max(c_o)],
                   "li_f_coordination_mean": round(float(np.mean(c_f)), 2), "li_f_coordination_sd": round(float(np.std(c_f, ddof=1)), 2), "li_f_coordination_range": [min(c_f), max(c_f)],
                   "li_o_first_peak_nm_range": [min(v["li_o_first_peak_nm"] for v in seeds.values()), max(v["li_o_first_peak_nm"] for v in seeds.values())],
                   "li_f_first_peak_nm_range": [min(v["li_f_first_peak_nm"] for v in seeds.values()), max(v["li_f_first_peak_nm"] for v in seeds.values())]},
       "reading": ("EXPLORATORY PILOT ONLY. With the workspace OpenFF generic parameters + NAGL charges, Li+ in EC is coordinated by about " + f"{np.mean(c_o):.2f}" + " EC oxygens (coordination number integrated over 0.15-0.30 nm; Li-O first peak ~0.195-0.205 nm) and sits in contact with PF6- (Li-F first peak ~0.215 nm, Li-F coordination ~" + f"{np.mean(c_f):.2f}" + "). "
                   "These are expected qualitative features (contact ion pair formation in low-dielectric EC with generic Li+ vdW sigma 1.83 A), but the parameters are NOT validated (no experimental Li+/PF6- parameterization, Li+ vdW is generic, NAGL charges for PF6- are not validated), trajectories are short single-threaded runs (40-120 ps) and not proven equilibrated/converged. "
                   "Therefore this pilot indicates the workflow runs end-to-end and gives a qualitative contact-ion-pair picture; it CANNOT be used as evidence about real LiPF6/EC electrolyte structure or conductivity. RCI16 parameter validation status remains BLOCKED_INPUT."),
       "limits": ["generic unvalidated ion parameters", "short single-seed runs (worst: 40 ps production), no block-SE or convergence check", "fixed-charge non-polarizable model", "assumed density 1.25 g/cm3, no NPT equilibration", "coordination numbers are integration-window dependent (0.15-0.30 nm)", "RDF computed from minimum-image distances"],
       "status": "EXPLORATORY_PILOT_DONE; parameter validation still BLOCKED_INPUT"}
(E / "RCI16_SALT_MD_PILOT.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out["summary"], ensure_ascii=False, indent=1))
for s, v in seeds.items(): print(s, v["prod_ps"], "ps  Li-O coord", v["li_o_coordination_0.15_0.30nm"], "peak", v["li_o_first_peak_nm"], "| Li-F coord", v["li_f_coordination_0.15_0.30nm"], "peak", v["li_f_first_peak_nm"])
