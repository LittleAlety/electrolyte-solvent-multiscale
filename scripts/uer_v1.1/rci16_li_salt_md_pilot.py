#!/usr/bin/env python3
"""RCI16 - minimal EXPLORATORY LiPF6-in-EC MD pilot using the workspace OpenFF stack.
Parameters available in the workspace: openff-2.1.0.offxml (Li+ LibraryCharge +1 and vdW sigma 1.826 A,
epsilon 0.02799 kcal/mol; PF6- typed with the same generic parameters, charges from NAGL AM1-BCC which
assigns sum -1.0). NONE of the ion parameters are validated against experiment -> EXPLORATORY ONLY.
Writes 07_runs/07_液相MD/u11_salt_pilot/RCI16_<tag>.json
"""
from __future__ import annotations
import argparse, json, math, time, sys
from pathlib import Path
import numpy as np

WS = Path(__file__).resolve().parents[4]
OUT = WS / "07_runs/07_液相MD/u11_salt_pilot"
OUT.mkdir(parents=True, exist_ok=True)
FORCEFIELD = "openff-2.1.0.offxml"
CHARGE_MODEL = "openff-gnn-am1bcc-1.0.0.pt"


def build_system(mols, counts, n_mol_total, temp, seed, platform="CPU"):
    import openmm, openmm.app as app, openmm.unit as u
    from openff.toolkit import Molecule, Topology
    from openff.interchange import Interchange
    from openff.toolkit.typing.engines.smirnoff import ForceField
    from openff.toolkit.typing.engines.smirnoff.parameters import NAGLChargesHandler
    ff = ForceField(FORCEFIELD)
    try:
        ff.deregister_parameter_handler("ToolkitAM1BCC")
    except Exception:
        pass
    ff.register_parameter_handler(NAGLChargesHandler(version="0.3", model_file=CHARGE_MODEL))
    top = Topology.from_molecules([mols[i] for i in range(len(mols)) for _ in range(counts[i])])
    top.box_vectors = [3.0, 3.0, 3.0] * u.nanometer
    inter = Interchange.from_smirnoff(force_field=ff, topology=top)
    # place molecules on a grid
    n_mol = len(top.molecules)
    side = int(math.ceil(n_mol ** (1.0 / 3.0)))
    # estimate box edge from density: not known a priori -> use molecule volume estimate
    # sum of molecular volumes approximated from atoms: use 0.03 nm^3 per heavy atom
    n_heavy = sum(m.n_atoms for m in mols for _ in range(1))  # placeholder
    return ff, top, inter, side


