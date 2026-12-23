#!/usr/bin/env python3
"""RCI15 - Natural Difference Orbitals (NDO) for the n=2 CN=4 [Li(DME)2] reduced state vs the n=1 cation reference.

For the vertical (cation geometry) and relaxed (reduced-optimized geometry) CN=4 states we run r2SCAN-3c/SMD
single points with %output Print[P_Overlap] 1 and Print[P_Density] 1 for both the radical (charge 0, mult 2)
and the cation (charge +1, mult 1) at the SAME geometry. From ORCA's printed AO-basis total density matrices
D(rad) and D(cat) and overlap S we form the difference density dD = D(rad) - D(cat) (trace = 1 electron) and
diagonalize the Loewdin-orthogonalized density S^{1/2} dD S^{1/2} v = n v (AO coefficients c = S^{-1/2} v).
Eigenvalues n>0 are electron-attaching (acceptor / attached-electron) NDOs,
n<0 are detachment (donor) NDOs. Li weights of the NDOs use Mulliken (sum_mu in Li c_mu (S c)_mu) and
Loewdin (sum_mu in Li (S^1/2 c)_mu^2) AO populations.

Jobs (r2SCAN-3c TightSCF SlowConv SMD(acetonitrile)):
  vertical radical 5333511 rci15_ndo_cn4v_radical_sp (job.xyz = rci15_cn4v_radical_hirshfeld geometry)
  vertical cation  5333512 rci15_ndo_cn4v_cation_sp  (job.xyz = cfm04_cn4_cation_dens geometry)
  relaxed radical  5333517 rci15_ndo_cn4r_radical_sp (job.xyz = rci15_cn4r_radical_hirshfeld geometry)
  relaxed cation   5333524 rci15_ndo_cn4r_cation_sp  (job.xyz = rci15_cn4r_cation_sp geometry)
Writes 08_evidence/07_分子间相互作用/RCI15_NDO_ANALYSIS.json and merges an ndo_analysis block into
RCI15_HIRSHFELD_PARTITION.json.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
import numpy as np
import scipy.linalg as sla

sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
JOBS = {
    "vertical": {"rad": ("rci15_ndo_cn4v_radical_spin", "5333682"), "cat": ("rci15_ndo_cn4v_cation_sp", "5333512"),
                 "geom_rad_src": "rci15_cn4v_radical_hirshfeld/job.xyz", "geom_cat_src": "cfm04_cn4_cation_dens/job.xyz"},
    "relaxed": {"rad": ("rci15_ndo_cn4r_radical_spin", "5333683"), "cat": ("rci15_ndo_cn4r_cation_sp", "5333524"),
                "geom_rad_src": "rci15_cn4r_radical_hirshfeld/job.xyz", "geom_cat_src": "rci15_cn4r_cation_sp/job.xyz"},
}


def read_xyz(p):
    L = Path(p).read_text(encoding="utf-8").splitlines(); n = int(L[0])
    els, X = [], []
    for l in L[2:2 + n]:
        t = l.split(); els.append(t[0]); X.append([float(t[1]), float(t[2]), float(t[3])])
    return els, np.array(X)


def parse_matrix(txt, header, occurrence="last"):
    """Parse an ORCA printed square matrix block (rows: 'i  v0 v1 ...', blocks of 6 columns with header lines)."""
    lines = txt.splitlines()
    hits = [i for i, l in enumerate(lines) if l.strip() == header and i > 0 and set(lines[i - 1].strip()) <= set("-")]
    if not hits:
        raise ValueError("header not found: " + header)
    i = (hits[-1] if occurrence == "last" else hits[0]) + 1
    while i < len(lines) and (lines[i].strip() == "" or set(lines[i].strip()) <= set("-")):
        i += 1
    entries = {}
    n = None
    while i < len(lines):
        toks = lines[i].split()
        if toks and all(t.isdigit() for t in toks):
            cols = [int(t) for t in toks]
            i += 1
            got = 0
            while i < len(lines):
                t = lines[i].split()
                if len(t) == len(cols) + 1 and t[0].isdigit():
                    try:
                        vals = [float(x) for x in t[1:]]
                    except ValueError:
                        break
                    r = int(t[0])
                    for c, v in zip(cols, vals):
                        entries[(r, c)] = v
                    if n is None or r + 1 > n:
                        n = r + 1
                    got += 1
                    i += 1
                else:
                    break
            if got == 0:
                break
        else:
            break
    M = np.zeros((n, n))
    for (r, c), v in entries.items():
        M[r, c] = v
    # symmetry check
    sym = float(np.abs(M - M.T).max())
    return M, sym


def load_job(name):
    p = RES / name / "job.out"
    txt = p.read_text(encoding="utf-8", errors="replace")
    D, symD = parse_matrix(txt, "DENSITY")
    S, symS = parse_matrix(txt, "OVERLAP MATRIX")
    try:
        spin, symSpin = parse_matrix(txt, "SPIN DENSITY")
    except ValueError:
        spin, symSpin = None, None
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    xyz = RES / name / "job.xyz"
    els, X = read_xyz(xyz)
    return {"D": D, "S": S, "spin": spin, "E": float(e[-1]) if e else None, "terminated": "TERMINATED NORMALLY" in txt, "els": els, "X": X,
            "sym_D": symD, "sym_S": symS, "sym_spin": symSpin, "n": D.shape[0]}


def ao_atom_map(name):
    """AO -> atom index mapping using pyscf's molden-built mol (same atom order / AO order as ORCA printout)."""
    from pyscf.tools import molden
    mf = {"rci15_ndo_cn4v_radical_sp": "rci15_cn4v_radical_hirshfeld/job.molden.input",
          "rci15_ndo_cn4v_radical_spin": "rci15_cn4v_radical_hirshfeld/job.molden.input",
          "rci15_ndo_cn4v_cation_sp": "cfm04_cn4_cation_dens/job.molden.input",
          "rci15_ndo_cn4r_radical_sp": "rci15_cn4r_radical_hirshfeld/job.molden.input",
          "rci15_ndo_cn4r_radical_spin": "rci15_cn4r_radical_hirshfeld/job.molden.input",
          "rci15_ndo_cn4r_cation_sp": "rci15_cn4r_cation_sp/job.molden.input"}[name]
    mol = molden.load(RES / mf, verbose=0)[0]
    labels = mol.ao_labels(fmt=None)   # tuples (atom index, symbol, orbital label, ...)
    atoms = [int(l[0]) for l in labels]
    return mol, atoms


