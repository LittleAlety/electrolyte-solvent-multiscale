# -*- coding: utf-8 -*-
"""C02 Same-geometry energy cycle for four wB97X-D4/def2-TZVP/SMD reduced states.

For each state with cation reference geometry Rc and neutral-radical geometry Rr:
    EA_vert = E+(Rc) - E0(Rc)        (vertical attachment at the cation geometry)
    EA_ad   = E+(Rc) - E0(Rr)        (adiabatic attachment, cation minimum to radical minimum)
    lambda0 = E0(Rc) - E0(Rr)        (neutral reorganisation energy)
    lambda+ = E+(Rr) - E+(Rc)        (cation reorganisation energy)
    closure: EA_ad = EA_vert + lambda0   and   EA_ad = (E+(Rr) - E0(Rr)) - lambda+

All four energies per state come from the AO-density SP jobs already booked in v1.1 (RCI15 NDO extensions 5-8).
Zero new compute. Outputs outputs/uer_v1_2/q2/C02_FOUR_POINT_CYCLE.json and .csv
"""
from __future__ import annotations
import csv, io, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
EV = WS / "08_evidence/07_分子间相互作用"
OUT = ROOT / "outputs/uer_v1_2/q2"
OUT.mkdir(parents=True, exist_ok=True)
HA_EV = 27.211386245988

ec_rel = json.loads((EV / "RCI15_NDO_EC2_WB97X.json").read_text(encoding="utf-8"))
ec_v = json.loads((EV / "RCI15_NDO_EC2_WB97X_VERTICAL.json").read_text(encoding="utf-8"))
dme4 = json.loads((EV / "RCI15_NDO_DME_WB97X.json").read_text(encoding="utf-8"))
dme3 = json.loads((EV / "RCI15_NDO_DME_CN3_WB97X.json").read_text(encoding="utf-8"))

# (state, relaxed_json, relaxed_key, vertical_json, vertical_key, reported electronic EA_ad ref, reported EA_ZPE ref, reference note)
S = [
 ("EC2_trans", ec_rel, "trans_relaxed_wb97x", ec_v, "trans_vertical_wb97x", 1.7600, 1.8427, "RCI13_EC2_WB97X_EA.json: both trans radical and trans cation are frequency-verified minima"),
 ("EC2_cis", ec_rel, "cis_relaxed_wb97x", ec_v, "cis_vertical_wb97x", 1.3237, 1.3296, "RCI13 cis: radical is a frequency-verified minimum; cation is a very flat stationary point (saddle region, no frequency-verified minimum); EA_ZPE range 1.329-1.336 eV, value shown = stationary point 3"),
 ("DME_n2_CN4", dme4, "dme_n2_cn4_relaxed_wb97x", dme4, "dme_n2_cn4_vertical_wb97x", 0.6015, 0.6161, "RCI14 unified thermochemistry; radical at the cation geometry lies ABOVE the cation (vertical attachment marginally unbound)"),
 ("DME_n2_CN3", dme3, "dme_n2_cn3_relaxed_wb97x", dme3, "dme_n2_cn3_vertical_wb97x", 0.9489, 0.9789, "RCI14 CN=3 cation frequency-verified minimum after follow-up"),
]
rows = []
for name, rj, rk, vj, vk, ea_ref, eazpe_ref, note in S:
    r = rj["states"][rk]; v = vj["states"][vk]
    E0_Rr = r["radical_job"]["E_Eh"]; Eplus_Rr = r["cation_job"]["E_Eh"]
    E0_Rc = v["radical_job"]["E_Eh"]; Eplus_Rc = v["cation_job"]["E_Eh"]
    assert r["geometry_identical_rad_vs_cat"] and v["geometry_identical_rad_vs_cat"]
    EA_vert = (Eplus_Rc - E0_Rc) * HA_EV
    EA_ad = (Eplus_Rc - E0_Rr) * HA_EV
    lam0 = (E0_Rc - E0_Rr) * HA_EV
    lamplus = (Eplus_Rr - Eplus_Rc) * HA_EV
    EA_at_Rr = (Eplus_Rr - E0_Rr) * HA_EV
    res1 = EA_ad - (EA_vert + lam0)
    res2 = EA_ad - (EA_at_Rr - lamplus)
    assert abs(res1) < 1e-9 and abs(res2) < 1e-9
    rows.append({"state": name, "level": "wB97X-D4/def2-TZVP/SMD", "E_plus_Rc_Eh": Eplus_Rc, "E0_Rc_Eh": E0_Rc, "E0_Rr_Eh": E0_Rr, "E_plus_Rr_Eh": Eplus_Rr,
                 "EA_vert_eV": round(EA_vert, 5), "EA_ad_eV": round(EA_ad, 5), "lambda0_eV": round(lam0, 5), "lambda_plus_eV": round(lamplus, 5),
                 "EA_at_Rr_eV": round(EA_at_Rr, 5), "closure_residual1_eV": round(res1, 12), "closure_residual2_eV": round(res2, 12),
                 "vertical_attachment_bound": bool(EA_vert > 0), "adiabatic_attachment_bound": bool(EA_ad > 0),
                 "EA_ad_reported_v1_1_eV": ea_ref, "EA_ZPE_reported_v1_1_eV": eazpe_ref, "delta_vs_reported_eV": round(EA_ad - ea_ref, 4), "note": note,
                 "evidence": "RCI15_NDO_EC2_WB97X.json / RCI15_NDO_EC2_WB97X_VERTICAL.json / RCI15_NDO_DME_WB97X.json / RCI15_NDO_DME_CN3_WB97X.json (job energies)"})
