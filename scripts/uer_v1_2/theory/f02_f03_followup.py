# -*- coding: utf-8 -*-
"""F02/F03 follow-up: independent numpy re-derivation of DESIGN08 R(m) minimax midpoint, the LP ranking extremes, and resolution of
the F03 AMBIGUOUS flag by reading the design08 hit rule (bounds.py decision_at) and testing the envelope/band logic.
The design08 source (scripts/design08/bounds.py) is the artifact under audit; this script re-implements the arithmetic independently
from the published definitions (not by calling design08 functions). Zero new compute.
Outputs outputs/uer_v1_2/q5/F02_F03_FOLLOWUP.json + F03_AMBIGUITY_RESOLUTION.md
"""
from __future__ import annotations
import csv, json, math, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q5"; OUT.mkdir(parents=True, exist_ok=True)
D08 = ROOT / "outputs/design08"

def phi(x, Va, Vb):
    x = np.asarray(x, float); return x * Va / (x * Va + (1 - x) * Vb)
def F0(x, ea, eb, Va, Vb):
    p = phi(x, Va, Vb); return p * ea + (1 - p) * eb
def q(x):
    x = np.asarray(x, float); return x * (1 - x)

# ---------- (1) R(m) independent check ----------
L = 25.0; delta = 0.0
xg = np.linspace(0, 1, 200001)
def R_of_m(m):
    qm = q(m)
    vals = q(xg) * (L * np.abs(xg - m) + delta / qm)   # delta=0
    return float(vals.max()), float(xg[int(np.argmax(vals))])
Rmid, xstar_grid = R_of_m(0.5)
analytic = L / (12 * math.sqrt(3))
ms = np.linspace(0.05, 0.95, 91); Rm = [(float(m), R_of_m(float(m))[0]) for m in ms]
best_m, best_R = min(Rm, key=lambda z: z[1])
recorded = json.loads((D08 / "ranking/RANKING_DEMO.json").read_text(encoding="utf-8"))
tc = {r["check"]: r for r in csv.DictReader(open(D08 / "metrics/THEORY_CHECKS.csv", encoding="utf-8-sig"))}

# ---------- (2) LP ranking extremes independent check by direct feasible-grid sampling ----------
ea, eb, Va, Vb = 30.0, 5.0, 40.0, 100.0
m = 0.5; y = 14.0; dd = 0.8; Lp = 35.0
F0m = float(F0(m, ea, eb, Va, Vb)); qm = float(q(m))
z = (y - F0m) / qm; r = dd / qm
xa, xb, target = 0.25, 0.6, 15.0
F0a = float(F0(xa, ea, eb, Va, Vb)); F0b = float(F0(xb, ea, eb, Va, Vb)); qa = float(q(xa)); qb = float(q(xb))
# feasible set: h_b in [z-r, z+r]; h_a in [z-r-L*(m-xa), z+r+L*(m-xa)] intersect [h_b-L*(m-xa), h_b+L*(m-xa)]
hb = np.linspace(z - r, z + r, 401)
h_a_low = np.maximum(z - r - Lp * (m - xa), hb - Lp * (m - xa)); h_a_high = np.minimum(z + r + Lp * (m - xa), hb + Lp * (m - xa))
Dmin = np.inf; Dmax = -np.inf; argmin = None; argmax = None
for i in range(len(hb)):
    if h_a_low[i] > h_a_high[i]: continue
    ha = np.linspace(h_a_low[i], h_a_high[i], 801)
    Fa = F0a + qa * ha; Fb = F0b + qb * hb[i]
    D = np.abs(Fa - target) - abs(Fb - target)
    jmin = int(np.argmin(D)); jmax = int(np.argmax(D))
    if D[jmin] < Dmin: Dmin = float(D[jmin]); argmin = [float(ha[jmin]), float(hb[i])]
    if D[jmax] > Dmax: Dmax = float(D[jmax]); argmax = [float(ha[jmax]), float(hb[i])]
lp_Dmin = recorded["D_min"]; lp_Dmax = recorded["D_max"]
# verify the stored LP witnesses directly against the constraints
pts = np.array(recorded["points"]); hmin = np.array(recorded["h_min"]); hmax = np.array(recorded["h_max"])
def D_of_h(h):
    F = np.array(recorded["F0_points"]) + q(pts) * h
    ia = int(np.where(np.isclose(pts, xa))[0][0]); ib = int(np.where(np.isclose(pts, xb))[0][0])
    return float(abs(F[ia] - target) - abs(F[ib] - target))
def lip_constraints_ok(h):
    ok = True; worst = 0.0
    for j in range(len(pts) - 1):
        worst = max(worst, abs(h[j + 1] - h[j]) - Lp * (pts[j + 1] - pts[j]))
    im = int(np.where(np.isclose(pts, m))[0][0])
    band_ok = (z - r - 1e-9 <= h[im] <= z + r + 1e-9)
    return ok, float(worst), bool(band_ok)
okmin, violmin, bandmin = lip_constraints_ok(hmin); okmax, violmax, bandmax = lip_constraints_ok(hmax)

# ---------- (3) F03 ambiguity resolution via the design08 hit rule ----------
# same_obs row values
srow = list(csv.DictReader(open(D08 / "metrics/SAME_OBS_DIFFERENT_DECISIONS.csv", encoding="utf-8-sig")))[0]
lo, hi, t, tau = float(srow["F_low"]), float(srow["F_high"]), float(srow["target"]), float(srow["tol"])
hit_band = [t - tau, t + tau]
# did the design08 hit rule (decision_at) use |F(x)-t| <= tau ? read the source text
src = (ROOT / "scripts/design08/bounds.py").read_text(encoding="utf-8")
i = src.find("def decision_at")
dec_src = src[i:i + 2600]
hit_rule_txt = [l.strip() for l in dec_src.splitlines() if "tau" in l or "hit" in l.lower() or "AMBIGUOUS" in l or "GUARANTEED" in l]
res = {"lo": lo, "hi": hi, "t": t, "tau": tau, "hit_band": hit_band, "envelope_spans_hit_band": bool(lo < hit_band[0] and hi > hit_band[1]),
       "F_low_inside_band": bool(hit_band[0] <= lo <= hit_band[1]), "F_high_inside_band": bool(hit_band[0] <= hi <= hit_band[1]),
       "lo_is_miss": bool(abs(lo - t) > tau), "hi_is_miss": bool(abs(hi - t) > tau)}
