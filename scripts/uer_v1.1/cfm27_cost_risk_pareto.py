#!/usr/bin/env python3
"""CFM27 - cost / residual-risk Pareto for the UER v1.1 CONFIRMATION phase.

Everything on the cost axis is taken from the real session ledger
(08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json: 251 sacct rows, 310.57 core-h).
Nothing here is a new calculation. The risk axis is an ORDINAL, analyst-assigned
coverage of the open residual risks that a decisive test would retire; it is NOT a
probability and NOT a measured error bar. The script writes:
  08_evidence/07_分子间相互作用/CFM27_COST_RISK_PARETO.json
  05_code/electrolyte-solvent-multiscale/docs/CFM27_COST_BY_WORK_PACKAGE.csv
  05_code/electrolyte-solvent-multiscale/docs/CFM27_COST_RISK_OPTIONS.csv
"""
from __future__ import annotations
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"

# ---------------------------------------------------------------------------
# 1. Real cost accounting from the ledger
# ---------------------------------------------------------------------------
ledger = json.loads((EV / "U11_EXP18_COST_LEDGER.json").read_text(encoding="utf-8"))
jobs = ledger["jobs"]
total_core_h = float(ledger["total_core_hours_this_session"])
assert abs(sum(j["core_hours"] for j in jobs) - total_core_h) < 0.02, "ledger sum mismatch"

by_wp = defaultdict(lambda: {"n_jobs": 0, "core_h": 0.0, "states": set(), "jobs": []})
for j in jobs:
    m = re.match(r"(cfm\d+)", j["name"])
    wp = m.group(1).upper() if m else "PRE_CFM"
    a = by_wp[wp]
    a["n_jobs"] += 1
    a["core_h"] += float(j["core_hours"])
    a["states"].add(j["state"])
    a["jobs"].append(j)

cfm_keys = sorted(k for k in by_wp if k != "PRE_CFM")
cfm_core_h = sum(by_wp[k]["core_h"] for k in cfm_keys)
pre_cfm_core_h = by_wp["PRE_CFM"]["core_h"]
cfm_n = sum(by_wp[k]["n_jobs"] for k in cfm_keys)

# Wasted = cancelled / failed jobs inside the CFM phase (opt that timed out at the
# frequency stage is NOT counted as waste: its converged geometry was used).
def is_waste(j):
    s = j["state"]
    if s in ("COMPLETED", "CANCELLED_TIMEOUT_AT_FREQ"):
        return False
    return s.startswith("CANCELLED") or s.startswith("FAILED")

waste_jobs = [j for j in jobs if j["name"].startswith("cfm") and is_waste(j)]
waste_core_h = sum(float(j["core_hours"]) for j in waste_jobs)

