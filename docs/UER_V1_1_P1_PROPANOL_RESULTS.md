# P1 — n-propanol microphysics: computed results

ORCA r2SCAN-3c TightSCF, 4 cores; all ORCA TERMINATED NORMALLY and converged.

| job | JobID | atoms | elapsed | result |
|---|---|---:|---|---|
| propanol monomer Opt+Freq | 5244864 | 12 | 2m24s | E=-194.302275914530 Eh; 36 freqs, **no imaginary** -> true minimum |
| propanol-propanol dimer Opt | 5244865 | 24 | 10m41s | E=-388.614924813299 Eh |
| propanol-formamide dimer Opt | 5244866 | 18 | 8m47s | E=-364.185114901908 Eh |

Pair interaction energies (r2SCAN-3c):
- dE(propanol-propanol) = **-6.509 kcal/mol**
- dE(propanol-formamide) = **-10.496 kcal/mol**
(consistent with siblings: ethanol-ethanol -6.43, ethanol-formamide -9.68, formamide-formamide -14.77)

Many-body exchange (synergy = dE_AB - 0.5(dE_AA+dE_BB)):
**synergy(propanol+formamide) = -10.496 - 0.5(-6.509 + -14.765) = +0.142 kcal/mol** (small).

## Does L1 improve the L0 failure on this pair? (retrospective)
Fit on the 9 verified pairs (L0 = eps endpoints; L1 = +|synergy|):
- L0 prediction of dev_mean: **7.214** (obs 11.569, error -4.36)
- L1 prediction: **3.276** (error **-8.29**)
- **L1 makes it WORSE** (+|synergy|=0.142 is near the low end of the 9-pair range 0.085-3.995).

=> Direct evidence for H-U11-18: on this family (alcohol + amide) the pair exchange/synergy
is SMALL while the dielectric non-ideality is LARGE (11.6), so the L1 term is uninformative
and even harmful. The L0 failure is NOT rescued by adding the pair exchange energy here:
the non-ideality of this pair is not carried by its two-body exchange term.
Caveat: retrospective (label seen); one new pair; dimer geometries are MMFF starting points
relaxed at r2SCAN-3c (not frequency-verified for the dimers).

## Frequency verification (round 161)
- propanol-propanol dimer (5248192): 72 freqs, **no imaginary** (lowest real 24.8 cm-1), ZPE 0.2178141 Eh, E=-388.614924819081 -> **legal minimum**
- propanol-formamide dimer (5248193): 54 freqs, **no imaginary** (lowest real 33.59 cm-1), ZPE 0.15593338 Eh, E=-364.185114901573 -> **legal minimum**
- ZPE-corrected dE(PP) = -5.384 kcal/mol (electronic -6.509; ZPE raises it by +1.13)
- formamide monomer ZPE: job 5248656 submitted to complete the ZPE-corrected dE(PF)

## ZPE-corrected energetics (round 161)

Monomer/dimer ZPEs (r2SCAN-3c, all frequency-verified, no imaginary modes):
propanol 0.10801074, formamide 0.04507919, PP dimer 0.2178141, PF dimer 0.15593338, FF dimer 0.09365690 Eh.

| quantity | electronic | ZPE-corrected |
|---|---:|---:|
| dE(propanol-propanol) | -6.509 | **-5.384** |
| dE(propanol-formamide) | -10.496 | **-8.711** |
| dE(formamide-formamide) | -14.765 | **-12.573** |
| **synergy(propanol+formamide)** | +0.142 | **+0.268** |

ZPE corrections weaken binding by ~1.1-1.8 kcal/mol; the synergy stays small and positive.

## Three-body pilot (propanol + 2 formamide, ABB) — in progress (round 164-165)

- Built a 24-atom ABB trimer starting geometry (MMFF random-pose search, lowest of 200
  trials, min interfragment distance 1.58 A) and ran r2SCAN-3c Opt (job 5249933).
- First attempt terminated NORMALLY after 72 cycles but **did NOT converge** (hit the
  default MaxIter; MAX gradient 0.0045 vs 0.0003; E = -534.051181530645 Eh).
- Restarted from the last geometry with %geom MaxIter 200 (job **5250710**, 4 cores).
- Planned: once converged, cut rigid fragments (f0 propanol [0:12], f1 formamide [12:18],
  f2 formamide [18:24]) and run 6 SP jobs (script prep_p1_trimer_fragments.py) to get
  E(3) = E_ABC - (E_AB+E_AC+E_BC) + (E_A+E_B+E_C) for this new-family trimer.

## ABB trimer optimization converged (round 166-167)

- Restart job 5250710 (MaxIter 200) converged: **HURRAY**, 99 cycles, E = **-534.064072366026 Eh**,
  ORCA TERMINATED NORMALLY. (First attempt 5249933 hit 72-cycle MaxIter without convergence.)
- Geometry downloaded; rigid fragments cut from the SAME converged trimer:
  f0 = propanol [0:12], f1 = formamide [12:18], f2 = formamide [18:24].
- 6 fragment SP jobs submitted at r2SCAN-3c: f0 5251547, f1 5251549, f2 5251550,
  f0f1 5251551, f0f2 5251552, f1f2 5251554. E(3) will be computed by analyze_p1_trimer_e3.py.

## E(3) of the propanol + 2 formamide (ABB) trimer (round 167)

Rigid fragments from the converged trimer (5250710, E=-534.064072366026 Eh), r2SCAN-3c SP:

| quantity | kcal/mol |
|---|---:|
| dE(f0f1) propanol–formamide | **+0.114** (essentially non-interacting) |
| dE(f0f2) propanol–formamide | **-4.176** |
| dE(f1f2) formamide–formamide | **-16.131** (strong H-bond) |
| sum of pair terms | -20.193 |
| **E(3) = E_ABC - Σpairs + Σmonomers** | **+0.153** |

=> **positive E(3)** for this ABB trimer, in contrast to the 16/16 negative E(3) of the
earlier four systems (-0.35..-4.80 kcal/mol). The three-body term is small and positive.

Caveats: single MMFF-derived starting geometry; trimer r2SCAN-3c Opt only (no frequency
verification -> not confirmed as a minimum); E3 small so conformer-dependent (cf. S13).
The strong H-bond is f1–f2; propanol–f1 is essentially non-interacting.
