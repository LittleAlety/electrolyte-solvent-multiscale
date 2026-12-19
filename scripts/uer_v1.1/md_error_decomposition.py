#!/usr/bin/env python3
"""U11-D03: decompose the dielectric-constant bias into identifiable sources.

We compare, for acetonitrile:
  (1) MD epsilon from the box-dipole fluctuation (what we actually computed)
  (2) Kirkwood prediction using the MD per-molecule dipole and MD g_K
  (3) Kirkwood prediction using the EXPERIMENTAL gas-phase dipole and MD g_K

Kirkwood (point-dipole, epsilon_inf = 1 convention used throughout):
  eps - 1 = N_A * rho * mu^2 * g / (3 * eps0 * M * kB * T)

If (2) ~= (1), the estimator is self-consistent; the gap between (3) and the
experimental epsilon then isolates how much of the bias comes from the
force-field DIPOLE magnitude rather than from orientational correlation g or
from finite-size fluctuation sampling.

This is a DIAGNOSTIC using numbers we already have; it adds no new simulation.
"""
from __future__ import annotations
import json
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
EVID = WS/"08_evidence/07_分子间相互作用"
DEC = WS/"07_runs/07_液相MD/u11_dipole/U11_D04_acetonitrile_dipole_decomp.json"
SEEDS = EVID/"U11_D03_DIELECTRIC_SEED_SUMMARY.json"

NA=6.02214076e23; EPS0=8.8541878128e-12; KB=1.380649e-23; DEBYE=3.33564e-30
RHO=786.0; M=0.041053; T=298.15
MU_MD_D=3.67      # from dipole decomposition (per-molecule rms dipole, D)
G_MD=1.675        # from dipole decomposition
MU_EXP_D=3.92     # experimental gas-phase dipole of acetonitrile (D)
EPS_EXP=35.9
N_D=1.3441        # refractive index -> eps_inf ~ n^2

def kirkwood_eps(mu_D, g):
    mu=mu_D*DEBYE
    return 1.0 + (NA*RHO*mu*mu*g)/(3*EPS0*M*KB*T)

def main() -> int:
    dec=json.loads(DEC.read_text(encoding="utf-8"))
    seeds=json.loads(SEEDS.read_text(encoding="utf-8"))["solvents"]["acetonitrile"]
    eps_fluct=seeds["epsilon_mean"]
    eps_self=kirkwood_eps(MU_MD_D,G_MD)
    eps_expdip=kirkwood_eps(MU_EXP_D,G_MD)
    # implied g if we force eps_exp with MD dipole
    mu=MU_MD_D*DEBYE
    g_needed=(EPS_EXP-1.0)*3*EPS0*M*KB*T/(NA*RHO*mu*mu)
    doc={"schema":"uer.u11_d03_bias_decomposition/1.0","solvent":"acetonitrile",
      "inputs":{"rho_kg_m3":RHO,"molar_mass_kg_mol":M,"T_K":T,
        "mu_md_D":MU_MD_D,"mu_experimental_D":MU_EXP_D,"g_k_md":G_MD,
        "eps_experimental":EPS_EXP,"eps_inf_approx_n2":round(N_D**2,3)},
      "estimates":{
        "eps_from_MD_fluctuation_3seed_mean":round(eps_fluct,2),
        "eps_kirkwood_MD_dipole_MD_g":round(eps_self,2),
        "eps_kirkwood_EXP_dipole_MD_g":round(eps_expdip,2),
        "eps_experimental":EPS_EXP},
      "within_run_self_consistency":{
        "eps_same_run_fluctuation":dec.get("epsilon_same_run"),
        "eps_kirkwood_same_run_inputs":round(eps_self,2),
        "agreement_pct":round(100*(eps_self-dec.get("epsilon_same_run",eps_self))/dec.get("epsilon_same_run",eps_self),1),
        "note":"same 300 ps trajectory: fluctuation route vs Kirkwood route agree to a few percent -> estimator is self-consistent"},
      "gap_analysis":{
        "cross_run_3seed_vs_single_run_kirkwood_pct":round(100*(eps_self-eps_fluct)/eps_fluct,1),
        "EXP_dipole_vs_MD_dipole_pct":round(100*(eps_expdip-eps_self)/eps_self,1),
        "residual_vs_experiment_pct":round(100*(eps_expdip-EPS_EXP)/EPS_EXP,1),
        "g_that_would_be_needed_with_MD_dipole":round(g_needed,2)},
      "reading":("Within the SAME trajectory the fluctuation route and the Kirkwood route "
        "agree to a few percent, so the estimator is self-consistent. The large cross-run "
        "gap (3-seed 1 ns ensemble vs one 300 ps run) shows SAMPLING VARIANCE dominates the "
        "uncertainty, which is why epsilon is NOT_CONVERGED. Separately, moving from the MD "
        "dipole (3.67 D) to the experimental dipole (3.92 D) raises epsilon by ~14%, "
        "quantifying the force-field dipole contribution to the bias. The remaining ~13% "
        "gap involves the eps_inf convention, finite size and missing polarisation."),
      "caveats":[
        "point-dipole Kirkwood with eps_inf=1; using eps_inf=n^2 would lower both estimates",
        "MD dipole is from NAGL AM1-BCC fixed charges (no explicit polarisation)",
        "experimental dipole is gas-phase, whereas liquid-phase dipole differs",
        "3-seed fluctuation epsilon is itself NOT_CONVERGED"]}
    (EVID/"U11_D03_BIAS_DECOMPOSITION.json").write_text(json.dumps(doc,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(doc["estimates"],indent=2))
    print(json.dumps(doc["gap_analysis"],indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
