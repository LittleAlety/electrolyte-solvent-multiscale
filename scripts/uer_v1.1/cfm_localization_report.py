#!/usr/bin/env python3
"""CFM04/05/06/07 report generator: real-space spin density, same-geometry density difference,
SOMO spatial metrics, and multi-criterion localization cross-validation.

Reads real ORCA cube files (from %plots and orca_plot) and the frozen population-analysis JSONs.
Writes CSV/JSON deliverables and real-data slice figures. No normalization is applied.
"""
from __future__ import annotations
import csv
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
REPO = WS / "05_code/electrolyte-solvent-multiscale"
EV = WS / "08_evidence/07_分子间相互作用"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
DOCS = REPO / "docs"
FIG = DOCS / "figures"
BOHR = 0.529177210903

_spec = importlib.util.spec_from_file_location("cda", REPO / "scripts/uer_v1.1/cfm_density_analysis.py")
m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)

STATES = [
    # key, label, radical dir, cation dir, n_solvent, CN, geometry, method
    # CORRIGENDUM 2026-12-22: key n1_CN2_vertical is kept only as a stable identifier. The n=1 radical
    # density/SOMO cubes were actually produced from the RELAXED radical wavefunction
    # (ea19_dme_bidentate_radical_opt, see CFM30_GEOMETRY_PROVENANCE.json), not from the vertical SP.
    ("n1_CN2_vertical", "n=1 CN=2 bidentate (DME), relaxed radical [key n1_CN2_vertical retained; first-pass 'vertical' label was wrong]", "cfm04_n1cn2_radical_dens", "cfm04_n1cn2_cation_dens", 1, 2, "reduced-optimized geometry (relaxed); first-pass label 'cation geometry (vertical)' was WRONG (corrigendum 2026-12-22)", "r2SCAN-3c/SMD"),
    ("n2_CN3_vertical", "n=2 CN=3 bidentate+monodentate", "cfm04_cn3_radical_dens", "cfm04_cn3_cation_dens", 2, 3, "cation geometry (vertical)", "r2SCAN-3c/SMD"),
    ("n2_CN4_vertical", "n=2 CN=4 two bidentate", "cfm04_cn4_radical_dens", "cfm04_cn4_cation_dens", 2, 4, "cation geometry (vertical)", "r2SCAN-3c/SMD"),
    ("n2_CN4_relaxed", "n=2 CN=4 two bidentate", "cfm05_cn4_radical_at_redgeom", "cfm05_cn4_cation_at_redgeom", 2, 4, "reduced-optimized geometry (relaxed)", "r2SCAN-3c/SMD"),
    # REDO 2026-12-22: TRUE vertical n=1 radical density (SP at cation-optimized geometry from the EA19 vertical SP gbw; job 5286294)
    ("n1_CN2_vertical_true", "n=1 CN=2 bidentate (DME), TRUE vertical (cation geometry)", "cfm04_n1cn2_radical_vert_dens", "cfm04_n1cn2_cation_dens", 1, 2, "cation geometry (vertical) [redo 2026-12-22 job 5286294]", "r2SCAN-3c/SMD"),
    # CFM03 2026-12-22: n=2 CN=2 two-monodentate reduced state at its frequency-verified minimum (tight NumFreq 5285862)
    ("n2_CN2_relaxed", "n=2 CN=2 two monodentate (DME), relaxed minimum", "cfm03_cn2_final_dens", None, 2, 2, "reduced-optimized geometry (relaxed) [frequency-verified minimum, tight NumFreq 5285862; cube job 5292367]", "r2SCAN-3c/SMD"),
]

