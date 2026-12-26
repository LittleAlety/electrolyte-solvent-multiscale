# -*- coding: utf-8 -*-
"""D01/D02 (first version): 124-pair master table + non-ideality endpoints recomputed from the design06 points.

Reads only existing repository data (outputs/design06/data/points.csv.gz, folds/main_folds.csv, docs/RCI04_DESIGN06_PAIR_PANEL.csv,
docs/RCI12_COVERAGE_MATRIX.csv, docs/RCI06_N9_L1_TABLE.csv). Zero new compute.
Outputs outputs/uer_v1_2/q3/D01_PAIR_MASTER.csv, D02_NONIDEALITY_ENDPOINTS.csv and D01_D02_SUMMARY.json.
"""
from __future__ import annotations
import csv, gzip, io, json, math, sys
from collections import defaultdict
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
OUT = ROOT / "outputs/uer_v1_2/q3"
OUT.mkdir(parents=True, exist_ok=True)

# ---------- load points ----------
pts = defaultdict(list)
with gzip.open(ROOT / "outputs/design06/data/points.csv.gz", "rt", encoding="utf-8") as f:
    rd = csv.DictReader(f)
    for row in rd:
        pts[row["pair_key"]].append(row)
assert len(pts) == 124, len(pts)
# ---------- folds ----------
fold_of = {}
with open(ROOT / "outputs/design06/folds/main_folds.csv", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        fold_of[row["curve_id"]] = row["fold"]
# ---------- v1.1 pair panel (recovered) ----------
panel = {r["pair_key"]: r for r in csv.DictReader(open(ROOT / "docs/RCI04_DESIGN06_PAIR_PANEL.csv", encoding="utf-8-sig"))}
assert len(panel) == 124
# ---------- L1 n=9 table mapping by (eps_lo, eps_hi, dev_mean) ----------
l1rows = list(csv.DictReader(open(ROOT / "docs/RCI06_N9_L1_TABLE.csv", encoding="utf-8-sig")))
l1_map = {}
for r in l1rows:
    elo, ehi, dm = float(r["eps_lo"]), float(r["eps_hi"]), float(r["dev_mean"])
    best = None
    for k, p in panel.items():
        if p["eps_a"] == "" or p["eps_b"] == "" or p["dev_mean"] == "" or p["n_points"] == "": continue
        ea, eb = float(p["eps_a"]), float(p["eps_b"])
        # design06 endpoint values can differ slightly from the n=9 table (e.g. dmso+water: 47.09 vs 45.94);
        # match on dev_mean and n_points, with at least one endpoint within 0.01 of the table value
        ep_match = (abs(ea - elo) < 0.01 or abs(eb - elo) < 0.01) and (abs(ea - ehi) < 0.01 or abs(eb - ehi) < 0.01)
        one_side = (abs(ea - elo) < 0.01 or abs(eb - elo) < 0.01 or abs(ea - ehi) < 0.01 or abs(eb - ehi) < 0.01)
        if abs(float(p["dev_mean"]) - dm) < 1e-4 and int(p["n_points"]) == int(float(r["dev_n"])) and (ep_match or one_side):
            best = k; break
    assert best is not None, r["pair"]
    l1_map[best] = r
assert len(l1_map) == 9, len(l1_map)

def dev_stats(vals):
    n = len(vals)
    if n == 0:
        return {"mean": None, "mad": None, "max_abs": None, "min": None, "max": None}
    return {"mean": sum(vals) / n, "mad": sum(abs(v) for v in vals) / n, "max_abs": max(abs(v) for v in vals), "min": min(vals), "max": max(vals)}

def R(x, nd=6):
    return "" if x is None else round(x, nd)

rows = []; end = []
for k in sorted(pts):
    P = pts[k]
    eps_a = float(P[0]["eps_a"]); eps_b = float(P[0]["eps_b"]); V_a = float(P[0]["V_a"]); V_b = float(P[0]["V_b"])
    # use only points with finite eps_meas and phi_meas for the target (same availability rule as RCI04: dropna on eps_meas/phi_meas/eps_a/eps_b)
    use = [p for p in P if p["eps_meas"] != "" and p["phi_meas"] != "" and p["eps_a"] != "" and p["eps_b"] != ""]
    molar = []; licht = []; looy = []; rel = []
    for p in use:
        em = float(p["eps_meas"]); phi = float(p["phi_meas"]); ea = float(p["eps_a"]); eb = float(p["eps_b"])
        molar.append(em - (phi * ea + (1 - phi) * eb))
        # Lichtenecker: ln eps = phi ln ea + (1-phi) ln eb
        licht.append(em - math.exp(phi * math.log(ea) + (1 - phi) * math.log(eb)))
        # Looyenga: eps^(1/3) = phi ea^(1/3) + (1-phi) eb^(1/3)
        looy.append(em - (phi * ea ** (1 / 3) + (1 - phi) * eb ** (1 / 3)) ** 3)
        rel.append((em - (phi * ea + (1 - phi) * eb)) / em)
    ms = dev_stats(molar); ls = dev_stats(licht); ys = dev_stats(looy); rs = dev_stats(rel)
    Ts = [float(p["T"]) for p in P]; phis = [float(p["phi_meas"]) for p in use if p["phi_meas"] != ""]
    doilist = sorted({p["doi"] for p in P})
    folds = sorted({fold_of[p["curve_id"]] for p in P if p["curve_id"] in fold_of})
    pv = panel[k]
    rows.append({
        "pair_key": k, "ik_a": P[0]["ik_a"], "ik_b": P[0]["ik_b"], "family_str": P[0]["family_str"], "stratum": P[0]["stratum"],
        "n_points": len(P), "n_points_with_target": len(use), "n_interior": sum(1 for p in P if p["interior"] == "1"), "n_curves": len({p["curve_id"] for p in P}),
        "T_min": min(Ts), "T_max": max(Ts), "phi_min": (min(phis) if phis else ""), "phi_max": (max(phis) if phis else ""),
        "eps_a": eps_a, "eps_b": eps_b, "V_a": V_a, "V_b": V_b,
        "split_origin": pv["split_origin"], "fold": pv["fold"], "component": pv["component"], "n_doi": len(doilist), "doi_list": ";".join(doilist),
        "dev_mean_molar_linear": R(ms["mad"]), "dev_mean_signed": R(ms["mean"]), "dev_max_abs": R(ms["max_abs"]),
        "L0_pure_component": "yes", "L4_measured": "yes",
        "L1_exchange": ("yes" if k in l1_map else "no"),
        "L2_trimer": "not_per_pair_in_v1_1_evidence", "L3_MD": "not_per_pair_in_v1_1_evidence",
        "in_118_train_pairs": pv["in_118_train_pairs"], "n_doi_v1_1": pv["n_doi"],
    })
    end.append({"pair_key": k, "n_points_with_target": len(use),
                "molar_linear_MAD": R(ms["mad"]), "molar_linear_signed_mean": R(ms["mean"]), "molar_linear_max_abs": R(ms["max_abs"]),
                "lichtenecker_MAD": R(ls["mad"]), "lichtenecker_signed_mean": R(ls["mean"]),
                "looyenga_MAD": R(ys["mad"]), "looyenga_signed_mean": R(ys["mean"]),
                "relative_MAD": R(rs["mad"]), "relative_signed_mean": R(rs["mean"]),
                "frac_points_positive_dev": (round(sum(1 for v in molar if v > 0) / len(molar), 4) if molar else ""),
                "asymmetry_max_pos_minus_max_neg": (round(max(molar) - min(molar), 6) if molar else ""),
                "range_pos_minus_neg": (round(max(molar) + min(molar), 6) if molar else "")})

def write_csv(path, rows):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    cols = list(rows[0].keys()); w.writerow(cols)
    for r in rows: w.writerow([r[c] for c in cols])
    path.write_text(buf.getvalue(), encoding="utf-8")
write_csv(OUT / "D01_PAIR_MASTER.csv", rows)
write_csv(OUT / "D02_NONIDEALITY_ENDPOINTS.csv", end)

# validation against RCI04
diffs = [abs(r["dev_mean_molar_linear"] - float(panel[r["pair_key"]]["dev_mean"])) for r in rows if r["dev_mean_molar_linear"] != "" and panel[r["pair_key"]]["dev_mean"] != ""]
dvals = [r["dev_mean_molar_linear"] for r in rows if r["dev_mean_molar_linear"] != ""]
import statistics as st
summary = {"schema": "uer.v1_2.d01_d02/1.0", "generated_at": rg.now_iso(), "n_pairs": len(rows), "n_points_total": sum(r["n_points"] for r in rows),
           "n_pairs_with_L1": sum(1 for r in rows if r["L1_exchange"] == "yes"), "n_pairs_with_target": len(dvals), "n_pairs_in_118": sum(1 for r in rows if r["in_118_train_pairs"] == "True"),
           "reproduction_of_RCI04_dev_mean": {"max_abs_diff": max(diffs), "n_pairs_matching_within_1e-5": sum(1 for d in diffs if d < 1e-5),
                                                "computed_distribution": {"min": min(dvals), "median": st.median(dvals), "max": max(dvals), "mean": round(sum(dvals) / len(dvals), 4)},
                                                "rci04_reported_distribution": {"min": 0.0068, "median": 0.8083, "max": 17.6043, "mean": 1.5431}},
           "nonideality_endpoint_distributions_119_pairs_with_target": {
               "molar_linear_MAD": {"median": round(st.median([e["molar_linear_MAD"] for e in end if e["molar_linear_MAD"] != ""]), 4)},
               "lichtenecker_MAD": {"median": round(st.median([e["lichtenecker_MAD"] for e in end if e["lichtenecker_MAD"] != ""]), 4)},
               "looyenga_MAD": {"median": round(st.median([e["looyenga_MAD"] for e in end if e["looyenga_MAD"] != ""]), 4)},
               "note": "signed means are near zero by construction for a well-behaved linear endpoint; they must never be the sole primary endpoint (sign cancellation)."},
           "T_range_K": {"min": min(r["T_min"] for r in rows), "max": max(r["T_max"] for r in rows)},
           "limitations": ["L2/L3 per-pair flags are not present in the v1.1 evidence (only aggregate counts 4/124 and 6/124) -> columns marked not_per_pair_in_v1_1_evidence",
                           "L1 flag mapped for the 9 recovered n=9 pairs by matching (eps_a, eps_b, dev_mean) to docs/RCI06_N9_L1_TABLE.csv",
                           "design06 endpoints eps_a/eps_b are compiled pure-component values without per-point uncertainty",
                           "Lichtenecker/Looyenga deviations computed with phi_meas (volume fraction); RK coefficients and curve asymmetry require curve-level fitting (D02 next step)"],
           "new_core_hours": 0.0}
rg.atomic_write_json(OUT / "D01_D02_SUMMARY.json", summary, allow_overwrite=True)
print("D01 rows", len(rows), "points", summary["n_points_total"], "L1 pairs", summary["n_pairs_with_L1"], "in118", summary["n_pairs_in_118"])
print("dev_mean reproduction max|diff|", max(diffs), "dist", summary["reproduction_of_RCI04_dev_mean"]["computed_distribution"])
print("medians molar/licht/looy:", summary["nonideality_endpoint_distributions_119_pairs_with_target"])
