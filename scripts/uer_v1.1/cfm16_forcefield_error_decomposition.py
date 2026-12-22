#!/usr/bin/env python3
"""CFM16 - force-field error decomposition of the fixed-charge MD dielectric response (ZERO new MD).
Reads existing 600 ps D04 dipole decompositions (u11_dipole/U11_D04_<solvent>_600ps_decomp.json),
the 600 ps ledger, the acetonitrile bias decomposition (D03) and the DMSO seed ensemble (BR21).

Decomposition (Kirkwood proportionality with eps_inf = 1, the convention used in U11-BR19/D03):
    R(eps) = (eps - 1)(2 eps + 1) / eps  ~  (rho / M) * g_K * mu^2 * const
so  R(eps_exp) / R(eps_MD) = (g_needed / g_MD) = (mu_needed / mu_MD)^2   (rho, M fixed at the simulated values)
  -> g_needed = g_MD * R(eps_exp)/R(eps_MD)     : orientational-correlation factor (if mu is right)
  -> mu_needed = mu_MD * sqrt(R(eps_exp)/R(eps_MD)) : single-molecule dipole factor (if g is right)
Both are ONE-FACTOR decompositions of the same gap (not independent mechanisms). Sampling variance is
compared from seed ensembles / run-length changes. Writes 08_evidence/07_分子间相互作用/CFM16_FORCEFIELD_ERROR_DECOMPOSITION.json.
"""
from __future__ import annotations
import json, math
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
MD = WS / "07_runs/07_液相MD"
EV = WS / "08_evidence/07_分子间相互作用"
DEBYE = 3.33564e-30  # C m per D
SOLVENTS = ["dmso", "dmf", "acetonitrile", "methanol", "ethanol", "ethylene_glycol", "formamide"]


def R(eps):
    return (eps - 1.0) * (2.0 * eps + 1.0) / eps


def R_kf(eps, einf):
    """Kirkwood-Frohlich left-hand side (3x scaled to match R when einf=1)."""
    return (eps - einf) * (2.0 * eps + einf) / eps


ledger = json.loads((EV / "U11_D04_600PS_LEDGER.json").read_text(encoding="utf-8"))
led = {r["solvent"]: r for r in ledger["rows"]}
mu_exp_available = {"acetonitrile": {"mu_gas_exp_D": 3.92, "source": "U11_D03_BIAS_DECOMPOSITION.json (gas-phase experimental dipole 3.92 D)"},
                    "dmso": {"mu_gas_exp_D": 3.96, "mu_liquid_lit_approx_D": 4.26, "source": "U11_BR19_DMSO_CANCELLATION.json (gas-phase 3.96 D; liquid literature approx 4.26 D)"}}
einf_available = {"acetonitrile": 1.807}

rows = []
for sol in SOLVENTS:
    dec = json.loads((MD / f"u11_dipole/U11_D04_{sol}_600ps_decomp.json").read_text(encoding="utf-8"))
    eps_md = dec["epsilon_same_run"]; g_md = dec["kirkwood_g"]; se_g = dec["kirkwood_g_block_se"]
    mu_md = math.sqrt(dec["mean_mu2_per_molecule"]) / DEBYE
    eps_exp = led[sol]["eps_exp"]
    ratio = R(eps_exp) / R(eps_md)
    row = {"solvent": sol, "forcefield": dec["forcefield"], "charge_model": dec["charge_model"], "n_molecules": dec["n_molecules"],
           "prod_ps": dec["prod_ps"], "n_samples": dec["n_samples"],
           "mu_md_rms_D": round(mu_md, 4), "g_K_md": g_md, "g_K_block_se": se_g, "cross_over_total": dec["cross_over_total"],
           "eps_md_same_run": eps_md, "eps_exp": eps_exp, "deviation_pct": round((eps_md - eps_exp) / eps_exp * 100.0, 2),
           "R_eps_md": round(R(eps_md), 4), "R_eps_exp": round(R(eps_exp), 4), "R_ratio_exp_over_md": round(ratio, 4),
           "g_needed_if_mu_fixed": round(g_md * ratio, 4), "g_needed_over_g_md": round(ratio, 4), "g_block_se_over_g_depth": round(se_g / g_md, 4),
           "mu_needed_D_if_g_fixed": round(mu_md * math.sqrt(ratio), 4), "mu_needed_over_mu_md": round(math.sqrt(ratio), 4),
           "other_800ps_or_other_runs": None}
    if sol in mu_exp_available:
        m = mu_exp_available[sol]
        rec = {}
        for key, val in m.items():
            if key.endswith("_D"):
                pred_R = R(eps_md) * (val / mu_md) ** 2
                # solve (e-1)(2e+1)/e = pred_R -> 2e^2 - (1+pred_R) e - 1 = 0
                b = 1.0 + pred_R
                eps_pred = (b + math.sqrt(b * b + 8.0)) / 4.0
                rec[key] = {"mu_D": val, "eps_if_g_fixed_at_mu": round(eps_pred, 3),
                            "residual_gap_vs_exp_pct": round((eps_pred - eps_exp) / eps_exp * 100.0, 2),
                            "g_needed_at_this_mu": round(g_md * ratio * (mu_md / val) ** 2, 4)}
        row["dipole_sensitivity"] = rec
        row["dipole_sensitivity_source"] = m["source"]
    if sol in einf_available:
        einf = einf_available[sol]
        row["eps_inf_sensitivity"] = {"eps_inf_n2": einf,
                                      "R_md_einf1": round(R(eps_md), 4), "R_md_einf_n2": round(R_kf(eps_md, einf), 4),
                                      "R_exp_einf1": round(R(eps_exp), 4), "R_exp_einf_n2": round(R_kf(eps_exp, einf), 4),
                                      "ratio_unchanged_approx": round(R_kf(eps_exp, einf) / R_kf(eps_md, einf), 4),
                                      "note": "using eps_inf = n_D^2 instead of 1 lowers the Kirkwood-Froehlich LHS by ~2% for acetonitrile; the decomposition ratios are essentially unchanged (compare R_ratio_exp_over_md)"}
    rows.append(row)