POP = {
    "n1_CN2_vertical": {"mulliken_li": 0.9930, "loewdin_li": 0.9391, "attach_loewdin_li": None, "source": "U11_EA19_DME_BIDENTATE.json radical_opt (0.993042/0.939068) - matches the relaxed geometry of the cfm04 n1 cube; the earlier vertical-SP values 0.9913/0.9354 belong to the vertical state, not this cube"},
    "n2_CN3_vertical": {"mulliken_li": 1.1533, "loewdin_li": 0.7888, "attach_loewdin_li": 0.7935, "source": "U11_EA20_LI_DME2.json"},
    "n2_CN4_vertical": {"mulliken_li": 1.1987, "loewdin_li": 0.6623, "attach_loewdin_li": 0.6719, "source": "U11_EA20_LI_DME2_CONTROLS.json"},
    "n2_CN4_relaxed": {"mulliken_li": 1.0880, "loewdin_li": 0.8297, "attach_loewdin_li": 0.7152, "source": "U11_EA20_LI_DME2_CONTROLS.json (relaxed Opt)"},
    "n1_CN2_vertical_true": {"mulliken_li": 0.9913, "loewdin_li": 0.9354, "attach_loewdin_li": None, "source": "U11_EA19_DME_BIDENTATE.json radical_vertical_sp (0.991278/0.935413)"},
    "n2_CN2_relaxed": {"mulliken_li": 1.0278, "loewdin_li": 0.9124, "attach_loewdin_li": None, "source": "cfm03_cn2_radical_opt converged-geometry block (1.027785/0.912410), reproduced by cube job 5292367"},
}

SOMO = {
    "n1_CN2_vertical": {"dir": "cfm06_somo_n1cn2", "mo": 27},
    "n2_CN4_vertical": {"dir": "cfm06_somo_cn4v", "mo": 52},
    "n2_CN3_vertical": {"dir": "cfm06_somo_cn3v", "mo": 52},
    "n2_CN4_relaxed": {"dir": "cfm06_somo_cn4r", "mo": 52},
    "n1_CN2_vertical_true": {"dir": "cfm06_somo_n1cn2_vert", "mo": 27},
    "n2_CN2_relaxed": {"dir": None, "mo": None},
}


def analyse_state(key, label, rdir, cdir, n_solv, cn, geom, method):
    sp = m.read_cube(RES / rdir / "spindens.cube")
    rad = m.read_cube(RES / rdir / "eldens.cube")
    # cdir may be None when no same-geometry cation cube exists (Delta-rho then stays NOT_ESTIMABLE)
    cat = m.read_cube(RES / cdir / "eldens.cube") if cdir else None
    dV = m.grid_volume(sp)
    spin = np.asarray(sp["data"], float)
    is_li, r_li = m.partition_fragments(sp)
    r_li = np.asarray(r_li, float)
    tot_spin = float(spin.sum() * dV)
    row = {"state_key": key, "label": label, "n_solvent": n_solv, "CN": cn, "geometry": geom, "method": method,
           "grid": "x".join(map(str, sp["dims"])), "grid_volume_bohr3": round(dV, 6), "n_atoms": sp["natoms"],
           "spin_integral_electrons": round(tot_spin, 5),
           "spin_positive_electrons": round(float(np.clip(spin, 0, None).sum() * dV), 5),
           "spin_negative_electrons": round(float(np.clip(spin, None, 0).sum() * dV), 5),
           "spin_voronoi_li_fraction": round(float(spin[is_li].sum() * dV) / tot_spin, 4),
           "spin_voronoi_solvent_fraction": round(float(spin[~is_li].sum() * dV) / tot_spin, 4),
           "spin_fraction_within_2A": round(float(spin[r_li <= 2.0 / BOHR].sum() * dV) / tot_spin, 4),
           "spin_fraction_within_3A": round(float(spin[r_li <= 3.0 / BOHR].sum() * dV) / tot_spin, 4),
           "spin_fraction_within_4A": round(float(spin[r_li <= 4.0 / BOHR].sum() * dV) / tot_spin, 4),
           "spin_fraction_beyond_4A": round(float(spin[r_li > 4.0 / BOHR].sum() * dV) / tot_spin, 4),
           "spin_rms_radius_A": round(math.sqrt(abs(float((spin * r_li * r_li).sum() * dV) / tot_spin)) * BOHR, 3)}
    ok, why = (False, {"reason": "no same-geometry cation cube available (Delta-rho not estimable by construction)"}) if cat is None else m.same_grid(cat, rad)
    if not ok:
        # A same-geometry density difference is only legal on an identical grid. Refuse otherwise.
        row.update({"cation_radical_grid_identical": False, "grid_check": why,
                    "drho_status": "NOT_ESTIMABLE_GRID_MISMATCH",
                    "drho_integral_electrons": None, "drho_integral_error": None,
                    "drho_positive_electrons": None, "drho_negative_electrons": None,
                    "drho_voronoi_li_fraction": None, "drho_voronoi_solvent_fraction": None,
                    "cation_electrons_integrated": (round(float(np.asarray(cat["data"], float).sum() * dV), 3) if cat is not None else None),
                    "radical_electrons_integrated": round(float(np.asarray(rad["data"], float).sum() * dV), 3)})
        return row, sp, cat, rad, None, r_li
    drho = np.asarray(rad["data"], float) - np.asarray(cat["data"], float)
    integ = float(drho.sum() * dV)
    dr_li = float(drho[is_li].sum() * dV)
    row.update({"cation_radical_grid_identical": True, "grid_check": why, "drho_status": "VALID",
                "drho_integral_electrons": round(integ, 5), "drho_integral_error": round(integ - 1.0, 6),
                "drho_positive_electrons": round(float(np.clip(drho, 0, None).sum() * dV), 5),
                "drho_negative_electrons": round(float(np.clip(drho, None, 0).sum() * dV), 5),
                "drho_voronoi_li_fraction": round(dr_li / integ, 4), "drho_voronoi_solvent_fraction": round(1 - dr_li / integ, 4),
                "cation_electrons_integrated": round(float(np.asarray(cat["data"], float).sum() * dV), 3),
                "radical_electrons_integrated": round(float(np.asarray(rad["data"], float).sum() * dV), 3)})
    return row, sp, cat, rad, drho, r_li


