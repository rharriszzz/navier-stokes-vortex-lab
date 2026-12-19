# Reproduce the 128² pressure diagnosis

[Scientific R330](../WATER_REPACKING.md) is request R353. [Plan](PLAN.md) · [Diagnostic](../../../physics_first/water_repacking_check.py) · [Arithmetic](../../../physics_first/water_repacking.py) · [Tests](../../../tests/test_water_repacking.py) · [Archive checks](../../../tests/test_water_repacking_archive.py) · [Plot](../../../physics_first/plot_water_repacking.py) · [Timings and console](resources.txt)

A successful diagnostic **requires** the [R329 failure](../r329/failure.txt). The diagnostic exits zero for a reproduced discrepancy with all independent checks passing. R329 itself remains stopped with exit 1. Do not use the R329 full driver or its unfinished archive as a prerequisite.

## Before the diagnostic

On PC/WSL2 daisy we verified the [R329 plan and inputs](../r329/PLAN.md), SHA-256 bindings, two preflight transcripts and recorded exits against the local measurement records. The first preflight, corrected preflight and driver exited 1, 0 and 1. The earlier replay recorded 480 tests and 71 successful comparisons. We compared the 59 saved R308–R324 replay outputs and the 12 R325–R328 outputs again, using the uncompressed R324 water JSON. Each R325–R328 record read `verified 0`. These were checks of existing evidence. No earlier wave driver was relaunched. The [published record](../r329/resources.txt) and bound files are sufficient to run this diagnostic without the local scratch directory.

The R329 preflight passed all 18 tests. The [first R330 preflight](preflight.txt) had an invalid manufactured input. For dr = −0.25 kg/m³ and de = −5 J/kg, HEOS reported two phases at the tangent midpoint (998.0821504679284 kg/m³, 293.14541462695234 K). The liquid check correctly refused it. This happened before the diagnostic launch. No output directory, running service or worker remained. Keep that pair as a rejection test and use +0.25 kg/m³ for the positive liquid control. All 12 corrected tests passed. No wave inputs or limits changed.

## Commands

From the repository root, use the R329 water environment, Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Use disk scratch on daisy because /tmp is nearly full. The plot uses system Python 3.14.4 and Matplotlib 3.10.7. Binary64 details and image bytes can depend on the environment. If the maximum differs, preserve the discrepancy and stop. The measured diagnostic ran in a transient user service with a separate success record. The equivalent foreground commands below also check the archive and compare the output bytes.

```bash
set -eu
ev=docs/physics-first/r330
dir=$(mktemp -d "$PWD/.r330.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
/usr/bin/time -v -o "$dir/preflight.txt" timeout 420 "$wp" -m unittest -v tests.test_water_midpoint.MidpointTests
/usr/bin/time -v -o "$dir/tests.txt" timeout 420 "$wp" -m unittest -v tests.test_water_repacking
/usr/bin/time -v -o "$dir/diagnostic.txt" timeout 420 "$wp" -m physics_first.water_repacking_check "$dir/r330"
for name in controls.json phases.csv; do cmp "$ev/$name" "$dir/r330/$name"; done
/usr/bin/time -v -o "$dir/archive.txt" timeout 420 "$wp" -m unittest -v tests.test_water_repacking_archive
/usr/bin/time -v -o "$dir/plot.txt" timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_repacking "$dir/r330" "$dir/pressure.png"
cmp "$ev/pressure.png" "$dir/pressure.png"
```

## Reading the trace

