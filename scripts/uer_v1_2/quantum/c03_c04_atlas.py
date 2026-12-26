# -*- coding: utf-8 -*-
"""C03 (first version) ELECTRON_LOCALIZATION_ATLAS.csv and C04 EC2 trans/cis structural review.

C03: merge the C01 state table (NDO metrics for 19 state pairs) with the real-space spin / Hirshfeld / Mulliken / Loewdin
     metrics recorded in v1.1 evidence (RCI15_HIRSHFELD_PARTITION.json, RCI13_EC2_WB97X_DENSITY.json, RCI13_EC2_CIS_WB97X_MINIMUM.json).
C04: recompute Li-O distances / Li coordination and EC carbonyl/ring C-O bond lengths directly from the frozen job.xyz
     geometries (wB97X trans radical/cation, cis radical/cation; r2SCAN trans/cis radical/cation), and tabulate the
     energetic/frequency evidence for trans vs cis. Zero new compute (reads existing outputs only).
Outputs outputs/uer_v1_2/q2/ELECTRON_LOCALIZATION_ATLAS.csv, EC2_TRANS_CIS_REVIEW.csv, C03_C04_SUMMARY.json
"""
from __future__ import annotations
import csv, io, json, math, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
WS = rg.WS
EV = WS / "08_evidence/07_分子间相互作用"
ORCA = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
OUT = ROOT / "outputs/uer_v1_2/q2"
OUT.mkdir(parents=True, exist_ok=True)

def write_csv(path, rows):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    cols = list(rows[0].keys()); w.writerow(cols)
    for r in rows: w.writerow([r[c] for c in cols])
    path.write_text(buf.getvalue(), encoding="utf-8")

# ---------------- C03 ----------------
c01 = json.loads((OUT / "C01_STATE_TRANSITION_TABLE.json").read_text(encoding="utf-8"))
hirs = json.loads((EV / "RCI15_HIRSHFELD_PARTITION.json").read_text(encoding="utf-8"))["comparison"]
dens = json.loads((EV / "RCI13_EC2_WB97X_DENSITY.json").read_text(encoding="utf-8"))
cis_full = json.loads((EV / "RCI13_EC2_CIS_WB97X_MINIMUM.json").read_text(encoding="utf-8"))
cisw = cis_full["cis_minimum"]
aux = {}
def put(label, method, **kw):
    aux[(label, method)] = kw
v = hirs["n2_CN4_vertical"]; r = hirs["n2_CN4_relaxed"]
put("DME n=2 CN=4 vertical", "r2SCAN-3c/SMD", voronoi_li=v["voronoi_li"], rms_A=v["rms_A"], hirshfeld_li=v["hirshfeld_li_spin"], mulliken_li=v["mulliken_li"], loewdin_li=v["loewdin_li"], source="RCI15_HIRSHFELD_PARTITION.json")
put("DME n=2 CN=4 relaxed", "r2SCAN-3c/SMD", voronoi_li=r["voronoi_li"], rms_A=r["rms_A"], hirshfeld_li=r["hirshfeld_li_spin"], mulliken_li=r["mulliken_li"], loewdin_li=r["loewdin_li"], source="RCI15_HIRSHFELD_PARTITION.json")
tr = dens["comparison_r2scan_trans_relaxed"]; sd = dens["spin_density_cube"]
put("EC2 trans relaxed", "r2SCAN-3c/SMD", voronoi_li=tr["spin_density_100"]["voronoi_li_fraction"], rms_A=tr["spin_density_100"]["rms_radius_A"], frac_within_2A=tr["spin_density_100"]["fraction_within_2A"], frac_beyond_4A=tr["spin_density_100"]["fraction_beyond_4A"], mulliken_li=tr["mulliken_li_spin"], loewdin_li=tr["loewdin_li_spin"], source="RCI13_EC2_WB97X_DENSITY.json comparison_r2scan_trans_relaxed")
put("EC2 trans relaxed", "wB97X-D4/def2-TZVP/SMD", voronoi_li=sd["voronoi_li_fraction"], rms_A=sd["rms_radius_A"], frac_within_2A=sd["fraction_within_2A"], frac_beyond_4A=sd["fraction_beyond_4A"], mulliken_li=dens["atomic_spin_populations"]["mulliken"]["spin_li"], loewdin_li=dens["atomic_spin_populations"]["loewdin"]["spin_li"], source="RCI13_EC2_WB97X_DENSITY.json (job 5351141)")
cr = dens["r2scan_cis_relaxed_reference"]
put("EC2 cis relaxed", "r2SCAN-3c/SMD", voronoi_li=cr["voronoi_li_fraction"], rms_A=cr["rms_radius_A"], loewdin_li=cr["loewdin_li_spin"], source="RCI13_EC2_WB97X_DENSITY.json r2scan_cis_relaxed_reference")
put("EC2 cis relaxed", "wB97X-D4/def2-TZVP/SMD", voronoi_li=cisw["voronoi_li_fraction"], rms_A=cisw["rms_radius_A"], frac_within_2A=cisw["fraction_within_2A"], frac_beyond_4A=cisw["fraction_beyond_4A"], mulliken_li=cisw["mulliken_li_spin"], loewdin_li=cisw["loewdin_li_spin"], source="RCI13_EC2_CIS_WB97X_MINIMUM.json cis_minimum")