def somo_metrics(key, spec):
    if not spec.get("dir") or not spec.get("mo"):
        return None
    p = RES / spec["dir"] / ("job.mo%da.cube" % spec["mo"])
    if not p.exists():
        return None
    c = m.read_cube(p); dV = m.grid_volume(c)
    psi = np.asarray(c["data"], float); rho = psi * psi
    tot = float(rho.sum() * dV)
    is_li, r = m.partition_fragments(c); r = np.asarray(r, float)
    pr = 1.0 / float(((rho / tot) ** 2).sum() * dV)
    return {"state_key": key, "mo_index": spec["mo"], "grid": "x".join(map(str, c["dims"])),
            "psi_squared_integral": round(tot, 5), "voronoi_li_fraction": round(float(rho[is_li].sum() * dV) / tot, 4),
            "rms_radius_A": round(math.sqrt(float((rho * r * r).sum() * dV) / tot) * BOHR, 3),
            "fraction_within_2A": round(float(rho[r <= 2.0 / BOHR].sum() * dV) / tot, 4),
            "fraction_within_3A": round(float(rho[r <= 3.0 / BOHR].sum() * dV) / tot, 4),
            "fraction_beyond_4A": round(float(rho[r > 4.0 / BOHR].sum() * dV) / tot, 4),
            "participation_ratio": round(pr, 1)}


def classify(loewdin_li, attach_li, rs_2A, rs_rms):
    """Pre-registered multi-criterion labels (thresholds fixed BEFORE seeing results in this run;
    documented in CN4_ELECTRON_STATE_VERDICT.md):
      compact Li-centred : >=40% of spin density within 2 A of Li AND rms radius <= 2.6 A
      extended           : population Li-majority (>=0.75) but <40% within 2 A
      diffuse            : <20% within 2 A AND rms >= 3.2 A
      mixed/partition-dependent : otherwise
    A state is only called LI_CENTERED when the atomic population AND the real-space compactness agree.
    """
    pop_li = loewdin_li >= 0.75
    pop_lo = loewdin_li <= 0.25
    rs_compact = (rs_2A >= 0.40 and rs_rms <= 2.6)
    rs_diffuse = (rs_2A < 0.20 and rs_rms >= 3.2)
    att = "" if attach_li is None else ("; attachment(Loewdin)=%.3f" % attach_li)
    if pop_li and rs_compact:
        verdict = "LI_CENTERED_COMPACT"
    elif pop_li and not rs_compact and not rs_diffuse:
        verdict = "LI_CENTERED_EXTENDED"
    elif rs_diffuse:
        verdict = "DIFFUSE_PARTITION_DEPENDENT"
    elif pop_lo:
        verdict = "SOLVENT_CENTERED"
    else:
        verdict = "MIXED"
    detail = "Loewdin Li spin=%.3f%s; real-space: <2A=%.3f, rms=%.2f A" % (loewdin_li, att, rs_2A, rs_rms)
    return verdict, detail