# Outcome per work package (facts already recorded in docs/CFM_STATUS_20261222_WAVE1.md,
# docs/CFM26_STATE_IDENTITY_ABSTENTION.md, docs/CFM03_11_CN2_REDUCED_AND_CONFORMER.md).
OUTCOMES = {
    "CFM03": ("n=2 CN=2 monodentate reduced state: Opt converged to CN=2 (37 cycles, E=-625.091210 Eh). Standard NumFreq 5281710 gave 2 soft imaginary modes (-43.90, -30.86 cm-1) and the state was first recorded as NOT_ACCEPTED_SADDLE_POINT; "
              "TIGHT NumFreq 5285862 (VeryTightSCF TightSCF SlowConv DefGrid3, 04:05:31, 16.3678 core-h) at the SAME geometry gives 0 imaginary modes (lowest real 15.06, 27.07, 52.52, 60.78, 67.20 cm-1), ZPE 0.28311154 Eh, H -624.78816945 Eh, G -624.85506173 Eh -> the two 'imaginary' modes were NUMERICAL NOISE. "
              "The saddle-point label is WITHDRAWN: the n=2 CN=2 reduced state is a frequency-verified local minimum (EA13 frequency gate passed) and its adiabatic electronic EA +1.3221 eV now rests on a verified minimum. ZPE-corrected adiabatic EA remains NOT_ESTIMABLE (no cation frequency). "
              "Real-space density at the minimum (cube job 5292367, plain SP at the final optimized geometry): spin integral 0.999529, Voronoi Li 0.656258, rms 2.464542 A, <=2A 0.434243, >4A 0.050176, Mulliken Li 1.027785 / Loewdin Li 0.912410 -> LI_CENTERED_COMPACT; Delta-rho NOT_ESTIMABLE (no same-geometry cation cube). "
              "Geometry-provenance guard: an earlier density job (5292168) ran at the Opt job's INPUT geometry (up to 1.276 A from the minimum) and reproduced the input-geometry population block (Loewdin 0.7563) - kept for provenance only, not used for the minimum.",
              "withdrew a false negative: standard-grid finite differences had produced a spurious saddle"),
"CFM04": ("Real-space spin density from converged gbw cubes (r2SCAN-3c/SMD): n=2 CN=4 vertical is DIFFUSE "
              "(Voronoi Li 0.0207, rms 3.636 A, 6.4% within 2 A, 28.5% beyond 4 A) despite Mulliken Li 1.199; "
              "n=2 CN=3 vertical intermediate (0.299 / 2.843 A); n=1 CN=2 compact (0.7686 / 2.402 A).",
              "reversed the atomic-population reading of CN=4 vertical"),
    "CFM05": ("Same-geometry electron density difference: n=2 states conserve electron number (integral 0.99965-0.99974); "
              "100^3 vs 150^3 grid convergence (spin integral diff 1.3e-4, VorLi diff 1e-4, rms diff 0.000 A); "
              "n=1 Delta-rho NOT_ESTIMABLE (cation/radical cube origins differ by 0.034 Bohr; earlier 1.0235 retracted).",
              "validated n=2 Delta-rho; retracted an invalid n=1 number"),
    "CFM06": ("SOMO spatial metrics for 4 states: n=1 compact (Li 0.698, rms 2.14 A); all three n=2 SOMOs diffuse "
              "(Li 0.039-0.043, rms 3.37-3.86 A); CN=4 relaxed net spin compact (Li 0.830) while its SOMO is not -> "
              "single SOMO is not a sufficient localization criterion (beta spin polarization).",
              "showed SOMO alone is not sufficient"),
    "CFM07": ("Partition robustness and localization cross-validation: CN=4 vertical Voronoi Li 0.021 vs covalent-basin 0.017, "
              "87.5% of spin outside all atomic covalent basins; n=1 0.769 vs 0.242 -> quantitative shares are partition dependent, "
              "the qualitative ordering is robust. Threshold sensitivity reported.",
              "bounded partition dependence"),
    "CFM09": ("n=3 [Li(DME)3]+: cation Opt A 5285814 (2bi+1mono initial) converged 27 cycles to CN=5 (two bidentate DME Li-O 2.021-2.090 A + one monodentate DME O 2.051 A, other O 4.495 A), E=-933.886472525 Eh; "
              "B 5285815 (3bi initial) converged 17 cycles to CN=6 (three bidentate DME, six O 2.122-2.150 A), E=-933.894139419 Eh, lower than A by 0.2086 eV (electronic energy). "
              "Radical vertical SP COMPLETED: A 5287844 E=-933.885679808 Eh, EA_vert=-0.0216 eV, S2=0.75038, Mulliken Li spin 1.6015, Loewdin Li 0.5172 (solvent 0.4828); "
              "B 5287845 E=-933.886939950 Eh, EA_vert=-0.1959 eV, S2=0.750385, Mulliken Li 1.8258, Loewdin Li 0.4810 (solvent 0.5190). "
              "STAB: B 5288053 COMPLETED normally, lowest stability eigenvalue +3.379e-2 (wavefunction stable); A 5288052 FAILED numerically in STAB Davidson diagonalization (error code -5 at iteration 0, aborted in LEANSCF) despite sacct COMPLETED -> no stability result for A. "
              "A radical Opt (5288516, 03:35:00, 14.3333 core-h) converged in 66 cycles to E=-933.903919323742 Eh and EJECTED the monodentate DME: final CN=4 (two bidentate DME, Li-O 2.084/2.055/2.097/2.058 A), third DME O at 5.032/5.717 A -> [Li(DME)2]* + free DME; electronic adiabatic (dissociative) EA +0.4748 eV vs the CN=5 cation (vertical -0.0216 eV; relaxation gain 0.4964 eV); referenced to the lowest-energy cation found (CN=6, 0.2086 eV below CN=5) the same dissociated candidate has EA +0.2661 eV (RCI02 unified reference). Its analytical AnFreq CRASHED: ORCA error termination in SCF RESPONSE at CPSCF iteration 13 (rank 2 signal 11, Segmentation fault); sacct misreports COMPLETED exit 0:0. Opt result valid, frequency NOT verified for the 49-atom structure (the [Li(DME)2]* fragment Li-O 2.055-2.097 A matches the frequency-verified n=2 CN=4 radical). Real-space spin density at the A relaxed geometry (job 5298168, 00:03:57, 0.2633 core-h, 100^3): spin integral 1.000444, Voronoi Li 0.373626, rms 2.866879 A, <=2A 0.278975, >4A 0.104915, Mulliken Li 1.12045 / Loewdin Li 0.829337 -> LI_CENTERED_COMPACT, essentially identical to the frequency-verified n=2 CN=4 relaxed radical (VorLi 0.3851, rms 2.842 A, Loewdin 0.8297) -> confirms the DME-ejected state is [Li(DME)2]* (CN=4) + free DME. "
              "B radical Opt (5292593, 02:21:10, 9.4111 core-h) converged in 17 cycles to E=-933.887830715362 Eh, retains CN=6 (three bidentate DME, Li-O 2.109-2.134 A); its analytical AnFreq COMPLETED NORMALLY: 141 vibrational modes, 0 imaginary (lowest real 19.29, 35.13, 44.49, 47.42, 57.02 cm-1), ZPE 0.42248521 Eh, H -933.43668991 Eh, G -933.51959201 Eh, S2=0.750413 -> FREQUENCY-VERIFIED MINIMUM; electronic adiabatic EA -0.1717 eV (vertical -0.1959 eV). "
              "A-derived radical (after DME loss, CN=4) is 0.4378 eV lower in electronic energy than the B-derived CN=6 radical; unified reference to the CN=6 cation: A dissociated +0.2661 eV, B retained -0.1717 eV. A is the lowest electronic-energy radical candidate found; it is NOT a confirmed preferred reaction pathway because A's frequency is unverified (AnFreq crashed), A's STAB failed numerically, and the separated-fragment/free-DME limit was not computed. ZPE-corrected EA NOT_ESTIMABLE (cation frequencies missing). PROVISIONAL: vertical attachment is unfavorable (negative EA) and Loewdin spin is NOT Li-dominated (<0.52) while Mulliken Li >1.6 -> strong scheme disagreement, likely diffuse/solvent-centred attachment.",
              "cation coordination minima CN=5/CN=6 found; radical vertical EA negative and Loewdin Li share ~0.48-0.52 (provisional SP-only); STAB/relaxation/frequency pending"),
    "CFM10": ("n=2 ethylene-carbonate control [Li(EC)2]+: trans cation Opt 5285919 converged 9 cycles to CN=2 (Li-O 1.857/1.831 A, O-Li-O 179.5 deg, E=-692.205416 Eh); cis cation Opt 5286227 converged 61 cycles to CN=2 (Li-O 1.860/1.861 A, O-Li-O 144.6 deg, E=-692.206408 Eh), lower than trans by 0.0270 eV; "
              "radical vertical SP COMPLETED: trans 5286237 E=-692.239937 Eh, EA_vert=+0.9394 eV, S2=0.750419, Mulliken Li 1.0484, Loewdin Li 0.8359 (solvent 0.1641); cis 5287849 E=-692.245548 Eh, EA_vert=+1.0651 eV, S2=0.750234, Mulliken Li 1.0685, Loewdin Li 0.9055 (solvent 0.0945). "
              "STAB COMPLETED normally for both: cis 5288054 lowest stability eigenvalue +1.204e-2 (stable), trans 5288155 +9.143e-3 (stable). "
              "Radical Opt AnFreq COMPLETED and frequency-verified as true minima (0 imaginary modes): trans 5288241 E=-692.267320802 Eh, 51 cycles, S2=0.753746, 57 modes, lowest real 5.42 cm-1, ZPE 0.14932011 Eh, electronic adiabatic EA=+1.6845 eV (gain +0.7451 eV), final CN=2 (Li-O 1.735/1.881 A); "
              "cis 5288244 E=-692.253687811 Eh, 28 cycles, S2=0.750139, 57 modes, lowest real 28.87 cm-1, ZPE 0.15228078 Eh, electronic adiabatic EA=+1.2866 eV (gain +0.2215 eV), final CN=2 (Li-O 1.926/1.939 A). Relaxed radical is 0.3710 eV lower for trans than cis. ZPE-corrected EA NOT_ESTIMABLE (cation frequencies missing). "
              "Real-space density of the relaxed minima DONE (plain SP at final geometries, 5293167/5293168): trans-derived radical is LIGAND-CENTRED (Mulliken Li 0.0315, Loewdin Li 0.0329, Voronoi Li 0.0142, rms 3.290 A, <=2A 0.1351, >4A 0.1287) -> NOT_LI_CENTERED; cis-derived radical is LI-CENTRED COMPACT (Mulliken Li 1.0120, Loewdin Li 0.9463, Voronoi Li 0.8018, rms 2.485 A, <=2A 0.4271, >4A 0.0551) but sits 0.3710 eV ABOVE the trans-derived ligand-centred radical. "
              "So the thermodynamically preferred reduced minimum of [Li(EC)2] is NOT Li-centred; the Li-centred minimum is metastable; the vertical populations (0.836/0.906) were misleading. ZPE-corrected EA NOT_ESTIMABLE (cation frequencies missing).: both EC2 cations bind the electron (positive vertical EA) and Loewdin Li share 0.836 (trans) / 0.906 (cis) is above the 0.75 default threshold - in contrast to n=2 DME (0.66-0.79) and n=3 DME (~0.5).",
              "in progress: CN=2 cations (cis/trans) + vertical EAs and populations for both; STAB/frequency/relaxation pending -> no final verdict"),
    "CFM08": ("Method/basis matrix (wB97X-D4): def2-TZVP vertical EA -0.0429 eV, VorLi 0.040, rms 3.384 A (diffuse persists); "
              "def2-TZVPD EA +0.8821 eV, VorLi 0.0018, rms 4.474 A; wB97X/TZVP cation re-opt stays CN=4 (max disp 0.062 A) -> "
              "sign reversal attributed to the diffuse basis, not geometry; TZVPD radical STAB numerically divergent -> state ABSTAIN. "
              "STAGE 3 (5293824, 02:32:43, 10.1811 core-h) wB97X-D4/def2-TZVP radical geometry Opt for CN=4: converged in 27 cycles to CN=4 (two bidentate DME retained, Li-O elongated to 2.096/2.096/2.188/2.211 A), E=-625.745371643794 Eh, S2=0.750131; electronic adiabatic EA +0.6015 eV (vs vertical -0.0408 eV; relaxation gain +0.6423 eV), close to the r2SCAN-3c/SMD adiabatic EA +0.6248 eV although the vertical EAs differ by 0.338 eV in sign. "
              "Atomic populations at the relaxed wB97X geometry: Mulliken Li 1.096, Loewdin Li 0.889 (vertical wB97X Loewdin Li only 0.542). REAL-SPACE spin density at the wB97X relaxed geometry (job 5298169, 00:08:08, 0.5422 core-h, 120^3): spin integral 0.999620, Voronoi Li 0.500826, rms 2.660124 A, <=2A 0.326634, >4A 0.063300, Mulliken Li 1.096345 / Loewdin Li 0.888602 -> LI_CENTERED_COMPACT (vs vertical wB97X VorLi 0.042, rms 3.375 A). Same picture as r2SCAN: vertical diffuse -> relaxed compact Li-centred. FREQUENCY VERIFICATION at wB97X-D4/def2-TZVP (job 5298796, 01:08:31, 4.5678 core-h, TERMINATED NORMALLY): analytical AnFreq at this geometry gives 93 vibrational modes, 0 imaginary (lowest real 36.17, 41.34, 48.75, 73.39, 89.52, 101.60 cm-1), ZPE 0.29017932 Eh, H -625.43615608 Eh, G -625.49966056 Eh -> FREQUENCY-VERIFIED LOCAL MINIMUM at wB97X-D4/def2-TZVP/SMD. ZPE-corrected EA at wB97X/TZVP: +0.6161 eV = EA_elec 0.6015 + (ZPE_cat - ZPE_rad) 0.0146 eV (RCI01 sign correction; earlier +0.5869 eV was wrong). Cation AnFreq 5301372, 00:37:23, 2.4922 core-h: 93 modes, 0 imaginary, lowest real 36.16 cm-1, ZPE 0.29071485 Eh; radical ZPE 0.29017932 Eh; H-based EA = H_cat - H_rad = 0.6125 eV; G-based 0.6394 eV. r2SCAN ZPE-corrected EA remains NOT_ESTIMABLE.",
              "found basis-dependent vertical EA sign, but adiabatic EA agrees (+0.60 vs +0.62 eV); wB97X relaxed CN=4 obtained (frequency pending); 1 state ABSTAIN"),
}
ZERO_COMPUTE = {
    "CFM07": "Partition robustness and localization cross-validation (from existing cubes, 0 new jobs): CN=4 vertical Voronoi Li 0.021 vs covalent-basin 0.017; 87.5% of spin outside all atomic covalent basins; n=1 0.769 vs 0.242 -> quantitative shares are partition dependent, qualitative ordering robust.",
    "CFM11": "Conformational competition (reuses existing cation/radical energies): vertical EA CN2 0.8056 > CN3 0.8150 >> CN4 0.2968; adiabatic CN2 1.3221 (saddle) > CN3 1.0202 > CN4 0.6248; reduction shrinks the CN4 advantage from 0.5406 to 0.1452 eV over CN3.",
    "CFM15": "Pure-liquid MD convergence from existing runs: DMSO 5 seeds epsilon 32.52-60.59 (mean 44.49, sd 10.82) vs block SE 0.17-0.81 -> NOT_CONVERGED; fixed-charge epsilon systematically low.",
    "CFM17": "Mixture dipole fluctuation decomposition of existing 80 ps runs: cross term fraction 0.038-0.371, AA cross term can be negative; descriptive only, no error bars.",
    "CFM19": "Excess molar volume availability: designated DOI absent from local ThermoML archive; related records have numeric arrays stripped -> V^E NOT_ESTIMABLE.",
    "CFM21": "L0 strong baseline on 100-system frozen panel: Ridge LOO-family R2 -1.745, LOO-DOI -2.643; ExtraTrees +0.329 / +0.347; linear L0 fails under grouped transfer, tree ensembles stay positive -> L0 cross-family insufficient.",
    "CFM22": "L1 family dependence: real pairwise features (16 non-formamide / 5 formamide dimers) show larger formamide dE and synergy proxy; historical n=9 table absent -> Delta-R2 NOT_ESTIMABLE.",
    "CFM26": "State-identity decision table: 13 states -> ACCEPT 4 (all n=1 relaxed), ESCALATE 7 (all n=2), ABSTAIN 2.",
    "CFM28": "MPIST sufficiency: NOT_IDENTIFIABLE (no information set certified sufficient).",
    "CFM29": "Counterexamples to monotone 'higher level is better': more negative energy at a saddle; Mulliken vs real-space opposite; single-seed epsilon near experiment != convergence.",
}