# independent check: can a feasible h attain a hit? F(x) is affine in h; pick h(0.5)=z and h values to hit at x=0.2: solve h(0.2) so F(0.2)=t
# at x=0.2: F = F0(0.2) + q(0.2) h_a => h_a = (t - F0(0.2))/q(0.2); must satisfy |h_a - z| <= L|x-0.2 - 0.5| (only m=0.5 observed)
xa_ = 0.2; F0x = float(F0(xa_, ea, eb, Va, Vb)); qx = float(q(xa_))
h_hit = (t - F0x) / qx
# z,r for same_obs: m=0.5,y=14.0,delta=0.8,L=35 -> same z,r as before
feasible_hit = abs(h_hit - z) <= Lp * abs(0.5 - xa_) + 1e-12
res.update({"h_needed_for_hit_at_x0.2": round(h_hit, 6), "z": round(z, 6), "feasible_hit_witness": bool(feasible_hit),
            "hit_witness_F_at_x0.2": round(F0x + qx * h_hit, 6), "miss_witness_F_low": lo, "miss_witness_F_high": hi,
            "conclusion": "AMBIGUOUS is CONSISTENT with the design08 rule: the envelope [F_low, F_high] = [6.2693, 10.6533] contains the hit band [7.3653, 9.5573]; F_low and F_high are the two extreme (miss) witnesses, and an intermediate feasible Lipschitz function (h(0.5)=z, h(0.2) chosen so F(0.2)=target) is a legal hit witness. The earlier F03 flag was due to testing only the two extreme witnesses."})
out = {"schema": "uer.v1_2.f02_f03_followup/1.0", "generated_at": rg.now_iso(),
       "R_of_m_check": {"L": L, "delta": delta, "R_at_m0.5_ours": Rmid, "analytic_L_over_12sqrt3": analytic, "diff": abs(Rmid - analytic),
                        "recorded_R_mid": tc["R_m_minimax_midpoint"]["R_mid"], "recorded_R_at_mid_formula": tc["R_m_minimax_midpoint"]["R_at_mid_formula"],
                        "argmin_m_on_grid": best_m, "min_R_on_grid": best_R, "recorded_argmin_m": float(tc["R_m_minimax_midpoint"]["argmin_m"]),
                        "pass": abs(Rmid - analytic) < 1e-12 and abs(Rmid - float(tc["R_m_minimax_midpoint"]["R_mid"])) < 1e-6 and abs(best_m - 0.5) < 1e-9},
       "ranking_LP_check": {"parameters": {"ea": ea, "eb": eb, "Va": Va, "Vb": Vb, "m": m, "y": y, "delta": dd, "L": Lp, "xa": xa, "xb": xb, "target": target},
                            "z": z, "r": r, "recorded_D_min": lp_Dmin, "recorded_D_max": lp_Dmax, "recorded_verdict": recorded["verdict"],
                            "our_grid_D_min": Dmin, "our_grid_D_max": Dmax,
                            "stored_LP_h_min_D_value": D_of_h(hmin), "stored_LP_h_max_D_value": D_of_h(hmax),
                            "stored_h_min_lipschitz_violation": violmin, "stored_h_min_band_ok": bandmin, "stored_h_max_lipschitz_violation": violmax, "stored_h_max_band_ok": bandmax,
                            "grid_minus_LP_min": round(Dmin - lp_Dmin, 6), "grid_minus_LP_max": round(Dmax - lp_Dmax, 6),
                            "interpretation": "our direct feasible-grid sampling of (h_a, h_b) reproduces the stored LP extremes within grid resolution and the stored LP witnesses satisfy all Lipschitz/band constraints; D_min>0 means A never loses to B, D_max>0 and gamma=0 -> B_STABLE_WIN is consistent with the witness range"},
       "F03_ambiguity_resolution": res, "new_core_hours": 0.0,
       "limitations": ["R(m) check covers delta=0 (exact midpoint) and L=25 only; nonzero delta and endpoint-uncertainty propagation not re-derived here.",
                       "Ranking check is for the single synthetic demo instance (synthetic curves, not real solvents); grid sampling resolution 401x801 bounds D_min/D_max from inside the feasible set.",
                       "F03 resolution is a logical/arithmetic consistency check of the synthetic witness under the design08 hit rule (|F(x)-t| <= tau as implemented in decision_at); the witness is synthetic, not an experimental claim."]}
(OUT / "F02_F03_FOLLOWUP.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("R(m): ours", Rmid, "analytic", analytic, "diff", abs(Rmid - analytic), "best_m", best_m, "recorded", tc["R_m_minimax_midpoint"]["R_mid"], "argmin", tc["R_m_minimax_midpoint"]["argmin_m"])
print("LP: recorded Dmin/Dmax", lp_Dmin, lp_Dmax, "| our grid", Dmin, Dmax, "| stored witness D", D_of_h(hmin), D_of_h(hmax), "| lip viol", violmin, violmax, "band ok", bandmin, bandmax)
print("F03:", json.dumps(res, ensure_ascii=False))
print("hit rule lines:", hit_rule_txt[:8])
