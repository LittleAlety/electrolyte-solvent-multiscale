# U11-S26 status — excess volume / mixing enthalpy not derivable from the current data

Attempt: design06 points (4488 valid) have V_a, V_b (pure molar volumes),
x, phi_ideal = x V_a/(x V_a+(1-x)V_b) and phi_meas.

- phi_meas equals phi_ideal for essentially all points (median difference 0,
  mean 0.001, sd 0.009) => phi_meas is NOT an independent measured volume
  fraction but the ideal-volume expression; V_mix = x V_a/phi_meas gives
  V^E = 0 by construction (noise ~ 1e-17, tails 1e-3-2e-2 cm3/mol).
- no measured mixture density / enthalpy is present in the design06 points.

=> S26 cannot be evaluated from the current data; would require mixture density
(or enthalpy) data not in the workspace. Status stays pending.