wp_rows = []
for wp in cfm_keys + sorted(ZERO_COMPUTE):
    if wp in by_wp:
        a = by_wp[wp]
        outcome, impact = OUTCOMES.get(wp, ("see docs/CFM_STATUS_20261222_WAVE1.md", ""))
        wp_rows.append({"wp": wp, "core_h": round(a["core_h"], 4), "n_jobs": a["n_jobs"],
                        "n_completed": sum(1 for j in a["jobs"] if j["state"] == "COMPLETED"),
                        "n_failed_or_cancelled": sum(1 for j in a["jobs"] if is_waste(j)),
                        "outcome": outcome, "verdict_impact": impact})
    else:
        wp_rows.append({"wp": wp, "core_h": 0.0, "n_jobs": 0, "n_completed": 0, "n_failed_or_cancelled": 0,
                        "outcome": ZERO_COMPUTE[wp], "verdict_impact": "zero new ORCA core-hours (reuses existing outputs/data)"})
wp_rows.sort(key=lambda r: (-r["core_h"], r["wp"]))

# ---------------------------------------------------------------------------
# 2. Open residual risks (status as of this checkpoint; each is traceable to a doc)
# ---------------------------------------------------------------------------
risks = [
    {"id": "K1", "risk": "n=2 CN=2 relaxed state: two very soft imaginary modes (-43.90/-30.86 cm-1) may be numerical noise rather than a true saddle.",
     "current_status": "RESOLVED: tight NumFreq 5285862 (VeryTightSCF TightSCF SlowConv DefGrid3, 16.3678 core-h, 192 displacements) gave 0 imaginary modes (lowest real 15.06, 27.07, 52.52, 60.78, 67.20 cm-1) -> the saddle-point label from the standard-grid NumFreq is WITHDRAWN; n=2 CN=2 relaxed is a frequency-verified local minimum (softest mode 15.06 cm-1; nearby lower minima separated by a soft mode not excluded)",
     "decisive_test": "tight NumFreq (TightSCF VeryTightSCF SlowConv DefGrid3) on the same geometry"},
    {"id": "K2", "risk": "def2-TZVPD radical state: STAB numerically divergent; vertical EA sign flips with basis (+0.297 r2SCAN / -0.043 TZVP / +0.882 TZVPD).",
     "current_status": "ABSTAIN", "decisive_test": "numerically stable STAB / frequency at TZVPD or larger; not currently attempted"},
    {"id": "K3", "risk": "No n=2 state meets ACCEPT: all 7 n=2 states ESCALATE; a Li-localized minimum at a higher level of theory is neither found nor excluded.",
     "current_status": "PARTIALLY ADDRESSED: the 13-state table (after the CFM03 correction) is ACCEPT 5 / ESCALATE 7 / ABSTAIN 1 - n=2 CN=2 relaxed is now ACCEPT (tight NumFreq 0 imaginary + real-space LI_CENTERED_COMPACT). The 7 ESCALATE are CN=3/CN=4 vertical and relaxed r2SCAN states, CN=2 vertical, and the wB97X/TZVP CN=3/CN=4 vertical states. Supplementary (not folded into the 13-state table): the wB97X-D4/def2-TZVP CN=4 relaxed radical is a frequency-verified minimum (93 modes, 0 imaginary, lowest real 36.17 cm-1), LI_CENTERED_COMPACT in real space (VorLi 0.501, rms 2.660 A), electronic adiabatic EA +0.6015 eV.", "decisive_test": "for the remaining ESCALATE states: numerically stable STAB/frequency at wB97X/TZVP or higher for CN=3 vertical; real-space density at the relaxed wB97X CN=3 geometry"},
    {"id": "K4", "risk": "Quantitative spin shares are partition dependent (Voronoi vs covalent basins); SOMO vs net spin disagree in CN=4 relaxed; Hirshfeld/stockholder and natural-difference-orbital decomposition.",
     "current_status": "PARTIALLY RESOLVED (RCI15): Hirshfeld Li spin 0.2736 (CN=4 vertical) vs 0.6274 (CN=4 relaxed) with total spin 0.9997 -> third partition confirms vertical non-Li-localized and relaxation increases Li spin; hierarchy Mulliken > Hirshfeld/Loewdin > Voronoi preserved. NDO still not done (needs wavefunction-level analysis).", "decisive_test": "natural difference orbital decomposition on gbw; Hirshfeld for n=1/CN=2/CN=3/EC2 states"},
    {"id": "K5", "risk": "L1 incremental value over L0: historical n=9 table was thought absent; RCI06 recovered it (U11_C10_SYNERGY_VS_NONIDEALITY.csv) and reproduced LOO delta-R2 +0.4852, but the 9 pairs share 7 solvents (2 components).",
     "current_status": "RECOVERED / EXPLORATORY_ONLY: LOO L0 R2 0.2107 -> L0+|DE_ex| 0.6959; leave-one-solvent-out delta R2 +0.4048; drop-one-solvent LOO delta range -0.192 to +0.864; bootstrap 95% CI [-0.126, 0.901] contains 0 -> reproducible but NOT source-independent", "decisive_test": "more binary pairs that do not share solvents/components, with |DE_ex| computed the same way"},
    {"id": "K6", "risk": "L0 dielectric baseline: pure-liquid CFM21 used dominant-DOI grouping that leaks for 43/100 multi-DOI molecules; on design06 mixture panel the L0 baseline (RCI10) reaches R2 0.31-0.49 (linear on endpoints/extended) and underpredicts the BR02 strong non-ideal system (4.38-5.66 vs 11.57).",
     "current_status": "L0 insufficient / mixed: BR02 independent dataset RECOVERED (RCI05: 33 eps + 11 V^E points, retrospective single system); CFM21 pure-liquid dominant-DOI LODO is leaky (RCI09: 7 DOI-graph components; Ridge LOCO R2 -2.97, ExtraTrees +0.194); design06 mixture L0 baseline RCI10 R2 0.31-0.49; BR02 external underprediction -5.9 to -7.2", "decisive_test": "prospective multi-DOI candidate datasets (E01 other 5 still not acquired) and solvent-disjoint transfer"},
    {"id": "K7", "risk": "Pure-liquid MD dielectric response not converged: DMSO 5 seeds epsilon 32.52-60.59 (mean 44.49, sd 10.82) vs block SE 0.17-0.81.",
     "current_status": "NOT_CONVERGED; CFM16 (zero new MD) one-factor decomposition: the 600 ps bias vs experiment corresponds to g_needed/g_MD 0.94-2.65 OR mu_needed/mu_MD 0.97-1.63; run-length/seed dispersion is comparable to the bias (DMSO 5-seed sd 24.3% of the mean; 300->600 ps changes epsilon by -16% to +112%) -> the force-field error is NOT_IDENTIFIABLE from existing runs. CFM18 (zero new MD): DMSO-water epsilon(x_A=0.25/0.50/0.75) = 22.99/14.05/19.83 (non-monotonic), AB cross-term share 0.371/0.273/0.038, corr(M_A,M_B) 0.655/0.388/0.053; single 80 ps runs -> DESCRIPTIVE_ONLY", "decisive_test": "more seeds / longer production (GPU time, not in ORCA core-h ledger); polarizable model to separate missing polarization from dipole/orientation errors"},
    {"id": "K8", "risk": "Excess molar volume V^E was reported not estimable because the designated DOI was absent from the local ThermoML archive.",
     "current_status": "ESTIMABLE_FROM_BR02_ASSETS: RCI05 recovered registered BR02 transcription for DOI 10.18596/jotcsa.1349140 (11 compositions at 293.15 K; Table 4 min -2.99 cm3/mol; density-derived min -4.733; max |diff| 1.801 cm3/mol; single system, data-quality flag)", "decisive_test": "additional independent V^E datasets and resolution of the Table 4 vs density-derived discrepancy"},
]