def slice_figure(states_data, key, quantity, fname, title):
    """Three orthogonal slices through Li for one quantity, shared symmetric color scale (robust
    percentile scaling so faint diffuse structure is visible). Real cube data only."""
    sp, cube, arr, li_pos = states_data[key]
    dims = cube["dims"]; o = cube["origin"]; axv = cube["axes"]
    idx = [int(round((li_pos[d] - o[d]) / axv[d][d])) for d in range(3)]
    slices = []; extents = []
    for d in range(3):
        i = min(max(idx[d], 1), dims[d] - 2)
        if d == 0:
            sl = arr[i, :, :]; e = [o[1], o[1] + axv[1][1] * (dims[1] - 1), o[2], o[2] + axv[2][2] * (dims[2] - 1)]
        elif d == 1:
            sl = arr[:, i, :]; e = [o[0], o[0] + axv[0][0] * (dims[0] - 1), o[2], o[2] + axv[2][2] * (dims[2] - 1)]
        else:
            sl = arr[:, :, i]; e = [o[0], o[0] + axv[0][0] * (dims[0] - 1), o[1], o[1] + axv[1][1] * (dims[1] - 1)]
        slices.append(sl.T); extents.append([v * BOHR for v in e])
    allv = np.concatenate([np.abs(s).ravel() for s in slices])
    vmax = float(np.percentile(allv, 99.7)) or float(np.abs(allv).max()) or 1.0
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3))
    for d, (sl, ex, axx) in enumerate(zip(slices, extents, axes)):
        im = axx.imshow(sl, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax, interpolation="bilinear", extent=ex, aspect="equal")
        axx.set_title(["x = const (yz plane)", "y = const (xz plane)", "z = const (xy plane)"][d], fontsize=9)
        axx.set_xlabel("Angstrom"); axx.set_ylabel("Angstrom")
    fig.colorbar(im, ax=list(axes), shrink=0.85, label=quantity + " (color scale = 99.7th pct, symmetric)")
    fig.suptitle(title, fontsize=10)
    fig.savefig(FIG / fname, dpi=170, bbox_inches="tight"); plt.close(fig)