out = {"schema": "uer.v1_2.c02_four_point_cycle/1.0", "generated_at": rg.now_iso(), "method": "same-geometry four-point energy cycle from existing wB97X-D4/def2-TZVP/SMD SP energies (zero new compute)",
       "conversion_eV_per_Eh": HA_EV, "states": rows,
       "findings": [
         "Closure holds to <1e-9 eV for all four states (algebraic identity; checks the bookkeeping of the four energies).",
         "EA_ad = EA_vert + lambda0: the adiabatic EA is the vertical EA at the cation geometry plus the neutral reorganisation energy.",
         "EC2 trans: EA_vert %+.4f, EA_ad %+.4f, lambda0 %.4f, lambda+ %.4f eV." % (rows[0]["EA_vert_eV"], rows[0]["EA_ad_eV"], rows[0]["lambda0_eV"], rows[0]["lambda_plus_eV"]),
         "EC2 cis: EA_vert %+.4f, EA_ad %+.4f, lambda0 %.4f, lambda+ %.4f eV (cation reference is a flat saddle-region stationary point, not a frequency-verified minimum)." % (rows[1]["EA_vert_eV"], rows[1]["EA_ad_eV"], rows[1]["lambda0_eV"], rows[1]["lambda_plus_eV"]),
         "DME CN=4: EA_vert %+.4f (NEGATIVE: vertical attachment unbound at wB97X), EA_ad %+.4f, lambda0 %.4f, lambda+ %.4f eV: here the positive adiabatic EA comes almost entirely from the large neutral reorganisation energy." % (rows[2]["EA_vert_eV"], rows[2]["EA_ad_eV"], rows[2]["lambda0_eV"], rows[2]["lambda_plus_eV"]),
         "DME CN=3: EA_vert %+.4f, EA_ad %+.4f, lambda0 %.4f, lambda+ %.4f eV." % (rows[3]["EA_vert_eV"], rows[3]["EA_ad_eV"], rows[3]["lambda0_eV"], rows[3]["lambda_plus_eV"]),
         "lambda0 ordering: EC2 trans %.4f > DME CN=4 %.4f > EC2 cis %.4f > DME CN=3 %.4f eV." % (rows[0]["lambda0_eV"], rows[2]["lambda0_eV"], rows[1]["lambda0_eV"], rows[3]["lambda0_eV"]),
         "The neutral reorganisation energy lambda0 is NOT monotone in coordination number (CN=4 > CN=3) and differs strongly between the two EC2 conformers (trans >> cis).",
         "CAVEAT: lambda0 and lambda+ are defined from SP energies at the two endpoint geometries; they are not a barrier, not a reaction path and not a rate. The cis cation reference is a shallow saddle region; the trans/cis comparison is between different conformers, not a transition."],
       "limitations": ["Only wB97X-D4/def2-TZVP/SMD endpoint SP energies; r2SCAN four-point cycle not built because E0(Rc) at the r2SCAN cation geometry is not available at r2SCAN.",
                       "Electronic energies only (no ZPE/thermal here); ZPE-corrected values are quoted from v1.1 evidence for reference.",
                       "EA_vert for DME CN=4 is negative: the neutral radical SCF solution at the cation geometry lies above the cation; finite-basis and electronic-binding issues (C06) apply."],
       "new_core_hours": 0.0}
rg.atomic_write_json(OUT / "C02_FOUR_POINT_CYCLE.json", out, allow_overwrite=True)
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
cols = list(rows[0].keys())
w.writerow(cols)
for r in rows: w.writerow([r[c] for c in cols])
(OUT / "C02_FOUR_POINT_CYCLE.csv").write_text(buf.getvalue(), encoding="utf-8")
for r in rows:
    print(f"{r['state']:12s} EA_vert={r['EA_vert_eV']:+.5f} EA_ad={r['EA_ad_eV']:+.5f} lam0={r['lambda0_eV']:.5f} lam+={r['lambda_plus_eV']:.5f} EA@Rr={r['EA_at_Rr_eV']:+.5f} | res {r['closure_residual1_eV']:.1e} {r['closure_residual2_eV']:.1e} | rep {r['EA_ad_reported_v1_1_eV']} d={r['delta_vs_reported_eV']:+.4f}")
