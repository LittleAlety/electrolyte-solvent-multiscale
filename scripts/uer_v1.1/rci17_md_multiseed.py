#!/usr/bin/env python3
"""RCI17 - new multi-seed fixed-charge MD ensemble for DMSO (216 molecules).

Runs N independent velocity seeds with the SAME force field / charge model / settings as
U11-D04 (openff-2.1.0 + NAGL AM1-BCC-like charges, PME, 2 fs Langevin), each for
`equil_ps` equilibration + `prod_ps` production sampled every 10 steps (0.2 ps),
and reports per-seed epsilon / Kirkwood g plus 8-block within-run estimates so that
within-run block SE can be compared with between-seed spread (RCI17 error separation).

Writes per-seed JSONs and a combined raw JSON under 07_runs/07_液相MD/u11_dipole_rci17/
(never touches historical U11_D04 / U11_BR21 files).
"""
from __future__ import annotations
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md_dipole_decomposition as mdd  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

E = mdd.E; EPS0 = mdd.EPS0; KB = mdd.KB


def block_stats(D, V, T):
    """Per-block epsilon / g from (S, N, 3) dipole samples (8 contiguous time blocks)."""
    nb = 8
    blocks = np.array_split(D, nb)
    eps_b, g_b = [], []
    for b in blocks:
        self_b = float((b ** 2).sum(axis=2).mean(axis=0).sum())
        Mb = b.sum(axis=1)
        total_b = float((Mb ** 2).sum(axis=1).mean())
        g_b.append(total_b / self_b)
        eps_b.append(1.0 + (total_b - float((Mb.mean(axis=0) ** 2).sum())) / (3 * EPS0 * V * KB * T))
    eps_b = np.array(eps_b); g_b = np.array(g_b)
    return {
        "n_blocks": nb, "block_len_ps": None,
        "eps_blocks": [float(x) for x in eps_b], "g_blocks": [float(x) for x in g_b],
        "eps_block_mean": float(eps_b.mean()), "eps_block_se": float(eps_b.std(ddof=1) / math.sqrt(nb)),
        "g_block_mean": float(g_b.mean()), "g_block_se": float(g_b.std(ddof=1) / math.sqrt(nb)),
    }


def run_seed(args, seed):
    import openmm.unit as u
    t0 = time.time()
    sim, mol, edge = mdd.build(args.smiles_or_solvent[0], args.n_mol, args.smiles_or_solvent[1], args.smiles_or_solvent[2], args.temperature, args.platform)
    sim.context.setVelocitiesToTemperature(args.temperature * u.kelvin, int(seed))
    nap = mol.n_atoms
    q = np.array(mol.partial_charges.m_as("elementary_charge"))
    q = np.tile(q, args.n_mol)
    sim.step(int(args.equil_ps * 500)); te = time.time() - t0 - 0.0
    samples = []
    n_prod = int(args.prod_ps * 500)
    t1 = time.time()
    for s in range(n_prod):
        sim.step(1)
        if s % 10 == 0:
            samples.append(mdd.per_mol_dipoles(sim, nap, args.n_mol, q))
    tp = time.time() - t1
    D = np.array(samples)
    S, N, _ = D.shape
    self_term = float((D ** 2).sum(axis=2).mean(axis=0).sum())
    Mtot = D.sum(axis=1)
    total = float((Mtot ** 2).sum(axis=1).mean())
    gK = total / self_term
    V = (edge * 1e-9) ** 3
    eps = 1.0 + (total - float((Mtot.mean(axis=0) ** 2).sum())) / (3 * EPS0 * V * KB * args.temperature)
    rec = {
        "schema": "uer.rci17.md_seed/1.0", "solvent": args.solvent, "seed": int(seed),
        "forcefield": mdd.FORCEFIELD, "charge_model": mdd.CHARGE_MODEL,
        "n_molecules": args.n_mol, "n_atoms_total": int(args.n_mol * nap),
        "temperature_K": args.temperature, "equil_ps": args.equil_ps, "prod_ps": args.prod_ps,
        "sample_interval_ps": 0.2, "n_samples": int(S), "box_edge_nm": round(edge, 3),
        "platform": args.platform, "threads": args.threads,
        "self_term_sum_mu2": self_term, "cross_term": total - self_term, "total_M2": total,
        "cross_over_total": (total - self_term) / total,
        "mean_mu2_per_molecule": self_term / N,
        "kirkwood_g": round(gK, 4), "kirkwood_g_block_se": None,
        "epsilon_same_run": round(eps, 4),
        "timing_s": {"equil": round(te, 1), "prod": round(tp, 1), "total": round(time.time() - t0, 1)},
        "note": "RCI17 new multi-seed run on the SAME fixed-charge U11-D04 setup; sampling/run-length dispersion probe, not a converged dielectric constant.",
    }
    bs = block_stats(D, V, args.temperature)
    bs["block_len_ps"] = round(args.prod_ps / bs["n_blocks"], 3)
    rec["blocks"] = bs
    rec["kirkwood_g_block_se"] = round(bs["g_block_se"], 4)
    rec["eps_block_se"] = round(bs["eps_block_se"], 4)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--solvent", default="dmso")
    ap.add_argument("--n-mol", type=int, default=216)
    ap.add_argument("--temperature", type=float, default=298.15)
    ap.add_argument("--equil-ps", type=float, default=30.0)
    ap.add_argument("--prod-ps", type=float, default=100.0)
    ap.add_argument("--platform", default="CPU")
    ap.add_argument("--threads", type=int, default=16)
    ap.add_argument("--seeds", default="20261231,20261232,20261233,20261234,20261235")
    ap.add_argument("--outdir", default="")
    a = ap.parse_args()
    smi, rho, mw = mdd.DATA[a.solvent]
    a.smiles_or_solvent = (smi, rho, mw)
    import os
    os.environ["OPENMM_CPU_THREADS"] = str(a.threads)
    # rebuild with the requested thread count (the imported module reads OPENMM_CPU_THREADS lazily)
    outdir = Path(a.outdir) if a.outdir else (mdd.WS / "07_runs/07_液相MD/u11_dipole_rci17")
    outdir.mkdir(parents=True, exist_ok=True)
    seeds = [int(x) for x in a.seeds.split(",") if x.strip()]
    records = []
    for seed in seeds:
        print(f"[RCI17] start seed {seed} @ {time.strftime('%H:%M:%S')}", flush=True)
        rec = run_seed(a, seed)
        records.append(rec)
        p = outdir / f"U11_RCI17_{a.solvent}_seed{seed}_{int(a.prod_ps)}ps.json"
        p.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[RCI17] seed {seed}: eps {rec['epsilon_same_run']} (blockSE {rec['eps_block_se']})  g {rec['kirkwood_g']} (blockSE {rec['kirkwood_g_block_se']})  timing {rec['timing_s']}", flush=True)
    raw = {"schema": "uer.rci17.md_multiseed_raw/1.0", "solvent": a.solvent, "n_molecules": a.n_mol,
           "equil_ps": a.equil_ps, "prod_ps": a.prod_ps, "platform": a.platform, "threads": a.threads,
           "seeds": seeds, "records": records,
           "completed": len(records) == len(seeds)}
    (outdir / f"RCI17_{a.solvent}_multiseed_raw.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[RCI17] done {len(records)}/{len(seeds)} seeds @ {time.strftime('%H:%M:%S')}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