Use [phases.csv](phases.csv) with [controls.json](controls.json). A phase k represents all (i,j) with (i + 2j) mod 128 = k. The density R and energy J are the [R325 means](../r325/phases.csv) in columns rho and I. The [R329 construction](../r329/REPLAY.md#what-the-check-compares) uses the same physical reference, with the decimal values for input preparation and HEOS values for the solver tangent. The CSV stores the shortest round-trip text for the binary64 values. Read as floats before converting exactly to decimals or rational numbers. Pressure differences are computed before formatting.

| Column or prefix | Meaning |
|:---|:---|
| change, failed | Repacked pressure minus direct in Pa, then 1 if the absolute value is at least 10⁻⁵ Pa |
| direct_, packed_ | Two traces of the same [R293 formula](../LIQUID_IMEX.md#recovering-a-small-pressure-change) |
| dr, de, rho_mid, temp_mid | Increments in kg/m³ and J/kg, actual solver midpoint in kg/m³ and K |
| pr_t, pt, er_t, cv | Pressure and specific internal energy derivatives with respect to density at fixed T and T at fixed density, in SI units |
| native_pr_e, native_pe | HEOS pressure derivatives with respect to density at fixed e and specific energy at fixed density |
| dtemp, pressure | Solver temperature increment in K and pressure increment in Pa |
| unrounded, direct_decimal, packed_decimal | Decimal midpoint pressures on original increments and on each exact binary input, saved in Pa |
| direct_error, packed_error | Each binary result minus its corresponding decimal midpoint, in Pa |
| native_change | Repacked minus direct from the two native pressure derivatives, in Pa |
| density, energy, smooth, location, evaluation, arithmetic | First signed decomposition below, in Pa |
| swap_ | Alternative decomposition substituting raw derivative values, in Pa |

The two exchanges at each affected phase in controls.json change only the indicated input from direct to repacked. For a quick replay of the raw pair in the same environment, pass arrays of the saved dr and de to `Liquid().thermo` as in the [single-state check](../../../physics_first/water_repacking.py). The archive tests independently reconstruct both inputs from rational R, J, ρ₀ and e₀, both tangent midpoints and the two arithmetic paths. They calculate the exact position within the last density interval, both sign budgets and final arithmetic error without HEOS calls.

## Independent checks

Let d and p mark the direct and repacked routes, x = (dr,de), and Δ mean p minus d. Write the pressure differential as the row vector (p_ρ − p_T e_ρ/cᵥ, p_T/cᵥ). Here both density derivatives on the right hold temperature fixed. Compute three versions at each x.

* C uses the decimal reference and decimal tangent midpoint.
* G uses the same decimal derivatives at the actual binary64 coordinates passed to HEOS.
* H transforms the four returned HEOS binary64 derivatives using decimal arithmetic.

For P returned by the original binary64 solver the first budget is

```text
ΔP = C_d[0] Δdr + C_d[1] Δde + (C_p − C_d) x_p
   + Δ[(G − C)x] + Δ[(H − G)x] + Δ[P − Hx].
```

The location term includes the ambient representation as well as the midpoint arithmetic. The evaluation term compares derivatives at the same coordinates, including any internal conversions by the library. The second budget starts with H_d Δx. At x_p it replaces p_ρ, p_T, e_ρ and cᵥ one at a time. Finish with Δ[P − Hx]. The maximum residuals across the grid were 3.93 × 10⁻⁵⁰ Pa or smaller in working precision. The serialized budgets close within 10⁻¹⁸ Pa.

For the 65 distinct means, 56-digit centered differences at 10⁻¹⁰ and 72-digit differences at 10⁻¹² agreed within 1.23 × 10⁻¹⁸ Pa. Independent Helmholtz series at ambient, phases 0, 16, 32, 64 and the affected state agreed within 1.38 × 10⁻²⁴ relative. Inversion recovered the saved full pressures and left less than 8.08 × 10⁻²⁶ J/kg energy residual. Symmetry was checked before using the same decimal result on each reflected state. All 128 phases were evaluated independently in binary64.

On both routes, native derivatives agreed with decimal values at the actual coordinates within 1.02 × 10⁻¹¹ relative. Native pressure differences agreed with the binary changes within 6.99 × 10⁻¹⁰ Pa. The eight-node integral and endpoint pressure agreed with full inversion within 3.28 × 10⁻⁶ Pa and 1.28 × 10⁻⁴ Pa respectively. The endpoint temperature agreed within 1.82 × 10⁻¹¹ K. The integral checks the full inversion. It does not measure the midpoint approximation error. All evaluations use the same water model. These tests distinguish arithmetic effects, without independent experimental validation of the model.