atlas = []
for s in c01["states"]:
    a = aux.get((s["state"], s["method"]), {})
    atlas.append({"state": s["state"], "composition": s["composition"], "coordination": s["coordination"], "geometry": s["geometry"], "method": s["method"],
                  "dominant_attachment_NDO_occupation": s["dominant_attachment_NDO_occupation"], "NDO_Li_Loewdin": s["Li_Loewdin_weight"], "NDO_Li_Mulliken": s["Li_Mulliken_weight"],
                  "attachment_density_Li_Loewdin": s["attachment_density_Li_Loewdin"], "n_attachment_NDO_gt_0.01": s["n_attachment_NDO_gt_0.01"], "attachment_NDO_sum": s["attachment_NDO_sum"],
                  "NDO_assignment": s["assignment"],
                  "realspace_Voronoi_Li_spin": a.get("voronoi_li", ""), "realspace_rms_radius_A": a.get("rms_A", ""),
                  "frac_within_2A": a.get("frac_within_2A", ""), "frac_beyond_4A": a.get("frac_beyond_4A", ""),
                  "Hirshfeld_Li_spin": a.get("hirshfeld_li", ""), "Mulliken_Li_spin": a.get("mulliken_li", ""), "Loewdin_Li_spin": a.get("loewdin_li", ""),
                  "realspace_source": a.get("source", ""), "evidence": s["evidence"]})
write_csv(OUT / "ELECTRON_LOCALIZATION_ATLAS.csv", atlas)