# sampling / run-length evidence (same existing files, descriptive)
dmso_seeds = json.loads((EV / "CFM15_PURE_MD_CONVERGENCE.json").read_text(encoding="utf-8"))
run_length = {}
for sol in SOLVENTS:
    p = MD / f"u11_dipole/U11_D04_{sol}_dipole_decomp.json"
    if p.exists():
        d2 = json.loads(p.read_text(encoding="utf-8"))
        r600 = next(r for r in rows if r["solvent"] == sol)
        run_length[sol] = {"short_run_prod_ps": d2["prod_ps"], "eps_short": d2["epsilon_same_run"], "g_short": d2["kirkwood_g"], "g_short_se": d2["kirkwood_g_block_se"],
                           "eps_600ps": r600["eps_md_same_run"], "g_600ps": r600["g_K_md"],
                           "eps_change_short_to_600ps_pct": round((r600["eps_md_same_run"] - d2["epsilon_same_run"]) / d2["epsilon_same_run"] * 100.0, 2)}

# seed ensemble dispersion (DMSO 5 seeds 600 ps) - from CFM15
seed_eps = [row for row in dmso_seeds["rows"] if row.get("solvent") == "dmso" and row.get("prod_ps") == 600.0] if isinstance(dmso_seeds.get("rows"), list) else []
sampling = {"dmso_5seed_600ps": dmso_seeds["dmso_600ps_seed_ensemble"],
            "dmso_seed_epsilon_sd_pct_of_mean": round(dmso_seeds["dmso_600ps_seed_ensemble"]["epsilon"]["sd"] / dmso_seeds["dmso_600ps_seed_ensemble"]["epsilon"]["mean"] * 100.0, 2),
            "dmso_seed_g_sd_pct_of_mean": round(dmso_seeds["dmso_600ps_seed_ensemble"]["kirkwood_g"]["sd"] / dmso_seeds["dmso_600ps_seed_ensemble"]["kirkwood_g"]["mean"] * 100.0, 2)}

