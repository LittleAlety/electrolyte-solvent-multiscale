# -*- coding: utf-8 -*-
"""C05 analysis: wB97X-level NDO completions for DME CN=2 and n=1.

Reuses the v1.1 NDO machinery (`rci15_ndo_analysis.py`: ORCA AO-matrix parsing, Loewdin-orthogonalised difference
density diagonalisation, Mulliken/Loewdin Li weights) on the freshly downloaded WHU-HPC ORCA 7.0.0 outputs.

Inputs: work/c05_orca/results/<state>_<rad|cat>/{<name>.out, <name>.molden.input, job.xyz}
Outputs: outputs/uer_v1_2/q2/C05_NDO_WB97X.csv, C05_NDO_WB97X.json
"""
from __future__ import annotations
import importlib.util, json, re, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = ROOT / "work/c05_orca/results"
OUT = ROOT / "outputs/uer_v1_2/q2"
SPEC = importlib.util.spec_from_file_location("rci15_ndo_analysis", WS / "05_code/electrolyte-solvent-multiscale/scripts/uer_v1.1/rci15_ndo_analysis.py")
base = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(base)
# v1.1 r2SCAN reference values (same states) for the level comparison
R2SCAN_REF = {
 "dme_n2_cn2_relaxed": {"rad_E": -625.091209825186, "cat_E": -625.043538039426},
 "dme_n1_cn2_relaxed": {"rad_E": -316.302059896902, "cat_E": -316.252699106584},
 "dme_n1_cn2_vertical": {"rad_E": -316.301737615786, "cat_E": -316.253032214985},
}
STATES = ["dme_n2_cn2_relaxed", "dme_n1_cn2_relaxed", "dme_n1_cn2_vertical"]


def load(name):
    p = RES / name / f"{name}.out"
    txt = p.read_text(encoding="utf-8", errors="replace")
    D, symD = base.parse_matrix(txt, "DENSITY")
    S, symS = base.parse_matrix(txt, "OVERLAP MATRIX")
    try:
        spin, symSpin = base.parse_matrix(txt, "SPIN DENSITY")
    except ValueError:
        spin, symSpin = None, None
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    els, X = base.read_xyz(RES / name / "job.xyz")
    return {"D": D, "S": S, "spin": spin, "E": float(e[-1]) if e else None,
            "terminated": "ORCA TERMINATED NORMALLY" in txt, "els": els, "X": X,
            "sym_D": symD, "sym_S": symS, "sym_spin": symSpin, "n": D.shape[0], "name": name, "nao": int(D.shape[0])}


rows = []
summary = {"schema": "uer.v1_2.c05_ndo_wb97x/1.0", "job": "WHU-HPC hpxg 5406783 (ORCA 7.0.0)",
           "level": "wB97X-D4 def2-TZVP TightSCF SlowConv SMD(acetonitrile); radical (0,2) and cation (+1,1) SPs with AO density/overlap/spin printed at the SAME geometry",
           "method": "dD = D(rad) - D(cat); NDO occupations = eigenvalues of S^{1/2} dD S^{1/2} (trace 1); Li weights by Mulliken and Loewdin",
           "states": {}}
for state in STATES:
    for label in ("rad", "cat"):
        name = f"{state}_{label}"
        j = load(name)
        summary["states"].setdefault(state, {})[label] = {
            "job": name, "E_Eh": j["E"], "terminated_normally": j["terminated"], "nao": j["nao"],
            "sym_D": j["sym_D"], "sym_S": j["sym_S"]}
        if label == "rad":
            R = j
        else:
            C = j
    els_r, Xr = R["els"], R["X"]; els_c, Xc = C["els"], C["X"]
    same_geom = (els_r == els_c) and float(np.abs(Xr - Xc).max()) < 1e-6
    assert same_geom, f"geometry differs for {state}"
    assert R["n"] == C["n"] and R["nao"] == C["nao"]
    S = R["S"]; assert np.abs(S - C["S"]).max() < 1e-6
    assert R["spin"] is not None, f"no spin density for {state}"
    D_alpha = R["D"]; D_spin = R["spin"]
    Dr = 2.0 * D_alpha - D_spin; Dc = C["D"]
    ne_r = float(np.trace(Dr @ S)); ne_c = float(np.trace(Dc @ S))
    dD = Dr - Dc; dD = 0.5 * (dD + dD.T)
    # AO -> atom map from the Molden file
    from pyscf.tools import molden
    mol = molden.load(RES / R["name"] / f"{R['name']}.molden.input", verbose=0)[0]
    labels = mol.ao_labels(fmt=None)
    atoms = [int(l[0]) for l in labels]
    li_idx = [i for i, e in enumerate(els_r) if e == "Li"]
    assert len(li_idx) == 1, li_idx
    li = li_idx[0]
    ao_li = [i for i, a in enumerate(atoms) if a == li]
    assert len(atoms) == R["n"], (len(atoms), R["n"])
    # Loewdin-orthogonalised difference density
    s_val, s_vec = np.linalg.eigh(S)
    s_half = s_vec @ np.diag(np.sqrt(s_val)) @ s_vec.T
    s_neg = s_vec @ np.diag(1.0 / np.sqrt(s_val)) @ s_vec.T
    W = s_half @ dD @ s_half
    W = 0.5 * (W + W.T)
    occ, vec = np.linalg.eigh(W)
    order = np.argsort(occ)[::-1]
    occ = occ[order]; vec = vec[:, order]
    c_ao = s_neg @ vec                      # AO coefficients of the NDOs
    # Li weights
    li_mull = np.array([float(np.sum(c_ao[ao_li, k] * (S @ c_ao[:, k])[ao_li])) for k in range(c_ao.shape[1])])
    c_lo = s_half @ c_ao
    li_loew = np.array([float(np.sum(c_lo[ao_li, k] ** 2)) for k in range(c_lo.shape[1])])
    pos = [(float(occ[k]), float(li_mull[k]), float(li_loew[k])) for k in range(len(occ)) if occ[k] > 0.01]
    top = pos[0] if pos else (None, None, None)
    rows.append({"state": state, "E_radical_Eh": round(R["E"], 9), "E_cation_Eh": round(C["E"], 9),
                 "E_diff_eV": round((R["E"] - C["E"]) * 27.211386245988, 5), "nao": R["nao"],
                 "n_ndo_positive_gt_0.01": len(pos), "ndo_sum": round(float(sum(o for o, _, _ in pos)), 4),
                 "top_ndo_occupation": round(top[0], 4) if top[0] is not None else None,
                 "top_ndo_Li_mulliken": round(top[1], 4) if top[1] is not None else None,
                 "top_ndo_Li_loewdin": round(top[2], 4) if top[2] is not None else None,
                 "top3": ";".join(f"{o:.3f}/{m:.3f}/{l:.3f}" for o, m, l in pos[:3]),
                 "r2scan_E_diff_eV": round((R2SCAN_REF[state]["rad_E"] - R2SCAN_REF[state]["cat_E"]) * 27.211386245988, 5)})
    summary["states"][state]["same_geometry"] = True
    summary["states"][state]["electron_count_trace"] = {"radical": round(ne_r, 4), "cation": round(ne_c, 4)}
    summary["states"][state]["n_ndo_positive"] = len(pos)
import pandas as pd
df = pd.DataFrame(rows); df.to_csv(OUT / "C05_NDO_WB97X.csv", index=False)
summary["table"] = rows
summary["new_core_hours"] = None
summary["note"] = "core-hours are recorded in COMPUTE_LEDGER.csv from the Slurm accounting"
(OUT / "C05_NDO_WB97X.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(df.to_string(index=False))
