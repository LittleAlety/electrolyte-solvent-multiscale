# -*- coding: utf-8 -*-
"""C01 (first version) STATE_TRANSITION_TABLE.csv: collect every reduced/oxidised state pair for which v1.1 evidence records
NDO Li weights and SP energies. Zero new compute; reads only frozen v1.1 evidence JSONs."""
from __future__ import annotations
import csv, io, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/uer_v1_2"))
from common import run_guard as rg
EV = rg.WS / "08_evidence/07_分子间相互作用"
OUT = ROOT / "outputs/uer_v1_2/q2"
OUT.mkdir(parents=True, exist_ok=True)

SRC = [
 # (file, state key, label, composition, coordination, geometry, method)
 ("RCI15_NDO_ANALYSIS.json", "vertical", "DME n=2 CN=4 vertical", "Li(DME)2", "CN=4 (2x bidentate)", "cation geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_ANALYSIS.json", "relaxed", "DME n=2 CN=4 relaxed", "Li(DME)2", "CN=4 (2x bidentate)", "relaxed radical geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_DME_VERTICAL.json", "dme_n2_cn3_vertical", "DME n=2 CN=3 vertical", "Li(DME)2", "CN=3 (bidentate+monodentate)", "cation geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_DME_EXTRA.json", "dme_n2_cn3_relaxed", "DME n=2 CN=3 relaxed", "Li(DME)2", "CN=3 (bidentate+monodentate)", "relaxed radical geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_DME_EXTRA.json", "dme_n2_cn2_relaxed", "DME n=2 CN=2 relaxed", "Li(DME)2", "CN=2 (2x monodentate)", "relaxed radical geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_DME_VERTICAL.json", "dme_n1_cn2_vertical", "DME n=1 CN=2 vertical", "Li(DME)", "CN=2 (bidentate)", "cation geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_DME_EXTRA.json", "dme_n1_cn2_relaxed", "DME n=1 CN=2 relaxed", "Li(DME)", "CN=2 (bidentate)", "relaxed radical geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_DME_WB97X.json", "dme_n2_cn4_vertical_wb97x", "DME n=2 CN=4 vertical", "Li(DME)2", "CN=4 (2x bidentate)", "cation geometry", "wB97X-D4/def2-TZVP/SMD"),
 ("RCI15_NDO_DME_WB97X.json", "dme_n2_cn4_relaxed_wb97x", "DME n=2 CN=4 relaxed", "Li(DME)2", "CN=4 (2x bidentate)", "relaxed radical geometry", "wB97X-D4/def2-TZVP/SMD"),
 ("RCI15_NDO_DME_CN3_WB97X.json", "dme_n2_cn3_vertical_wb97x", "DME n=2 CN=3 vertical", "Li(DME)2", "CN=3 (bidentate+monodentate)", "cation geometry", "wB97X-D4/def2-TZVP/SMD"),
 ("RCI15_NDO_DME_CN3_WB97X.json", "dme_n2_cn3_relaxed_wb97x", "DME n=2 CN=3 relaxed", "Li(DME)2", "CN=3 (bidentate+monodentate)", "relaxed radical geometry", "wB97X-D4/def2-TZVP/SMD"),
 ("RCI15_NDO_EC2_VERTICAL.json", "trans_vertical_r2cat_geom", "EC2 trans vertical", "Li(EC)2", "CN=4 (2x bidentate, trans)", "r2SCAN cation geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_EC2.json", "trans_relaxed_r2scan", "EC2 trans relaxed", "Li(EC)2", "CN=4 (2x bidentate, trans)", "r2SCAN relaxed radical geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_EC2_VERTICAL.json", "cis_vertical_r2cat_geom", "EC2 cis vertical", "Li(EC)2", "CN=4 (2x bidentate, cis)", "r2SCAN cation geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_EC2.json", "cis_relaxed_r2scan", "EC2 cis relaxed", "Li(EC)2", "CN=4 (2x bidentate, cis)", "r2SCAN relaxed radical geometry", "r2SCAN-3c/SMD"),
 ("RCI15_NDO_EC2_WB97X_VERTICAL.json", "trans_vertical_wb97x", "EC2 trans vertical", "Li(EC)2", "CN=4 (2x bidentate, trans)", "wB97X cation minimum geometry", "wB97X-D4/def2-TZVP/SMD"),
 ("RCI15_NDO_EC2_WB97X.json", "trans_relaxed_wb97x", "EC2 trans relaxed", "Li(EC)2", "CN=4 (2x bidentate, trans)", "wB97X relaxed radical minimum geometry", "wB97X-D4/def2-TZVP/SMD"),
 ("RCI15_NDO_EC2_WB97X_VERTICAL.json", "cis_vertical_wb97x", "EC2 cis vertical", "Li(EC)2", "CN=4 (2x bidentate, cis)", "wB97X cis-cation stationary-point geometry (flat saddle region)", "wB97X-D4/def2-TZVP/SMD"),
 ("RCI15_NDO_EC2_WB97X.json", "cis_relaxed_wb97x", "EC2 cis relaxed", "Li(EC)2", "CN=4 (2x bidentate, cis)", "wB97X relaxed radical minimum geometry", "wB97X-D4/def2-TZVP/SMD"),
]
HA_EV = 27.211386245988
cache = {}
rows = []
for fn, key, label, comp, cn, geom, method in SRC:
    if fn not in cache:
        cache[fn] = json.loads((EV / fn).read_text(encoding="utf-8"))
    v = cache[fn]["states"][key]
    top = v["top_ndos_by_abs_occupation"][0]
    E0 = v["radical_job"]["E_Eh"]; Ep = v["cation_job"]["E_Eh"]
    rows.append({"state": label, "composition": comp, "coordination": cn, "geometry": geom, "method": method,
                 "E_radical_Eh": E0, "E_cation_Eh": Ep, "E_radical_minus_cation_eV": round((E0 - Ep) * HA_EV, 4),
                 "dominant_attachment_NDO_occupation": top["occupation"], "Li_Loewdin_weight": top["li_loewdin"], "Li_Mulliken_weight": top["li_mulliken"],
                 "attachment_density_Li_Loewdin": v["attachment_density_li_loewdin"], "n_attachment_NDO_gt_0.01": v["n_attachment_ndo_gt_0.01"],
                 "attachment_NDO_sum": v["attachment_sum_occupation"], "electron_count_difference": v["electron_count_from_trace_DS"]["difference"],
                 "assignment": "Li-centred" if top["li_loewdin"] >= 0.75 else ("ligand-centred" if top["li_loewdin"] < 0.25 else "mixed"),
                 "evidence": fn, "state_key": key})
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
cols = list(rows[0].keys()); w.writerow(cols)
for r in rows: w.writerow([r[c] for c in cols])
(OUT / "STATE_TRANSITION_TABLE.csv").write_text(buf.getvalue(), encoding="utf-8")
out = {"schema": "uer.v1_2.c01_state_transition_table/1.0", "generated_at": rg.now_iso(), "n_states": len(rows), "new_core_hours": 0.0,
       "note": "First version: only the states with NDO evidence (r2SCAN and wB97X). Hirshfeld/real-space spin only for CN=4 two states (v1.1); other states and n=3 channels to be appended when their evidence is integrated.",
       "states": rows}
rg.atomic_write_json(OUT / "C01_STATE_TRANSITION_TABLE.json", out, allow_overwrite=True)
for r in rows:
    print(f"{r['method'][:6]:6s} {r['state']:24s} Li_L={r['Li_Loewdin_weight']:.4f} E0-E+={r['E_radical_minus_cation_eV']:+.3f} eV -> {r['assignment']}")