# ---------------------------------------------------------------------------
# 3. Decision options (cost estimates extrapolated from MEASURED analogues in the ledger)
# ---------------------------------------------------------------------------
options = [
    {"id": "O1", "action": "tight NumFreq for the n=2 CN=2 relaxed state (job 5285862 running, 8 h wall limit; first attempt 5285504 cancelled after 8/192 displacements)",
     "cost_low": 20.0, "cost_high": 32.0, "cost_unit": "ORCA core-h",
     "basis": "first attempt 5285504 measured 8 displaced gradients in 00:15:59 (~2 min each) -> 192 displacements ~ 6.4 h x 4 cores ~ 25.6 core-h; range 20-32 core-h, ceiling 8 h x 4 cores = 32 core-h; standard NumFreq 5281710 cost 7.430 core-h for comparison",
     "addresses": ["K1"], "status": "in flight; 1.0656 core-h of cancelled first attempt booked as waste, 5285862 not yet booked"},
    {"id": "O2", "action": "wB97X-D4/def2-TZVP radical geometry re-optimization + NumFreq/STAB for n=2 CN=4 vertical and CN=3",
     "cost_low": 40.0, "cost_high": 52.0, "cost_unit": "ORCA core-h",
     "basis": "measured wB97X/TZVP cation re-opt 2.708 core-h / 9 cycles = 0.30 core-h per cycle; 30-50 cycles -> 9-15 core-h per state; measured high-level DME NumFreq 11.41 core-h -> 20-26 core-h per state, x2 states",
     "addresses": ["K3"], "status": "not started"},
    {"id": "O3", "action": "Hirshfeld/stockholder partition + natural-difference-orbital decomposition from existing cubes/gbw",
     "cost_low": 0.0, "cost_high": 0.0, "cost_unit": "ORCA core-h (analysis time only)",
     "basis": "reuses converged gbw and cubes already on disk; ORCA 7.0.0 orca_2mkl/orca_plot present",
     "addresses": ["K4"], "status": "not started; zero marginal ORCA core-h"},
    {"id": "O4", "action": "extend L1 pairwise dE to 16 additional real pairs",
     "cost_low": 70.0, "cost_high": 70.0, "cost_unit": "ORCA core-h",
     "basis": "measured mean dimer r2SCAN-3c Opt 1.466 core-h x 3 dimers per pair (AB+AA+BB) = 4.4 core-h per pair; 16 pairs",
     "addresses": ["K5"], "status": "not started"},
    {"id": "O7", "action": "numerically stabilized STAB for the def2-TZVPD radical state (re-converge wavefunction, alternative SCF strategy, or larger basis)",
     "cost_low": 1.0, "cost_high": 4.0, "cost_unit": "ORCA core-h",
     "basis": "three prior TZVPD STAB attempts consumed 0.988 + 0.012 + 0.798 core-h before cancellation; TZVPD radical SP measured 3.147 core-h; allows 1-3 further attempts",
     "addresses": ["K2"], "status": "previously failed 3 times (SCF struggle, then Davidson divergence); not scheduled"},
    {"id": "O5", "action": "recover independent experimental dielectric / excess-volume data through legitimate channels (CFM20)",
     "cost_low": 0.0, "cost_high": 0.0, "cost_unit": "ORCA core-h (external access risk)",
     "basis": "no new calculation; blocked by data availability so far",
     "addresses": ["K6", "K8"], "status": "BR02 already registered and recovered by RCI05 (33 eps + 11 V^E points, retrospective single system); other E01 candidates not acquired"},
    {"id": "O6", "action": "longer / more-seed pure-liquid MD (e.g. 6 seeds x 3 ns instead of 5 x 0.6 ns + 1 x 1.2 ns)",
     "cost_low": 0.0, "cost_high": 0.0, "cost_unit": "GPU-hours (not in ORCA core-h ledger)",
     "basis": "measured timing_s prod 1834.4 s per 600 ps seed (DMSO seed1); 18 ns ~ 30.6 GPU-hours",
     "addresses": ["K7"], "status": "not started; different resource pool"},
]

