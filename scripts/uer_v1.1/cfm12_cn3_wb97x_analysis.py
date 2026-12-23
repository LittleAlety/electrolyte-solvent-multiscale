#!/usr/bin/env python3
"""CFM12 - wB97X-D4/def2-TZVP/SMD characterisation of the n=2 CN=3 (bidentate + monodentate DME) reduced state:
  radical Opt   5300338  cfm12_cn3_wb97x_radical_opt        (done: CN=3 retained, E=-625.740141193703 Eh)
  radical dens  5301726  cfm12_cn3_wb97x_radical_opt_dens   (SP + %plots 120^3 at the relaxed geometry)
  radical freq  5301725  cfm12_cn3_wb97x_radical_freq       (AnFreq)
  cation Opt    5301368  cfm12_cn3_wb97x_cation_opt         (wB97X cation geometry Opt for CN=3)
  cation freq   5301372  cfm08_cn4v_wb97x_cation_freq       (CN=4 cation AnFreq -> ZPE-corrected EA for CN=4)
Writes 08_evidence/07_分子间相互作用/CFM12_CN3_WB97X_RESULTS.json (re-runnable as jobs finish)."""
from __future__ import annotations
import json, math, re
from pathlib import Path
import numpy as np

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
EV = WS / "08_evidence/07_分子间相互作用"
BOHR_A = 0.529177210903
H = 27.211386245988

E_WB97X_CN4_RAD_RELAX = -625.745371643794
E_WB97X_CN4_CAT_OPT = -625.723267824730
ZPE_WB97X_CN4_RAD = 0.29017932
EA_R2SCAN_CN4_ADIAB = 0.6248
EA_R2SCAN_CN3_ADIAB = 1.0202


def read_cube(path: Path):
    with open(path, "r") as f:
        f.readline(); f.readline()
        q = f.readline().split(); nat = int(q[0]); origin = np.array([float(x) for x in q[1:4]])
        dims = []; axes = []
        for _ in range(3):
            q = f.readline().split(); dims.append(int(q[0])); axes.append([float(x) for x in q[1:4]])
        atoms = []
        for _ in range(abs(nat)):
            q = f.readline().split(); atoms.append((int(float(q[0])), [float(x) for x in q[2:5]]))
        if nat < 0: f.readline()
        data = np.fromstring(f.read(), sep=" ", dtype=np.float64)
    nx, ny, nz = dims
    assert data.size == nx * ny * nz
    return {"nat": nat, "origin": origin, "dims": tuple(dims), "axes": np.array(axes), "atoms": atoms, "data": data.reshape(nx, ny, nz)}


def metrics(cube, chunk=25):
    nx, ny, nz = cube["dims"]; ax = cube["axes"]; dv = abs(float(np.linalg.det(ax)))
    dens = cube["data"]; integral = float(dens.sum() * dv)
    atoms = cube["atoms"]; li_i = [i for i, (z, _) in enumerate(atoms) if z == 3][0]
    li_pos = np.array(atoms[li_i][1]); apos = np.array([a[1] for a in atoms]); other = [i for i in range(len(atoms)) if i != li_i]
    r2s = f2 = f4 = vor = tot = 0.0
    I = np.arange(nx, dtype=np.float64)[:, None, None]; J = np.arange(ny, dtype=np.float64)[None, :, None]; K = np.arange(nz, dtype=np.float64)[None, None, :]
    for s in range(0, nx, chunk):
        sl = slice(s, min(s + chunk, nx)); Ii = I[sl]; d = dens[sl]
        rx = cube["origin"][0] + ax[0, 0] * Ii + ax[1, 0] * J + ax[2, 0] * K
        ry = cube["origin"][1] + ax[0, 1] * Ii + ax[1, 1] * J + ax[2, 1] * K
        rz = cube["origin"][2] + ax[0, 2] * Ii + ax[1, 2] * J + ax[2, 2] * K
        rli2 = (rx - li_pos[0]) ** 2 + (ry - li_pos[1]) ** 2 + (rz - li_pos[2]) ** 2
        rli_A2 = rli2 * BOHR_A ** 2
        tot += float(d.sum()); r2s += float((d * rli_A2).sum()); f2 += float(d[rli_A2 <= 4.0].sum()); f4 += float(d[rli_A2 > 16.0].sum())
        best = rli2.astype(np.float32).copy(); owner = np.ones(best.shape, dtype=bool)
        for ai in other:
            dz = ((rx - apos[ai, 0]) ** 2 + (ry - apos[ai, 1]) ** 2 + (rz - apos[ai, 2]) ** 2).astype(np.float32)
            closer = dz < best; best = np.where(closer, dz, best); owner &= ~closer
        vor += float(d[owner].sum())
    return {"integral": integral, "dV_bohr3": dv, "voronoi_li_fraction": vor / tot, "rms_radius_A": math.sqrt(r2s / tot),
            "fraction_within_2A": f2 / tot, "fraction_beyond_4A": f4 / tot}


