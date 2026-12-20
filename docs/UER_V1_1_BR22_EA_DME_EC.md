# BR22 — DME and EC electron affinities at r2SCAN-3c / SMD(acetonitrile)

Level: r2SCAN-3c TightSCF SlowConv Opt AnFreq SMD(acetonitrile), 4 cores (first pass;
the high-level wB97X-D4 level remains definitive).

| solvent | EA electronic (eV) | EA with ZPE (eV) | anion imaginary modes | bound anion? |
|---|---:|---:|---|---|
| DME | -0.435 | -0.716 | none | **NO** |
| EC  | -0.993 | -1.105 | none | **NO** |

Both anions converge to geometries with no imaginary frequencies, but the anion is HIGHER
in energy than the neutral (negative EA) -> no bound isolated anion for DME or EC in
SMD(acetonitrile) at r2SCAN-3c.

Contrast (S32/U11-C07): acetonitrile has EA = +1.176 eV (bound anion) at the wB97X-D4 level.
So the stability ranking so far: acetonitrile bound (high level); DME and EC unbound
(r2SCAN-3c). CAVEAT: EA sign and magnitude are level-sensitive (meta-GGA hybrid vs
range-separated wB97X-D4); the r2SCAN-3c signs should be re-checked at the high level
before any firm ranking claim.
