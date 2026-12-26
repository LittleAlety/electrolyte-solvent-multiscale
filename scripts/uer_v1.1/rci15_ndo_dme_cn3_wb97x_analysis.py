#!/usr/bin/env python3
"""RCI15 extension 6: Natural Difference Orbitals (NDO) for the VERTICAL wB97X-D4/def2-TZVP/SMD EC2 reduced states
[Li(EC)2] (trans at its wB97X cation minimum; cis at its wB97X cis-cation stationary-point geometry), relative to the cation reference at the same geometry.

Same method as rci15_ndo_analysis.py (n=2 CN=4 DME states):
  radical: r2SCAN-3c TightSCF SlowConv SMD(acetonitrile), charge 0 mult 2, Print[P_Overlap], Print[P_Density], Print[P_SpinDensity]
  cation : r2SCAN-3c TightSCF SlowConv SMD(acetonitrile), charge +1 mult 1, Print[P_Overlap], Print[P_Density]
at the SAME geometry (the r2SCAN relaxed radical geometry of each conformer).
dD = D(rad) - D(cat); NDO occupations = eigenvalues of S^{1/2} dD S^{1/2}; Li weights via Mulliken / Loewdin.
Writes 08_evidence/07_分子间相互作用/RCI15_NDO_DME_CN3_WB97X.json
"""
from __future__ import annotations
import importlib.util, json, re, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
SPEC = importlib.util.spec_from_file_location("rci15_ndo_analysis", WS / "05_code/electrolyte-solvent-multiscale/scripts/uer_v1.1/rci15_ndo_analysis.py")
base = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(base)

STATES = {
    "dme_n2_cn3_relaxed_wb97x": {"rad": ("rci15_ndo_dme_cn3r_wb97x_radical_spin", "5394929"), "cat": ("rci15_ndo_dme_cn3r_wb97x_cation_sp", "5394930")},
    "dme_n2_cn3_vertical_wb97x": {"rad": ("rci15_ndo_dme_cn3v_wb97x_radical_spin", "5394935"), "cat": ("rci15_ndo_dme_cn3v_wb97x_cation_sp", "5394936")},
}
JOBS_DETAIL = [
    {"job_id": "5394929", "name": "rci15_ndo_dme_cn3r_wb97x_radical_spin", "state": "COMPLETED", "sacct_elapsed": "00:07:43", "cpus": 4, "core_hours": 0.5144},
    {"job_id": "5394930", "name": "rci15_ndo_dme_cn3r_wb97x_cation_sp", "state": "COMPLETED", "sacct_elapsed": "00:05:09", "cpus": 4, "core_hours": 0.3433},
    {"job_id": "5394935", "name": "rci15_ndo_dme_cn3v_wb97x_radical_spin", "state": "COMPLETED", "sacct_elapsed": "00:07:03", "cpus": 4, "core_hours": 0.47},
    {"job_id": "5394936", "name": "rci15_ndo_dme_cn3v_wb97x_cation_sp", "state": "COMPLETED", "sacct_elapsed": "00:04:32", "cpus": 4, "core_hours": 0.3022},
    {"job_id": "5395172", "name": "rci15_ndo_dme_cn3_wb97x_molden", "state": "COMPLETED", "sacct_elapsed": "00:00:02", "cpus": 1, "core_hours": 0.0006},
]

def load_job_local(name):
    p = RES / name / "job.out"
    txt = p.read_text(encoding="utf-8", errors="replace")
    D, symD = base.parse_matrix(txt, "DENSITY")
    S, symS = base.parse_matrix(txt, "OVERLAP MATRIX")
    try:
        spin, symSpin = base.parse_matrix(txt, "SPIN DENSITY")
    except ValueError:
        spin, symSpin = None, None
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    els, X = base.read_xyz(RES / name / "job.xyz")
    return {"D": D, "S": S, "spin": spin, "E": float(e[-1]) if e else None, "terminated": "TERMINATED NORMALLY" in txt, "els": els, "X": X,
            "sym_D": symD, "sym_S": symS, "sym_spin": symSpin, "n": D.shape[0], "name": name}

def ao_map_local(name):
    from pyscf.tools import molden
    mol = molden.load(RES / name / "job.molden.input", verbose=0)[0]
    labels = mol.ao_labels(fmt=None)
    atoms = [int(l[0]) for l in labels]
    return mol, atoms