# Portfolios on the ORCA core-h axis (zero-cost O3 always included; O5/O6 are off-axis resources)
portfolios = [
    {"id": "P0", "members": ["O3"], "cost_low": 0.0, "cost_high": 0.0, "risks": ["K4"]},
    {"id": "P1", "members": ["O3", "O7"], "cost_low": 1.0, "cost_high": 4.0, "risks": ["K4", "K2"]},
    {"id": "P2", "members": ["O3", "O7", "O1"], "cost_low": 21.0, "cost_high": 36.0, "risks": ["K4", "K2", "K1"]},
    {"id": "P3", "members": ["O3", "O7", "O1", "O2"], "cost_low": 61.0, "cost_high": 88.0, "risks": ["K4", "K2", "K1", "K3"]},
    {"id": "P4", "members": ["O3", "O7", "O1", "O2", "O4"], "cost_low": 131.0, "cost_high": 158.0, "risks": ["K4", "K2", "K1", "K3", "K5"]},
]
for p in portfolios:
    p["n_risks_addressed"] = len(p["risks"])
    p["core_h_per_risk_addressed"] = None if not p["risks"] else round(((p["cost_low"] + p["cost_high"]) / 2) / len(p["risks"]), 2)

SUCCESS_OUTLOOK = {"O1": "high (standard NumFreq completed; tight settings are a numerical check)",
                   "O2": "medium (wB97X cation re-opt converged in 9 cycles; radical SCF at TZVPD was ill-conditioned)",
                   "O3": "high (reuses converged cubes/gbw; analysis only)",
                   "O4": "high (routine dimer optimizations)",
                   "O5": "low so far (no data recovered through legitimate channels)",
                   "O6": "medium (convergence not guaranteed by longer runs)",
                   "O7": "low-medium (3 prior failures: SCF struggle, then Davidson divergence)"}
