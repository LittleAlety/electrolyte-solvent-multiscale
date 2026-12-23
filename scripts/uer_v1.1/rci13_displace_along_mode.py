#!/usr/bin/env python3
"""RCI13 follow-up: displace the wB97X-relaxed EC2 radical geometry along its single imaginary normal mode
(-8.31 cm-1, mode 6) to step off the shallow saddle, and write a new starting geometry for re-optimization.

Usage: rci13_displace_along_mode.py [--mode 6] [--max-disp 0.15] [--sign 1]
Reads:  results/orca_jobs/rci13_ec2_trans_wb97x_radical_freq/job.out + job.xyz
Writes: orca_jobs/rci13_ec2_trans_wb97x_radical_opt2/job.xyz and displacement_summary.json
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve()
RUN = HERE.parents[4] / "07_runs/06_分子间相互作用/u11_interaction_energies"
SRC = RUN / "results/orca_jobs/rci13_ec2_trans_wb97x_radical_freq"
DST = RUN / "orca_jobs/rci13_ec2_trans_wb97x_radical_opt2"
MASS = {"H": 1.008, "C": 12.011, "O": 15.999, "Li": 6.94}


def parse_normal_modes(txt):
    i = txt.rfind("NORMAL MODES")
    block = txt[i:].splitlines()
    modes = {}
    cols = None
    for line in block:
        toks = line.split()
        if not toks:
            continue
        if all(t.isdigit() for t in toks) and len(toks) >= 2 and not line.lstrip()[0].isdigit() or (all(t.isdigit() for t in toks) and len(toks) == 6):
            # header line of mode indices (no leading row index)
            cols = [int(t) for t in toks]
            continue
        if cols is not None and re.match(r"^\s*\d+\s+-?\d+\.\d+", line):
            row = int(toks[0]); vals = [float(x) for x in toks[1:]]
            if len(vals) != len(cols):
                continue
            for m, v in zip(cols, vals):
                modes.setdefault(m, {})[row] = v
            continue
        if cols is not None and modes and not line.strip().startswith(("0", "1", "2", "3", "4", "5", "6", "7", "8", "9")) and "NORMAL" not in line and "-----" not in line and "***" not in line and "These modes" not in line and "M(i,i)" not in line and "Thus" not in line:
            cols = None
        if cols is not None and line.strip().startswith("IR SPECTRUM"):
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
    cart = v / np.sqrt(m)              # Cartesian displacement direction (mass-weighted -> Cartesian)
    cart = cart.reshape(n, 3)
    cart = cart / np.abs(cart).max()   # scale so the largest atomic displacement = max-disp Angstrom
    cart = a.sign * cart * a.max_disp
    X2 = X + cart
    DST.mkdir(parents=True, exist_ok=True)
    lines = [str(n), f"wB97X-D4/def2-TZVP/SMD optimized radical displaced along imaginary mode {a.mode} (-8.31 cm-1), sign {a.sign:+d}, max atomic displacement {a.max_disp} A"]
    for e, x in zip(els, X2):
        lines.append(f"{e:2s} {x[0]:16.10f} {x[1]:16.10f} {x[2]:16.10f}")
    (DST / "job.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")
    disp = np.linalg.norm(cart, axis=1)
    summary = {"mode": a.mode, "sign": a.sign, "max_disp_A": a.max_disp, "per_atom_disp_A": [round(float(x), 4) for x in disp],
               "per_atom_element": els, "largest_atoms": sorted([(round(float(disp[i]), 3), i, els[i]) for i in range(n)], reverse=True)[:6],
               "source_geometry": str(SRC / "job.xyz"), "output_geometry": str(DST / "job.xyz")}
    (DST / "displacement_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
