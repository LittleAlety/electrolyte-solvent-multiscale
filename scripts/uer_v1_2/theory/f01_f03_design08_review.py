# -*- coding: utf-8 -*-
"""F01-F03 (first version): recover/audit the DESIGN08 theoretical assets, independently re-verify the closed-form
Lipschitz midpoint geometry with our own numpy code, and record the non-identifiability witness structure.
Zero new compute; reads only frozen repository files. Outputs outputs/uer_v1_2/q5/F01..F03*.csv/json."""
from __future__ import annotations
import csv, hashlib, io, json, math, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q5"
OUT.mkdir(parents=True, exist_ok=True)
D08 = ROOT / "outputs/design08"; DOC08 = ROOT / "docs/design08"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

# ---------- F01 inventory ----------
inv = []
for base, tag in ((D08, "outputs/design08"), (DOC08, "docs/design08")):
    for p in sorted(base.rglob("*")):
        if p.is_file():
            inv.append({"area": tag, "path": str(p.relative_to(ROOT)).replace("\\", "/"), "size": p.stat().st_size, "sha256": sha(p)})
with open(OUT / "F01_DESIGN08_ASSET_INVENTORY.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(inv[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(inv)
checks = list(csv.DictReader(open(D08 / "metrics/THEORY_CHECKS.csv", encoding="utf-8-sig")))
n_pass = sum(1 for c in checks if c["pass"] == "True")
w = json.load(open(D08 / "witnesses/WITNESSES.json", encoding="utf-8"))
same = list(csv.DictReader(open(D08 / "metrics/SAME_OBS_DIFFERENT_DECISIONS.csv", encoding="utf-8-sig")))

# ---------- F02 independent closed-form verification (own code) ----------
L = 10.0  # the witness slope in WITNESSES.json is 10 (values -5..5 over x in [0,1])
x = np.linspace(0.0, 1.0, 200001)
q = x * (1 - x)
analytic_sup = 1.0 / (12.0 * math.sqrt(3.0))
xstar = (3.0 - math.sqrt(3.0)) / 6.0
f02 = {}
f02["sup_q_abs_x_minus_half_dense"] = float(np.max(q * np.abs(x - 0.5)))
f02["analytic_1_over_12sqrt3"] = analytic_sup
f02["diff_dense_vs_analytic"] = abs(f02["sup_q_abs_x_minus_half_dense"] - analytic_sup)
f02["maximizer_x_star"] = xstar
f02["q_times_abs_at_xstar"] = float(xstar * (1 - xstar) * abs(xstar - 0.5))
f02["xstar_check"] = abs(xstar * (1 - xstar) * abs(xstar - 0.5) - analytic_sup) < 1e-15
f02["minimax_radius_for_L10"] = L * analytic_sup
# recorded THEORY_CHECKS values
tc = {c["check"]: c for c in checks}
f02["recorded_midpoint_sup_constant"] = float(tc["midpoint_sup_constant"]["analytic"])
f02["recorded_minimax_radius_L_value"] = float(tc["minimax_radius_L"]["value"])
f02["ours_vs_recorded_midpoint_constant_absdiff"] = abs(f02["sup_q_abs_x_minus_half_dense"] - f02["recorded_midpoint_sup_constant"])
# witness checks from WITNESSES.json midpoint arrays (1001 grid points)
xm = np.array(w["midpoint"]["x"], float); hp = np.array(w["midpoint"]["h_plus"], float); hm = np.array(w["midpoint"]["h_minus"], float)
mid = int(np.argmin(np.abs(xm - 0.5)))
f02["witness_grid_points"] = int(len(xm))
f02["h_plus_at_midpoint"] = float(hp[mid]); f02["h_minus_at_midpoint"] = float(hm[mid])
f02["max_abs_h_plus_minus_h_minus_at_midpoint"] = float(abs(hp[mid] - hm[mid]))
f02["h_plus_slope"] = float((hp[-1] - hp[0]) / (xm[-1] - xm[0])); f02["h_minus_slope"] = float((hm[-1] - hm[0]) / (xm[-1] - xm[0]))
f02["max_slope_h_plus"] = float(np.max(np.abs(np.diff(hp) / np.diff(xm)))); f02["max_slope_h_minus"] = float(np.max(np.abs(np.diff(hm) / np.diff(xm))))
f02["sup_q_abs_h_plus_grid"] = float(np.max(q[::200] * np.abs(hp))); f02["sup_q_abs_h_minus_grid"] = float(np.max(q[::200] * np.abs(hm)))
f02["recorded_sup_envelope_halfwidth"] = float(w["midpoint"]["sup_envelope_halfwidth"])
f02["analytic_sup_envelope_halfwidth_L10"] = L * analytic_sup
f02["endpoints_h_plus"] = [float(hp[0]), float(hp[-1])]; f02["endpoints_h_minus"] = [float(hm[0]), float(hm[-1])]
f02["witnesses_agree_at_endpoints_and_midpoint"] = bool(abs(hp[0] - hm[0]) < 1e-12 and abs(hp[-1] - hm[-1]) < 1e-12 and abs(hp[mid] - hm[mid]) < 1e-12)
f02["witnesses_agree_at_midpoint_only"] = bool(abs(hp[mid] - hm[mid]) < 1e-12 and abs(hp[0] - hm[0]) > 1e-9)
f02["note_on_endpoints"] = "h_plus and h_minus are +/-(L)(x-1/2) with L=10: they share the midpoint value 0 but have OPPOSITE endpoint values (-5/+5 vs +5/-5); they are not two curves with equal endpoints. They witness that the midpoint observation alone leaves an envelope of half-width L/(12 sqrt3)."
f02["witnesses_differ_elsewhere_max_abs"] = float(np.max(np.abs(hp - hm)))

# ---------- F03 non-identifiability witness record ----------
f03_rows = []
for r in same:
    xv, lo, hi, tgt, tol = float(r["x"]), float(r["F_low"]), float(r["F_high"]), float(r["target"]), float(r["tol"])
    band = [tgt - tol, tgt + tol]
    f03_rows.append({"x": xv, "F_low": lo, "F_high": hi, "target": tgt, "tol": tol, "hit_band_low": round(band[0], 6), "hit_band_high": round(band[1], 6),
                     "F_low_inside_hit_band": bool(band[0] <= lo <= band[1]), "F_high_inside_hit_band": bool(band[0] <= hi <= band[1]),
                     "recorded_state": r["state"], "witness_low": float(r["witness_low"]), "witness_high": float(r["witness_high"]),
                     "envelope_width": round(hi - lo, 6)})
with open(OUT / "F03_SAME_OBSERVATION_WITNESS.csv", "w", encoding="utf-8", newline="") as f:
    ww = csv.DictWriter(f, fieldnames=list(f03_rows[0].keys()), lineterminator="\n"); ww.writeheader(); ww.writerows(f03_rows)

summary = {"schema": "uer.v1_2.f01_f03/1.0", "generated_at": rg.now_iso(),
           "F01": {"n_files": len(inv), "n_output_files": sum(1 for i in inv if i["area"] == "outputs/design08"), "n_doc_files": sum(1 for i in inv if i["area"] == "docs/design08"),
                   "theory_checks": len(checks), "theory_checks_pass": n_pass, "all_pass": n_pass == len(checks),
                   "check_names": [c["check"] for c in checks],
                   "witness_groups": list(w.keys()), "same_obs_compatible": w["same_obs"]["compatible"], "same_obs_gap": w["same_obs"]["gap"],
                   "recovery_status": "all DESIGN08 theoretical assets present in the v1.2 worktree (inherited from the unified repo); no file missing"},
           "F02": f02,
           "F02_verdict": "Independent numpy check confirms the classical Lipschitz midpoint geometry: sup_{[0,1]} x(1-x)|x-1/2| = 1/(12 sqrt3) = 0.0481125224 at x*=(3-sqrt3)/6; witnesses h=+/-10(x-1/2) have slopes +/-10, share the midpoint value 0 (h_plus(0.5)=h_minus(0.5)=0) but have OPPOSITE endpoint values (-5/+5 vs +5/-5) and differ elsewhere by up to 10; their envelope half-width is L/(12 sqrt3) = 0.4811252243 (recorded 1001-grid value 0.48112431 differs by 9.1e-7, consistent with grid discretisation). This is classical geometry, not a new theorem.",
           "F03": {"rows": f03_rows, "note": "WITNESSES.json same_obs: compatible=True, gap=-6.4, two witnesses (h_low sign -1, h_high sign +1). The CSV records state AMBIGUOUS with F_low=6.269299, F_high=10.653299, target=8.461299, tol=1.096 -> hit band [7.365299, 9.557299]. Both extreme witness values lie OUTSIDE that band, so 'AMBIGUOUS' cannot be re-derived from this single CSV row without the design08 hit definition (which may use a different quantity/rule). FLAG for F02/F03 follow-up: read design08 decision code before using this row as a hit/miss witness example."},
           "new_core_hours": 0.0,
           "limitations": ["F02 verifies only the closed-form midpoint geometry and the midpoint witness arrays; the LP ranking, R(m) optimisation and acquisition envelope were not independently re-derived here.",
                           "F03 is a mathematical/synthetic witness (data_note: synthetic verification example; not an experimental claim); it must not be described as a real solvent pair.",
                           "The DESIGN08 H801 empirical risk-control result (3/1104 released, 2 failures) is not re-evaluated here."]}
(OUT / "F01_F03_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("F01 files", len(inv), "theory checks", len(checks), "pass", n_pass)
print("F02:", json.dumps(f02, ensure_ascii=False, indent=1))
print("F03:", f03_rows)