g_rat = ", ".join(f"{r['solvent']} {r['g_needed_over_g_md']:.2f}" for r in rows)
mu_rat = ", ".join(f"{r['solvent']} {r['mu_needed_over_mu_md']:.2f}" for r in rows)
devs = ", ".join(f"{r['solvent']} {r['deviation_pct']:+.1f}%" for r in rows)
rl = ", ".join(f"{k} {v['eps_change_short_to_600ps_pct']:+.0f}%" for k, v in run_length.items())
dmso_sens = next(r for r in rows if r["solvent"] == "dmso").get("dipole_sensitivity", {})
acn_sens = next(r for r in rows if r["solvent"] == "acetonitrile").get("dipole_sensitivity", {})
acn_einf = next(r for r in rows if r["solvent"] == "acetonitrile").get("eps_inf_sensitivity")
verdict = ("NOT_IDENTIFIABLE as a unique attribution. "
  f"(1) The 600 ps fixed-charge epsilon deviates from experiment by: {devs}. The one-factor decomposition of R(exp)/R(MD) gives g_needed/g_MD = {g_rat}; equivalently mu_needed/mu_MD = {mu_rat}. Each factor alone would close the gap; the data cannot say which is 'wrong'. "
  f"(2) Sampling/run-length dispersion is comparable to the bias: the shorter existing runs -> 600 ps change epsilon by {rl}; the DMSO 5-seed 600 ps ensemble spans epsilon 32.52-60.59 (mean 44.49, sd 10.82 = 24.3% of the mean) while the within-run g_K block SE is 0.17-0.81 (smaller than the seed spread). "
  f"(3) Dipole sensitivity at fixed simulated g: acetonitrile with mu = {acn_sens['mu_gas_exp_D']['mu_D']} D (gas-phase exp) gives epsilon = {acn_sens['mu_gas_exp_D']['eps_if_g_fixed_at_mu']} (residual {acn_sens['mu_gas_exp_D']['residual_gap_vs_exp_pct']:+.1f}% vs exp); DMSO with mu = {dmso_sens['mu_gas_exp_D']['mu_D']} D (gas) gives {dmso_sens['mu_gas_exp_D']['eps_if_g_fixed_at_mu']} ({dmso_sens['mu_gas_exp_D']['residual_gap_vs_exp_pct']:+.1f}%) and with mu = {dmso_sens['mu_liquid_lit_approx_D']['mu_D']} D (liquid lit. approx) gives {dmso_sens['mu_liquid_lit_approx_D']['eps_if_g_fixed_at_mu']} ({dmso_sens['mu_liquid_lit_approx_D']['residual_gap_vs_exp_pct']:+.1f}%) -> the apparent DMSO agreement at mu_MD = 4.52 D is partly error cancellation (consistent with U11-BR19). "
  f"(4) eps_inf = n_D^2 vs 1 changes the acetonitrile Kirkwood-Froehlich ratios only slightly (ratio with eps_inf=1: {acn_einf['R_exp_einf1']/acn_einf['R_md_einf1']:.4f}; with eps_inf=n_D^2: {acn_einf['ratio_unchanged_approx']}) -> the eps_inf convention is not the main issue. "
  "Conclusion: the fixed-charge openff-2.1.0 + NAGL AM1-BCC model is biased low for the high-epsilon H-bonding solvents in these 600 ps runs, but missing electronic polarization cannot be isolated from dipole-magnitude and orientational-correlation errors with the existing runs; a unique force-field error decomposition is NOT_IDENTIFIABLE without longer/multi-seed trajectories and/or a polarizable model.")
out = {"schema": "uer.cfm16.forcefield_error_decomposition/1.0", "date": "2026-12-23",
       "purpose": "CFM16: decompose the fixed-charge MD dielectric bias vs experiment into one-factor orientational (g_K) and single-molecule dipole (mu) contributions, and compare with sampling/run-length dispersion. Zero new MD; reads existing 600 ps D04 decompositions.",
       "method": "Kirkwood proportionality R(eps)=(eps-1)(2eps+1)/eps ~ (rho/M) g_K mu^2; eps_inf=1 (same convention as U11-BR19/D03). g_needed = g_MD*R(eps_exp)/R(eps_MD); mu_needed = mu_MD*sqrt(R(eps_exp)/R(eps_MD)).",
       "rows": rows, "run_length_sensitivity": run_length, "seed_sampling": sampling, "verdict": verdict,
       "caveats": ["single 600 ps run per solvent (except DMSO seed ensemble); NOT_CONVERGED", "Kirkwood proportionality with eps_inf=1; point-dipole approximation", "mu_MD is the NAGL AM1-BCC fixed-charge dipole; not the experimental liquid-phase dipole", "gas-phase experimental dipoles differ from liquid-phase values (cited only for acetonitrile and DMSO where they exist in the workspace)", "no salts, no polarizable model in these runs"]}

(EV / "CFM16_FORCEFIELD_ERROR_DECOMPOSITION.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for r in rows:
    print(f"{r['solvent']:15s} eps_md {r['eps_md_same_run']:7.3f} exp {r['eps_exp']:6.1f} dev {r['deviation_pct']:7.2f}% | mu_md {r['mu_md_rms_D']:5.2f} D g {r['g_K_md']:5.3f} | g_needed {r['g_needed_if_mu_fixed']:6.3f} (x{r['g_needed_over_g_md']:.2f}) | mu_needed {r['mu_needed_D_if_g_fixed']:5.2f} D (x{r['mu_needed_over_mu_md']:.2f})")
print("run-length eps change short->600ps %:", {k: v["eps_change_short_to_600ps_pct"] for k, v in run_length.items()})
print("seed sampling:", sampling)
for r in rows:
    if "dipole_sensitivity" in r: print(r["solvent"], json.dumps(r["dipole_sensitivity"]))