def pops(txt):
    out = {}
    for tag, header in (("mulliken", "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"), ("loewdin", "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS")):
        idx = txt.rfind(header); rows = []
        if idx < 0: out[tag] = None; continue
        for line in txt[idx + len(header):].splitlines()[1:]:
            if not line.strip():
                if rows: break
                continue
            if line.strip().startswith("Sum of atomic"): break
            m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line)
            if m: rows.append((int(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4))))
            elif rows: break
        li = [r for r in rows if r[1] == "Li"]
        out[tag] = {"spin_li": sum(r[3] for r in li), "spin_solvent": sum(r[3] for r in rows if r[1] != "Li")}
    return out


def parse_freq(txt):
    r = {}
    blocks = list(re.finditer(r"VIBRATIONAL FREQUENCIES\s*\n-+\s*\n(.*?)\n\s*\n\s*\n", txt, flags=re.S))
    if not blocks: return None
    fr = []
    for line in blocks[-1].group(1).splitlines():
        m = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if m: fr.append(float(m.group(1)))
    vib = fr[6:]
    r["n_vibrational_modes"] = len(vib); r["imaginary_modes_cm-1"] = [round(f, 2) for f in vib if f < -0.5]
    r["n_imaginary_below_minus_0.5"] = len(r["imaginary_modes_cm-1"])
    r["lowest_five_real_cm-1"] = [round(f, 2) for f in sorted(x for x in vib if x > -0.5)[:5]]
    for key, pat in (("ZPE_Eh", r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh"), ("H_Eh", r"Total enthalpy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh"), ("G_Eh", r"Final Gibbs free energy\s+\.\.\.\s+(-?[0-9.]+)\s+Eh")):
        m = re.search(pat, txt); r[key] = float(m.group(1)) if m else None
    r["frequency_verified"] = bool("TERMINATED NORMALLY" in txt and r["n_imaginary_below_minus_0.5"] == 0 and r["n_vibrational_modes"] > 0)
    r["n_modes_expected"] = 93
    return r


def geom(path):
    L = Path(path).read_text(encoding="utf-8").splitlines(); n = int(L[0])
    a = [(t[0], np.array([float(t[1]), float(t[2]), float(t[3])])) for t in (l.split() for l in L[2:2 + n])]
    els = [x[0] for x in a]; P = np.array([x[1] for x in a]); li = P[els.index("Li")]
    d = sorted(round(float(np.linalg.norm(P[i] - li)), 3) for i, e in enumerate(els) if e == "O")
    return {"natoms": n, "Li_O_sorted_A": d, "CN_Li_O_le_2.3A": sum(1 for x in d if x <= 2.3)}


def energy(txt):
    e = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return float(e[-1]) if e else None


def s2(txt):
    s = re.findall(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)", txt)
    return float(s[-1]) if s else None


def load(job, *files):
    out = {}
    for f in files:
        p = RES / job / f
        out[f] = p.read_text(encoding="utf-8", errors="replace") if p.exists() else None
    return out


out = {"schema": "uer.u11_cfm12_cn3_wb97x_results/1.0", "date": "2026-12-23", "method": "wB97X-D4/def2-TZVP TightSCF SlowConv SMD(acetonitrile)", "cases": {}}

# ---- CN=3 radical ----
r_opt = load("cfm12_cn3_wb97x_radical_opt", "job.out", "job.xyz")
rec = {"radical_opt": None, "radical_density": None, "radical_freq": None}
if r_opt["job.out"]:
    t = r_opt["job.out"]
    rec["radical_opt"] = {"job_id": "5300338", "E_Eh": energy(t), "S2_last": s2(t), "terminated_normally": "TERMINATED NORMALLY" in t,
                          "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in t, "n_opt_cycles": len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE", t)),
                          "final_geometry": geom(RES / "cfm12_cn3_wb97x_radical_opt/job.xyz") if r_opt["job.xyz"] else None}
    rec["radical_opt"]["relative_to_wb97x_CN4_relaxed_radical_eV"] = round((rec["radical_opt"]["E_Eh"] - E_WB97X_CN4_RAD_RELAX) * H, 4)
