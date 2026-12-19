# Reproduce the independent derivative check

[Scientific R331](../WATER_DERIVATIVES.md) is request R354. [Plan](PLAN.md) · [Derivative calculation](../../../physics_first/water_derivatives.py) · [Driver](../../../physics_first/water_derivatives_check.py) · [Preflight](../../../tests/test_water_derivatives.py) · [Archive tests](../../../tests/test_water_derivatives_archive.py) · [Plot](../../../physics_first/plot_water_derivatives.py) · [Exit codes, times, memory and checksums](resources.txt)

## Commands

Use PC/WSL2 daisy's water interpreter, Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. The plots use system Python 3.14.4 with Matplotlib 3.10.7. Use disk scratch because /tmp is nearly full. Binary64 outputs and PNG bytes may depend on the environment.

First verify the [R330 record](../r330/resources.txt). We checked the seven published digests, the earlier preflight refusal, recorded exits and the input chain through R329. The R330 diagnostic must exit zero and reproduce the original two negative violations. Its archived CSV, JSON and plot must match. Do not run the full R329 driver. These commands start in the repository root and include the single R330 replay.

```bash
set -eu
dir=$(mktemp -d "$PWD/.r331.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
water_pressure_step() {
    stage=$1
    shift
    /usr/bin/time -v -o "$dir/$stage.time" timeout 420 "$@" >"$dir/$stage.log" 2>&1
}
ev=docs/physics-first
for n in r330 r331; do
    grep -E '^[0-9a-f]{64}  ' "$ev/$n/resources.txt" | sha256sum -c -
done
water_pressure_step inputs "$wp" -c 'from physics_first.water_derivatives_check import inputs; inputs()'
water_pressure_step r329_preflight "$wp" -m unittest -v tests.test_water_midpoint.MidpointTests
water_pressure_step r330_preflight "$wp" -m unittest -v tests.test_water_repacking
water_pressure_step r330_diagnostic "$wp" -m physics_first.water_repacking_check "$dir/r330"
for name in controls.json phases.csv; do cmp "$ev/r330/$name" "$dir/r330/$name"; done
water_pressure_step r330_archive "$wp" -m unittest -v tests.test_water_repacking_archive
water_pressure_step r330_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_repacking "$dir/r330" "$dir/r330.png"
cmp "$ev/r330/pressure.png" "$dir/r330.png"
echo 'verified 0' >"$dir/replay.exit"
water_pressure_step r331_preflight "$wp" -m unittest -v tests.test_water_derivatives
water_pressure_step r331_driver "$wp" -m physics_first.water_derivatives_check "$dir/r331"
for name in controls.json phases.csv; do cmp "$ev/r331/$name" "$dir/r331/$name"; done
water_pressure_step r331_archive "$wp" -m unittest -v tests.test_water_derivatives_archive
water_pressure_step r331_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_derivatives "$dir/r331" "$dir/r331.png"
cmp "$ev/r331/pressure.png" "$dir/r331.png"
echo 'verified 0' >"$dir/r331.exit"
```

The run recorded here used foreground commands. The replay of R330 took 22.94 s for the diagnostic and reproduced all three files. The corrected R331 driver took 42.58 s and exited zero. We compared the published copies of the two new data files against the measured outputs and generated the final plot twice with identical bytes. We did not repeat the corrected R331 numerical driver. The 18 R329, 12 R330, six R330 archive, 13 R331 and six R331 archive tests all passed.

## Reflection check during development

The [first R331 driver](first-driver.txt) exited 1 after 42.31 s at a whole-row bitwise comparison before writing output or reaching the pressure decision. No task process or result directory remained. That exception did not record a field or phase. We retained the traceback, original source digests and offending lines. The comparison incorrectly required the errors against **different unrounded decimal references** to have identical bits.

