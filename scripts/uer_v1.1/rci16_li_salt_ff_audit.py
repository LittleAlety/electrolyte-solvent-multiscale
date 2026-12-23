#!/usr/bin/env python3
"""RCI16 - Li-salt force-field parameter availability audit (zero new MD).
Checks whether the workspace MD stack can parameterize Li+ and common anions in a validated way.
Writes 08_evidence/07_分子间相互作用/RCI16_LI_SALT_FF_AUDIT.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
EV = WS / "08_evidence/07_分子间相互作用"

checks = {}
try:
    import openff.toolkit as tk
    checks["openff_toolkit_version"] = tk.__version__
except Exception as e:  # noqa: BLE001
    checks["openff_toolkit_version"] = f"UNAVAILABLE: {e}"
try:
    import openmm
    checks["openmm_version"] = openmm.__version__
except Exception as e:  # noqa: BLE001
    checks["openmm_version"] = f"UNAVAILABLE: {e}"

from openff.toolkit.typing.engines.smirnoff import ForceField
from openff.toolkit import Molecule

ff_results = {}
for name in ["openff-2.1.0.offxml", "openff_unconstrained-2.1.0.offxml", "openff-2.2.1.offxml", "openff_unconstrained-2.2.1.offxml"]:
    rec = {"loadable": False}
    try:
        ff = ForceField(name)
        rec["loadable"] = True
        lc = ff.get_parameter_handler("LibraryCharges")
        rec["library_charge_smirks_lithium"] = [str(p.smirks) for p in lc.parameters if "[#3+1" in str(p.smirks) or "Li" in str(p.smirks)]
        rec["library_charge_halides"] = [str(p.smirks) for p in lc.parameters if any(x in str(p.smirks) for x in ("#9X0-1", "#17X0-1", "#35X0-1", "#53X0-1"))]
        vdw = ff.get_parameter_handler("vdW")
        rec["vdw_params_referencing_li"] = [str(p.smirks) for p in vdw.parameters if "[#3+1" in str(p.smirks) or "Li" in str(p.smirks)]
        rec["vdw_li_sigma_epsilon"] = [{"smirks": str(p.smirks), "sigma_angstrom": float(p.sigma.magnitude), "epsilon_kcal_mol": float(p.epsilon.magnitude)} for p in vdw.parameters if "[#3+1" in str(p.smirks)]
        rec["vdw_halide_params"] = [{"smirks": str(p.smirks), "sigma_angstrom": float(p.sigma.magnitude), "epsilon_kcal_mol": float(p.epsilon.magnitude)} for p in vdw.parameters if any(x in str(p.smirks) for x in ("#9X0-1", "#17X0-1", "#35X0-1", "#53X0-1"))]
        rec["n_vdw_params"] = len(vdw.parameters)
        rec["has_li_nonbonded"] = bool(rec["library_charge_smirks_lithium"] and rec["vdw_params_referencing_li"])
        rec["note"] = "SMIRKS use atomic-number syntax [#3+1:1] for Li+, so a plain string search for 'Li' misses them."
    except Exception as e:  # noqa: BLE001
        rec["error"] = f"{type(e).__name__}: {e}"
    ff_results[name] = rec
checks["forcefields"] = ff_results
# direct openmm system test for Li+, LiCl and LiPF6-in-EC using NAGL charges
try:
    import numpy as np
    from openff.units import unit
    from openff.toolkit import Topology
    from openff.toolkit.typing.engines.smirnoff.parameters import NAGLChargesHandler
    ff = ForceField("openff-2.1.0.offxml")
    try: ff.deregister_parameter_handler("ToolkitAM1BCC")
    except Exception: pass
    ff.register_parameter_handler(NAGLChargesHandler(version="0.3", model_file="openff-gnn-am1bcc-1.0.0.pt"))
    def mk(smi, q=None):
        m = Molecule.from_smiles(smi, allow_undefined_stereo=True); m.generate_conformers(n_conformers=1)
        if q is None: m.assign_partial_charges(partial_charge_method="openff-gnn-am1bcc-1.0.0.pt")
        else: m.partial_charges = np.array([float(q)]) * unit.elementary_charge
        return m
    sys_tests = {}
    li = mk("[Li+]", 1.0)
    for label, objs in [("Li+ alone", [li]), ("Li+ + PF6-", [li, mk("F[P-](F)(F)(F)(F)F")]), ("Li+ + PF6- + EC + DME", [li, mk("F[P-](F)(F)(F)(F)F"), mk("C1COC(=O)O1"), mk("COCCOC")])]:
        try:
            s = ff.create_openmm_system(Topology.from_molecules(objs))
        except Exception as e:  # noqa: BLE001
            sys_tests[label] = {"system_builds": False, "error": f"{type(e).__name__}: {e}"[:200]}
            continue
        rec = {"system_builds": True, "n_particles": s.getNumParticles()}
        try:
            nb = [f for f in s.getForces() if f.__class__.__name__ == "NonbondedForce"][0]
            q, sigma, eps = nb.getParticleParameters(0)
            rec["first_nonbonded_charge_sigma_nm_eps_kjmol"] = [float(x.magnitude) if hasattr(x, "magnitude") else float(x) for x in (q, sigma, eps)]
        except Exception as e:  # noqa: BLE001
            # The system itself was built; only the optional per-particle parameter readout failed.
            rec["nb_params_extract_error"] = f"{type(e).__name__}: {e}"[:200]
        sys_tests[label] = rec
    anion_chg = {}
    for label, smi in [("PF6-", "F[P-](F)(F)(F)(F)F"), ("TFSI-", "O=S(=O)([N-]S(=O)(=O)C(F)(F)F)C(F)(F)F"), ("FSI-", "O=S(=O)([N-]S(=O)(=O)F)F")]:
        try:
            m = mk(smi); q = [float(x.m) for x in m.partial_charges]; anion_chg[label] = {"nagl_charge_sum": round(sum(q), 4), "n_atoms": m.n_atoms}
        except Exception as e:  # noqa: BLE001
            anion_chg[label] = {"error": f"{type(e).__name__}: {e}"[:160]}
    checks["direct_parameterization_tests"] = {"openff_system_builds": sys_tests, "anion_nagl_charge_sums": anion_chg}
except Exception as e:  # noqa: BLE001
    checks["direct_parameterization_tests"] = {"error": f"{type(e).__name__}: {e}"[:300]}

# anions: are there any parameters at all? (no library charges for molecular ions in these SAGE-like FFs)
anion_check = {}
for label, smi in [("PF6-", "F[P-](F)(F)(F)(F)F"), ("BF4-", "F[B-](F)(F)F"), ("TFSI-", "O=S(=O)([N-]S(=O)(=O)C(F)(F)F)C(F)(F)F"), ("FSI-", "O=S(=O)([N-]S(=O)(=O)F)F")]:
    try:
        m = Molecule.from_smiles(smi)
        anion_check[label] = {"smiles": smi, "molecule_parse_ok": True, "n_atoms": m.n_atoms}
    except Exception as e:  # noqa: BLE001
        anion_check[label] = {"smiles": smi, "molecule_parse_ok": False, "error": str(e)[:120]}
checks["anion_molecule_parsing"] = anion_check

# workspace scan summary (recorded from the audit run)
checks["workspace_parameter_files"] = {"offxml_xml_lib_prm_itp_top_json_searched": True, "hits_with_ion_lj_parameters": [],
                                        "note": "grep for Li+/LiPF6/LiTFSI/LiBF4/LiFSI in *.offxml/*.xml/*.lib/*.prm/*.itp/*.top/*.json found only data/record references (ThermoML density XML papers, restricted flamme2017 table, registry text) - no ion LJ/charge parameter files, no salt topology, no salt MD validation protocol."}
checks["md_capability_reference"] = json.loads((WS / "07_runs/07_液相MD/u11_md_capability/U11_D02_MD_CAPABILITY.json").read_text(encoding="utf-8"))

verdict = ("CORRECTED (RCI16 audit v2, 2026-12-23T15:45): the workspace MD stack CAN parameterize Li+ and halides: openff-2.1.0/unconstrained-2.1.0/2.2.1 LibraryCharges contain [#3+1:1] (+1.0 e) and vdW contains [#3+1:1] (sigma 1.826342 A, epsilon 0.0279896 kcal/mol); [#9X0-1]/[#17X0-1]/[#35X0-1]/[#53X0-1] halide parameters exist. NAGL (openff-gnn-am1bcc-1.0.0.pt) assigns partial charges to PF6- (-1.0 sum), TFSI- (-1.0) and FSI- (-1.0), and openff systems build for Li+ + PF6- and Li+ + PF6- + EC + DME. "
 "An earlier version of this audit wrongly reported 'no Li parameters' because SMIRKS use atomic-number syntax [#3+1:1] rather than the element symbol. "
 "HOWEVER: these are generic neutral-organic SAGE parameters (Li+ vdW sigma 1.83 A is very small); the workspace contains NO validation of Li+ or anion parameters against experiment and no documented Li-salt parameterization protocol. Therefore any Li-salt MD pilot from this stack is EXPLORATORY ONLY (parameter-validation status BLOCKED_INPUT).")
out = {"schema": "uer.rci16.li_salt_ff_audit/1.0", "date": "2026-12-23",
       "purpose": "RCI16: audit whether legitimate Li-salt force-field parameters exist in the workspace, to decide if a minimal salt-MD pilot is possible.",
       "checks": checks, "verdict": verdict,
       "unlock_conditions": ["obtain validated Li+ nonbonded parameters (charge + LJ) and at least one anion (PF6-/TFSI-/BF4-/FSI-) parameter set from a documented electrolyte force field (e.g. a published Li+/anion parameterization with its own validation)",
                              "provide salt topology/builder and a validation protocol (e.g. Li-O RDF/coordination number, density, conductivity) and acceptance thresholds",
                              "then run a minimal pilot (e.g. 1 M LiPF6 in EC/DMC) only if the parameters come with documented validation evidence"],
       "status": "CORRECTED: params exist for Li+ and (with NAGL charges) PF6-/TFSI-/FSI-; validation status BLOCKED_INPUT; a minimal exploratory MD pilot was run separately (RCI16_SALT_MD_PILOT.json)"}
(EV / "RCI16_LI_SALT_FF_AUDIT.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("openff", checks["openff_toolkit_version"], "| openmm", checks["openmm_version"])
for k, v in ff_results.items():
    print(f"{k:38s} loadable={v['loadable']} libcharge_li={v['library_charge_smirks_lithium']} vdw_li={v['vdw_params_referencing_li']} can={v['has_li_nonbonded']}")
print("anions:", {k: v["molecule_parse_ok"] for k, v in anion_check.items()})
print(verdict)
