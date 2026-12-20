# BR24 — asset lineage / provenance update for new BREAKTHROUGH assets

- DATA_LINEAGE.csv: added 8 parent-child edges for the new assets:
  BR02 (meta) describes BR02-EPS; BR02-DERIVED/QC/FROZENL0/L0 and S26-VOL derived_from
  BR02-DERIVED; BR13 derived_from H01-EXCH; P1-L1 derived_from BR02.
- ASSET_REGISTRY.csv: populated producer_commit (14 assets) and calculation_id for
  ASSET-U11-C07-DECHIGH = "5230277;5230278" and ASSET-U11-P1-L1 = "5244864;5244865;5244866";
  content_sha256 already present for all assets.
Lineage graph (DATA_LINEAGE) and registry consistency test still pass (153 tests).
