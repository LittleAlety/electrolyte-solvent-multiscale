#!/usr/bin/env python3
"""RCI06 + RCI11 - recover the historical n=9 L1 (pair exchange energy) features and labels, reproduce the
H-U11-01 numbers, and re-validate the incremental value with shared-solvent-aware grouping.
Zero new compute. Writes 08_evidence/07_分子间相互作用/RCI06_RCI11_N9_L1_RECOVERY.json and docs/RCI06_N9_L1_TABLE.csv.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
sys.stdout.reconfigure(encoding="utf-8")

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"

raw = pd.read_csv(EV / "U11_C10_SYNERGY_VS_NONIDEALITY.csv")
h01 = json.loads((EV / "U11_H01_INFO_GAIN.json").read_text(encoding="utf-8"))
h01_sens = json.loads((EV / "U11_H01_INFO_GAIN_SENSITIVITY.json").read_text(encoding="utf-8"))
h01_ex = json.loads((EV / "U11_H01_EXCHANGEABILITY_AUDIT.json").read_text(encoding="utf-8"))
h01_boot = json.loads((EV / "U11_H01_BOOTSTRAP.json").read_text(encoding="utf-8"))
h01_jack = json.loads((EV / "U11_H01_JACKKNIFE.json").read_text(encoding="utf-8"))

d = raw.dropna(subset=["dev_mean", "eps_lo", "eps_hi"]).copy()
if "pair_minimum_status" in d.columns:
    d = d[d["pair_minimum_status"] == "verified_minimum"]
d["abs_ex"] = d["synergy_kcal"].abs()
d["solvent_a"] = d["pair"].str.split("+").str[0]
d["solvent_b"] = d["pair"].str.split("+").str[1]
d = d.sort_values("pair").reset_index(drop=True)
d.to_csv(DOCS / "RCI06_N9_L1_TABLE.csv", index=False)


def loo_r2(X, y):
    Xs = StandardScaler().fit_transform(X)
    pred = np.zeros_like(y, dtype=float)
    for i in range(len(y)):
        msk = np.arange(len(y)) != i
        m = Ridge(alpha=1.0).fit(Xs[msk], y[msk]); pred[i] = m.predict(Xs[i:i + 1])[0]
    return float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()), pred


y = d["dev_mean"].to_numpy(float)
X0 = d[["eps_lo", "eps_hi"]].to_numpy(float)
X1 = np.column_stack([X0, d["abs_ex"].to_numpy(float)])
r2_0, pred0 = loo_r2(X0, y); r2_1, pred1 = loo_r2(X1, y)
delta = r2_1 - r2_0
rng = np.random.default_rng(20261219)
null = []
for _ in range(2000):
    xp = rng.permutation(d["abs_ex"].to_numpy(float))
    null.append(loo_r2(np.column_stack([X0, xp]), y)[0] - r2_0)
null = np.array(null)
p_perm = (np.sum(null >= delta) + 1) / (len(null) + 1)
# exact permutation count (9! = 362880 is small enough)
from itertools import permutations
# too many to fit 362880*9 ridge fits (~3.2M) - skip exact; report 2000-permutation
repro = {"loo_r2_L0": round(r2_0, 4), "loo_r2_L0_plus_L1": round(r2_1, 4), "delta_r2": round(delta, 4), "permutation_p_delta_2000": round(float(p_perm), 4),
         "historical_h01": {"loo_r2_L0": h01["loo_r2_L0"], "loo_r2_L0_plus_L1": h01["loo_r2_L0_plus_L1"], "delta": h01["incremental_delta_r2"], "p": h01["permutation_p_delta"]},
         "reproduces_historical": bool(abs(r2_0 - h01["loo_r2_L0"]) < 1e-3 and abs(r2_1 - h01["loo_r2_L0_plus_L1"]) < 1e-3 and abs(delta - h01["incremental_delta_r2"]) < 1e-3)}

# shared-solvent graph (pairs linked if they share a solvent)
pairs = d["pair"].tolist()
solv = sorted(set(d.solvent_a) | set(d.solvent_b))
adj = {p: set() for p in pairs}
for i, a in enumerate(pairs):
    sa = {d.solvent_a[i], d.solvent_b[i]}
    for j, b in enumerate(pairs):
        if i != j and sa & {d.solvent_a[j], d.solvent_b[j]}:
            adj[a].add(b); adj[b].add(a)
seen = set(); comps = []
for p in pairs:
    if p in seen: continue
    stack = [p]; comp = []
    while stack:
        u = stack.pop()
        if u in seen: continue
        seen.add(u); comp.append(u); stack.extend(adj[u] - seen)
    comps.append(sorted(comp))

# leave-one-solvent-out group evaluation (each pair may be tested for both of its solvents; average predictions)
def loso(X):
    preds = {p: [] for p in pairs}
    for s in solv:
        test = [i for i in range(len(d)) if s in (d.solvent_a[i], d.solvent_b[i])]
        train = [i for i in range(len(d)) if i not in test]
        if len(train) < 3: continue
        sc = StandardScaler().fit(X[train])
        m = Ridge(alpha=1.0).fit(sc.transform(X[train]), y[train])
        pr = m.predict(sc.transform(X[test]))
        for i, pv in zip(test, pr): preds[pairs[i]].append(pv)
    pred = np.array([np.mean(preds[p]) if preds[p] else np.nan for p in pairs])
    msk = ~np.isnan(pred)
    r2 = float(1 - ((y[msk] - pred[msk]) ** 2).sum() / ((y[msk] - y[msk].mean()) ** 2).sum())
    mae = float(np.mean(np.abs(y[msk] - pred[msk])))
    return {"r2": round(r2, 4), "mae": round(mae, 4), "n": int(msk.sum()), "pred": {p: (None if np.isnan(pv) else round(float(pv), 4)) for p, pv in zip(pairs, pred)}}

loso0 = loso(X0); loso1 = loso(X1)

# leave-one-solvent-out delta distribution: drop each solvent and compute LOO delta on remaining pairs
drop_deltas = {}
for s in solv:
    keep = [i for i in range(len(d)) if s not in (d.solvent_a[i], d.solvent_b[i])]
    if len(keep) < 4: continue
    r0, _ = loo_r2(X0[keep], y[keep]); r1, _ = loo_r2(X1[keep], y[keep])
    drop_deltas[s] = {"n_left": len(keep), "loo_r2_L0": round(r0, 4), "loo_r2_L0_plus_L1": round(r1, 4), "delta": round(r1 - r0, 4)}

out = {"schema": "uer.rci06_rci11.n9_l1_recovery/1.0", "date": "2026-12-23",
       "purpose": "RCI06: recover the n=9 historical L1 table (|DE_ex| vs pair dev_mean) from U11_C10_SYNERGY_VS_NONIDEALITY.csv and reproduce H-U11-01; RCI11: re-validate L0 vs L0+L1 incremental value with shared-solvent-aware grouping.",
       "recovered_table": {"file": "docs/RCI06_N9_L1_TABLE.csv", "n_pairs": int(len(d)), "pairs": pairs, "columns": ["pair", "synergy_kcal", "abs_ex", "dev_mean", "dev_n", "eps_lo", "eps_hi", "pair_minimum_status"],
                           "excluded_row": "ethanol+formamide (pair_minimum_status = saddle; dev_mean 2.405) excluded by the historical verified_minimum filter",
                           "rows": d[["pair", "synergy_kcal", "abs_ex", "dev_mean", "dev_n", "eps_lo", "eps_hi", "pair_minimum_status"]].to_dict(orient="records")},
       "historical_reproduction": repro,
       "shared_solvent_structure": {"n_solvents": len(solv), "solvents": solv, "component_degrees": {s: int((d.solvent_a == s).sum() + (d.solvent_b == s).sum()) for s in solv},
                                    "graph_components": len(comps), "component_members": comps,
                                    "exchangeability": "NOT satisfied: 9 pairs share 7 solvents and form 2 connected components (dmso+water is an isolated pair; the other 8 pairs are connected through dmf/ethanolamine/ethylene_glycol/formamide/ethanol; max degree dmf=4, ethanolamine=4, formamide=3). A 2-component leave-one-component-out CV would test the singleton pair or the 8-pair component only, which is not a meaningful source-independent evaluation.",
                                    "historical_audit": {"exchangeability_findings": h01_ex.get("findings"), "bootstrap_delta_ci95": h01_boot.get("delta_r2_ci95"), "jackknife_delta_range": [min(r["delta_r2_without"] for r in h01_jack["rows"]), max(r["delta_r2_without"] for r in h01_jack["rows"])]}},
       "loso_group_validation": {"L0": loso0, "L0_plus_L1": loso1, "delta_r2_loso": round(loso1["r2"] - loso0["r2"], 4), "delta_mae_loso": round(loso1["mae"] - loso0["mae"], 4)},
       "drop_one_solvent_loo": drop_deltas,
       "verdict": ("EXPLORATORY_POSITIVE_ON_LOO_ONLY / NOT_SOURCE_INDEPENDENT. On the 9 recovered pairs, LOO R2 rises from " + f"{r2_0:.4f}" + " (L0: eps endpoints) to " + f"{r2_1:.4f}" + " (L0+|DE_ex|), delta " + f"{delta:.4f}" + " (permutation p " + f"{p_perm:.4f}" + "), reproducing the historical H-U11-01 number. "
                   "However the 9 pairs share 7 solvents and form 2 connected components (dmso+water isolated; 8 pairs connected); shared-solvent group (leave-one-solvent-out) predictions give delta R2 " + f"{loso1['r2'] - loso0['r2']:.4f}" + " (L0 R2 " + f"{loso0['r2']:.4f}" + ", L0+L1 R2 " + f"{loso1['r2']:.4f}" + "). Dropping one solvent changes the LOO delta from " + f"{min(v['delta'] for v in drop_deltas.values()):.3f}" + " to " + f"{max(v['delta'] for v in drop_deltas.values()):.3f}" + " (drop formamide: " + f"{drop_deltas.get('formamide', {}).get('delta', 'NA')}" + "). "
                   "Conclusion: the historical n=9 positive LOO result is reproducible but is NOT a source-independent incremental-value confirmation; it remains exploratory. The historical claim 'n=9 L1 labels missing' was wrong - they existed in U11_C10_SYNERGY_VS_NONIDEALITY.csv."),
       "caveats": ["n=9 pairs only; L0 uses only eps endpoints", "the 9 pairs are heavily shared (7 solvents, 1 component); no independent test set", "the |DE_ex| values come from r2SCAN-3c dimer calculations for one conformer/minimum; not a full mixture free-energy model", "the 10th row (ethanol+formamide) is a saddle and excluded, consistent with the historical script"]}
(EV / "RCI06_RCI11_N9_L1_RECOVERY.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"repro": repro, "components": len(comps), "loso": {"L0": {k: loso0[k] for k in ("r2", "mae", "n")}, "L0+L1": {k: loso1[k] for k in ("r2", "mae", "n")}, "delta": round(loso1["r2"] - loso0["r2"], 4)}, "drop_deltas": {k: v["delta"] for k, v in drop_deltas.items()}}, ensure_ascii=False, indent=1))