for _o in options:
    _o["success_outlook_ordinal"] = SUCCESS_OUTLOOK[_o["id"]]

# Non-dominance check: lower cost and at least as many risks addressed, strictly better on one.
for p in portfolios:
    dominated = False
    for q in portfolios:
        if q is p:
            continue
        if (q["cost_high"] <= p["cost_low"] and q["n_risks_addressed"] >= p["n_risks_addressed"]
                and (q["cost_high"] < p["cost_low"] or q["n_risks_addressed"] > p["n_risks_addressed"])):
            dominated = True
    p["pareto_non_dominated"] = not dominated
    # add the risks not covered
    p["risks_not_addressed"] = [r["id"] for r in risks if r["id"] not in p["risks"]]

out = {
    "schema": "uer.u11_cfm27_cost_risk_pareto/1.0",
    "date": "2026-12-22",
    "source_ledger": "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json",
    "ledger_snapshot": {"total_core_h": total_core_h, "n_jobs": len(jobs),
                        "pre_cfm_core_h": round(pre_cfm_core_h, 2), "cfm_phase_core_h": round(cfm_core_h, 2),
                        "cfm_phase_jobs": cfm_n, "cfm_share_of_session": round(cfm_core_h / total_core_h, 4),
                        "cfm_waste_core_h": round(waste_core_h, 4),
                        "cfm_waste_share": round(waste_core_h / cfm_core_h, 4),
                        "cfm_waste_jobs": [{"job_id": j["job_id"], "name": j["name"], "state": j["state"], "core_hours": j["core_hours"]} for j in waste_jobs],
                        "not_yet_counted": ["5285862 cfm03_cn2_numfreq_tight RUNNING (tight NumFreq, 8 h wall limit)", "5285814 cfm09_dme3_2bi1mono_cation_opt RUNNING", "5285815 cfm09_dme3_3bi_cation_opt RUNNING"]},
    "cost_by_work_package": wp_rows,
    "not_started_or_partial_wps_as_of_this_checkpoint": ["CFM13", "CFM14"],
    "not_started_note": "CFM13/CFM14 are BLOCKED_INPUT (no validated ion force-field parameters/topology in workspace). CFM20 BR02 independent data were already registered and are recovered by RCI05 (33 eps + 11 V^E points; retrospective); the other 5 E01 candidates are not acquired. CFM19 V^E is ESTIMABLE from BR02 assets.",
    "retrospective_verdict_value": [
        {"work": "CFM04+05+06+07", "core_h": round(by_wp["CFM04"]["core_h"] + by_wp["CFM05"]["core_h"] + by_wp["CFM06"]["core_h"], 2),
         "bought": "real-space spin density overturned the Mulliken 'Li-localized' reading of CN=4 vertical; retracted an invalid n=1 Delta-rho; showed SOMO alone is not sufficient"},
        {"work": "CFM03", "core_h": round(by_wp["CFM03"]["core_h"], 2),
         "bought": "NumFreq + displaced re-optimization demoted the n=2 CN=2 relaxed state to saddle; flagged adiabatic EA as saddle value (tight check pending); includes 1.0656 core-h of cancelled first tight attempt 5285504"},
        {"work": "CFM08", "core_h": round(by_wp["CFM08"]["core_h"], 2),
         "bought": "found basis-dependent sign of vertical EA; attributed to diffuse basis not geometry; one state ABSTAIN; wB97X/TZVP relaxed CN=4 adiabatic EA +0.6015 eV (close to r2SCAN +0.6248 eV)"},
        {"work": "zero-new-compute analyses (CFM11/15/17/19/21/22/26/28/29)", "core_h": 0.0,
         "bought": "L0 cross-family insufficiency, MD non-convergence, mixture cross-term variability, state decision table ACCEPT 5 / ESCALATE 7 / ABSTAIN 1 (after CFM03 correction); CFM16 force-field error one-factor decomposition (NOT_IDENTIFIABLE); CFM18 composition dependence (DESCRIPTIVE_ONLY)"},
    ],
    "open_residual_risks": risks,
    "options": options,
    "pareto_portfolios_orca_core_h_axis": portfolios,
    "off_axis_resources": ["O5: zero ORCA core-h but blocked by external data availability", "O6: GPU-hours, not comparable with ORCA core-h"],
    "caveats": [
        "Coverage counts each retired risk once and ignores the probability that a test succeeds; the ordinal success outlook per option is reported separately (O7 is cheap but has failed three times, so a low core-hour-per-risk ratio is NOT a recommendation).",
        "Risk coverage is ordinal and analyst-assigned from the decisive-test logic; it is not a probability, not a measured variance reduction, and not a validated decision rule.",
        "Cost figures for future options are extrapolations from measured analogues in the same ledger; they carry the spread of those analogues, not a formal uncertainty.",
        "A single realized campaign cannot measure expected value of information: the retrospective rows list what actually changed a verdict, not what would have happened without the work.",
        "Zero ORCA core-h does not mean zero cost: agent time and wall-clock are not tracked in this ledger; MD uses GPU time outside the ORCA core-h ledger.",
        "Waste is counted as failed/cancelled jobs only; the Opt that timed out at the frequency stage is not waste because its converged geometry was reused.",
        "This is a decision aid for the next confirmation increment, not evidence for or against any physical hypothesis.",
    ],
}
(EV / "CFM27_COST_RISK_PARETO.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

with (DOCS / "CFM27_COST_BY_WORK_PACKAGE.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["wp", "core_h", "n_jobs", "n_completed", "n_failed_or_cancelled", "verdict_impact", "outcome"])
    w.writeheader()
    for r in wp_rows:
        w.writerow(r)
with (DOCS / "CFM27_COST_RISK_OPTIONS.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["option_id", "action", "cost_low_core_h", "cost_high_core_h", "cost_unit", "addresses_risks", "status", "basis"])
    for o in options:
        w.writerow([o["id"], o["action"], o["cost_low"], o["cost_high"], o["cost_unit"], ";".join(o["addresses"]), o["status"], o["basis"]])
    for p in portfolios:
        w.writerow([p["id"], "PORTFOLIO " + "+".join(p["members"]), p["cost_low"], p["cost_high"], "ORCA core-h",
                    ";".join(p["risks"]), "pareto_non_dominated=%s" % p["pareto_non_dominated"], ""])

print("ledger total %.2f core-h / %d jobs; CFM phase %.2f core-h / %d jobs (%.1f%%), waste %.4f core-h (%.1f%%)" % (
    total_core_h, len(jobs), cfm_core_h, cfm_n, 100 * cfm_core_h / total_core_h, waste_core_h, 100 * waste_core_h / cfm_core_h))
for r in wp_rows:
    print("%-6s %8.3f core-h  jobs=%2d  waste=%d" % (r["wp"], r["core_h"], r["n_jobs"], r["n_failed_or_cancelled"]))
for p in portfolios:
    print(p["id"], p["members"], p["cost_low"], p["cost_high"], p["risks"], "non_dominated=", p["pareto_non_dominated"])
