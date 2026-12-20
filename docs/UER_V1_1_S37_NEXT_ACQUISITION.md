# U11-S37 draft — "what should we compute next?" from measured value-per-cost

Illustrative only; based on the measured S36 table and the S10/S12/S14 pilots.

| candidate acquisition | measured signal | cost (measured/est.) | eta (signal per cost) |
|---|---|---|---:|
| L1: add \|ΔE_ex\| for a new pair | ΔR² = +0.485 (n=9, LOO) | ~4.4 core-h/pair (3 dimers × 1.47) | ~0.11 R² per core-h |
| L0: more descriptors | ΔR² negative (overfit) | 0 | not useful |
| L3: longer MD | g_K not converged (sd ~ mean) | ~0.1–0.3 core-h per 120 ps (local CPU) | unknown (no V yet) |
| L2: polarizability | 16/16 Δα done | ~1 min per Polar job | descriptive only |
| independent confirmation panel | not available | external | highest credibility value |

Greedy rule from the S33–S37 framework: pick A maximizing E[V(A|B)] / C(A).
With the current numbers:
1. **first** freeze an independent confirmation panel (cost: external data; it is
   the only thing that converts the exploratory ΔR²>0 into a validated claim);
2. **then** extend L1 to the 24-pair discovery panel (cheap per pair, ~1.5 core-h
   per dimer) — expected value degrades as |ΔE_ex| levels off but remains the
   best measured value-per-cost;
3. L3 is needed only for the systems where G(r) shows long-range correlation
   (DMSO, DMF, methanol); not before g_K is converged.

This is a draft decision rule, not a validated policy; the risk estimates carry
the same n=9 uncertainty as the bootstrap interval [−0.13, +0.90].
