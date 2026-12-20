# BR20 — finite-size check (acetonitrile dipole correlation)

| system | prod_ps | box (nm) | g_K | eps | cross/total |
|---|---:|---:|---:|---:|---:|
| 216 molecules | 300 | 2.66 | 1.418 ± 0.21 | 22.97 | 0.403 |
| 512 molecules | 150 | 3.54 | 1.150 ± 0.12 | 18.70 | 0.130 |

216-molecule run-to-run g values (4 runs): 0.947, 1.258, 1.121, 1.675 (mean 1.25, sd 0.31).

**Verdict: NOT separable.** The 512-molecule difference (Δg −0.53, Δeps −7.5) cannot be
attributed to finite size because (a) only one run per size, (b) different production
lengths (300 vs 150 ps), and (c) the 216-molecule g itself scatters 0.95–1.68 across runs.
A proper finite-size test needs matched lengths and multiple seeds at both sizes —
left as a pre-registered follow-up (BR21 protocol).
