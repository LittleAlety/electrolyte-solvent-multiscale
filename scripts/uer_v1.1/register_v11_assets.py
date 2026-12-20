#!/usr/bin/env python3
"""Register UER v1.1 scientific evidence as assets and link to WPs."""
from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = Path(os.environ.get("UER_WORKSPACE_ROOT", REPO.parents[1])).resolve()
sys.path.insert(0, str(REPO / "src"))
from uer.registry import AssetRegistry  # noqa: E402

REG = REPO / "registry"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    reg = AssetRegistry(REG)
    items = [
        ("ASSET-U11-INTERACTION-ENERGIES",
         WS / "08_evidence/07_分子间相互作用/U11_C09_C10_SYNERGY.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-INTERACTION-CSV",
         WS / "08_evidence/07_分子间相互作用/U11_C09_INTERACTION_ENERGIES.csv",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-SYNERGY-CSV",
         WS / "08_evidence/07_分子间相互作用/U11_C10_SYNERGY_VS_NONIDEALITY.csv",
         "mixtures", "dataset", "QC-B", ["U11-C10"]),
        ("ASSET-U11-INTERACTION-NOTE",
         WS / "08_evidence/07_分子间相互作用/U11_C09_SCIENTIFIC_NOTE.md",
         "intermolecular", "evidence_report", "QC-B", ["U11-C09", "U11-C10"]),
        ("ASSET-U11-MD-CAPABILITY",
         WS / "07_runs/07_液相MD/u11_md_capability/U11_D02_MD_CAPABILITY.json",
         "collective_response", "evidence_report", "QC-B", ["U11-D01", "U11-D02"]),
        ("ASSET-U11-DIELECTRIC-ACN",
         WS / "07_runs/07_液相MD/u11_dielectric/U11_D03_acetonitrile_eps.json",
         "dielectric", "dataset", "QC-C", ["U11-D03"]),
        ("ASSET-U11-DIMER-MANIFEST",
         WS / "07_runs/06_分子间相互作用/u11_interaction_energies/DIMER_GEOMETRY_MANIFEST.json",
         "intermolecular", "registry", "QC-B", ["U11-C09"]),
        ("ASSET-U11-HPC-MANIFEST",
         WS / "07_runs/06_分子间相互作用/u11_interaction_energies/HPC_SUBMISSION_MANIFEST.json",
         "intermolecular", "registry", "QC-B", ["U11-C09"]),
        ("ASSET-U11-INDEPENDENT-CANDIDATES",
         WS / "08_evidence/07_分子间相互作用/U11_E01_INDEPENDENT_SOURCE_CANDIDATES.md",
         "cross", "evidence_report", "QC-B", ["U11-E01", "U11-E02"]),
        ("ASSET-U11-EA-PLAN",
         WS / "05_code/electrolyte-solvent-multiscale/docs/UER_V1_1_EA_PLAN.md",
         "electronic_structure", "specification", "QC-B", ["U11-C07"]),
        ("ASSET-U11-DIELECTRIC-SEEDS",
         WS / "08_evidence/07_分子间相互作用/U11_D03_DIELECTRIC_SEED_SUMMARY.json",
         "dielectric", "dataset", "QC-C", ["U11-D03", "U11-D04"]),
        ("ASSET-U11-DIPOLE-DECOMP",
         WS / "07_runs/07_液相MD/u11_dipole/U11_D04_acetonitrile_dipole_decomp.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-HYPOTHESES",
         WS / "05_code/electrolyte-solvent-multiscale/docs/UER_V1_1_HYPOTHESES.csv",
         "cross", "specification", "QC-B", ["U11-E05", "U11-F01"]),
        ("ASSET-U11-EXCHANGE-DEF",
         WS / "05_code/electrolyte-solvent-multiscale/docs/UER_V1_1_EXCHANGE_ENERGY_DEF.md",
         "intermolecular", "specification", "QC-B", ["U11-C09"]),
        ("ASSET-U11-PERMTEST",
         WS / "08_evidence/07_分子间相互作用/U11_C10_PERMUTATION_TEST.json",
         "mixtures", "dataset", "QC-B", ["U11-C10"]),
        ("ASSET-U11-EA-RESULT",
         WS / "08_evidence/07_分子间相互作用/U11_C07_ELECTRON_AFFINITY.json",
         "electronic_structure", "dataset", "QC-B", ["U11-C07"]),
        ("ASSET-U11-L0-CEILING",
         WS / "08_evidence/07_分子间相互作用/U11_E05_L0_CEILING.json",
         "information_value", "dataset", "QC-B", ["U11-E05", "U11-E07"]),
        ("ASSET-U11-BIAS-DECOMP",
         WS / "08_evidence/07_分子间相互作用/U11_D03_BIAS_DECOMPOSITION.json",
         "dielectric", "dataset", "QC-C", ["U11-D03"]),
        ("ASSET-U11-EXP01-05",
         WS / "08_evidence/07_分子间相互作用/U11_EXP01_05_L0_BASELINE.json",
         "information_value", "dataset", "QC-B", ["U11-E05", "U11-E07"]),
        ("ASSET-U11-INFO-LEVELS",
         WS / "05_code/electrolyte-solvent-multiscale/docs/UER_V1_1_INFO_LEVELS.md",
         "information_value", "specification", "QC-B", ["U11-E05", "U11-F01"]),
        ("ASSET-U11-PANEL24",
         WS / "08_evidence/07_分子间相互作用/U11_EXP07_PANEL24_DISCOVERY.json",
         "mixtures", "specification", "QC-B", ["U11-C09", "U11-E05"]),
        ("ASSET-U11-FREQ-VERIFICATION",
         WS / "08_evidence/07_分子间相互作用/U11_C09_FREQUENCY_VERIFICATION.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-H01-INFO-GAIN",
         WS / "08_evidence/07_分子间相互作用/U11_H01_INFO_GAIN.json",
         "information_value", "dataset", "QC-B", ["U11-E05", "U11-C09"]),
        ("ASSET-U11-COST-LEDGER",
         WS / "08_evidence/07_分子间相互作用/U11_EXP18_COST_LEDGER.json",
         "information_value", "dataset", "QC-B", ["U11-E06", "U11-F03"]),
        ("ASSET-U11-SNAPSHOT",
         WS / "08_evidence/07_分子间相互作用/U11_STATUS_SNAPSHOT.json",
         "information_value", "dataset", "QC-B", ["U11-E05", "U11-F01"]),
        ("ASSET-U11-THREEBODY-E3",
         WS / "08_evidence/07_分子间相互作用/U11_C09_THREE_BODY_E3.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-H01-SENS",
         WS / "08_evidence/07_分子间相互作用/U11_H01_INFO_GAIN_SENSITIVITY.json",
         "information_value", "dataset", "QC-B", ["U11-E05", "U11-C09"]),
        ("ASSET-U11-TRIMER-DIPOLE",
         WS / "08_evidence/07_分子间相互作用/U11_C09_TRIMER_DIPOLE_NONADDITIVITY.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-DIPOLE-DMF",
         WS / "07_runs/07_液相MD/u11_dipole/U11_D04_dmf_dipole_decomp.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-DIPOLE-DMSO",
         WS / "07_runs/07_液相MD/u11_dipole/U11_D04_dmso_dipole_decomp.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-EVIDENCE-REGISTER",
         WS / "08_evidence/07_分子间相互作用/EVIDENCE_REGISTER_v1.1.csv",
         "information_value", "registry", "QC-B", ["U11-E05", "U11-H01"]),
        ("ASSET-U11-SUBTASKS",
         WS / "05_code/electrolyte-solvent-multiscale/docs/UER_V11_SUBTASKS.csv",
         "information_value", "registry", "QC-B", ["U11-E05", "U11-F01"]),
        ("ASSET-U11-S17",
         WS / "07_runs/07_液相MD/u11_dipole/U11_S17_acetonitrile_spatial_time_dipole.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S38",
         WS / "08_evidence/07_分子间相互作用/U11_S38_COUNTEREXAMPLE_LIBRARY.json",
         "information_value", "dataset", "QC-B", ["U11-E05"]),
        ("ASSET-U11-S34",
         WS / "08_evidence/07_分子间相互作用/U11_S34_FEATURE_CORRELATION.json",
         "information_value", "dataset", "QC-B", ["U11-E05"]),
        ("ASSET-U11-S17-DMSO",
         WS / "07_runs/07_液相MD/u11_dipole/U11_S17_dmso_spatial_time_dipole.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S36",
         WS / "08_evidence/07_分子间相互作用/U11_S36_COST_RISK_PARETO.json",
         "information_value", "dataset", "QC-B", ["U11-F03", "U11-E06"]),
        ("ASSET-U11-S16",
         WS / "08_evidence/07_分子间相互作用/U11_S16_ENERGY_VS_RESPONSE.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-S22",
         WS / "08_evidence/07_分子间相互作用/U11_S22_SHAPE_SIZE.json",
         "collective_response", "dataset", "QC-B", ["U11-D04"]),
        ("ASSET-U11-S35",
         WS / "08_evidence/07_分子间相互作用/U11_S35_LOCAL_SUFFICIENCY.json",
         "information_value", "dataset", "QC-B", ["U11-E05"]),
        ("ASSET-U11-S21",
         WS / "07_runs/07_液相MD/u11_dipole/U11_S21_methanol_hbond.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S06",
         WS / "08_evidence/07_分子间相互作用/U11_S06_SCAN_formamide__formamide.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-E3-VS",
         WS / "08_evidence/07_分子间相互作用/U11_C09_E3_VS_NONIDEALITY.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-L2-FULL",
         WS / "08_evidence/07_分子间相互作用/U11_C09_L2_FULL_ANALYSIS.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-S11",
         WS / "08_evidence/07_分子间相互作用/U11_S11_BOLTZMANN_1D.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-S06-BARRIER",
         WS / "08_evidence/07_分子间相互作用/U11_S06_SCAN_BARRIER_SUMMARY.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-DIPOLE-METHANOL",
         WS / "07_runs/07_液相MD/u11_dipole/U11_D04_methanol_dipole_decomp.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-DIPOLE-ETHANOL",
         WS / "07_runs/07_液相MD/u11_dipole/U11_D04_ethanol_dipole_decomp.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-DIPOLE-EG",
         WS / "07_runs/07_液相MD/u11_dipole/U11_D04_ethylene_glycol_dipole_decomp.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-L3-LEDGER",
         WS / "08_evidence/07_分子间相互作用/U11_L3_GK_LEDGER.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-L3-CROSS",
         WS / "08_evidence/07_分子间相互作用/U11_L3_GK_CROSS_SOLVENT.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S23",
         WS / "07_runs/07_液相MD/u11_mixture/U11_S23_dmso_water_x0.50.json",
         "collective_response", "dataset", "QC-C", ["U11-D08"]),
        ("ASSET-U11-S12",
         WS / "08_evidence/07_分子间相互作用/U11_S12_THREE_BODY_POLARIZABILITY.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-S12-S16",
         WS / "08_evidence/07_分子间相互作用/U11_S12_S16_ANALYSIS.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-GK-VARIANCE",
         WS / "08_evidence/07_分子间相互作用/U11_L3_GK_RUN_VARIANCE.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S06-GK",
         WS / "08_evidence/07_分子间相互作用/U11_S06_BARRIER_VS_GK.json",
         "collective_response", "dataset", "QC-C", ["U11-C09"]),
        ("ASSET-U11-S13",
         WS / "08_evidence/07_分子间相互作用/U11_S13_CONFORMER_PILOT.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-S21-ETHANOL",
         WS / "07_runs/07_液相MD/u11_dipole/U11_S21_ethanol_hbond.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S21-FORMAMIDE",
         WS / "07_runs/07_液相MD/u11_dipole/U11_S21_formamide_hbond.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S21-EG",
         WS / "07_runs/07_液相MD/u11_dipole/U11_S21_ethylene_glycol_hbond.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S17-LEDGER",
         WS / "08_evidence/07_分子间相互作用/U11_S17_S20_LEDGER.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-S21-TAU",
         WS / "08_evidence/07_分子间相互作用/U11_S21_TAU_VS_COLL.json",
         "collective_response", "dataset", "QC-C", ["U11-D04"]),
        ("ASSET-U11-H01-BOOTSTRAP",
         WS / "08_evidence/07_分子间相互作用/U11_H01_BOOTSTRAP.json",
         "information_value", "dataset", "QC-B", ["U11-E05"]),
        ("ASSET-U11-H01-JACK",
         WS / "08_evidence/07_分子间相互作用/U11_H01_JACKKNIFE.json",
         "information_value", "dataset", "QC-B", ["U11-E05"]),
        ("ASSET-U11-S14",
         WS / "08_evidence/07_分子间相互作用/U11_S14_FOUR_BODY_PILOT.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-S15",
         WS / "08_evidence/07_分子间相互作用/U11_S14_S15_TRUNCATION.json",
         "intermolecular", "dataset", "QC-B", ["U11-C09"]),
        ("ASSET-U11-S29",
         WS / "08_evidence/07_分子间相互作用/U11_S29_IONIZATION_PILOT.json",
         "electronic_structure", "dataset", "QC-B", ["U11-C07"]),
        ("ASSET-U11-S01",
         WS / "08_evidence/07_分子间相互作用/U11_S01_S02_MONOMER_RESPONSE.json",
         "electronic_structure", "dataset", "QC-B", ["U11-C05"]),
        ("ASSET-U11-S04",
         WS / "08_evidence/07_分子间相互作用/U11_S04_QUADRUPOLE_MONOMERS.json",
         "electronic_structure", "dataset", "QC-B", ["U11-C05"]),
        ("ASSET-U11-S03",
         WS / "08_evidence/07_分子间相互作用/U11_S03_CHELPG.json",
         "electronic_structure", "dataset", "QC-B", ["U11-C05"]),
        ("ASSET-U11-DEC-PLAN",
         WS / "05_code/electrolyte-solvent-multiscale/docs/UER_V1_1_DEC_PLAN.md",
         "electronic_structure", "specification", "QC-B", ["U11-C07"]),
    ]
    added = 0
    updated = [0]
    for aid, path, domain, atype, level, wps in items:
        if not path.exists():
            print("MISSING", path)
            continue
        if aid in reg.assets:
            # upsert: keep the asset in sync when a mutable evidence file is updated
            reg.assets[aid]["canonical_path"] = path.resolve().relative_to(WS.resolve()).as_posix()
            reg.assets[aid]["content_sha256"] = sha(path)
            updated[0] += 1
        else:
            reg.register(dict(
                asset_id=aid, asset_type=atype, scientific_domain=domain,
                canonical_path=path.resolve().relative_to(WS.resolve()).as_posix(),
                storage_scope="external", content_sha256=sha(path),
                schema_version="1.0", source_asset_ids="", producer_commit="",
                calculation_id="", observation_id="", qc_status="passed",
                evidence_level=level, availability="present",
                license_status="see source", supersedes_asset_id=""))
            added += 1
        for wp in wps:
            if not any(l["wp_id"] == wp and l["asset_id"] == aid for l in reg.links):
                reg.link_wp(wp, aid, "OUTPUT", acceptance_status="pending")
    reg.save()
    print(f"registered {added} new, refreshed {updated[0]} existing; total {len(reg.assets)}; links {len(reg.links)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
