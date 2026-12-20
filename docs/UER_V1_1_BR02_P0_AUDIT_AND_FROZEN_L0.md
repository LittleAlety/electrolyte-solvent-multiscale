# BR02 P0 — data QC + frozen L0 models (round 138)

## Point-level vs system-level (kept separate!)
- historical target: `dev_mean` = mean |dev| over the pair's points (per-pair scalar).
- BR02 new point-level (293.15 K, n=11): signed dev = 0 … +20.268; mean|dev| 11.569;
  max|dev| 20.268; mean relative 23.8 % (dev/eps_ideal), max 38.0 % (U11_BR02_QC_AUDIT.json).
- BR02 system-level: dev_mean = 11.569 — INSIDE training pair-level range 0.007–17.604
  (median 0.80, 118 pairs); the earlier "exceeds training max" applied only to POINT-level dev.
- composition: x = mole fraction formamide; eps increases monotonically with x;
  pure limits 21.55 (x=0) and 112.79 (x=1).

## V^E inconsistency
No simple re-derivation from reported densities reproduces Table 4: H0 (V=M/rho)
min −4.73, max|diff| 1.80; H1 (paper Table-3 pure Vm) min −6.19, diff 3.20; H2 worse.
Table-3 pure propanol V_m=77.292 implies M=62.08 vs actual 60.095 → likely author basis error.

## Frozen L0 models (trained ONLY on historical design06, no BR02 info)
config: features [eps_a, eps_b]; target point-level dev; Ridge(alpha=1, StandardScaler),
GPR(Constant*RBF + WhiteKernel(1e-2), random_state=0, normalize_y); seed 0; train n=5066
points; data sha256 in JSON; code = scripts/uer_v1.1/br02_frozen_l0_models.py.
Retrospective on BR02 (target seen -> NOT blind):
- point-level MAE: Ridge 12.62, GPR 11.57, zero-baseline 11.57; RMSE Ridge 14.50, GPR 13.59.
- system-level: observed 11.569; Ridge pred 8.087, GPR pred 2.121 (n_train_pairs=118).
Historical LOO R2 reference (EXP02, absolute target): GPR 0.735, kNN5 0.555, Ridge 0.532.
=> endpoint-only L0 baselines give little/no composition dependence and under-predict the
new strongly non-ideal pair; an L1 (pair exchange energy) term is needed (P1, needs HPC).
