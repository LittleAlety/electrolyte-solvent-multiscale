#!/usr/bin/env python3
"""RCI13 cation follow-up: displace the wB97X-optimized EC2 trans cation geometry along its single imaginary normal mode
(-51.60 cm-1, mode 6) to step off the saddle point and write a new starting geometry for re-optimization.

Reads:  results/orca_jobs/rci13_ec2_trans_wb97x_cation_freq/job.out + job.xyz
Writes: orca_jobs/rci13_ec2_trans_wb97x_cation_opt2/job.xyz + displacement_summary.json
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve()
RUN = HERE.parents[4] / "07_runs/06_分子间相互作用/u11_interaction_energies"
SRC = RUN / "results/orca_jobs/rci13_ec2_trans_wb97x_cation_freq"
DST = RUN / "orca_jobs/rci13_ec2_trans_wb97x_cation_opt2"
MASS = {"H": 1.008, "C": 12.011, "O": 15.999, "Li": 6.94}


def parse_normal_modes(txt):
    i = txt.rfind("NORMAL MODES")
    block = txt[i:].splitlines()
    cols = None; modes = {}
    for line in block:
        toks = line.split()
        if not toks: continue
        if len(toks) == 6 and all(t.isdigit() for t in toks):
            # header of a column block (no leading row index) OR a row line? rows start with row idx then 6 floats (not all digits)
            cols = [int(t) for t in toks]; continue
        if cols is not None and len(toks) == len(cols) + 1 and toks[0].lstrip('-').isdigit() and '.' in line:
            row = int(toks[0]); vals = [float(x) for x in toks[1:]]
            for m, v in zip(cols, vals):
                modes.setdefault(m, {})[row] = v
            continue
        if line.strip().startswith("IR SPECTRUM"):
            break
    out = {}
    for m, d in modes.items():
        n = max(d) + 1
        if len(d) == n:
            out[m] = np.array([d[r] for r in range(n)])
    return out


def read_xyz(p):
    L = p.read_text(encoding="utf-8").splitlines(); n = int(L[0])
    els = []; X = []
    for l in L[2:2 + n]:
        t = l.split(); els.append(t[0]); X.append([float(t[1]), float(t[2]), float(t[3])])
    return els, np.array(X)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", type=int, default=6)
    ap.add_argument("--max-disp", type=float, default=0.15)
    ap.add_argument("--sign", type=int, default=1)
    a = ap.parse_args()
    txt = (SRC / "job.out").read_text(encoding="utf-8", errors="replace")
    modes = parse_normal_modes(txt)
    v = modes[a.mode]
    els, X = read_xyz(SRC / "job.xyz")
    n = len(els)
    assert v.size == 3 * n, (v.size, n)
    m = np.repeat([MASS[e] for e in els], 3)
    cart = (v / np.sqrt(m)).reshape(n, 3)
    cart = cart / np.abs(cart).max()
    cart = a.sign * cart * a.max_disp
    X2 = X + cart
    DST.mkdir(parents=True, exist_ok=True)
    lines = [str(n), f"wB97X-D4/def2-TZVP/SMD EC2 trans cation displaced along imaginary mode {a.mode} (-51.60 cm-1), sign {a.sign:+d}, max atomic displacement {a.max_disp} A"]
    for e, x in zip(els, X2):
        lines.append(f"{e:2s} {x[0]:16.10f} {x[1]:16.10f} {x[2]:16.10f}")
    (DST / "job.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")
    disp = np.linalg.norm(cart, axis=1)
    summary = {"mode": a.mode, "sign": a.sign, "max_disp_A": a.max_disp, "per_atom_disp_A": [round(float(x), 4) for x in disp],
               "per_atom_element": els, "largest_atoms": sorted([(round(float(disp[i]), 3), i, els[i]) for i in range(n)], reverse=True)[:8],
               "source_geometry": str(SRC / "job.xyz"), "output_geometry": str(DST / "job.xyz")}
    (DST / "displacement_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("mode", "sign", "max_disp_A", "largest_atoms")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
