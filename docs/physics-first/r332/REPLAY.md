# Reproducing the midpoint force comparison

[Report](../WATER_MIDPOINT_FORCE.md) · [Plan](PLAN.md) · [Driver](../../../physics_first/water_midpoint_force_check.py) · [Preflight](../../../tests/test_water_midpoint_force.py) · [Independent archive checks](../../../tests/test_water_midpoint_force_archive.py) · [Plot](../../../physics_first/plot_water_midpoint_force.py) · [Timing, exits and digests](resources.txt)

## Run in order

Use the [R331 environment and commands](../r331/REPLAY.md#commands) from the repository root. Execute that block **once**, including R330. Require all exits and file comparisons to succeed. Both `replay.exit` and `r331.exit` must read `verified 0`. This reproduces the original production failures and checks the separate offline reference. Do not run the R329 full driver. Keep the same shell, disk scratch directory and limits for the following commands.

```bash
test "$(cat "$dir/replay.exit")" = 'verified 0'
test "$(cat "$dir/r331.exit")" = 'verified 0'
grep -F 'Violations [(62, -1.2390082702040672e-05), (66, -1.2390082702040672e-05)]' "$dir/r330_diagnostic.log"
grep -E '^[0-9a-f]{64}  ' "$ev/r332/resources.txt" | sha256sum -c -
water_pressure_step r332_preflight "$wp" -m unittest -v tests.test_water_midpoint_force
water_pressure_step r332_driver "$wp" -u -m physics_first.water_midpoint_force_check "$dir/r332"
for name in controls.json phases.csv; do cmp "$ev/r332/$name" "$dir/r332/$name"; done
water_pressure_step r332_archive "$wp" -m unittest -v tests.test_water_midpoint_force_archive
water_pressure_step r332_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_midpoint_force "$dir/r332" "$dir/r332.png"
cmp "$ev/r332/pressure.png" "$dir/r332.png"
water_pressure_step r328_tests "$wp" -m unittest -v tests.test_water_force
echo 'verified 0' >"$dir/r332.exit"
```

The driver refuses an existing output directory. It appends signed rows and writes a summary after each completed grid. If a command fails, retain the logs and any partial output, check the exit, resources and process state and stop. A partial table cannot stand in for a successful exit. No numerical command uses more than one thread, 1,536 MiB of address space or 420 seconds. The water interpreter on daisy is Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Plotting uses system Python 3.14.4 with Matplotlib 3.10.7. Binary readings, extended precision checks and figure bytes may vary on other systems.

## How to read the signed data

Join [phases.csv](phases.csv) to [R325](../r325/phases.csv) on n and phase k. Each k occurs n times on the square. The fields use SI units.

| Column | Meaning |
|:---|:---|
| dr, de | Unrounded changes in density (kg/m³) and specific energy (J/kg) |
| full, added, midpoint | Prefixes for full inversion, midpoint minus full, and the decimal midpoint |
| pressure | Pressure relative to ambient, or the added difference, in Pa |
| force_x, force_y | Force per volume on the positive faces at k + ½ and k + 1, in N/m³ |
| accel_x, accel_y | Force divided by the matching face density, in m/s² |
| force_loop | Counterclockwise force integral around the four centers, in Pa |
| circulation, curl | Acceleration integral about k + 1½ in m²/s² and its quotient by h² in s⁻² |
| limit, added_gap, midpoint_gap | Leading term and signed measured fields minus that term at the same positions |
| offline_direct, offline_packed | Binary64 check pressures represented as decimals, in Pa |
| conversion, backend, repacking | Pressure changes in Pa due to rounding increments, evaluating the offline formula on them, and switching from direct to repacked inputs |

The three changes in the last row take the unrounded midpoint pressure to the repacked offline pressure in order. In [controls.json](controls.json), `precision.implementation` is the direct offline pressure minus the decimal one propagated through the mechanical operators. The corresponding packed comparison is `packed_implementation`. The pressure checks include both routes against their own decimal input as well as the original unrounded calculation. The sensitivity helper in R329 takes a binary pressure under the historical name `production`. R332 supplies only the offline direct reading there. No production reading enters the forces.

The archive tests reconstruct the four directed edges directly from R325 densities and the three pressure columns. They also check phase keys, signed sums, cross terms, reversals, RMS, extrema, orders, the endpoint bound and the 1% decision. The R328 checks use the original staggered operators on the full square, a recentered loop and an independent Fourier integration with a shifted datum. [Details](../r328/REPLAY.md#independent-checks)

## Measured pressure and force

Each range gives signed extrema across one copy of the phases. Force and acceleration extrema have equal magnitudes on opposite faces to the precision shown. Horizontal and vertical RMS values are combined in quadrature. The [controls](controls.json) also give separate orders, sign counts and extremum indices on the two face lattices, the loop and the cell centers.

| n | Field | Pressure range (Pa) | Pressure RMS (Pa) | Force RMS (N/m³) | Force order | Peak Fₓ (N/m³) | Peak Fᵧ (N/m³) | Peak aₓ (m/s²) | Peak aᵧ (m/s²) |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | full | -187.60859 to -0.21622 | 114.96663 | 18520.448 | — | 11863.509 | 23658.518 | 11.88133 | 23.69438 |
| 64 | added | -54.23275 to 52.80407 | 29.91831 | 5601.762 | — | 3923.132 | 7787.480 | 3.92893 | 7.79892 |
| 64 | midpoint | -187.60859 to 52.58785 | 119.03799 | 19221.550 | — | 15198.206 | 30120.985 | 15.23033 | 30.18417 |
| 128 | full | -47.00501 to -0.01354 | 28.79617 | 4663.517 | 1.9896 | 2985.688 | 5962.712 | 2.99019 | 5.97174 |
| 128 | added | -54.47956 to 53.04225 | 30.05388 | 5655.921 | -0.0139 | 3955.065 | 7882.004 | 3.96089 | 7.89365 |
| 128 | midpoint | -54.49401 to 53.02871 | 41.79632 | 7243.835 | 1.4079 | 6631.183 | 13248.050 | 6.64534 | 13.27625 |
| 256 | full | -11.75996 to -0.00085 | 7.20246 | 1167.976 | 1.9974 | 747.391 | 1494.021 | 0.74852 | 1.49627 |
| 256 | added | -54.54143 to 53.10194 | 30.08785 | 5669.563 | -0.0035 | 3959.595 | 7919.122 | 3.96543 | 7.93078 |
| 256 | midpoint | -54.54233 to 53.10110 | 30.99642 | 5761.052 | 0.3304 | 4534.829 | 9068.950 | 4.54456 | 9.08838 |

## Numerical sensitivity

Values are in µPa. Each is the signed value with the greatest magnitude across that grid. Direct means round the increments once. Packed means round the absolute states and references before subtraction. The two error columns for each route compare against the decimal formula using that route's exact binary increments and then against the decimal formula using unrounded increments. The native comparison checks the independent HEOS density and specific energy derivatives at the same binary location against the offline reading, taking the larger magnitude across both routes.

| n | Packed − direct | Worst phases | Direct, own | Direct, raw | Packed, own | Packed, raw | Native minus offline |
|---:|---:|:---|---:|---:|---:|---:|---:|
| 64 | -0.228523 | 6, 58 | +0.225741 | +0.225733 | +0.227465 | -0.412907 | +3.121211 |
| 128 | -0.240630 | 0 | +0.227732 | +0.227738 | +0.227295 | -0.461867 | -8.106115 |
| 256 | -0.243424 | 28, 228 | +0.227343 | +0.227384 | +0.228813 | -0.440630 | +7.577240 |

The 56- and 72-digit midpoint readings agreed within 1.23 × 10⁻¹⁸ Pa. Direct increment conversion changed pressure by less than 1.27 × 10⁻¹⁰ Pa. The analytic and centered slopes agreed within 1.43 × 10⁻²⁴ relative. Re-inversion gave the R325 pressure to 1.33 × 10⁻³² Pa or better with energy residual below 8.08 × 10⁻²⁶ J/kg. The largest absolute path, endpoint pressure and temperature discrepancies were below 3.28 × 10⁻⁶ Pa, 1.54 × 10⁻⁴ Pa and 2.10 × 10⁻¹¹ K. The separate point state check agreed with the R320 pressures within 6.36 µPa.

| Maximum discrepancy over all grids | Force (N/m³) | Acceleration (m/s²) | Circulation rate (m²/s²) | Curl (s⁻²) |
|:---|---:|---:|---:|---:|
| Full R294 square vs phase calculation | 8.44 × 10⁻¹⁵ | 8.46 × 10⁻¹⁸ | 4.91 × 10⁻²¹ | 2.44 × 10⁻¹⁵ |
| Fourier means and shifted full inversion | 8.03 × 10⁻¹² | 8.05 × 10⁻¹⁵ | 7.92 × 10⁻²⁴ | 9.58 × 10⁻¹⁸ |

The R328 mechanical fields and six R329 coarse acceleration RMS values matched exactly. The largest pressure force loop magnitude was 6.25 × 10⁻⁵⁵ Pa. The recentered loop and direct acceleration integral agreed within 2.09 × 10⁻⁵⁷ m²/s². Both net forces vanished at working precision and the net power per depth stayed below 3.11 × 10⁻⁵⁵ W/m. Pressure offsets changed no mechanical field by more than 2.56 × 10⁻⁴⁷ in SI. The largest mean square residual after including the cross term was 6.3 × 10⁻⁴⁸ in squared SI units.

## Recorded run

The [record](resources.txt) covers the prerequisite checks, one R330 replay, one R331 replay, one R332 measurement and the archive checks. R330 and R331 each reproduced both data files and the plot byte for byte. All 91 targeted tests passed, comprising 21 for R328, 18 for R329, 18 for R330, 19 for R331 and 15 for R332. The R332 driver exited zero in 173.05 s. Both archived files matched the measured outputs and two plot generations matched byte for byte. We did not repeat the numerical measurement or run the full historical suite.
