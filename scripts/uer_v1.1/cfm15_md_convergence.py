#!/usr/bin/env python3
"""CFM15 — representative pure-solvent MD convergence check from EXISTING trajectories' summary JSONs
(no new MD runs). Reports seed-to-seed spread vs within-run block SE for DMSO (5 x 600 ps seeds +
1 x 1200 ps), production-length change (300 vs 600 ps acetonitrile), and single-run values for the
other solvents. Effective sample size is estimated as N_eff = (g / SE_block)^2 (rough)."""
from __future__ import annotations
import csv
import json
import math
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
MD = WS / "07_runs/07_液相MD/u11_dipole"
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def main():
    rows = []
    for f in sorted(MD.glob("U11_BR21_dmso_seed*.json")):
        d = load(f)
        rows.append({"run": f.stem, "solvent": d.get("solvent"), "family": "seed_ensemble", "prod_ps": d.get("prod_ps"), "n_samples": d.get("n_samples"),
                     "n_molecules": d.get("n_molecules"), "box_edge_nm": d.get("box_edge_nm"), "equil_ps": d.get("equil_ps"),
                     "kirkwood_g": d.get("kirkwood_g"), "kirkwood_g_block_se": d.get("kirkwood_g_block_se"),
                     "epsilon_same_run": d.get("epsilon_same_run"), "cross_over_total": d.get("cross_over_total"),
                     "neff_estimate": round((d["kirkwood_g"] / d["kirkwood_g_block_se"]) ** 2, 1) if d.get("kirkwood_g_block_se") else None,
                     "note": d.get("note")})
    for f in sorted(MD.glob("U11_D04_*_decomp.json")):
        d = load(f)
        rows.append({"run": f.stem, "solvent": d.get("solvent"), "family": "single_run", "prod_ps": d.get("prod_ps"), "n_samples": d.get("n_samples"),
                     "n_molecules": d.get("n_molecules"), "box_edge_nm": d.get("box_edge_nm"), "equil_ps": d.get("equil_ps"),
                     "kirkwood_g": d.get("kirkwood_g"), "kirkwood_g_block_se": d.get("kirkwood_g_block_se"),
                     "epsilon_same_run": d.get("epsilon_same_run"), "cross_over_total": d.get("cross_over_total"),
                     "neff_estimate": round((d["kirkwood_g"] / d["kirkwood_g_block_se"]) ** 2, 1) if d.get("kirkwood_g_block_se") else None,
                     "note": d.get("note")})
    cols = ["run", "solvent", "family", "prod_ps", "n_samples", "n_molecules", "box_edge_nm", "equil_ps", "kirkwood_g", "kirkwood_g_block_se", "epsilon_same_run", "cross_over_total", "neff_estimate", "note"]
    with open(DOCS / "PURE_LIQUID_MD_CONVERGENCE.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    with open(DOCS / "DIELECTRIC_BLOCK_STATISTICS.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run", "solvent", "family", "prod_ps", "kirkwood_g", "kirkwood_g_block_se", "epsilon_same_run", "cross_over_total"], extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    with open(DOCS / "MD_EFFECTIVE_SAMPLE_SIZE.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run", "solvent", "family", "prod_ps", "n_samples", "kirkwood_g", "kirkwood_g_block_se", "neff_estimate"], extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

    def stats(vals):
        n = len(vals); m = sum(vals) / n
        sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1)) if n > 1 else None
        return {"n": n, "mean": round(m, 4), "sd": round(sd, 4) if sd is not None else None, "min": round(min(vals), 3), "max": round(max(vals), 3)}

    dmso600 = [r for r in rows if r["solvent"] == "dmso" and r["family"] == "seed_ensemble" and r["prod_ps"] == 600.0]
    out = {"schema": "uer.cfm15.pure_md_convergence/1.0",
           "purpose": "CFM15: convergence status of existing pure-solvent MD dielectric/Kirkwood statistics (no new MD)",
           "dmso_600ps_seed_ensemble": {"epsilon": stats([r["epsilon_same_run"] for r in dmso600]), "kirkwood_g": stats([r["kirkwood_g"] for r in dmso600]),
                                        "block_se_range": [min(r["kirkwood_g_block_se"] for r in dmso600), max(r["kirkwood_g_block_se"] for r in dmso600)],
                                        "cross_over_total": stats([r["cross_over_total"] for r in dmso600])},
           "dmso_1200ps_seed6": [r for r in rows if r["run"] == "U11_BR21_dmso_seed6_1200ps"][0],
           "acetonitrile_300_vs_600ps": [r for r in rows if r["solvent"] == "acetonitrile"],
           "verdict": "NOT_CONVERGED: DMSO 600 ps seed-to-seed epsilon spread 32.5-60.6 (sd ~11) is far larger than within-run block SE (g SE 0.17-0.81); the 1200 ps seed gives epsilon 58.0 (g 3.41). Dielectric constant of DMSO is not converged at 600 ps with these fixed-charge settings; no defensible 'converged length' can be claimed.",
           "rows": rows,
           "caveats": ["summary JSONs only; block SE is within-run, seed spread is between-run; no autocorrelation-time or block-length reanalysis possible without trajectories",
                       "forcefield openff-2.1.0 + NAGL AM1-BCC-like charges (fixed charge)", "DMSO experimental epsilon ~46.7-47 at 298 K (for context only; not used as a fitting target here)"]}
    (EV / "CFM15_PURE_MD_CONVERGENCE.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("rows", len(rows))
    print("DMSO 600ps epsilon", out["dmso_600ps_seed_ensemble"]["epsilon"], "g", out["dmso_600ps_seed_ensemble"]["kirkwood_g"])
    for r in rows:
        print(f"{r['run']:42s} {r['solvent']:15s} {r['prod_ps']} g={r['kirkwood_g']} se={r['kirkwood_g_block_se']} eps={r['epsilon_same_run']} Neff~{r['neff_estimate']}")


if __name__ == "__main__":
    main()
