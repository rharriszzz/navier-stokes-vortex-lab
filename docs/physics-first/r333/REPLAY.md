# Reproduce the two midpoint force contributions

[Report](../WATER_ATTRIBUTION.md) · [Fixed plan](PLAN.md) · [Pressure calculation](../../../physics_first/water_attribution.py) · [Driver](../../../physics_first/water_attribution_check.py) · [Preflight](../../../tests/test_water_attribution.py) · [Archive checks](../../../tests/test_water_attribution_archive.py) · [Plot](../../../physics_first/plot_water_attribution.py) · [Times, exits and digests](resources.txt)

## Run in order

Start at the repository root. First execute the [R332 replay](../r332/REPLAY.md#run-in-order) once, including the single R331 block that also runs R330. Require the original violations, all tests, successful exits and nine byte comparisons. Keep the full R329 driver stopped. Use that same shell, disk scratch directory, water interpreter and limits for the commands below. No numerical command may use more than one thread, 1,536 MiB address space or 420 seconds. Preserve any failure, inspect the logs, timing and processes, and stop. The driver refuses an existing output directory and writes after each checked grid. A partial archive cannot establish completion.

```bash
test "$(cat "$dir/r332.exit")" = 'verified 0'
grep -E '^[0-9a-f]{64}  ' "$ev/r333/resources.txt" | sha256sum -c -
water_pressure_step r333_preflight "$wp" -m unittest -v tests.test_water_attribution
water_pressure_step r333_driver "$wp" -u -m physics_first.water_attribution_check "$dir/r333"
for name in controls.json phases.csv; do cmp "$ev/r333/$name" "$dir/r333/$name"; done
water_pressure_step r333_archive "$wp" -m unittest -v tests.test_water_attribution_archive
water_pressure_step r333_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_attribution "$dir/r333" "$dir/r333.png"
cmp "$ev/r333/pressure.png" "$dir/r333.png"
echo 'verified 0' >"$dir/r333.exit"
```

On daisy the water Python is 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Plotting uses system Python 3.14.4 with Matplotlib 3.10.7+dfsg1. A preliminary version assertion I added expected the literal string `3.10.7` and exited 1. The package manager reported `3.10.7+dfsg1-2build1`. The water version check had imported its dependencies. No project calculation, reservation or managed worker had started. Only the version logs and plot cache existed and the foreground process had exited. I checked the full version string and continued from the first input checks. The [record](resources.txt) retains both exits. All figure byte checks remain in force. Software, extended precision and font differences on another system may affect exact reproduction.

## Read the archive

Join [phases.csv](phases.csv), [R332](../r332/phases.csv) and [R325](../r325/phases.csv) on n and phase k. Read the decimal strings directly. Every phase occurs n times on the periodic square. Use [controls.json](controls.json) for extrema, signed counts, orders, balances and precision.

| Column | Meaning in SI units |
|:---|:---|
| rho_half | Density halfway between ambient and the mean (kg/m³) |
| tangent_T, solved_T, delta_T | Estimated and solved temperatures there, then estimated minus solved (K) |
| half_pressure | Actual halfway pressure relative to ambient (Pa) |
| H | Differential at the solved midpoint applied to the full increments (Pa) |
| pr_t, pt, er_t, cv | Derivatives of pressure and specific energy with respect to density and temperature at that point |
| cubic_temperature, cubic_quadrature | Leading pressure terms from ambient derivatives on the cell's own direction (Pa) |
| temperature, quadrature, added | Prefixes for M − H, H − F and their sum M − F |
| pressure, force_x, force_y, accel_x, accel_y | Center pressure (Pa), positive face forces (N/m³) and accelerations (m/s²) at k + ½ and k + 1 |
| force_loop, circulation, curl | Oriented force integral (Pa), acceleration integral (m²/s²) and its quotient by h² (s⁻²) at k + 1½ |
| limit, gap | Point prediction and measured minus predicted values at the same face or loop |

In each budget, `contributions` compares the two errors on the same lattice. The other two sign counts compare each with their sum. The cross term is twice the mean product in squared SI units. The archive tests use only the standard library. They reconstruct H using the transformed slopes, recompute all four edges including periodic wraps, check addition against R332, and recompute the cross term by subtracting mean squares. They also check the evidence for both production failures, point bounds, signs, extrema, RMS and orders.

## Force magnitudes and signed extrema

Use A for the temperature estimate and B for one-point quadrature. Force is per volume. Both positive and negative face extrema have the indicated magnitude to the digits shown. Each order is log₂ of the previous RMS divided by the current one. Both acceleration orders were about −0.014 and then −0.0035. Pressure, force and acceleration have a nonzero smooth limit for each contribution.

| n | Part | Pressure range (Pa) | Pressure RMS (Pa) | Force RMS (N/m³) | Peak x (N/m³) | Peak y (N/m³) | Peak x (m/s²) | Peak y (m/s²) |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|
| 64 | A | −11.6592 to +13.4009 | 7.01742 | 1314.975 | 972.990 | 1935.165 | 0.97443 | 1.93801 |
| 64 | B | −67.6337 to +64.4633 | 36.92790 | 6914.891 | 4896.122 | 9722.645 | 4.90336 | 9.73692 |
| 128 | A | −11.7108 to +13.4630 | 7.04926 | 1327.725 | 982.094 | 1958.885 | 0.98354 | 1.96176 |
| 128 | B | −67.9426 to +64.7531 | 37.09526 | 6981.769 | 4937.159 | 9839.853 | 4.94443 | 9.85429 |
| 256 | A | −11.7237 to +13.4786 | 7.05725 | 1330.937 | 983.748 | 1966.497 | 0.98519 | 1.96939 |
| 256 | B | −68.0200 to +64.8257 | 37.13721 | 6998.615 | 4943.275 | 9885.618 | 4.95054 | 9.90017 |

All n horizontal and n − 2 resolved vertical face pairs opposed. The two unresolved y positions join symmetric cells. Pressure contributions opposed at n − 2 centers. Two centers were unresolved on each grid. The curl had no unresolved signs. At n = 128 the reinforcing loops start at phases 20 and 105, and at n = 256 at 84 and 169. Circulation extrema equal h² times the corresponding curl extrema. The point prediction uses R320 point values only. For each gap subtract predictions at the same face or loop before forming RMS and divide by the measured RMS for that component.

| n | Part | Curl range (10⁻⁶ s⁻²) | Positive / negative | Acceleration gap (%) | Curl gap (%) |
|---:|:---|:---|---:|---:|---:|
| 64 | A | −580.933 to +344.551 | 44 / 20 | 1.4433 | 2.0321 |
| 64 | B | −1729.859 to +3042.380 | 20 / 44 | 1.4389 | 2.0286 |
| 128 | A | −148.173 to +87.452 | 86 / 42 | 0.3593 | 0.5040 |
| 128 | B | −440.306 to +778.987 | 44 / 84 | 0.3582 | 0.5031 |
| 256 | A | −37.188 to +21.968 | 170 / 86 | 0.0897 | 0.1257 |
| 256 | B | −110.460 to +195.903 | 84 / 172 | 0.0895 | 0.1255 |

## Numerical checks

R332's saved density and specific energy increments, full pressure and tangent approximation matched the new readings exactly. The 56- and 72-digit H readings agreed within 1.23 × 10⁻¹⁸ Pa. Midpoint energy residuals stayed below 3.25 × 10⁻²⁸ J/kg, and the centered and analytic slopes agreed within 1.43 × 10⁻²⁴ relative. The largest absolute discrepancy with a native HEOS differential at the solved location was 6.896 µPa or less. HEOS density and energy inversions checked both the half and full segments. The maximum errors were under 3.28 × 10⁻⁶ Pa for the integrals, 1.70 × 10⁻⁴ Pa for the endpoint pressures and 2.43 × 10⁻¹¹ K for temperatures. The measured errors use only decimal pressures.

At working precision the force loops and both net forces were zero. The recentered circulation differed from the direct sum by at most 8.18 × 10⁻⁵⁸ m²/s². Net kinetic work per depth was below 7.82 × 10⁻⁵⁶ W/m. A pressure offset changed the fields by at most 2.56 × 10⁻⁴⁷ in SI. The largest addition discrepancy was 2.048 × 10⁻⁵¹ in SI and the mean square residual was at most 3 × 10⁻⁴⁸ in squared SI units. Measuring the summed pressure directly recovered all R332 added fields exactly. The two sets of point predictions summed to the R332 predictions within 1.26 × 10⁻⁵⁰ in SI.

| Maximum discrepancy | Force (N/m³) | Acceleration (m/s²) | Circulation rate (m²/s²) | Curl (s⁻²) |
|:---|---:|---:|---:|---:|
| Extended precision R294 square vs phase calculation | 1.27 × 10⁻¹⁴ | 1.26 × 10⁻¹⁷ | 1.07 × 10⁻²¹ | 3.17 × 10⁻¹⁵ |
| Change from higher precision pressure | 1.54 × 10⁻¹⁶ | 1.54 × 10⁻¹⁹ | 6.72 × 10⁻³⁰ | 1.23 × 10⁻²³ |

## Recorded run

The [record](resources.txt) covers the one R330, R331 and R332 replay each and one R333 measurement. All nine prior data and figure files matched byte for byte. R333 exited zero in 151.72 s at 156744 KiB peak resident memory. The archived CSV and JSON matched the measured outputs. After checking label legibility we rendered the final plot twice with identical bytes. All 111 targeted tests passed, comprising 91 from the prerequisite replay, 13 new preflight tests and seven new archive checks. We did not repeat the numerical measurement or run the full historical suite.
