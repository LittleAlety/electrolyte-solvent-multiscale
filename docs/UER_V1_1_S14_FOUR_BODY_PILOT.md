# U11-S14 pilot — four-body non-additivity E(4), cyclic water tetramer

System: (H2O)4 cyclic (S4-like ring), optimised at r2SCAN-3c (23 cycles,
E = −305.716705966055 Eh). Fragments are rigid cuts from the SAME optimised
tetramer: 4 monomers, 6 dimers, 4 trimers (14 single points at r2SCAN-3c).

Many-body expansion:
E_bind = Σ E(2) + Σ E(3) + Σ E(4) + ...

| order | value (kcal/mol) | share of binding |
|---|---:|---:|
| 2-body (6 pairs) | −20.33 | 75.9 % |
| 3-body (4 trimers) | −5.85 | 21.8 % |
| **4-body (1 tetramer)** | **−0.627** | **2.3 %** |
| total binding | −26.80 | 100 % |

Details:
- 4 H-bonded ring dimers: −4.22 kcal/mol each; 2 diagonal dimers: −1.72 each
- 4 trimers: E(3) = −1.46 kcal/mol each (nearly identical by symmetry)
- E(4) = −0.627 kcal/mol; ratio |E4| / |sum E3| = 0.107, |E4| / |binding| = 0.023

Reading: for this cyclic water tetramer the many-body series is converging:
each higher order is ~27% (3/2) then ~11% (4/3) of the previous. The four-body
term is not negligible at this accuracy. Pilot only: one water cluster, rigid
fragments, no frequency verification, no other systems.

## S15 truncation-error view (same tetramer)

| truncation | approx binding (kcal/mol) | error (kcal/mol) | relative error |
|---|---:|---:|---:|
| 2-body only | −20.329 | −6.474 | 24.2 % |
| 2+3 body | −26.176 | −0.627 | 2.3 % |
| full 2+3+4 | −26.803 | 0 | 0 |

So on this water tetramer: 2-body truncation misses ~24% of the binding energy
and the 2+3 truncation misses ~2.3%. One system only.