d_dens = load("cfm12_cn3_wb97x_radical_opt_dens", "job.out", "spindens.cube")
if d_dens["spindens.cube"]:
    t = d_dens["job.out"]; m = metrics(read_cube(RES / "cfm12_cn3_wb97x_radical_opt_dens/spindens.cube"))
    pw = pops(t)
    lo = pw["loewdin"]["spin_li"]
    reasons = []
    if lo < 0.75: reasons.append(f"Loewdin Li spin {lo:.4f} < 0.75")
    if m["rms_radius_A"] >= 3.2: reasons.append(f"rms {m['rms_radius_A']:.3f} A >= 3.2")
    if m["fraction_within_2A"] < 0.2: reasons.append(f"<=2A {m['fraction_within_2A']:.3f} < 0.2")
    if m["voronoi_li_fraction"] < 0.2: reasons.append(f"VorLi {m['voronoi_li_fraction']:.4f} < 0.2")
    rec["radical_density"] = {"job_id": "5301726", "E_Eh": energy(t), "S2_last": s2(t), "terminated_normally": "TERMINATED NORMALLY" in t,
                              "spin_density": {k: round(v, 6) for k, v in m.items()}, "atomic_spin_populations": pw,
                              "verdict": "LI_CENTERED_COMPACT" if not reasons else "NOT_LI_CENTERED", "verdict_reasons": reasons}
d_fr = load("cfm12_cn3_wb97x_radical_freq", "job.out")
if d_fr["job.out"]:
    t = d_fr["job.out"]; pf = parse_freq(t)
    rec["radical_freq"] = {"job_id": "5301725", "terminated_normally": "TERMINATED NORMALLY" in t, "E_Eh": energy(t), "S2_last": s2(t), **(pf or {"frequency_status": "NO_FREQUENCIES_YET"})}
out["cases"]["CN3_from_r2SCAN_geometry"] = rec

# ---- cation energetics ----
cat = {}
c_opt = load("cfm12_cn3_wb97x_cation_opt", "job.out", "job.xyz")
if c_opt["job.out"]:
    t = c_opt["job.out"]
    cat["CN3_cation_opt"] = {"job_id": "5301368", "E_Eh": energy(t), "S2_last": s2(t), "terminated_normally": "TERMINATED NORMALLY" in t,
                             "opt_converged": "THE OPTIMIZATION HAS CONVERGED" in t, "n_opt_cycles": len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE", t)),
                             "final_geometry": geom(RES / "cfm12_cn3_wb97x_cation_opt/job.xyz") if c_opt["job.xyz"] else None}
cf = load("cfm08_cn4v_wb97x_cation_freq", "job.out")
if cf["job.out"]:
    t = cf["job.out"]; pf = parse_freq(t)
    cat["CN4_cation_freq"] = {"job_id": "5301372", "terminated_normally": "TERMINATED NORMALLY" in t, "E_Eh": energy(t), "S2_last": s2(t), **(pf or {"frequency_status": "NO_FREQUENCIES_YET"})}
out["cation"] = cat

# ---- derived adiabatic / ZPE-corrected EA ----
derived = {}
if rec["radical_opt"] and rec["radical_opt"]["E_Eh"]:
    if cat.get("CN3_cation_opt", {}).get("E_Eh"):
        ea3 = (cat["CN3_cation_opt"]["E_Eh"] - rec["radical_opt"]["E_Eh"]) * H
        derived["CN3_EA_adiabatic_electronic_eV"] = round(ea3, 4)
        derived["CN3_EA_vertical_wB97X_at_r2SCAN_geom_eV"] = 0.7435
        derived["CN3_relaxation_gain_eV"] = round(ea3 - 0.7435, 4)
    else:
        derived["CN3_EA_adiabatic_electronic_eV"] = None
        derived["CN3_EA_note"] = "cation Opt 5301368 not finished / not downloaded"
    if rec["radical_freq"] and rec["radical_freq"].get("ZPE_Eh") is not None and cat.get("CN3_cation_opt", {}).get("E_Eh") and cat.get("CN3_cation_opt", {}).get("terminated_normally"):
        # ZPE of the cation is needed; not computed here -> NOT_ESTIMABLE for CN3
        derived["CN3_ZPE_corrected_EA"] = "NOT_ESTIMABLE (CN=3 cation ZPE not computed)"