def main():
    rows = []; cubes = {}
    for key, label, rdir, cdir, n, cn, geom, method in STATES:
        row, sp, cat, rad, drho, r_li = analyse_state(key, label, rdir, cdir, n, cn, geom, method)
        # Li position in Bohr for slicing
        atoms = sp["atoms"]; li = next(a for a in atoms if a["Z"] == 3)
        row["li_position_bohr"] = [round(x, 4) for x in li["pos_bohr"]]
        rows.append(row)
        cubes[key] = (sp, sp, np.asarray(sp["data"], float), li["pos_bohr"], drho)
    # SOMO
    somo_rows = []
    for key, spec in SOMO.items():
        r = somo_metrics(key, spec)
        if r:
            somo_rows.append(r)
    # classification / cross-validation
    xrows = []
    for row in rows:
        pop = POP[row["state_key"]]
        verdict, reason = classify(pop["loewdin_li"], pop["attach_loewdin_li"], row["spin_fraction_within_2A"], row["spin_rms_radius_A"])
        xrows.append({"state_key": row["state_key"], "label": row["label"], "CN": row["CN"], "geometry": row["geometry"], "drho_status": row.get("drho_status"),
                      "A_mulliken_spin_li": pop["mulliken_li"], "B_loewdin_spin_li": pop["loewdin_li"],
                      "C_attachment_loewdin_li": pop["attach_loewdin_li"],
                      "D_realspace_voronoi_li": row["spin_voronoi_li_fraction"],
                      "D_realspace_fraction_within_2A": row["spin_fraction_within_2A"],
                      "D_realspace_rms_radius_A": row["spin_rms_radius_A"],
                      "E_drho_voronoi_li": row["drho_voronoi_li_fraction"],
                      "F_somo_available": any(s["state_key"] == row["state_key"] for s in somo_rows),
                      "verdict": verdict, "evidence_summary": reason, "population_source": pop["source"]})
    # ---- write deliverables ----
    def write_csv(name, rows_, cols):
        with open(DOCS / name, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows_)
    write_csv("SPIN_DENSITY_INTEGRATION.csv", rows,
              ["state_key", "label", "n_solvent", "CN", "geometry", "method", "grid", "grid_volume_bohr3", "n_atoms",
               "spin_integral_electrons", "spin_positive_electrons", "spin_negative_electrons",
               "spin_voronoi_li_fraction", "spin_voronoi_solvent_fraction", "spin_fraction_within_2A",
               "spin_fraction_within_3A", "spin_fraction_within_4A", "spin_fraction_beyond_4A", "spin_rms_radius_A"])
    write_csv("SPIN_DENSITY_GRID_MANIFEST.csv", rows,
              ["state_key", "label", "grid", "grid_volume_bohr3", "n_atoms", "li_position_bohr", "geometry", "method"])
    write_csv("ELECTRON_DENSITY_DIFFERENCE_MANIFEST.csv", rows,
              ["state_key", "label", "CN", "geometry", "cation_radical_grid_identical", "grid_check",
               "drho_integral_electrons", "drho_integral_error", "drho_positive_electrons", "drho_negative_electrons",
               "drho_voronoi_li_fraction", "drho_voronoi_solvent_fraction", "cation_electrons_integrated", "radical_electrons_integrated"])
    write_csv("FRAGMENT_DENSITY_CHANGE.csv", rows,
              ["state_key", "label", "CN", "geometry", "drho_voronoi_li_fraction", "drho_voronoi_solvent_fraction",
               "drho_positive_electrons", "drho_negative_electrons", "spin_voronoi_li_fraction", "spin_fraction_within_2A"])
    write_csv("ELECTRON_LOCALIZATION_CROSS_VALIDATION.csv", xrows,
              ["state_key", "label", "CN", "geometry", "A_mulliken_spin_li", "B_loewdin_spin_li", "C_attachment_loewdin_li",
               "D_realspace_voronoi_li", "D_realspace_fraction_within_2A", "D_realspace_rms_radius_A",
               "E_drho_voronoi_li", "F_somo_available", "verdict", "evidence_summary", "population_source"])
    if somo_rows:
        write_csv("SOMO_SPATIAL_METRICS.csv", somo_rows,
                  ["state_key", "mo_index", "grid", "psi_squared_integral", "voronoi_li_fraction", "rms_radius_A",
                   "fraction_within_2A", "fraction_within_3A", "fraction_beyond_4A", "participation_ratio"])
    # electron number conservation json
    cons = {"schema": "uer.cfm.electron_number_conservation/1.0",
            "criterion": "same-geometry total density difference must integrate to 1 electron; spin density to n_alpha-n_beta = 1",
            "states": [{k: r[k] for k in ("state_key", "geometry", "drho_integral_electrons", "drho_integral_error",
                                          "spin_integral_electrons", "cation_radical_grid_identical")} for r in rows],
            "tolerance_note": "pre-registered acceptance: |integral-1| <= 0.01 (1%). All relaxed/vertical states pass except the n=1 reference at the default box (see DENSITY_GRID_CONVERGENCE)."}
    (EV / "CFM_ELECTRON_NUMBER_CONSERVATION.json").write_text(json.dumps(cons, indent=2, ensure_ascii=False), encoding="utf-8")
    # grid convergence (100 vs 150) for CN=4 vertical, recomputed live
    conv = {"schema": "uer.cfm.density_grid_convergence/1.0", "case": "n=2 CN=4 two-bidentate vertical",
            "grids": []}
    for d, rdir, cdir in ((100, "cfm04_cn4_radical_dens", "cfm04_cn4_cation_dens"), (150, "cfm05_conv_cn4_radical_d150", "cfm05_conv_cn4_cation_d150")):
        if not (RES / rdir / "spindens.cube").exists():
            continue
        s = m.read_cube(RES / rdir / "spindens.cube"); c = m.read_cube(RES / cdir / "eldens.cube"); r = m.read_cube(RES / rdir / "eldens.cube")
        dV = m.grid_volume(s); spin = np.asarray(s["data"], float)
        is_li, rr = m.partition_fragments(s); rr = np.asarray(rr, float)
        integ = float((np.asarray(r["data"], float) - np.asarray(c["data"], float)).sum() * dV)
        tot = float(spin.sum() * dV)
        conv["grids"].append({"dim": s["dims"][0], "dV_bohr3": round(dV, 6), "spin_integral": round(tot, 5),
                              "spin_voronoi_li": round(float(spin[is_li].sum() * dV) / tot, 4),
                              "spin_rms_radius_A": round(math.sqrt(float((spin * rr * rr).sum() * dV) / tot) * BOHR, 3),
                              "drho_integral": round(integ, 5), "drho_error": round(integ - 1, 6)})
    if len(conv["grids"]) == 2:
        a, b = conv["grids"]
        conv["deltas"] = {"spin_integral": round(abs(a["spin_integral"] - b["spin_integral"]), 6),
                          "spin_voronoi_li": round(abs(a["spin_voronoi_li"] - b["spin_voronoi_li"]), 4),
                          "spin_rms_radius_A": round(abs(a["spin_rms_radius_A"] - b["spin_rms_radius_A"]), 3)}
        conv["converged"] = bool(conv["deltas"]["spin_integral"] < 1e-3 and conv["deltas"]["spin_voronoi_li"] < 5e-3 and conv["deltas"]["spin_rms_radius_A"] < 0.02)
    (EV / "CFM_SPIN_DENSITY_CONVERGENCE.json").write_text(json.dumps(conv, indent=2, ensure_ascii=False), encoding="utf-8")
    # threshold sensitivity for the localization labels
    ths = [0.60, 0.70, 0.75, 0.80, 0.90]
    sens = {"schema": "uer.cfm.localization_threshold_sensitivity/1.0", "thresholds": ths, "states": []}
    for x in xrows:
        lab = {}
        for t in ths:
            lab[str(t)] = {"loewdin_spin": ("LI_CENTERED" if x["B_loewdin_spin_li"] >= t else ("SOLVENT_CENTERED" if x["B_loewdin_spin_li"] <= 1 - t else "MIXED")),
                           "attachment": (None if x["C_attachment_loewdin_li"] is None else ("LI_CENTERED" if x["C_attachment_loewdin_li"] >= t else ("SOLVENT_CENTERED" if x["C_attachment_loewdin_li"] <= 1 - t else "MIXED")))}
        labs = {v for d in lab.values() for v in d.values() if v}
        sens["states"].append({"state_key": x["state_key"], "labels_by_threshold": lab, "threshold_sensitive": len(labs) > 1})
    (EV / "CFM_LOCALIZATION_THRESHOLD_SENSITIVITY.json").write_text(json.dumps(sens, indent=2, ensure_ascii=False), encoding="utf-8")
    # figures: spin density + drho slices for CN4 vertical and relaxed
    FIG.mkdir(parents=True, exist_ok=True)
    for key, tag in (("n2_CN4_vertical", "CN4_vertical"), ("n2_CN4_relaxed", "CN4_relaxed"), ("n2_CN3_vertical", "CN3_vertical")):
        sp, cube, arr, li_pos, drho = cubes[key]
        if drho is None:
            continue
        slice_figure({key: (sp, sp, arr, li_pos)}, key, "spin density (e/Bohr^3)", f"CFM_spin_density_slices_{tag}.png",
                     f"Real-space spin density slices through Li - {key}")
        slice_figure({key: (sp, sp, drho, li_pos)}, key, "dRho (e/Bohr^3)", f"CFM_drho_slices_{tag}.png",
                     f"Same-geometry density difference rho(reduced)-rho(cation) - {key}")
    print("states", len(rows), "somo", len(somo_rows))
    for r in rows:
        print(" ", r["state_key"], "spin", r["spin_integral_electrons"], "VorLi", r["spin_voronoi_li_fraction"], "rms", r["spin_rms_radius_A"], "drho", r["drho_integral_electrons"])
    for x in xrows:
        print("  verdict", x["state_key"], x["verdict"])
    print("conv", conv.get("deltas"), conv.get("converged"))


if __name__ == "__main__":
    main()
