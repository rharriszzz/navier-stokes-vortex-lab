# Reproduce the pressure estimate from neighboring water cells

[Report](../WATER_COVARIANCE.md) · [Fixed plan](PLAN.md) · [Calculation](../../../physics_first/water_covariance.py) · [Driver](../../../physics_first/water_covariance_check.py) · [Preflight](../../../tests/test_water_covariance.py) · [Independent archive checks](../../../tests/test_water_covariance_archive.py) · [Plot](../../../physics_first/plot_water_covariance.py) · [Times, exits and digests](resources.txt)

## Run in order

Run the [R334 commands](../r334/REPLAY.md#run-in-order) once from the repository root, including R330 through R333. Leave the full R329 driver stopped. Require 134 passing tests, successful exits, fifteen byte matches and the two original negative violations. Continue with the same disk scratch directory, one numerical thread, 1,536 MiB address space and 420 s per command. The water interpreter on daisy is Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Figures use Python 3.14.4 and Matplotlib 3.10.7+dfsg1. Binary results, extended precision and figure bytes can depend on the platform.

```bash
for stage in replay r331 r332 r333 r334; do test "$(cat "$dir/$stage.exit")" = 'verified 0'; done
grep -F 'Violations [(62, -1.2390082702040672e-05), (66, -1.2390082702040672e-05)]' "$dir/r330_diagnostic.log"
grep -E '^[0-9a-f]{64}  ' "$ev/r335/resources.txt" | sha256sum -c -
water_pressure_step r335_preflight "$wp" -m unittest -v tests.test_water_covariance
water_pressure_step r335_driver "$wp" -u -m physics_first.water_covariance_check "$dir/r335"
for name in controls.json phases.csv; do cmp "$ev/r335/$name" "$dir/r335/$name"; done
water_pressure_step r335_archive "$wp" -m unittest -v tests.test_water_covariance_archive
water_pressure_step r335_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_covariance "$dir/r335" "$dir/r335.png"
cmp "$ev/r335/pressure.png" "$dir/r335.png"
echo 'verified 0' >"$dir/r335.exit"
```

The driver refuses an existing output directory and writes each completed grid before starting the next. Stop on a failed prerequisite, changed or missing production failure, failed independent control, unresolved contradiction or resource limit. Preserve the logs, partial output, process state and timings. A partial archive cannot establish completion.

## Read the archive

Join [phases.csv](phases.csv) to the [R325 means](../r325/phases.csv) and [R328 mechanical fields](../r328/phases.csv) on n and phase k. Each phase occurs n times in the periodic square. Read decimal strings directly. The [controls](controls.json) give maximum discrepancies, sign counts, extrema and their locations, cross terms, RMS and orders. A phase step right adds one and a step up adds two. All indices wrap.

| Column | Meaning |
|:---|:---|
| temp, residual | Liquid temperature (K) and absolute energy inversion residual (J/kg) |
| rr, rj, jj | Entries of the pressure Hessian in R (kg/m³) and J (J/m³), in Pa divided by the two corresponding input units |
| direct_rr, direct_rj, direct_jj | Centered second differences from nine pressure inversions in the same coordinates |
| x, y | Pressure contributions from variation in each spatial direction (Pa) |
| density, mixed, energy | Contributions from the three Hessian entries (Pa), with the factor two included in mixed |
| full, estimate, sum | R328 bias F, neighbor estimate E and their sum S |
| prediction, gap | Negative of the leading R325 or R328 prediction, then E minus this prediction |
| pressure | Signed pressure contribution in Pa at cell k |
| force_x, force_y, accel_x, accel_y | Force density (N/m³) and acceleration (m/s²) at positive faces centered at k + ½ and k + 1 |
| force_loop, circulation, curl | Counterclockwise force integral (Pa), acceleration integral (m²/s²) and the latter divided by h² (s⁻²), centered at k + 1½ |

The independent archive tests use Python's standard library. They form E from the two-cell differences with weight 1/96, reconstruct signed predictions, traverse each loop from its four pressure jumps and recompute signs, RMS, orders, cross terms and the decision. They check the recorded direct Hessian against the analytic one. Calculating the liquid properties themselves requires the water interpreter.

## Signed results

F is the pressure bias from the uniform cell, E is the estimated change and S is their signed sum. Each row describes one copy of every phase. A range gives minimum to maximum. The two components of each face field have separate extrema. Vector RMS is the square root of the sum of their mean squares.

### Cell pressures and face values

| n | Field | Pressure range (Pa) | Pressure RMS (Pa) | Force RMS (N/m³) | Acceleration RMS (m/s²) |
|---:|:---|---:|---:|---:|---:|
| 64 | F | −187.609 to −0.216215 | 114.967 | 18520.4 | 18.5538 |
| 64 | E | 4.03225e−108 to 185.367 | 113.547 | 18320.9 | 18.3538 |
| 64 | S | −2.24175 to −0.216215 | 1.42542 | 199.629 | 0.199988 |
| 128 | F | −47.005 to −0.0135362 | 28.7962 | 4663.52 | 4.67191 |
| 128 | E | 2.78649e−103 to 46.864 | 28.7069 | 4650.91 | 4.65928 |
| 128 | S | −0.141058 to −0.0135362 | 0.0896306 | 12.6129 | 0.0126356 |
| 256 | F | −11.76 to −0.000846367 | 7.20246 | 1167.98 | 1.17008 |
| 256 | E | 0 to 11.7511 | 7.19687 | 1167.19 | 1.16929 |
| 256 | S | −0.00883241 to −0.000846367 | 0.00561042 | 0.790447 | 0.000791867 |

### Force density (N/m³)

| n | Field | x range | x RMS | y range | y RMS | x signs + / − / ? | y signs + / − / ? |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 64 | F | −11863.5 to 11863.5 | 8314.63 | −23658.5 to 23658.5 | 16549.1 | 32 / 32 / 0 | 31 / 31 / 2 |
| 64 | E | −11734.7 to 11734.7 | 8225.03 | −23402.2 to 23402.2 | 16370.8 | 32 / 32 / 0 | 31 / 31 / 2 |
| 64 | S | −128.851 to 128.851 | 89.6227 | −256.336 to 256.336 | 178.381 | 32 / 32 / 0 | 31 / 31 / 2 |
| 128 | F | −2985.69 to 2985.69 | 2087.6 | −5962.71 to 5962.71 | 4170.17 | 64 / 64 / 0 | 63 / 63 / 2 |
| 128 | E | −2977.56 to 2977.56 | 2081.96 | −5946.5 to 5946.5 | 4158.89 | 64 / 64 / 0 | 63 / 63 / 2 |
| 128 | S | −8.1284 to 8.1284 | 5.64612 | −16.2182 to 16.2182 | 11.2786 | 64 / 64 / 0 | 63 / 63 / 2 |
| 256 | F | −747.391 to 747.391 | 522.46 | −1494.02 to 1494.02 | 1044.61 | 128 / 128 / 0 | 127 / 127 / 2 |
| 256 | E | −746.882 to 746.882 | 522.107 | −1493 to 1493 | 1043.9 | 128 / 128 / 0 | 127 / 127 / 2 |
| 256 | S | −0.508944 to 0.508944 | 0.353584 | −1.01781 to 1.01781 | 0.706955 | 128 / 128 / 0 | 127 / 127 / 2 |

### Acceleration (m/s²)

| n | Field | x range | x RMS | y range | y RMS | x signs + / − / ? | y signs + / − / ? |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 64 | F | −11.8813 to 11.8813 | 8.3296 | −23.6944 to 23.6944 | 16.5789 | 32 / 32 / 0 | 31 / 31 / 2 |
| 64 | E | −11.7523 to 11.7523 | 8.23984 | −23.4377 to 23.4377 | 16.4003 | 32 / 32 / 0 | 31 / 31 / 2 |
| 64 | S | −0.129044 to 0.129044 | 0.0897837 | −0.256724 to 0.256724 | 0.178701 | 32 / 32 / 0 | 31 / 31 / 2 |
| 128 | F | −2.99019 to 2.99019 | 2.09136 | −5.97174 to 5.97174 | 4.17768 | 64 / 64 / 0 | 63 / 63 / 2 |
| 128 | E | −2.98205 to 2.98205 | 2.0857 | −5.9555 to 5.9555 | 4.16638 | 64 / 64 / 0 | 63 / 63 / 2 |
| 128 | S | −0.00814065 to 0.00814065 | 0.00565626 | −0.0162426 to 0.0162426 | 0.0112989 | 64 / 64 / 0 | 63 / 63 / 2 |
| 256 | F | −0.74852 to 0.74852 | 0.523401 | −1.49627 to 1.49627 | 1.04649 | 128 / 128 / 0 | 127 / 127 / 2 |
| 256 | E | −0.748011 to 0.748011 | 0.523047 | −1.49525 to 1.49525 | 1.04578 | 128 / 128 / 0 | 127 / 127 / 2 |
| 256 | S | −0.00050971 to 0.00050971 | 0.000354219 | −0.00101934 to 0.00101934 | 0.000708225 | 128 / 128 / 0 | 127 / 127 / 2 |

### Counterclockwise loops

Circulation rate is in m²/s² and curl is in s⁻². Each field uses its own resolution floor. A question mark marks an unresolved sign.

| n | Field | Circulation range | RMS | Curl range | RMS | Circulation + / − / ? | Curl + / − / ? |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 64 | F | −8.05779e−09 to 8.40575e−09 | 5.36042e−09 | −0.00330047 to 0.003443 | 0.00219563 | 32 / 32 / 0 | 32 / 32 / 0 |
| 64 | E | −8.31411e−09 to 7.97176e−09 | 5.30275e−09 | −0.00340546 to 0.00326523 | 0.00217201 | 32 / 32 / 0 | 32 / 32 / 0 |
| 64 | S | −8.60388e−11 to 9.16432e−11 | 5.77432e−11 | −3.52415e−05 to 3.75371e−05 | 2.36516e−05 | 30 / 34 / 0 | 30 / 34 / 0 |
| 128 | F | −1.27635e−10 to 1.32455e−10 | 8.45226e−11 | −0.000209117 to 0.000217013 | 0.000138482 | 62 / 66 / 0 | 62 / 66 / 0 |
| 128 | E | −1.32091e−10 to 1.27295e−10 | 8.42944e−11 | −0.000216418 to 0.000208559 | 0.000138108 | 66 / 62 / 0 | 66 / 62 / 0 |
| 128 | S | −3.40621e−13 to 3.63648e−13 | 2.28452e−13 | −5.58073e−07 to 5.95802e−07 | 3.74295e−07 | 62 / 66 / 0 | 62 / 66 / 0 |
| 256 | F | −2.00074e−12 to 2.0762e−12 | 1.32367e−12 | −1.3112e−05 to 1.36066e−05 | 8.67483e−06 | 126 / 130 / 0 | 126 / 130 / 0 |
| 256 | E | −2.07478e−12 to 1.9994e−12 | 1.32278e−12 | −1.35973e−05 to 1.31033e−05 | 8.66897e−06 | 130 / 126 / 0 | 130 / 126 / 0 |
| 256 | S | −1.3346e−15 to 1.42502e−15 | 8.95235e−16 | −8.74642e−09 to 9.33899e−09 | 5.86702e−09 | 122 / 130 / 4 | 122 / 130 / 4 |

### RMS orders

Each entry is log₂ of the RMS on n/2 divided by the RMS on n. Both values must exceed the applicable floor.

| n | Field | Pressure | Force x | Force y | Force | Accel. x | Accel. y | Accel. | Circulation | Curl |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | F | 1.99727 | 1.99381 | 1.98858 | 1.98963 | 1.99381 | 1.98858 | 1.98963 | 5.98687 | 3.98687 |
| 128 | E | 1.98382 | 1.98208 | 1.97685 | 1.9779 | 1.98208 | 1.97685 | 1.9779 | 5.97516 | 3.97516 |
| 128 | S | 3.99125 | 3.98853 | 3.9833 | 3.98435 | 3.98853 | 3.9833 | 3.98435 | 7.98162 | 5.98162 |
| 256 | F | 1.99932 | 1.99845 | 1.99715 | 1.99741 | 1.99845 | 1.99715 | 1.99741 | 5.99672 | 3.99672 |
| 256 | E | 1.99596 | 1.99552 | 1.99422 | 1.99448 | 1.99552 | 1.99422 | 1.99448 | 5.99379 | 3.99379 |
| 256 | S | 3.99781 | 3.99713 | 3.99583 | 3.99609 | 3.99713 | 3.99583 | 3.99609 | 7.99541 | 5.99541 |

### Signed cancellation

Compare F with E in the first three counts and F with S in the next two. The last column is twice the mean product of F and E in squared SI units. Add the x and y cross terms for the vector mean square.

| n | Field | Same | Opposite | Unresolved | Reversed in S | Unresolved in S | Cross term |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 64 | pressure | 0 | 62 | 2 | 0 | 0 | −26108.2 |
| 64 | force x | 0 | 64 | 0 | 0 | 0 | −1.36776e+08 |
| 64 | force y | 0 | 62 | 2 | 0 | 2 | −5.41845e+08 |
| 64 | accel x | 0 | 64 | 0 | 0 | 0 | −137.269 |
| 64 | accel y | 0 | 62 | 2 | 0 | 2 | −543.798 |
| 64 | circulation | 0 | 64 | 0 | 2 | 0 | −5.68499e−17 |
| 64 | curl | 0 | 64 | 0 | 2 | 0 | −9.53783e−06 |
| 128 | pressure | 0 | 126 | 2 | 0 | 0 | −1653.3 |
| 128 | force x | 0 | 128 | 0 | 2 | 0 | −8.69259e+06 |
| 128 | force y | 0 | 126 | 2 | 0 | 2 | −3.46866e+07 |
| 128 | accel x | 0 | 128 | 0 | 2 | 0 | −8.72391 |
| 128 | accel y | 0 | 126 | 2 | 0 | 2 | −34.8116 |
| 128 | circulation | 0 | 128 | 0 | 0 | 0 | −1.42496e−20 |
| 128 | curl | 0 | 128 | 0 | 0 | 0 | −3.82509e−08 |
| 256 | pressure | 0 | 254 | 2 | 0 | 0 | −103.67 |
| 256 | force x | 0 | 256 | 0 | 0 | 0 | −545561 |
| 256 | force y | 0 | 254 | 2 | 2 | 2 | −2.18093e+06 |
| 256 | accel x | 0 | 256 | 0 | 0 | 0 | −0.547526 |
| 256 | accel y | 0 | 254 | 2 | 2 | 2 | −2.18879 |
| 256 | circulation | 0 | 256 | 0 | 2 | 4 | −3.50186e−24 |
| 256 | curl | 0 | 256 | 0 | 2 | 4 | −1.50404e−10 |

### Independent leading predictions

RMS of E minus the prediction, divided by RMS of E, in percent. Each subtraction is pointwise on the corresponding lattice.

| n | Pressure | Force | Acceleration | Circulation rate | Curl |
|---:|---:|---:|---:|---:|---:|
| 64 | 1.50646 | 2.07273 | 2.07271 | 2.32546 | 2.32546 |
| 128 | 0.374373 | 0.514029 | 0.514022 | 0.576168 | 0.576168 |
| 256 | 0.093454 | 0.128249 | 0.128248 | 0.14372 | 0.14372 |

The predictions agreed with all resolved signs. At each n, two pressure phases and two vertical faces were unresolved in the estimate and its prediction. The tiny positive minima of E at 64 and 128 reflect last-digit asymmetries in the stored means. At a temperature extremum symmetry gives zero centered gradients. The estimates at all six extrema were below 3 × 10⁻¹⁰³ Pa. All three residual pressure profiles were negative throughout.

On 128² cells, the remaining horizontal accelerations reversed relative to the original at phases 32 and 95. On 256² the remaining vertical accelerations reversed at 64 and 190. Residual loop signs reversed at 15 and 46 on 64² and at 64 and 189 on 256². At 256² phases 126, 127, 254 and 255 fell below both loop floors. The statements count one copy of each phase. Each occurs n times on the square.

## Numerical checks

There were 46, 96 and 192 distinct stored pairs on the three grids, counting differences even in the final decimal places. All 448 phases used their own neighbors. Re-inverting the mean energies from a common 293 K starting guess reproduced the R325 pressures within 9.33 × 10⁻²⁴ Pa. All energy residuals for the mean and perturbed states were below 4.53 × 10⁻²⁶ J/kg. The maximum relative discrepancy of the HEOS first derivatives was 9.97 × 10⁻¹² or less. The eight-node pressure integral differed by at most 3.28 µPa. The HEOS endpoint agreed within 154 µPa and 2.05 × 10⁻¹¹ K.

| Maximum relative discrepancy | RR | RJ | JJ |
|:---|---:|---:|---:|
| Pressure differences versus analytic Hessian at 72 digits | 1.106 × 10⁻¹⁵ | 3.805 × 10⁻¹⁶ | 1.175 × 10⁻¹⁶ |
| Analytic Hessian at 56 versus 72 digits | 1.816 × 10⁻⁴¹ | 1.690 × 10⁻⁴¹ | 1.800 × 10⁻⁴¹ |

The centered pressure stencil used ±10⁻⁵ kg/m³ and ±10 J/m³. The mixed entry comes from the four corner pressures with alternating signs divided by four times the product of the steps. The estimate changed by at most 1.84 × 10⁻³⁹ Pa on increasing precision. Shifting J by 65536 R and lowering the specific energy datum by 65536 J/kg changed it by at most 1.6 × 10⁻⁵² Pa. At phase 32 on 256², the density, mixed and energy terms in the original coordinates were +0.133982, −1.184449 and +6.794130 Pa. Those individual terms depend on the energy datum.

All R328 fields and face densities matched exactly. Net forces per depth were below 2.89 × 10⁻⁵⁴ N/m and net work below 6.47 × 10⁻⁵⁶ W/m in magnitude. The local work split agreed to 10⁻⁵² W/m³. Force integrals closed within 1.57 × 10⁻⁵⁴ Pa and the recentered acceleration loop agreed within 3.68 × 10⁻⁵⁷ m²/s². The pressure offset changed the mechanical fields by at most 2.48 × 10⁻⁴⁷ in SI. Absolute addition and mean square discrepancies were at most 1.46 × 10⁻⁵¹ in SI and 7 × 10⁻⁴⁷ in squared SI units respectively.

| Maximum absolute discrepancy | Force (N/m³) | Acceleration (m/s²) | Circulation rate (m²/s²) | Curl (s⁻²) |
|:---|---:|---:|---:|---:|
| R294 square including both seams versus phase calculation | 7.11 × 10⁻¹⁵ | 7.81 × 10⁻¹⁸ | 4.58 × 10⁻²¹ | 1.88 × 10⁻¹⁵ |
| Higher precision pressures, same face densities | 1.26 × 10⁻²⁰ | 1.26 × 10⁻²³ | 2.92 × 10⁻³¹ | 4.84 × 10⁻²⁵ |

## Recorded run

The [timing record](resources.txt) covers one ordered replay from R330 through R334, followed by one R335 measurement. All fifteen earlier outputs matched byte for byte. R335 exited zero in 215.18 s with peak resident memory of 156332 KiB. Both archived measurement files matched the run. We inspected the figure and reproduced it byte for byte from the archive. All 157 targeted tests passed, including 134 prior tests, 15 new preflight tests and eight new archive checks. No numerical repeat of R335 or full historical suite ran.