def main():
    out = {"schema": "uer.rci15.ndo_ec2/1.0", "date": "2026-12-26",
           "purpose": "RCI15 extension 8: natural difference orbitals (NDO) for the wB97X-D4/def2-TZVP/SMD n=2 CN=3 (bidentate + monodentate) DME reduced states [Li(DME)2], relaxed (at the wB97X-relaxed radical geometry) and vertical (at the wB97X cation geometry), relative to the cation (charge +1, mult 1) at the SAME geometry.",
           "method": base.__doc__.split("Writes")[0].strip() if base.__doc__ else "",
           "jobs": {k: {"radical": v["rad"], "cation": v["cat"]} for k, v in STATES.items()},
           "geometry_source": {"dme_n2_cn3_relaxed_wb97x": "results/orca_jobs/cfm12_cn3_wb97x_radical_opt/job.xyz (wB97X-D4/def2-TZVP/SMD relaxed CN=3 radical geometry, 33 atoms, E=-625.740141193703 Eh)", "dme_n2_cn3_vertical_wb97x": "results/orca_jobs/rci14_cn3_wb97x_cation_opt2/job.xyz (wB97X-D4/def2-TZVP/SMD CN=3 cation geometry, 33 atoms, E=-625.705268893521 Eh)"},
           "level": "wB97X-D4 def2-TZVP TightSCF SlowConv SMD(acetonitrile); radical (0,2) and cation (+1,1) SPs with AO density matrices at the same geometry; dD = D(rad) - D(cat), NDO occupations and Li weights as in rci15_ndo_analysis.py",
           "jobs_detail": JOBS_DETAIL, "total_hpc_core_hours": round(sum(j["core_hours"] for j in JOBS_DETAIL), 4),
           "states": {}}
    for state, v in STATES.items():
        jr, jc = v["rad"][0], v["cat"][0]
        R, C = load_job_local(jr), load_job_local(jc)
        els_r, Xr = R["els"], R["X"]; els_c, Xc = C["els"], C["X"]
        same_geom = (els_r == els_c) and float(np.abs(Xr - Xc).max()) < 1e-6
        mol_r, atoms_r = ao_map_local(jr); mol_c, atoms_c = ao_map_local(jc)
        li_idx = [i for i, e in enumerate(els_r) if e == "Li"]; assert len(li_idx) == 1
        li = li_idx[0]
        ao_li = [i for i, a in enumerate(atoms_r) if a == li]
        assert atoms_r == atoms_c and len(atoms_r) == R["n"], (len(atoms_r), R["n"])
        S = R["S"]; assert np.abs(S - C["S"]).max() < 1e-6
        assert R["spin"] is not None
        D_alpha = R["D"]; D_spin = R["spin"]; Dr = 2.0 * D_alpha - D_spin; Dc = C["D"]
        ne_r = float(np.trace(Dr @ S)); ne_c = float(np.trace(Dc @ S)); ne_alpha = float(np.trace(D_alpha @ S)); ne_spin = float(np.trace(D_spin @ S))
        dD = Dr - Dc; dD = 0.5 * (dD + dD.T)
        w, U = np.linalg.eigh(S)
        Shalf = (U * np.sqrt(w)) @ U.T; Shalf_inv = (U * (1.0 / np.sqrt(w))) @ U.T
        dD_L = Shalf @ dD @ Shalf; dD_L = 0.5 * (dD_L + dD_L.T)
        evals, V = np.linalg.eigh(dD_L); order = np.argsort(-evals); evals = evals[order]; V = V[:, order]
        evecs = Shalf_inv @ V
        def li_weights(c):
            sc = S @ c
            wm = float(sum(c[m] * sc[m] for m in ao_li))
            cs = Shalf @ c
            wl = float(sum(cs[m] ** 2 for m in ao_li))
            return wm, wl
        ndo = []
        for k in range(min(12, len(evals))):
            if abs(evals[k]) < 1e-3: continue
            wm, wl = li_weights(evecs[:, k])
            cs = Shalf @ evecs[:, k]
            atom_w = {}
            for a in range(len(els_r)):
                idx = [i for i, aa in enumerate(atoms_r) if aa == a]
                atom_w[a] = float(sum(cs[i] ** 2 for i in idx))
            top = sorted(atom_w.items(), key=lambda x: -x[1])[:4]
            ndo.append({"index": int(k), "occupation": round(float(evals[k]), 4), "li_mulliken": round(wm, 4), "li_loewdin": round(wl, 4),
                        "top_atoms_loewdin": [{"atom": int(a), "element": els_r[a], "weight": round(float(x), 4)} for a, x in top]})
        pos = evals[evals > 1e-3]; neg = evals[evals < -1e-3]
        D_att = sum(n * np.outer(evecs[:, k], evecs[:, k]) for k, n in enumerate(evals) if n > 0.01)
        D_det = sum((-n) * np.outer(evecs[:, k], evecs[:, k]) for k, n in enumerate(evals) if n < -0.01)
        mull_att_li = float(sum((D_att @ S)[m, m] for m in ao_li)); low_att_li = float(sum((Shalf @ D_att @ Shalf)[m, m] for m in ao_li))
        mull_det_li = float(sum((D_det @ S)[m, m] for m in ao_li)); low_det_li = float(sum((Shalf @ D_det @ Shalf)[m, m] for m in ao_li))
        out["states"][state] = {
            "radical_job": {"job": jr, "job_id": v["rad"][1], "E_Eh": R["E"], "terminated_normally": R["terminated"]},
            "cation_job": {"job": jc, "job_id": v["cat"][1], "E_Eh": C["E"], "terminated_normally": C["terminated"]},
            "geometry_identical_rad_vs_cat": bool(same_geom), "nao": int(R["n"]), "li_atom_index": int(li), "n_lo_ao_on_Li": len(ao_li),
            "symmetry_max_abs_D": R["sym_D"], "symmetry_max_abs_S": R["sym_S"], "symmetry_max_abs_spin": R["sym_spin"],
            "radical_alpha_trace_DS": round(ne_alpha, 4), "radical_spin_trace_DS": round(ne_spin, 4),
            "electron_count_from_trace_DS": {"radical": round(ne_r, 4), "cation": round(ne_c, 4), "difference": round(ne_r - ne_c, 4)},
            "ndo_occupation_sum": round(float(evals.sum()), 4), "n_attachment_ndo_gt_0.01": int((evals > 0.01).sum()), "n_detachment_ndo_lt_minus_0.01": int((evals < -0.01).sum()),
            "attachment_sum_occupation": round(float(pos[pos > 0.01].sum()), 4), "detachment_sum_occupation": round(float(neg[neg < -0.01].sum()), 4),
            "top_ndos_by_abs_occupation": ndo,
            "attachment_density_li_mulliken": round(mull_att_li, 4), "attachment_density_li_loewdin": round(low_att_li, 4),
            "detachment_density_li_mulliken": round(mull_det_li, 4), "detachment_density_li_loewdin": round(low_det_li, 4),
        }
        print(state, "ne", round(ne_r, 3), round(ne_c, 3), "sum n", round(float(evals.sum()), 4),
              "| top:", [(round(float(evals[k]), 4), round(li_weights(evecs[:, k])[1], 4)) for k in range(min(4, len(evals)))],
              "| att Li Loewdin", round(low_att_li, 4), "| det Li Loewdin", round(low_det_li, 4))
    out["status"] = ("DONE (extension 8): wB97X-D4/def2-TZVP/SMD NDO for the n=2 CN=3 (bidentate + monodentate) DME reduced state - relaxed (at the wB97X-relaxed radical geometry) and vertical (at the wB97X cation geometry) vs the cation at the same geometry. "
                     "With the CN=4 wB97X NDO (RCI15_NDO_DME_WB97X.json) and the EC2 wB97X NDO (RCI15_NDO_EC2_WB97X.json, RCI15_NDO_EC2_WB97X_VERTICAL.json) the wB97X-level NDO now covers the CN=4 and CN=3 DME complexes and the EC2 trans/cis conformers (vertical+relaxed). "
                     "Remaining without wB97X NDO: DME n=2 CN=2, n=1 CN=2 (r2SCAN NDO only) and the n=2 CN=2 vertical state.")
    out["caveats"] = ["NDO from the difference of AO-basis total density matrices of two separate wB97X-D4/def2-TZVP/SMD SCF calculations (radical charge 0 mult 2; cation charge +1 mult 1, closed shell) at identical geometry/basis.",
                      "Occupation numbers are natural occupation numbers of the difference density (sum = 1.0 for one attached electron); small positive/negative values reflect electronic relaxation/polarization between the two states.",
                      "Li weight of an NDO is a basis-dependent AO population (Mulliken and Loewdin given); the cube-based Voronoi/Hirshfeld analyses are the primary real-space measures.",
                      "The relaxed-state cation reference is a vertical (frozen-geometry) +1 calculation at the relaxed radical geometry; the vertical-state radical and cation are both at the cation geometry. The NDOs characterise the relaxed/vertical reduced state and do NOT by themselves demonstrate a dynamical accepting-centre switch.",
                      "The vertical attachment energy is reported as E(radical) - E(cation) at the cation geometry; a positive value means the neutral radical SCF solution lies above the cation (vertical attachment unbound at this level).",
                      "wB97X NDO for the DME n=2 CN=2 and n=1 CN=2 states was not computed (r2SCAN NDO only)."]
    (EV / "RCI15_NDO_DME_CN3_WB97X.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote RCI15_NDO_DME_CN3_WB97X.json")

if __name__ == "__main__":
    main()
