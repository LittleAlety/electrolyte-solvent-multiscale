"""CFM03 tight-NumFreq adjudication: the two 'imaginary modes' were numerical noise."""
from __future__ import annotations
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO.parents[1]
EV = WS / "08_evidence/07_分子间相互作用"
RES = WS / "07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"


def _d():
    return json.loads((EV / "CFM03_TIGHT_NUMFREQ_ADJUDICATION.json").read_text(encoding="utf-8"))


def test_cfm03_tight_numfreq_has_no_imaginary_modes():
    d = _d()
    t = d["tight_numfreq_5285862"]
    assert t["terminated_normally"] is True
    assert t["n_vibrational_modes"] == 93
    assert t["n_imaginary_below_minus_0.5"] == 0
    assert t["imaginary_modes_cm-1"] == []
    assert t["lowest_five_real_cm-1"][0] > 0
    assert abs(t["ZPE_Eh"] - 0.28311154) < 1e-9
    assert abs(t["H_Eh"] + 624.78816945) < 1e-8
    assert abs(t["G_Eh"] + 624.85506173) < 1e-8
    s = d["standard_numfreq_5281710"]
    assert s["n_imaginary_below_minus_0.5"] == 2
    assert s["imaginary_modes_cm-1"] == [-43.9, -30.86]


def test_cfm03_adjudication_withdraws_saddle_label():
    d = _d()
    adj = d["adjudication"]
    assert "NUMERICAL NOISE" in adj["reading"].upper()
    assert any("WITHDRAWN" in c for c in adj["consequences"])
    assert abs(d["EA_adiabatic_electronic_eV"] - 1.3221) < 5e-4
    assert any("ZPE-corrected adiabatic EA remains NOT_ESTIMABLE" in c for c in adj["consequences"])
    assert d["limits"] and any("soft" in l for l in d["limits"])


def test_cfm03_tight_output_matches_raw_file():
    d = _d()
    t = (RES / "cfm03_cn2_numfreq_tight/job.out").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"Zero point energy\s+\.\.\.\s+([0-9.]+)\s+Eh", t)
    assert abs(float(m.group(1)) - d["tight_numfreq_5285862"]["ZPE_Eh"]) < 1e-9
    assert "TERMINATED NORMALLY" in t
