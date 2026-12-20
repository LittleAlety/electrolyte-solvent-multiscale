# BR19 — is the DMSO 600 ps epsilon agreement genuine or error cancellation?

Kirkwood-Froehlich: R(eps)=(eps-1)(2eps+1)/eps ∝ g*mu^2/Vm.

DMSO 600 ps: eps_sim=49.46, g_sim=2.795, mu_sim(N AGL AM1-BCC)=4.52 D; eps_exp=46.7.
At the SIMULATED mu, reproducing eps_exp needs g=2.638 -> g_sim only ~6% high (near-genuine).

Dipole sensitivity (g needed for eps_exp at lower "true" dipoles):
| mu_ref (D) | g needed | g_sim/g_needed |
|---|---:|---:|
| 4.52 (sim) | 2.638 | 1.06 |
| 4.26 (liquid approx) | 2.97 | 0.94 |
| 3.96 (gas-phase exp) | 3.44 | 0.81 |

Reading: if the true liquid dipole is ~4.0–4.3 D (below the NAGL 4.52 D), the simulation's
mu is too large (mu^2 too large) AND its g is too small relative to what eps_exp needs —
the two errors compensate. **So the DMSO "+5.9 %" agreement cannot be taken as a validated
mechanism; error cancellation cannot be excluded.** (Contrast: the H-bond-donor solvents are
far too LOW, not compensating.)
Caveat: Vm held at simulated value; single 600 ps run.
