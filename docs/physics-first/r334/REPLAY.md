# Reproduce the two-sample water comparison

[Report](../WATER_GAUSS.md) · [Fixed plan](PLAN.md) · [Calculation](../../../physics_first/water_gauss.py) · [Driver](../../../physics_first/water_gauss_check.py) · [Preflight](../../../tests/test_water_gauss.py) · [Archive tests](../../../tests/test_water_gauss_archive.py) · [Plot](../../../physics_first/plot_water_gauss.py) · [Timings and digests](resources.txt)

## Run in order

From the repository root run the [R333 commands](../r333/REPLAY.md#run-in-order) once, including their R332 and R331 blocks. The latter includes R330. Leave the full R329 driver stopped. Require all exits, tests, twelve byte matches and the two signed production violations. Continue in the same shell and new disk scratch directory with one numerical thread, 1,536 MiB address space and 420 s per command. The water Python on daisy is 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. The plotting Python is 3.14.4 with Matplotlib 3.10.7+dfsg1. Binary readings, extended precision and figure bytes may be platform dependent.

```bash
for stage in replay r331 r332 r333; do test "$(cat "$dir/$stage.exit")" = 'verified 0'; done
grep -F 'Violations [(62, -1.2390082702040672e-05), (66, -1.2390082702040672e-05)]' "$dir/r330_diagnostic.log"
grep -E '^[0-9a-f]{64}  ' "$ev/r334/resources.txt" | sha256sum -c -
water_pressure_step r334_preflight "$wp" -m unittest -v tests.test_water_gauss
water_pressure_step r334_driver "$wp" -u -m physics_first.water_gauss_check "$dir/r334"
for name in controls.json phases.csv; do cmp "$ev/r334/$name" "$dir/r334/$name"; done
water_pressure_step r334_archive "$wp" -m unittest -v tests.test_water_gauss_archive
water_pressure_step r334_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_gauss "$dir/r334" "$dir/r334.png"
cmp "$ev/r334/pressure.png" "$dir/r334.png"
echo 'verified 0' >"$dir/r334.exit"
```

Preserve failures, check logs, times and process state and stop on a failed prerequisite, scientific control, unresolved contradiction or resource limit. The driver refuses an existing directory. It checkpoints the point control and each completed grid. Partial output cannot establish success.

## Read the archive

Join [phases.csv](phases.csv) by n and phase k to the [R325 means](../r325/phases.csv), [R328 forces](../r328/phases.csv), [R332 increments](../r332/phases.csv) and [R333 midpoint](../r333/phases.csv). Read decimal strings directly. Each phase occurs n times. [Controls](controls.json) include maxima of independent discrepancies, signed counts, extrema and indices, RMS, orders and cross terms.

| Column or group | Meaning |
|:---|:---|
| low, high | Samples at s₋ and s₊ in increasing path order |
| s, rho, temp, bias, residual | Path coordinate, density (kg/m³), temperature (K), actual node pressure above ambient (Pa) and absolute energy residual (J/kg) |
| pr_t, pt, er_t, cv | Pressure and specific energy derivatives with respect to density at fixed temperature and temperature at fixed density, in SI |
| differential | Pressure derivative along the full segment (Pa) |
| full, H, G | Pressure above ambient and mechanical fields using full inversion, one sample and two samples |
| one, two, change | Signed contributions H − F, G − F and G − H |
| pressure, force_x, force_y, accel_x, accel_y | Cell pressure (Pa), positive face forces (N/m³) and accelerations (m/s²) at k + ½ and k + 1 |
| force_loop, circulation, curl | Counterclockwise force integral (Pa), acceleration integral (m²/s²) and that integral divided by h² (s⁻²) at k + 1½ |
| limit, gap | R320 point prediction for the two-sample error and measured minus predicted fields |

For each sum the sign checks compare its two terms, then each term with the sum. Cross terms are twice the mean product on one lattice. Add the x and y terms for vector mean squares. Orders are base-two logarithms of successive RMS ratios above the [fixed floors](PLAN.md#independent-checks). The independent archive tests reconstruct both differentials, pressure sums, face forces, oriented loops, sign counts, mean squares and the decision from the tables alone.

## Signed extrema and RMS

### Cell and face readings

Pressure is in Pa, force per volume in N/m³ and acceleration in m/s². The two extrema of each face component have equal magnitude to the precision shown. RMS combines both directions.

| n | Field | Pressure range | Pressure RMS | Force RMS | Force x | Force y | Accel. x | Accel. y | Accel. RMS |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 64 | F | −187.609 to −0.216215 | 114.967 | 18520.4 | ±11863.5 | ±23658.5 | ±11.8813 | ±23.6944 | 18.5538 |
| 64 | H − F | −67.6337 to 64.4633 | 36.9279 | 6914.89 | ±4896.12 | ±9722.64 | ±4.90336 | ±9.73692 | 6.92729 |
| 64 | G − F | −0.000350696 to 0.000179978 | 0.000137497 | 0.0321775 | ±0.0320457 | ±0.0628274 | ±3.20918e−05 | ±6.29185e−05 | 3.2229e−05 |
| 64 | H | −187.609 to 64.2471 | 121.115 | 19549.3 | ±16007.3 | ±31700.9 | ±16.0412 | ±31.7683 | 19.5883 |
| 64 | G | −187.609 to −0.216035 | 114.967 | 18520.4 | ±11863.5 | ±23658.5 | ±11.8813 | ±23.6943 | 18.5538 |
| 64 | G − H | −64.4631 to 67.6333 | 36.9278 | 6914.86 | ±4896.1 | ±9722.59 | ±4.90333 | ±9.73687 | 6.92726 |
| 128 | F | −47.005 to −0.0135362 | 28.7962 | 4663.52 | ±2985.69 | ±5962.71 | ±2.99019 | ±5.97174 | 4.67191 |
| 128 | H − F | −67.9426 to 64.7531 | 37.0953 | 6981.77 | ±4937.16 | ±9839.85 | ±4.94443 | ±9.85429 | 6.99429 |
| 128 | G − F | −0.000353495 to 0.000181227 | 0.000138562 | 0.0326951 | ±0.0323712 | ±0.0646071 | ±3.24179e−05 | ±6.47001e−05 | 3.27473e−05 |
| 128 | H | −67.957 to 64.7395 | 47.1945 | 8263.03 | ±7471.6 | ±14914 | ±7.48755 | ±14.9458 | 8.28016 |
| 128 | G | −47.005 to −0.013355 | 28.7962 | 4663.51 | ±2985.67 | ±5962.67 | ±2.99017 | ±5.9717 | 4.6719 |
| 128 | G − H | −64.7529 to 67.9422 | 37.0951 | 6981.74 | ±4937.13 | ±9839.79 | ±4.9444 | ±9.85423 | 6.99426 |
| 256 | F | −11.76 to −0.000846367 | 7.20246 | 1167.98 | ±747.391 | ±1494.02 | ±0.74852 | ±1.49627 | 1.17008 |
| 256 | H − F | −68.02 to 64.8257 | 37.1372 | 6998.61 | ±4943.28 | ±9885.62 | ±4.95054 | ±9.90017 | 7.01116 |
| 256 | G − F | −0.000354199 to 0.00018154 | 0.000138829 | 0.032826 | ±0.0325054 | ±0.064945 | ±3.25522e−05 | ±6.50385e−05 | 3.28784e−05 |
| 256 | H | −68.0209 to 64.8248 | 37.902 | 7056.02 | ±5380.08 | ±10757.8 | ±5.39162 | ±10.7809 | 7.06934 |
| 256 | G | −11.76 to −0.000664827 | 7.20246 | 1167.97 | ±747.372 | ±1493.98 | ±0.748501 | ±1.49623 | 1.17007 |
| 256 | G − H | −64.8255 to 68.0197 | 37.1371 | 6998.59 | ±4943.25 | ±9885.56 | ±4.95051 | ±9.90011 | 7.01113 |

### Counterclockwise loops

The circulation rate is in m²/s² and curl in s⁻². The last column counts curl signs by phase. The force integral closes to the balance tolerance.

| n | Field | Circulation range | Circulation RMS | Curl range | Curl RMS | + / − / unresolved |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 64 | F | −8.05779e−09 to 8.40575e−09 | 5.36042e−09 | −0.00330047 to 0.003443 | 0.00219563 | 32 / 32 / 0 |
| 64 | H − F | −4.22329e−09 to 7.42769e−09 | 3.75696e−09 | −0.00172986 to 0.00304238 | 0.00153885 | 20 / 44 / 0 |
| 64 | G − F | −3.72347e−14 to 3.52539e−14 | 1.92151e−14 | −1.52513e−08 to 1.444e−08 | 7.8705e−09 | 32 / 32 / 0 |
| 64 | H | −1.09132e−08 to 9.77968e−09 | 6.34634e−09 | −0.00447004 to 0.00400576 | 0.00259946 | 38 / 26 / 0 |
| 64 | G | −8.05778e−09 to 8.40578e−09 | 5.36042e−09 | −0.00330047 to 0.00344301 | 0.00219563 | 32 / 32 / 0 |
| 64 | G − H | −7.42769e−09 to 4.22327e−09 | 3.75695e−09 | −0.00304238 to 0.00172985 | 0.00153885 | 44 / 20 / 0 |
| 128 | F | −1.27635e−10 to 1.32455e−10 | 8.45226e−11 | −0.000209117 to 0.000217013 | 0.000138482 | 62 / 66 / 0 |
| 128 | H − F | −2.68741e−10 to 4.75456e−10 | 2.38373e−10 | −0.000440306 to 0.000778987 | 0.000390551 | 44 / 84 / 0 |
| 128 | G − F | −2.40071e−15 to 2.31466e−15 | 1.23154e−15 | −3.93332e−09 to 3.79234e−09 | 2.01775e−09 | 62 / 66 / 0 |
| 128 | H | −3.66827e−10 to 4.77784e−10 | 2.47756e−10 | −0.000601009 to 0.000782801 | 0.000405923 | 44 / 84 / 0 |
| 128 | G | −1.27634e−10 to 1.32456e−10 | 8.45227e−11 | −0.000209116 to 0.000217016 | 0.000138482 | 62 / 66 / 0 |
| 128 | G − H | −4.75456e−10 to 2.6874e−10 | 2.38373e−10 | −0.000778987 to 0.000440304 | 0.00039055 | 84 / 44 / 0 |
| 256 | F | −2.00074e−12 to 2.0762e−12 | 1.32367e−12 | −1.3112e−05 to 1.36066e−05 | 8.67483e−06 | 126 / 130 / 0 |
| 256 | H − F | −1.68548e−11 to 2.98924e−11 | 1.49545e−11 | −0.00011046 to 0.000195903 | 9.80058e−05 | 84 / 172 / 0 |
| 256 | G − F | −1.50801e−16 to 1.46159e−16 | 7.74588e−17 | −9.88293e−10 to 9.5787e−10 | 5.07634e−10 | 122 / 122 / 12 |
| 256 | H | −1.83514e−11 to 2.97822e−11 | 1.49281e−11 | −0.000120268 to 0.00019518 | 9.7833e−05 | 84 / 172 / 0 |
| 256 | G | −2.00067e−12 to 2.07631e−12 | 1.32368e−12 | −1.31116e−05 to 1.36073e−05 | 8.67486e−06 | 126 / 130 / 0 |
| 256 | G − H | −2.98924e−11 to 1.68548e−11 | 1.49545e−11 | −0.000195903 to 0.000110459 | 9.80055e−05 | 172 / 84 / 0 |

### RMS orders

The row for n compares n/2 with n. A negative order means that RMS increased.

| n | Field | Pressure | Force | Acceleration | Circulation | Curl |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | F | 1.99727 | 1.98963 | 1.98963 | 5.98687 | 3.98687 |
| 128 | H − F | −0.00652356 | −0.0138861 | −0.0138859 | 3.97827 | 1.97827 |
| 128 | G − F | −0.0111285 | −0.0230193 | −0.023017 | 3.9637 | 1.9637 |
| 128 | H | 1.35969 | 1.24238 | 1.24226 | 4.67894 | 2.67894 |
| 128 | G | 1.99727 | 1.98963 | 1.98963 | 5.98686 | 3.98686 |
| 128 | G − H | −0.00652354 | −0.013886 | −0.0138859 | 3.97827 | 1.97827 |
| 256 | F | 1.99932 | 1.99741 | 1.99741 | 5.99672 | 3.99672 |
| 256 | H − F | −0.00163047 | −0.00347676 | −0.00347674 | 3.99457 | 1.99457 |
| 256 | G − F | −0.00278154 | −0.00576754 | −0.00576695 | 3.99089 | 1.99089 |
| 256 | H | 0.316343 | 0.227817 | 0.228082 | 4.05281 | 2.05281 |
| 256 | G | 1.99932 | 1.99742 | 1.99742 | 5.99671 | 3.99671 |
| 256 | G − H | −0.00163047 | −0.00347676 | −0.00347673 | 3.99457 | 1.99457 |

### Cancellation and reversal

The first three counts compare the two terms. The next two compare the first term with the sum. Faces count x and y accelerations separately and loops use curl. The cross term is in m²/s⁴ for faces and s⁻⁴ for loops.

| n | Sum | Lattice | Same | Opposite | Unresolved | Reversed in sum | Unresolved in sum | Cross term |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 64 | F + (H − F) | Faces | 64 | 62 | 2 | 0 | 2 | −8.52759 |
| 64 | F + (H − F) | Loops | 32 | 32 | 0 | 6 | 0 | −4.31639e−07 |
| 64 | F + (G − F) | Faces | 64 | 62 | 2 | 0 | 2 | −0.000310179 |
| 64 | F + (G − F) | Loops | 32 | 32 | 0 | 0 | 0 | 2.25824e−12 |
| 64 | H + (G − H) | Faces | 62 | 64 | 2 | 0 | 2 | −87.447 |
| 64 | H + (G − H) | Loops | 26 | 38 | 0 | 6 | 0 | −4.30447e−06 |
| 64 | (H − F) + (G − H) | Faces | 0 | 126 | 2 | 0 | 2 | −95.9743 |
| 64 | (H − F) + (G − H) | Loops | 0 | 64 | 0 | 12 | 0 | −4.73611e−06 |
| 128 | F + (H − F) | Faces | 128 | 126 | 2 | 88 | 2 | −2.18572 |
| 128 | F + (H − F) | Loops | 62 | 66 | 0 | 58 | 0 | −6.9338e−09 |
| 128 | F + (G − F) | Faces | 128 | 126 | 2 | 0 | 2 | −7.92142e−05 |
| 128 | F + (G − F) | Loops | 64 | 64 | 0 | 0 | 0 | 3.74113e−14 |
| 128 | H + (G − H) | Faces | 38 | 216 | 2 | 88 | 2 | −95.654 |
| 128 | H + (G − H) | Loops | 8 | 120 | 0 | 58 | 0 | −2.98125e−07 |
| 128 | (H − F) + (G − H) | Faces | 0 | 254 | 2 | 0 | 2 | −97.8397 |
| 128 | (H − F) + (G − H) | Loops | 0 | 128 | 0 | 18 | 0 | −3.05059e−07 |
| 256 | F + (H − F) | Faces | 258 | 252 | 2 | 240 | 2 | −0.549847 |
| 256 | F + (H − F) | Loops | 126 | 130 | 0 | 126 | 0 | −1.09094e−10 |
| 256 | F + (G − F) | Faces | 254 | 252 | 6 | 0 | 2 | −1.99093e−05 |
| 256 | F + (G − F) | Loops | 126 | 118 | 12 | 0 | 0 | 5.93089e−16 |
| 256 | H + (G − H) | Faces | 12 | 498 | 2 | 240 | 2 | −97.7626 |
| 256 | H + (G − H) | Loops | 4 | 252 | 0 | 126 | 0 | −1.91011e−08 |
| 256 | (H − F) + (G − H) | Faces | 0 | 510 | 2 | 0 | 6 | −98.3124 |
| 256 | (H − F) + (G − H) | Loops | 0 | 256 | 0 | 42 | 12 | −1.92102e−08 |

## Numerical checks

The R325 means gave the R332 unrounded increments, including the exact kinetic subtraction and the compensated datum check. Recomputing the R328 fields and the R333 one-point contribution recovered the saved values exactly. The two-sample readings at 56 and 72 digits agreed within 1.224 × 10⁻¹⁸ Pa, including the point control. The two node temperatures came from separate energy solves. Absolute energy residuals stayed below 5.02 × 10⁻²⁶ J/kg. Centered and independent analytic slopes agreed within 1.48 × 10⁻²⁴ relative. The ambient series reproduced the independently derived cubic coefficients within 9.08 × 10⁻²⁴ Pa.

Each native HEOS pressure differential agreed with the decimal differential to within 8.357 µPa. Independent integration to each sample and the full endpoint differed from decimal pressures by at most 3.271 µPa. The individual HEOS endpoint flashes differed by up to 171 µPa and 2.35 × 10⁻¹¹ K. Those endpoint checks establish the liquid path at the specified tolerance. Their pressure accuracy alone would be insufficient for measuring the small two-sample residual.

Both net forces vanished at working precision. Net kinetic work per depth stayed below 7.82 × 10⁻⁵⁶ W/m. Force integrals were below 3.13 × 10⁻⁵⁵ Pa in magnitude. The recentered loop agreed with the direct sum to 2.09 × 10⁻⁵⁷ m²/s². The largest offset discrepancy was 2.56 × 10⁻⁴⁷ in SI. The four addition checks had discrepancies at most 4.36 × 10⁻⁵¹ in SI and mean square residuals at most 1.6 × 10⁻⁴⁷ in squared SI units.

| Maximum discrepancy | Force (N/m³) | Acceleration (m/s²) | Circulation rate (m²/s²) | Curl (s⁻²) |
|:---|---:|---:|---:|---:|
| Extended precision R294 square vs phase calculation | 1.64 × 10⁻¹⁴ | 1.64 × 10⁻¹⁷ | 4.58 × 10⁻²¹ | 3.40 × 10⁻¹⁵ |
| Higher precision sample readings, fixed full reference | 1.54 × 10⁻¹⁶ | 1.54 × 10⁻¹⁹ | 8.86 × 10⁻³⁰ | 7.70 × 10⁻²⁴ |

## Recorded run

The [resource record](resources.txt) covers one ordered R330 through R333 replay and a single R334 measurement. All twelve previous outputs matched byte for byte, including the figures. The R334 driver exited zero in 289.45 s with peak resident memory of 157988 KiB. Both new data files matched the measured copies. We checked the figure visually and reproduced its final bytes from the archived data. All 134 targeted tests passed, comprising 111 from the replay, 15 new preflight tests and eight independent archive checks. We did not repeat the new numerical measurement or run the full historical test suite.
