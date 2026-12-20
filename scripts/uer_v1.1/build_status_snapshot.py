#!/usr/bin/env python3
"""U11-H: one machine-readable snapshot of all current UER v1.1 results.

Every number is copied from an evidence JSON file (no recomputation); the
snapshot is a reading aid, the evidence files remain the source of truth.
"""
from __future__ import annotations
import json
from pathlib import Path

WS=Path(__file__).resolve().parents[4]
E=WS/"08_evidence/07_分子间相互作用"

def j(name):
    p=E/name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

def main() -> int:
    syn=j("U11_C09_C10_SYNERGY.json")
    perm=j("U11_C10_PERMUTATION_TEST.json")
    h01=j("U11_H01_INFO_GAIN.json")
    l0=j("U11_EXP01_05_L0_BASELINE.json")
    freq=j("U11_C09_FREQUENCY_VERIFICATION.json")
    ea=j("U11_C07_ELECTRON_AFFINITY.json")
    md=j("U11_D03_DIELECTRIC_SEED_SUMMARY.json")
    _dip_path = WS/"07_runs/07_液相MD/u11_dipole/U11_D04_acetonitrile_dipole_decomp.json"
    dip = json.loads(_dip_path.read_text(encoding="utf-8")) if _dip_path.exists() else None
    bias=j("U11_D03_BIAS_DECOMPOSITION.json")
    cost=j("U11_EXP18_COST_LEDGER.json")
    panel=j("U11_EXP07_PANEL24_DISCOVERY.json")
    e3=j("U11_C09_THREE_BODY_E3.json")

    snap={
      "schema":"uer.u11_status_snapshot/1.0",
      "date":"2026-12-19",
      "U11_C09_dimer_interaction":{
         "level":"r2SCAN-3c / ORCA 7.0.0 / WHU HPC",
         "n_dimer_jobs_completed": syn.get("n_pairs_done") if syn else None,
         "n_dimer_total": syn.get("n_pairs_total") if syn else None,
         "strongest": (min(syn["interaction_energies"], key=lambda r:r["dE_kcal"])["name"] if syn and syn.get("interaction_energies") else None),
         "strongest_dE_kcal": (min(syn["interaction_energies"], key=lambda r:r["dE_kcal"])["dE_kcal"] if syn and syn.get("interaction_energies") else None),
         "n_synergy_pairs_with_dev": h01.get("n_pairs") if h01 else None,
      },
      "U11_C10_exchange_vs_nonideality":{
         "spearman_rho": perm.get("spearman_rho_abs_exchange_vs_dev") if perm else None,
         "p_exact_two_sided": perm.get("p_value_two_sided") if perm else None,
         "n_pairs": perm.get("n_pairs") if perm else None,
         "shared_component_warning": True,
      },
      "H_U11_01_info_gain":{
         "loo_r2_L0": h01.get("loo_r2_L0") if h01 else None,
         "loo_r2_L0_plus_L1": h01.get("loo_r2_L0_plus_L1") if h01 else None,
         "delta_r2": h01.get("incremental_delta_r2") if h01 else None,
         "permutation_p_delta": h01.get("permutation_p_delta") if h01 else None,
         "status": h01.get("status") if h01 else None,
      },
      "L0_baseline_audit":{
         "LOO_R2_absolute_L0c_Ridge": (l0["EXP01"]["loo_r2_absolute_target"] if l0 else None),
         "LOO_R2_relative_target": (l0["EXP01"]["loo_r2_relative_target_absdev_over_eps"] if l0 else None),
         "model_comparison": (l0["EXP02_model_comparison_same_LOO"] if l0 else None),
         "leave_one_solvent_out_mean_r2": (l0["EXP03_leave_one_solvent_out"]["mean_r2"] if l0 else None),
         "family_grouped_mean_r2": (l0["EXP04_family_grouped"]["mean_r2"] if l0 else None),
         "n_pairs": l0.get("n_pairs_L0c") if l0 else None,
      },
      "freq_verification":{
         "n_verified": freq.get("n_verified_minimum") if freq else None,
         "n_not_minimum": freq.get("n_not_minimum") if freq else None,
         "not_minimum": [x["dimer"] for x in (freq.get("not_minimum") or [])] if freq else None,
      },
      "electron_affinity":{
         "level": ea.get("level") if ea else None,
         "results": [{k:r.get(k) for k in ("solvent","status","EA_ev_electronic","EA_ev_with_ZPE","legal_bound_anion")}
                      for r in (ea.get("results") or [])] if ea else None,
         "failed": [x.get("solvent") for x in (ea.get("failed_or_diverged") or [])] if ea else None,
      },
      "MD":{
         "acetonitrile_3seeds": (md["solvents"]["acetonitrile"] if md else None),
         "dipole_decomp": {k:dip.get(k) for k in ("kirkwood_g","kirkwood_g_block_se","cross_over_total","mean_mu2_per_molecule")} if dip else None,
         "bias_decomposition": (bias.get("estimates") if bias else None),
      },
      "cost":{
         "total_core_hours_session": cost.get("total_core_hours_this_session") if cost else None,
         "mean_dimer_opt_core_hours": cost.get("mean_dimer_opt_core_hours") if cost else None,
      },
      "three_body_E3": ([{k:r.get(k) for k in ("composition","system","E3_kcal")} for r in e3["rows"]]
                        if e3 else None),
      "three_body_polarizability": ([{k:r.get(k) for k in ("composition","system","dalpha_iso","dalpha_anisotropy")} for r in json.loads((E/"U11_S12_THREE_BODY_POLARIZABILITY.json").read_text(encoding="utf-8"))["rows"] if r.get("status")=="ok"]
                                   if (E/"U11_S12_THREE_BODY_POLARIZABILITY.json").exists() else None),
      "barrier_summary": (json.loads((E/"U11_S06_SCAN_BARRIER_SUMMARY.json").read_text(encoding="utf-8"))["rows"]
                          if (E/"U11_S06_SCAN_BARRIER_SUMMARY.json").exists() else None),
      "l3_ledger": (json.loads((E/"U11_L3_GK_LEDGER.json").read_text(encoding="utf-8"))["rows"]
                    if (E/"U11_L3_GK_LEDGER.json").exists() else None),
      "panel24": {"n": panel.get("n_pairs") if panel else None,
                  "type": panel.get("panel_type") if panel else None},
      "l3_ledger_600ps": (json.loads((E/"U11_D04_600PS_LEDGER.json").read_text(encoding="utf-8"))["rows"] if (E/"U11_D04_600PS_LEDGER.json").exists() else None),
      "eda_dimers": (json.loads((E/"U11_S10_EDA_DIMERS.json").read_text(encoding="utf-8"))["rows"] if (E/"U11_S10_EDA_DIMERS.json").exists() else None),
      "four_body_pilot": (json.loads((E/"U11_S14_FOUR_BODY_PILOT.json").read_text(encoding="utf-8")) if (E/"U11_S14_FOUR_BODY_PILOT.json").exists() else None),
      "truncation_pilot": (json.loads((E/"U11_S14_S15_TRUNCATION.json").read_text(encoding="utf-8")) if (E/"U11_S14_S15_TRUNCATION.json").exists() else None),
      "s17_s20_ledger": (json.loads((E/"U11_S17_S20_LEDGER.json").read_text(encoding="utf-8"))["rows"] if (E/"U11_S17_S20_LEDGER.json").exists() else None),
      "tau_analysis": (json.loads((E/"U11_S21_TAU_VS_COLL.json").read_text(encoding="utf-8")) if (E/"U11_S21_TAU_VS_COLL.json").exists() else None),
      "hbond_lifetime": ({d.name.replace("U11_S21_","").replace("_hbond.json",""): {k: json.loads(d.read_text(encoding="utf-8")).get(k) for k in ("mean_hbonds_per_molecule","mean_continuous_lifetime_ps","median_continuous_lifetime_ps")}
                              for d in sorted((WS/"07_runs/07_液相MD/u11_dipole").glob("U11_S21_*_hbond.json"))}),
      "open":[
         "independent experimental data not acquired (L4 NOT_TESTED)",
         "no frozen confirmation panel yet (24-pair discovery panel only)",
         "DEC high-level Opt+AnFreq still not submitted (16-core slot)",
         "MD dielectric not converged; fixed-charge model poor for H-bond donors",
         "only 4 systems for E3-vs-dev and barrier analyses; n=4 descriptive",
         "mixture MD pilots single 80 ps runs, eps far below experiment",
      ]
    }
    (E/"U11_STATUS_SNAPSHOT.json").write_text(json.dumps(snap,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(snap,indent=2,ensure_ascii=False)[:3000])
    return 0

if __name__=="__main__":
    raise SystemExit(main())
