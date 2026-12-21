#!/usr/bin/env python3
"""EA22 exploratory ranking compression from matched-definition electronic EAs.
All numbers are read from frozen evidence; outputs are explicitly exploratory (four molecules, single conformer)."""
from __future__ import annotations
import csv, json, statistics
from pathlib import Path

WS = Path(__file__).resolve().parents[4]
EV = WS / "08_evidence/07_分子间相互作用"
DOCS = WS / "05_code/electrolyte-solvent-multiscale/docs"
SOLV = ["acetonitrile", "dme", "ec", "dmc"]


def load(n):
    return json.loads((EV / n).read_text(encoding="utf-8"))


def main():
    d = load("U11_EA_DEFINITION_AUDIT.json")
    rows = {r["solvent"]: r for r in d["rows"]}
    rad = {r["solvent"]: r for r in load("U11_EA_R3_LI_RADOPT.json")["rows"]}
    acc = load("U11_EA_R3_LI_ACCEPTANCE.json")
    datasets = {
        "bare_adiabatic_r2scan3c_SMD_electronic": {s: rows[s]["bare_adiabatic_r2scan3c_SMD_electronic"]["value_eV"] for s in SOLV},
        "bare_adiabatic_highlevel_SMD_electronic": {s: rows[s]["bare_adiabatic_highlevel_SMD_electronic"]["value_eV"] for s in SOLV},
        "bare_vertical_gas_r2scan3c": {s: rows[s]["bare_vertical_gas_r2scan3c"]["value_eV"] for s in SOLV},
        "Li_complex_vertical_r2scan3c_SMD_electronic": {s: rows[s]["Li_complex_vertical_r2scan3c_SMD_electronic"]["value_eV"] for s in SOLV},
        "Li_complex_adiabatic_r2scan3c_SMD_electronic": {s: rows[s]["Li_complex_adiabatic_r2scan3c_SMD_electronic"]["value_eV"] for s in SOLV},
    }
    out_rows = []
    rankings = {}
    for name, vals in datasets.items():
        ordered = sorted(SOLV, key=lambda s: vals[s], reverse=True)
        rankings[name] = ordered
        xs = [vals[s] for s in SOLV]
        rng = max(xs) - min(xs)
        sd = statistics.stdev(xs)
        pw = [abs(vals[a] - vals[b]) for i, a in enumerate(SOLV) for b in SOLV[i + 1:]]
        metrics = {"range_eV": rng, "stdev_eV": sd, "mean_abs_pairwise_diff_eV": sum(pw) / len(pw), "max_abs_pairwise_diff_eV": max(pw), "ranking_desc": ">".join(ordered)}
        for s in SOLV:
            out_rows.append({"record_type": "value", "dataset": name, "solvent": s, "EA_eV": vals[s], "rank_desc": ordered.index(s) + 1,
                             "eligible_state": ("NOT_SOLVENT_BOUND_STATE" if name.startswith("Li_complex") else ("NEGATIVE_GAS_EA_NOT_BOUND" if "gas" in name else "PROTOCOL_DEPENDENT_PROVISIONAL"))})
        for k, v in metrics.items():
            out_rows.append({"record_type": "metric", "dataset": name, "solvent": k, "EA_eV": v if not isinstance(v, str) else "", "rank_desc": v if isinstance(v, str) else "", "eligible_state": ""})
        print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in metrics.items()})
    # compression bare adiabatic r2scan vs Li complex adiabatic
    def metrics(name):
        vals = datasets[name]; xs = [vals[s] for s in SOLV]
        pw = [abs(vals[a] - vals[b]) for i, a in enumerate(SOLV) for b in SOLV[i + 1:]]
        return max(xs) - min(xs), statistics.stdev(xs), sum(pw) / len(pw), max(xs) - min(xs)
    b = metrics("bare_adiabatic_r2scan3c_SMD_electronic"); c = metrics("Li_complex_adiabatic_r2scan3c_SMD_electronic")
    summary = {"bare_r2scan_range_eV": b[0], "complex_range_eV": c[0], "range_compression_fraction": 1 - c[0] / b[0],
               "bare_r2scan_stdev_eV": b[1], "complex_stdev_eV": c[1], "stdev_compression_fraction": 1 - c[1] / b[1],
               "bare_mean_pairwise_diff_eV": b[2], "complex_mean_pairwise_diff_eV": c[2], "mean_pairwise_compression_fraction": 1 - c[2] / b[2],
               "ranking_bare_r2scan_desc": ">".join(rankings["bare_adiabatic_r2scan3c_SMD_electronic"]),
               "ranking_complex_adiabatic_desc": ">".join(rankings["Li_complex_adiabatic_r2scan3c_SMD_electronic"]),
               "rank_correlation_spearman": None,
               "no_valid_solvent_ranking": "NO_VALID_SOLVENT_RANKING: under strict EA13 acceptance no solvent-centred reduced state passes all gates (gas EAs negative; SMD bare-solvent positives are protocol values; DME high-level Hessian has 1 imaginary mode; EC/DMC lack high-level frequencies; Li complexes reduce on Li). The complex EAs are Li-centred adducts, not solvent anions.",
               "exploratory_caveat": "Four molecules, one conformer each, electronic energies only, r2SCAN-3c/SMD; exploratory only, not a validated ranking."}
    # Spearman between bare and complex adiabatic
    rb = [rankings["bare_adiabatic_r2scan3c_SMD_electronic"].index(s) + 1 for s in SOLV]
    rc = [rankings["Li_complex_adiabatic_r2scan3c_SMD_electronic"].index(s) + 1 for s in SOLV]
    n = len(SOLV)
    summary["rank_correlation_spearman"] = 1 - 6 * sum((x - y) ** 2 for x, y in zip(rb, rc)) / (n * (n * n - 1))
    summary["rankings_after_state_check"] = "NO_VALID_SOLVENT_RANKING"
    summary["unfiltered_ranking"] = "bare r2SCAN-3c/SMD adiabatic electronic: " + summary["ranking_bare_r2scan_desc"] + " (descriptive; all SMD protocol values, not solvent-anion verified states)"
    summary["false_release_note"] = "If Li-complex EAs were used without electronic-state checking, the four EAs would look uniformly positive (+1.42..+1.49 eV) and compressed, and the bare-solvent order would be nearly reversed; this would falsely pass Li-centred adducts as 'solvent electron acceptors'. After state check: NO_VALID_SOLVENT_RANKING; no solvent can be promoted on this data."
    cols = ["record_type", "dataset", "solvent", "EA_eV", "rank_desc", "eligible_state"]
    with open(DOCS / "EA_RANKING_COMPRESSION.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out_rows)
    (EV / "U11_EA_RANKING_COMPRESSION.json").write_text(json.dumps({"schema": "uer.u11_ea_ranking_compression/1.0", "datasets": datasets, "rankings_desc": rankings, "compression_summary": summary}, indent=2, ensure_ascii=False), encoding="utf-8")
    print("SUMMARY", json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