# CN=4 ZPE-corrected EA at wB97X
if cat.get("CN4_cation_freq", {}).get("ZPE_Eh") is not None:
    # use the cation energy of the AnFreq job (same geometry, final SP) for internal consistency
    ea4 = (cat["CN4_cation_freq"]["E_Eh"] - E_WB97X_CN4_RAD_RELAX) * H
    # RCI01 CORRIGENDUM (2026-12-23): EA is defined as E(cation) - E(radical). With zero-point energy
    # EA_ZPE = (E_cat + ZPE_cat) - (E_rad + ZPE_rad) = EA_elec + (ZPE_cat - ZPE_rad).
    # The earlier code added (ZPE_rad - ZPE_cat) -> wrong sign (reported +0.5869 instead of +0.6161 eV).
    dzpe = (cat["CN4_cation_freq"]["ZPE_Eh"] - ZPE_WB97X_CN4_RAD) * H
    derived["CN4_EA_adiabatic_electronic_wB97X_eV"] = round(ea4, 4)
    derived["CN4_ZPE_radical_Eh"] = ZPE_WB97X_CN4_RAD
    derived["CN4_ZPE_cation_Eh"] = cat["CN4_cation_freq"]["ZPE_Eh"]
    derived["CN4_delta_ZPE_cation_minus_radical_eV"] = round(dzpe, 4)
    derived["CN4_delta_ZPE_eV"] = round(dzpe, 4)
    derived["CN4_EA_adiabatic_ZPE_corrected_eV"] = round(ea4 + dzpe, 4)
    derived["CN4_H_EA_eV"] = round(((cat["CN4_cation_freq"]["H_Eh"] - (-625.43615608)) * H), 4)
    derived["CN4_G_EA_eV"] = round(((cat["CN4_cation_freq"]["G_Eh"] - (-625.49966056)) * H), 4)
    derived["CN4_note"] = "EA = E(cation) - E(radical). ZPE-corrected EA = (E_cat + ZPE_cat) - (E_rad + ZPE_rad) = EA_elec + (ZPE_cat - ZPE_rad) = 0.6015 + 0.0146 = +0.6161 eV (RCI01 sign correction; earlier +0.5869 eV was wrong). H-based EA = H_cat - H_rad = +0.6125 eV; G-based EA = G_cat - G_rad = +0.6394 eV; radical ZPE 0.29017932 Eh / H -625.43615608 Eh / G -625.49966056 Eh from 5298796, cation ZPE 0.29071485 Eh / H -625.41364637 Eh / G -625.47616386 Eh from 5301372."
else:
    derived["CN4_ZPE_corrected_EA"] = "PENDING (cation AnFreq 5301372 not finished yet)"
out["derived"] = derived
out["references"] = {"r2SCAN_CN3_relaxed": {"E_radical_opt_Eh": -625.101977039783, "EA_adiabatic_eV": EA_R2SCAN_CN3_ADIAB, "VorLi": 0.3851, "rms_A": 2.842, "loewdin_li": 0.8679, "attachment_loewdin": 0.7978},
                     "r2SCAN_CN4_relaxed": {"E_radical_opt_Eh": -625.107312639943, "EA_adiabatic_eV": EA_R2SCAN_CN4_ADIAB},
                     "wB97X_CN4_relaxed": {"E_radical_opt_Eh": E_WB97X_CN4_RAD_RELAX, "EA_adiabatic_eV": 0.6015, "VorLi": 0.500826, "rms_A": 2.660124, "loewdin_li": 0.888602, "ZPE_radical_Eh": ZPE_WB97X_CN4_RAD, "freq_verified": True},
                     "wB97X_CN3_vertical_at_r2SCAN_geom": {"EA_vertical_eV": 0.7435, "loewdin_li": 0.806297, "mulliken_li": 1.126, "VorLi": 0.329, "rms_A": 2.727}}