def main():
    out = {"schema": "uer.rci15.ndo/1.0", "date": "2026-12-23",
           "purpose": "RCI15 natural difference orbitals (NDO) for the n=2 CN=4 two-bidentate DME reduced state in its vertical (cation geometry) and relaxed (reduced-optimized geometry) forms, obtained from AO-basis total density matrices (radical charge 0 mult 2 minus cation reference charge +1 mult 1 at the same geometry).",
           "method": ("r2SCAN-3c/TightSCF/SlowConv/SMD(acetonitrile) single points with %output Print[P_Overlap] 1 Print[P_Density] 1 (and Print[P_SpinDensity] 1 for the UKS radical) for radical and cation at the SAME geometry. "
                      "For the UKS radical ORCA prints the alpha density (DENSITY) and alpha-beta (SPIN DENSITY); total radical density = 2*alpha - spin = alpha + beta. "
                      "dD = D(rad) - D(cat) in ORCA AO basis (trace_S(dD)=1); NDO occupations are the eigenvalues of the Loewdin-orthogonalized S^{1/2} dD S^{1/2} (numpy.linalg.eigh), AO coefficients c = S^{-1/2} v (c^T S c = 1). "
                      "n>0: attachment (electron-accepting) NDOs with occupation n; n<0: detachment NDOs. Li weights: Mulliken w_M = sum_{mu in Li} c_mu (S c)_mu; "
                      "Loewdin w_L = sum_{mu in Li} (S^{1/2} c)_mu^2. Attachment density D_att = sum_{n_k>0.01} n_k c_k c_k^T."),
           "jobs": {k: {"radical": v["rad"], "cation": v["cat"]} for k, v in JOBS.items()},
           "states": {}}
    for state, v in JOBS.items():
        jr, jc = v["rad"][0], v["cat"][0]
        R, C = load_job(jr), load_job(jc)
        els_r, Xr = R["els"], R["X"]; els_c, Xc = C["els"], C["X"]
        same_geom = (els_r == els_c) and float(np.abs(Xr - Xc).max()) < 1e-6
        mol_r, atoms_r = ao_atom_map(jr)
        mol_c, atoms_c = ao_atom_map(jc)
        li_idx = [i for i, e in enumerate(els_r) if e == "Li"]
        assert len(li_idx) == 1, li_idx
        li = li_idx[0]
        ao_li = [i for i, a in enumerate(atoms_r) if a == li]
        assert atoms_r == atoms_c and len(atoms_r) == R["n"] == 359, (len(atoms_r), R["n"])
        S = R["S"]
        assert np.abs(S - C["S"]).max() < 1e-6
        # UKS radical: ORCA's "DENSITY" block is the alpha density (trace 52); "SPIN DENSITY" is alpha - beta (trace 1).
        # total radical density = alpha + beta = 2*alpha - spin.
        assert R["spin"] is not None, "radical job must print SPIN DENSITY (alpha-beta) to recover the beta density"
        D_alpha = R["D"]; D_spin = R["spin"]
        Dr = 2.0 * D_alpha - D_spin
        Dc = C["D"]          # closed-shell cation: total density (trace = 102)
        ne_r = float(np.trace(Dr @ S)); ne_c = float(np.trace(Dc @ S))
        ne_alpha = float(np.trace(D_alpha @ S)); ne_spin = float(np.trace(D_spin @ S))
        dD = Dr - Dc
        dD = 0.5 * (dD + dD.T)
        # Natural difference orbitals: diagonalize the Loewdin-orthogonalized difference density
        #   S^{1/2} dD S^{1/2} v = n v ,  AO coefficients c = S^{-1/2} v  (c^T S c = 1)
        w, U = sla.eigh(S)
        Shalf = (U * np.sqrt(w)) @ U.T
        Shalf_inv = (U * (1.0 / np.sqrt(w))) @ U.T
        dD_L = Shalf @ dD @ Shalf
        dD_L = 0.5 * (dD_L + dD_L.T)
        evals, V = np.linalg.eigh(dD_L)
        order = np.argsort(-evals)
        evals = evals[order]; V = V[:, order]
        evecs = Shalf_inv @ V
        def li_weights(c):
            sc = S @ c
            wm = float(sum(c[m] * sc[m] for m in ao_li))
            cs = Shalf @ c
            wl = float(sum(cs[m] ** 2 for m in ao_li))
            return wm, wl
        ndo = []
        for k in range(min(12, len(evals))):
            if abs(evals[k]) < 1e-3:
                continue
            wm, wl = li_weights(evecs[:, k])
            # per-atom Loewdin weights for this NDO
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
        mull_att_li = float(sum((D_att @ S)[m, m] for m in ao_li))
        low_att_li = float(sum((Shalf @ D_att @ Shalf)[m, m] for m in ao_li))
        mull_det_li = float(sum((D_det @ S)[m, m] for m in ao_li))
        low_det_li = float(sum((Shalf @ D_det @ Shalf)[m, m] for m in ao_li))
        out["states"][state] = {
            "radical_job": {"job": jr, "job_id": v["rad"][1], "E_Eh": R["E"], "terminated_normally": R["terminated"]},
            "cation_job": {"job": jc, "job_id": v["cat"][1], "E_Eh": C["E"], "terminated_normally": C["terminated"]},
            "geometry_identical_rad_vs_cat": bool(same_geom),
            "nao": int(R["n"]), "li_atom_index": int(li),
            "n_lo_ao_on_Li": len(ao_li),
            "symmetry_max_abs_D": R["sym_D"], "symmetry_max_abs_S": R["sym_S"], "symmetry_max_abs_spin": R["sym_spin"],
            "radical_alpha_trace_DS": round(ne_alpha, 4), "radical_spin_trace_DS": round(ne_spin, 4),
            "radical_total_density_construction": "D_total(radical) = 2*D_alpha - D_spin (ORCA prints alpha density as DENSITY and alpha-beta as SPIN DENSITY for UKS)",
            "electron_count_from_trace_DS": {"radical": round(ne_r, 4), "cation": round(ne_c, 4), "difference": round(ne_r - ne_c, 4)},
            "ndo_occupation_sum": round(float(evals.sum()), 4),
            "n_attachment_ndo_gt_0.01": int((evals > 0.01).sum()), "n_detachment_ndo_lt_minus_0.01": int((evals < -0.01).sum()),
            "attachment_sum_occupation": round(float(pos[pos > 0.01].sum()), 4), "detachment_sum_occupation": round(float(neg[neg < -0.01].sum()), 4),
            "top_ndos_by_abs_occupation": ndo,
            "attachment_density_li_mulliken": round(mull_att_li, 4), "attachment_density_li_loewdin": round(low_att_li, 4),
            "detachment_density_li_mulliken": round(mull_det_li, 4), "detachment_density_li_loewdin": round(low_det_li, 4),
        }
        print(state, "ne", round(ne_r, 3), round(ne_c, 3), "sum n", round(float(evals.sum()), 4),
              "| top:", [(round(float(evals[k]), 4), round(li_weights(evecs[:, k])[1], 4)) for k in range(min(4, len(evals)))],
              "| att Li Loewdin", round(low_att_li, 4), "| det Li Loewdin", round(low_det_li, 4))

    out["status"] = "DONE: NDO computed for the n=2 CN=4 vertical and relaxed reduced states (vs cation reference at the same geometry); other states (n=1, CN=2, CN=3, EC2) not computed."
    out["caveats"] = [
        "NDO from the difference of AO-basis total density matrices of two separate SCF calculations (radical charge 0 mult 2; cation charge +1 mult 1, closed shell) at identical geometry/basis; both SCF wavefunctions are single-determinant r2SCAN-3c/SMD solutions.",
        "Occupation numbers are natural occupation numbers of the difference density (sum = 1.0 for one attached electron); small positive/negative values reflect electronic relaxation/polarization between the two states.",
        "Li weight of an NDO is a basis-dependent AO population (Mulliken and Loewdin given); the real-space Voronoi/Hirshfeld analyses in RCI15_HIRSHFELD_PARTITION.json use the cube-based densities and are the primary real-space measures.",
        "The radical densities here are r2SCAN-3c/SMD; no wB97X density was computed for these states in RCI15.",
    ]
    (EV / "RCI15_NDO_ANALYSIS.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote RCI15_NDO_ANALYSIS.json")


if __name__ == "__main__":
    main()
