# BR14/BR15 audit — 16/16 negative E(3) and 16/16 negative d-alpha

## E(3) (U11_C09_THREE_BODY_E3.json)
- definition re-checked: E3 = E_ABC - (E_AB+E_AC+E_BC) + (E_A+E_B+E_C), rigid
  fragments cut from the SAME optimised trimer, r2SCAN-3c.
- independent recompute from the stored per-fragment energies: **max abs error 0.000000 kcal/mol** (exact).
- **16/16 all_terminated = true; 16/16 negative.**
- 4 systems x 4 compositions (AAA/AAB/ABB/BBB) -> grid complete.

## d-alpha (U11_S12_THREE_BODY_POLARIZABILITY.json)
- definition re-checked: dalpha_iso = alpha_iso(ABC) - [Σ_pair alpha - Σ_monomer alpha]
  (same higher-order sign convention as E3).
- recompute from stored fragment alphas: **max abs error 0.0024 a.u.** (consistent with
  3-decimal rounding of stored alphas). **16/16 negative; d-alpha tensors symmetric.**
- **Naming issue (documentation only):** the field `alpha_iso_sum_fragments_naive` holds
  the PAIR-additive reference (Σpairs - Σmonomers), NOT the sum of monomer alphas.
  The arithmetic is correct; only the label is misleading.

## Conclusion
The 16/16 negative signs are reproducible from the stored numbers under a single,
consistent many-body convention; no sign/definition inconsistency was found in
either dataset. A numeric sign agreement is NOT evidence of a universal mechanism
(it is a property of these 16 clusters at this level; see E3-vs-non-ideality result).