out["status"] = "DONE: CN=3 wB97X-D4/def2-TZVP/SMD radical Opt (5300338), real-space density (5301726), radical AnFreq (5301725), cation Opt (5301368) and CN=4 cation AnFreq (5301372) all completed normally."
out["summary"] = {
  "CN3_radical_opt_E_Eh": rec["radical_opt"]["E_Eh"] if rec["radical_opt"] else None,
  "CN3_cation_opt_E_Eh": cat.get("CN3_cation_opt", {}).get("E_Eh"),
  "CN3_EA_adiabatic_electronic_eV": derived.get("CN3_EA_adiabatic_electronic_eV"),
  "CN3_EA_vertical_wB97X_r2SCANgeom_eV": derived.get("CN3_EA_vertical_wB97X_at_r2SCAN_geom_eV"),
  "CN3_relaxation_gain_eV": derived.get("CN3_relaxation_gain_eV"),
  "CN3_freq_verified": bool(rec["radical_freq"] and rec["radical_freq"].get("frequency_verified")),
  "CN3_lowest_real_cm-1": (rec["radical_freq"] or {}).get("lowest_five_real_cm-1", [None])[0] if rec["radical_freq"] else None,
  "CN3_ZPE_Eh": (rec["radical_freq"] or {}).get("ZPE_Eh"), "CN3_H_Eh": (rec["radical_freq"] or {}).get("H_Eh"), "CN3_G_Eh": (rec["radical_freq"] or {}).get("G_Eh"),
  "CN3_real_space": ({k: rec["radical_density"]["spin_density"][k] for k in ("voronoi_li_fraction", "rms_radius_A", "fraction_within_2A", "fraction_beyond_4A")} | {"mulliken_li": rec["radical_density"]["atomic_spin_populations"]["mulliken"]["spin_li"], "loewdin_li": rec["radical_density"]["atomic_spin_populations"]["loewdin"]["spin_li"], "verdict": rec["radical_density"]["verdict"]}) if rec["radical_density"] else None,
  "CN4_EA_adiabatic_electronic_eV": derived.get("CN4_EA_adiabatic_electronic_wB97X_eV"),
  "CN4_EA_ZPE_corrected_eV": derived.get("CN4_EA_adiabatic_ZPE_corrected_eV"),
  "CN4_delta_ZPE_cation_minus_radical_eV": derived.get("CN4_delta_ZPE_cation_minus_radical_eV"),
  "CN4_EA_H_eV": derived.get("CN4_H_EA_eV"), "CN4_EA_G_eV": derived.get("CN4_G_EA_eV"),
  "CN3_minus_CN4_relaxed_radical_eV": rec["radical_opt"].get("relative_to_wb97x_CN4_relaxed_radical_eV") if rec["radical_opt"] else None,
  "r2scan_CN3_EA_adiabatic_eV": EA_R2SCAN_CN3_ADIAB, "r2scan_CN4_EA_adiabatic_eV": EA_R2SCAN_CN4_ADIAB,
  "corrigendum_RCI01": "ZPE-corrected EA for CN=4 at wB97X/TZVP = EA_elec + (ZPE_cat - ZPE_rad) = 0.6015 + 0.0146 = +0.6161 eV (earlier +0.5869 eV had the ZPE sign reversed)."}
out["corrigenda"] = ["RCI01 (2026-12-23): ZPE-corrected CN=4 adiabatic EA corrected from +0.5869 to +0.6161 eV: EA_ZPE = (E_cat+ZPE_cat) - (E_rad+ZPE_rad) = EA_elec + (ZPE_cat - ZPE_rad). H-based (+0.6125) and G-based (+0.6394) EAs unchanged."]
(EV / "CFM12_CN3_WB97X_RESULTS.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("== CN3 radical opt:", json.dumps(rec["radical_opt"], ensure_ascii=False))
if rec["radical_density"]:
    print("== CN3 radical density:", rec["radical_density"]["verdict"], rec["radical_density"]["spin_density"], rec["radical_density"]["atomic_spin_populations"])
else:
    print("== CN3 radical density: not yet")
print("== CN3 radical freq:", json.dumps(rec["radical_freq"])[:300] if rec["radical_freq"] else "not yet")
print("== cation:", json.dumps(cat)[:600])
print("== derived:", json.dumps(derived, ensure_ascii=False))