# ---------------- C04 ----------------
def read_xyz(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    n = int(lines[0].strip()); out = []
    for l in lines[2:2 + n]:
        p = l.split(); out.append((p[0], float(p[1]), float(p[2]), float(p[3])))
    return out

def dist(a, b): return math.sqrt(sum((x - y) ** 2 for x, y in zip(a[1:], b[1:])))

GEOM = [
 ("wB97X-D4/def2-TZVP/SMD", "trans", "radical", "rci13_ec2_trans_wb97x_radical_opt2", "minimum (opt2, freq2 0 imaginary)"),
 ("wB97X-D4/def2-TZVP/SMD", "trans", "cation", "rci13_ec2_trans_wb97x_cation_opt2", "minimum (opt2, freq2 0 imaginary)"),
 ("wB97X-D4/def2-TZVP/SMD", "cis", "radical", "rci13_ec2_cis_wb97x_radical_freq", "minimum (freq 0 imaginary)"),
 ("wB97X-D4/def2-TZVP/SMD", "cis", "cation", "rci13_ec2_cis_wb97x_cation_opt", "stationary point in a very flat saddle region (imaginary mode -8.95 cm-1)"),
 ("r2SCAN-3c/SMD", "trans", "radical", "cfm10_ec2_trans_radical_opt", "relaxed radical geometry (r2SCAN)"),
 ("r2SCAN-3c/SMD", "trans", "cation", "cfm10_ec2_trans_cation_opt", "cation geometry (r2SCAN)"),
 ("r2SCAN-3c/SMD", "cis", "radical", "cfm10_ec2_cis_radical_opt", "relaxed radical geometry (r2SCAN)"),
 ("r2SCAN-3c/SMD", "cis", "cation", "cfm10_ec2_cis_cation_opt", "cation geometry (r2SCAN)"),
]
geo_rows = []
for level, conf, state, jobdir, status in GEOM:
    p = ORCA / jobdir / "job.xyz"
    assert p.exists(), str(p)
    atoms = read_xyz(p)
    li = [a for a in atoms if a[0] == "Li"][0]
    Os = [a for a in atoms if a[0] == "O"]
    li_o = sorted(round(dist(li, o), 3) for o in Os)
    Cs = [a for a in atoms if a[0] == "C"]
    co = []
    for c in Cs:
        ds = sorted(round(dist(c, o), 3) for o in Os if dist(c, o) < 1.65)
        if ds: co.append(ds)
    co_sorted = sorted(co)
    geo_rows.append({"level": level, "conformer": conf, "state": state, "job_dir": jobdir, "geometry_status": status,
                     "n_atoms": len(atoms), "Li_O_distances_A": ";".join(str(x) for x in li_o),
                     "Li_CN_within_2.6A": sum(1 for x in li_o if x < 2.6), "Li_CN_within_2.2A": sum(1 for x in li_o if x < 2.2),
                     "Li_nearest_O_A": li_o[0],
                     "EC_CO_shortest_A": ";".join(str(c[0]) for c in co_sorted), "EC_CO_ring_A": ";".join("/".join(str(x) for x in c[1:]) for c in co_sorted)})
write_csv(OUT / "EC2_TRANS_CIS_REVIEW.csv", geo_rows)

# energetic/frequency summary from v1.1 evidence (values quoted from the evidence JSONs)
cismin = cisw; dens_json = dens
ea_trans = json.loads((EV / "RCI13_EC2_WB97X_EA.json").read_text(encoding="utf-8"))
lig = json.loads((EV / "RCI13_EC2_LIGAND_STAB.json").read_text(encoding="utf-8"))
cis_ea = json.loads((EV / "RCI13_EC2_CIS_CATION_STATIONARY_EA.json").read_text(encoding="utf-8"))
energy_rows = [
 {"property": "E_opt (radical) Eh", "trans": -692.844278555688, "cis": cismin["E_opt_Eh"], "cis_minus_trans": round(cismin["E_opt_Eh"] - (-692.844278555688), 6), "note": "wB97X-D4/def2-TZVP/SMD relaxed radical minima"},
 {"property": "ZPE Eh", "trans": 0.15266344, "cis": cismin["ZPE_Eh"], "cis_minus_trans": round(cismin["ZPE_Eh"] - 0.15266344, 8), "note": ""},
 {"property": "H Eh", "trans": -692.67761366, "cis": cismin["H_Eh"], "cis_minus_trans": round(cismin["H_Eh"] + 692.67761366, 6), "note": ""},
 {"property": "G Eh", "trans": -692.73272114, "cis": cismin["G_Eh"], "cis_minus_trans": round(cismin["G_Eh"] + 692.73272114, 6), "note": ""},
 {"property": "dE cis-trans eV", "trans": 0.0, "cis": cis_full["cis_minus_trans_wB97X"]["dE_opt_eV"], "cis_minus_trans": cis_full["cis_minus_trans_wB97X"]["dE_opt_eV"], "note": "electronic (Opt energies); dG = %.4f eV" % cis_full["cis_minus_trans_wB97X"]["dG_eV"]},
 {"property": "EA_elec eV (trans minimum-to-minimum; cis at stationary point)", "trans": 1.7600, "cis": cis_ea["electron_affinity_at_cis_stationary_point_eV"]["EA_electronic_eV"], "cis_minus_trans": round(cis_ea["electron_affinity_at_cis_stationary_point_eV"]["EA_electronic_eV"] - 1.7600, 4), "note": "trans from RCI13_EC2_WB97X_EA.json minimum_to_minimum: electronic 1.7600, ZPE-corrected 1.8427 eV; cis cation is a saddle-region stationary point"},
 {"property": "EA_ZPE eV", "trans": 1.8427, "cis": cis_ea["electron_affinity_at_cis_stationary_point_eV"]["EA_ZPE_corrected_eV"], "cis_minus_trans": round(cis_ea["electron_affinity_at_cis_stationary_point_eV"]["EA_ZPE_corrected_eV"] - 1.8427, 4), "note": "cis ZPE-corrected value at stationary point 1; range 1.329-1.336 eV across three stationary points"},
 {"property": "r2SCAN trans-cis EA difference eV", "trans": 1.6845, "cis": 1.2866, "cis_minus_trans": round(1.2866 - 1.6845, 4), "note": "r2SCAN-3c/SMD derived radical EA (RCI13 summary); trans lower by 0.3710 eV on r2SCAN"},
]
write_csv(OUT / "EC2_TRANS_CIS_ENERGETICS.csv", [{k: r[k] for k in ("property", "trans", "cis", "cis_minus_trans", "note")} for r in energy_rows])

summary = {"schema": "uer.v1_2.c03_c04/1.0", "generated_at": rg.now_iso(), "n_atlas_rows": len(atlas),
           "atlas_rows_with_realspace": sum(1 for a in atlas if a["realspace_source"] != ""),
           "ndo_vs_realspace": {"DME_CN4_r2SCAN_vertical": {"NDO_Li_Loewdin": 0.6647, "Voronoi_Li_spin": 0.0207, "Hirshfeld_Li_spin": 0.273613, "Loewdin_Li_spin": 0.6623, "Mulliken_Li_spin": 1.1987},
                                "DME_CN4_r2SCAN_relaxed": {"NDO_Li_Loewdin": 0.8302, "Voronoi_Li_spin": 0.3851, "Hirshfeld_Li_spin": 0.627392, "Loewdin_Li_spin": 0.8297, "Mulliken_Li_spin": 1.088},
                                "EC2_trans_r2SCAN_relaxed": {"NDO_Li_Loewdin": 0.0366, "Voronoi_Li_spin": 0.014236, "Loewdin_Li_spin": 0.032937, "Mulliken_Li_spin": 0.031498},
                                "EC2_trans_wB97X_relaxed": {"NDO_Li_Loewdin": 0.0459, "Voronoi_Li_spin": 0.014033, "Loewdin_Li_spin": 0.04072, "Mulliken_Li_spin": 0.047136},
                                "EC2_cis_r2SCAN_relaxed": {"NDO_Li_Loewdin": 0.9444, "Voronoi_Li_spin": 0.801807, "Loewdin_Li_spin": 0.946297},
                                "EC2_cis_wB97X_relaxed": {"NDO_Li_Loewdin": 0.9711, "Voronoi_Li_spin": 0.880018, "Loewdin_Li_spin": 0.973053, "Mulliken_Li_spin": 1.00838}},
           "c04_geometry_findings": [{"level": g["level"], "conformer": g["conformer"], "state": g["state"], "Li_O": g["Li_O_distances_A"], "Li_CN_2.6A": g["Li_CN_within_2.6A"], "Li_CN_2.2A": g["Li_CN_within_2.2A"], "EC_CO_shortest": g["EC_CO_shortest_A"], "EC_CO_ring": g["EC_CO_ring_A"]} for g in geo_rows],
           "new_core_hours": 0.0,
           "limitations": ["C03: real-space spin / Hirshfeld / Mulliken / Loewdin values are only available for DME CN=4 (r2SCAN two states) and EC2 trans/cis relaxed (r2SCAN + wB97X); the other 13 atlas rows carry NDO metrics only.",
                           "NDO weights and real-space Voronoi fractions are different quantities (AO-space difference-density decomposition vs real-space spin integration); they are reported side by side, never converted into each other or treated as probabilities.",
                           "C04: Li-O distances recomputed from frozen job.xyz; coordination count depends on the cutoff (2.6 A vs 2.2 A reported; both shown). EC carbonyl/ring C-O assignment uses a 1.65 A C-O cutoff and is a geometric heuristic, not a bond-order analysis.",
                           "wB97X cis cation geometry is a stationary point in a flat saddle region, not a frequency-verified minimum; cis energetics/EA are stationary-point values.",
                           "No cis<->trans interconversion path or barrier was computed (still open, C08/C09)."]}
rg.atomic_write_json(OUT / "C03_C04_SUMMARY.json", summary, allow_overwrite=True)
print("atlas rows", len(atlas), "with real-space", summary["atlas_rows_with_realspace"])
for g in geo_rows:
    print(f"{g['level'][:6]:6s} {g['conformer']:5s} {g['state']:7s} Li-O {g['Li_O_distances_A']:24s} CN(2.6)={g['Li_CN_within_2.6A']} CN(2.2)={g['Li_CN_within_2.2A']} C=O {g['EC_CO_shortest_A']} ring {g['EC_CO_ring_A']}")
print("--- energetics")
for e in energy_rows: print(f"  {e['property']:62s} trans={e['trans']} cis={e['cis']} diff={e['cis_minus_trans']}")