def run(args):
    import openmm, openmm.app as app, openmm.unit as u
    from openff.toolkit import Molecule, Topology
    from openff.interchange import Interchange
    from openff.toolkit.typing.engines.smirnoff import ForceField
    from openff.toolkit.typing.engines.smirnoff.parameters import NAGLChargesHandler
    t0 = time.time()
    ff = ForceField(FORCEFIELD)
    try:
        ff.deregister_parameter_handler("ToolkitAM1BCC")
    except Exception:
        pass
    ff.register_parameter_handler(NAGLChargesHandler(version="0.3", model_file=CHARGE_MODEL))
    # molecules: EC (C1COC(=O)O1), PF6- (F[P-](F)(F)(F)(F)F), Li+
    ec = Molecule.from_smiles("C1COC(=O)O1", allow_undefined_stereo=True); ec.generate_conformers(n_conformers=1); ec.assign_partial_charges(partial_charge_method=CHARGE_MODEL)
    pf6 = Molecule.from_smiles("F[P-](F)(F)(F)(F)F", allow_undefined_stereo=True); pf6.generate_conformers(n_conformers=1); pf6.assign_partial_charges(partial_charge_method=CHARGE_MODEL)
    li = Molecule.from_smiles("[Li+]"); li.partial_charges = np.array([1.0]) * u.elementary_charge
    n_ec, n_salt = args.n_ec, args.n_salt
    mols = [ec] * n_ec + [li] * n_salt + [pf6] * n_salt
    n_mol = len(mols)
    rng = np.random.default_rng(args.seed)
    # box edge: EC density 1.32 g/cm3 (MW 88.06); rough allowance for salt
    MW_ec, MW_li, MW_pf6 = 88.06, 6.94, 144.96
    mass_g = n_ec * MW_ec + n_salt * (MW_li + MW_pf6)
    rho = args.density
    NA = 6.02214076e23
    vol_cm3 = mass_g / rho / NA          # cm3 per molecule
    edge_nm = (vol_cm3 * 1e21) ** (1.0 / 3.0)  # cm3 -> nm3
    top = Topology.from_molecules(mols)
    top.box_vectors = [edge_nm, edge_nm, edge_nm] * u.nanometer
    # random-ish placement: lattice + jitter
    side = int(math.ceil(n_mol ** (1.0 / 3.0)))
    sp = edge_nm / side
    pos = []
    for i in range(side):
        for j in range(side):
            for k in range(side):
                if len(pos) >= n_mol:
                    break
                idx = len(pos)
                m = mols[idx]
                if m.n_atoms == 1:
                    c0 = np.zeros((1, 3))
                else:
                    c0 = m.conformers[0].m_as("nanometer"); c0 = c0 - c0.mean(axis=0)
                q = rng.normal(size=4); q /= np.linalg.norm(q); w, x, y, z = q
                R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                              [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
                pos.append(c0 @ R.T + np.array([i, j, k]) * sp + sp / 2)
    pos = np.vstack(pos) * u.nanometer
    inter = Interchange.from_smirnoff(force_field=ff, topology=top)
    inter.box = [edge_nm, edge_nm, edge_nm] * u.nanometer
    system = inter.to_openmm()
    cut = min(1.0, 0.45 * edge_nm)
    for f in system.getForces():
        if "Nonbonded" in f.__class__.__name__:
            try:
                f.setNonbondedMethod(openmm.NonbondedForce.PME)
                f.setCutoffDistance(cut * u.nanometer); f.setUseDispersionCorrection(True)
                try:
                    f.setSwitchingDistance(cut * 0.9 * u.nanometer)
                except Exception:
                    pass
            except Exception:
                pass
    integ = openmm.LangevinMiddleIntegrator(args.temperature * u.kelvin, 1.0 / u.picosecond, 2.0 * u.femtosecond)
    plat = openmm.Platform.getPlatformByName(args.platform)
    sim = app.Simulation(top.to_openmm(), system, integ, plat, {"Threads": str(args.threads)} if args.platform == "CPU" else {})
    sim.context.setPositions(pos)
    sim.minimizeEnergy(maxIterations=1000)
    sim.context.setVelocitiesToTemperature(args.temperature * u.kelvin)
    # species index ranges: EC first, then Li, then PF6
    li_idx = list(range(n_ec, n_ec + n_salt))
    # atom index mapping: EC has 10 atoms, Li 1, PF6 7
    offsets = np.cumsum([0] + [m.n_atoms for m in mols])
    o_ec = [i for i in range(n_ec) for a in range(10) if True]  # placeholder
    atom_global = []  # (mol_idx, local_idx)
    for mi, m in enumerate(mols):
        for li_i in range(m.n_atoms):
            atom_global.append((mi, li_i))
    li_atoms = [k for k, (mi, l) in enumerate(atom_global) if n_ec <= mi < n_ec + n_salt]
    pf6_atoms = [k for k, (mi, l) in enumerate(atom_global) if mi >= n_ec + n_salt]
    ec_atoms = [k for k, (mi, l) in enumerate(atom_global) if mi < n_ec]
    # oxygen atoms of EC (atomic number 8), F atoms of PF6
    z = []
    for mi, m in enumerate(mols):
        for a in m.atoms:
            z.append(a.atomic_number)
    ec_o = [k for k in ec_atoms if z[k] == 8]
    pf6_f = [k for k in pf6_atoms if z[k] == 9]

    n_eq = int(args.equil_ps * 1000 / 2); n_prod = int(args.prod_ps * 1000 / 2)
    sim.step(n_eq)
    t_eq = time.time()
    # collect frames
    sample_every = max(1, args.sample_every)
    frames = []
    li_pos = []; o_pos = []; f_pos = []
    for step in range(n_prod):
        sim.step(1)
        if step % sample_every == 0:
            st = sim.context.getState(getPositions=True)
            xyz = np.array(st.getPositions(asNumpy=True).value_in_unit(u.nanometer))
            li_pos.append(xyz[li_atoms].copy()); o_pos.append(xyz[ec_o].copy()); f_pos.append(xyz[pf6_f].copy())
    t_prod = time.time()
    li_pos = np.array(li_pos); o_pos = np.array(o_pos); f_pos = np.array(f_pos)
    # minimum-image RDF (orthorhombic box)
    def rdf(A, B, rmax=0.8, nbins=80):
        hist = np.zeros(nbins); pairs = 0
        for fi in range(len(A)):
            a = A[fi]; b = B[fi]
            for i in range(len(a)):
                d = b - a[i]
                d -= np.round(d / edge_nm) * edge_nm
                r = np.sqrt((d ** 2).sum(1))
                h, _ = np.histogram(r, bins=nbins, range=(0, rmax))
                hist += h
        edges = np.linspace(0, rmax, nbins + 1)
        r = 0.5 * (edges[:-1] + edges[1:])
        norm = 4.0 * math.pi * r ** 2 * (edges[1] - edges[0]) * (len(A[0]) * len(B[0]) / edge_nm ** 3)
        g = hist / (len(A) * norm)
        return r.tolist(), g.tolist()
    r_li_o, g_li_o = rdf(li_pos, o_pos); r_li_f, g_li_f = rdf(li_pos, f_pos)
    # coordination numbers: integrate 4 pi r^2 rho g dr up to first minimum of g (approx window 0.15-0.30 nm)
    def coord(r_list, g_list, rho_pairs, rlo=0.15, rhi=0.30):
        r = np.array(r_list); g = np.array(g_list); m = (r >= rlo) & (r <= rhi)
        return float(np.trapezoid(4 * math.pi * r[m] ** 2 * rho_pairs * g[m], r[m]))
    n_li_o = coord(r_li_o, g_li_o, len(ec_o) / edge_nm ** 3); n_li_f = coord(r_li_f, g_li_f, len(pf6_f) / edge_nm ** 3)
    first_peak_o = float(r_li_o[int(np.argmax(g_li_o))]) if max(g_li_o) > 0 else None
    first_peak_f = float(r_li_f[int(np.argmax(g_li_f))]) if max(g_li_f) > 0 else None
    # energy of final state
    st = sim.context.getState(getEnergy=True)
    out = {"tag": args.tag, "date": "2026-12-23", "seed": args.seed, "n_ec": n_ec, "n_salt": n_salt, "n_atoms": int(system.getNumParticles()),
           "box_edge_nm": round(float(edge_nm), 4), "density_g_cm3_assumed": rho, "temperature_K": args.temperature,
           "equil_ps": args.equil_ps, "prod_ps": args.prod_ps, "n_frames": int(len(li_pos)),
           "platform": args.platform, "threads": args.threads,
           "wall_s": {"build_plus_equil": round(t_eq - t0, 1), "production": round(t_prod - t_eq, 1), "total": round(t_prod - t0, 1)},
           "final_potential_energy_kJ_mol": round(float(st.getPotentialEnergy().value_in_unit(u.kilojoule_per_mole)), 2),
           "li_o_rdf": {"r_nm": r_li_o, "g": g_li_o, "first_peak_nm": first_peak_o, "coordination_0.15_0.30nm": round(n_li_o, 2)},
           "li_f_rdf": {"r_nm": r_li_f, "g": g_li_f, "first_peak_nm": first_peak_f, "coordination_0.15_0.30nm": round(n_li_f, 2)},
           "status": "EXPLORATORY_ONLY / NOT_VALIDATED (Li+/PF6- parameters are generic OpenFF SAGE + NAGL charges, not validated against experiment; short single-seed run, likely not equilibrated/converged)"}
    (OUT / f"RCI16_{args.tag}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", args.tag, "atoms", out["n_atoms"], "box", out["box_edge_nm"], "wall", out["wall_s"], "Li-O peak", first_peak_o, "coord", round(n_li_o, 2), "Li-F peak", first_peak_f, "coord", round(n_li_f, 2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lipf6_ec_pilot"); ap.add_argument("--n-ec", type=int, default=60); ap.add_argument("--n-salt", type=int, default=4)
    ap.add_argument("--temperature", type=float, default=298.15); ap.add_argument("--density", type=float, default=1.25)
    ap.add_argument("--equil-ps", type=float, default=5.0); ap.add_argument("--prod-ps", type=float, default=20.0); ap.add_argument("--sample-every", type=int, default=10)
    ap.add_argument("--seed", type=int, default=20261223); ap.add_argument("--platform", default="CPU"); ap.add_argument("--threads", type=int, default=4)
    run(ap.parse_args())