The R325 raw means at 31 reflected pairs differ in the last decimal places. The maximum differences are 5 × 10⁻⁵³ kg/m³ and 5 × 10⁻⁴⁹ J/m³. Centered differences involve repeated subtraction. At phases 38 and 90, the unrounded decimal midpoint pressures differ by 2.72923 × 10⁻²³ Pa. Subtracting them from the very same saved R330 production reading (−44.77406128856819 Pa) gives binary64 residuals of 5.29926623806515 × 10⁻⁹ and 5.299266238065177 × 10⁻⁹ Pa. This reproduces the checker error independently of the new derivatives.

We added that regression and tests rejecting a one-bit error in either a pressure or a residual. For each phase the checker now subtracts **that phase's** decimal reference from the opposite phase's pressure and requires bitwise agreement with the stored residual. It checks both directions. The two readings, all coefficients, exact-input errors, budgets and repacking changes must still match bit for bit. The unrounded reference differences must meet the R329 reflection tolerance of 10⁻¹⁸ Pa. The largest was 5.795 × 10⁻²³ Pa or less. The archive preserves the unequal residuals for 15 direct and 13 repacked pairs. Applying the original whole-row check to this archive first rejects phases 1 and 127. Only those two residual columns differ anywhere under reflection. All 128 comparisons use their own values. The fixed plan, pressure limits and calculation were unchanged.

## Reading and checking the archive

Join [phases.csv](phases.csv) to the [R330 trace](../r330/phases.csv) by phase. Read the binary64 values as floats before converting to rationals or exact decimals. In R331, `original_change` and `change` are production and offline repacked minus direct pressures in Pa. The value `unrounded` records the decimal midpoint on unrounded increments. The following fields use prefixes `direct_` and `packed_`.

| Field | Meaning |
|:---|:---|
| dtemp, pressure | Offline temperature and pressure increments in K and Pa |
| decimal, error, raw_error | Ideal decimal midpoint on these binary inputs, then offline minus that reference and offline minus the unrounded reference, all in Pa |
| location, series, coefficients, arithmetic | Signed terms of error in Pa, in that order |
| pr_t, pt, er_t, cv | Four binary64 derivatives in [SI units](../WATER_DERIVATIVES.md#one-change-to-the-calculation) |
| Derivative suffixes _error and _original_error | Rounded analytic or original HEOS value minus the decimal analytic value at the very same location |
| native_error | HEOS contraction in density and specific energy minus the offline pressure, in Pa |

Compute differences before rounding for storage. Starting with the decimal pressure on exact binary inputs, move the tangent to the actual solver location. Replace centered differences by analytic derivatives, round those to binary64, then perform the final arithmetic in binary64. These four changes sum to the signed error. After serialization their largest sum residual was 2.65 × 10⁻²³ Pa or less. Archive tests reconstruct the pressure and final rounding term using exact rational arithmetic, the coefficient term from the stored derivative errors, both single-input paths in both orders, extrema including ties, and the reflection checks.

[Controls](controls.json) cover 84 distinct binary midpoint locations and both ambient representations. The analytic and centered calculations agreed within 1.43 × 10⁻²⁴ relative on all six slopes. The largest difference in pressure between them at fixed location was 1.22 × 10⁻¹⁸ Pa or less. The two analytic precisions agreed within 5.00 × 10⁻⁴⁶ Pa. After rounding, all four coefficients were within half a binary64 spacing of their series values. The native derivative contraction came closest to its limit on the repacked inputs at 62 and 66, with a discrepancy of −8.10612 µPa against 10 µPa.

Re-inverting the means recovered R325 pressures within 1.25 × 10⁻³² Pa, with specific energy residual below 8.08 × 10⁻²⁶ J/kg. The eight-node integral, endpoint pressure and temperature agreed with full inversion within 3.28 × 10⁻⁶ Pa, 1.28 × 10⁻⁴ Pa and 1.82 × 10⁻¹¹ K. These are checks of the full pressure reference. They do not bound the error from replacing the integral by a midpoint reading.
