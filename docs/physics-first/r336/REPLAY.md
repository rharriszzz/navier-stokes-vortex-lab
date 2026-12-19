# Reproduce the water pressure rates from neighboring cells

[Report](../WATER_COVARIANCE_RATE.md) · [Fixed plan](PLAN.md) · [Derivative](../../../physics_first/water_covariance_rate.py) · [Driver](../../../physics_first/water_covariance_rate_check.py) · [Preflight](../../../tests/test_water_covariance_rate.py) · [Archive tests](../../../tests/test_water_covariance_rate_archive.py) · [Plot](../../../physics_first/plot_water_covariance_rate.py) · [Timings and digests](resources.txt)

## Run in order

Start at the repository root. Follow the [R335 replay](../r335/REPLAY.md#run-in-order) once, including R330 through R334. Keep the full R329 driver stopped. Require 157 passing tests, six successful completion records, the same two signed violations and 18 byte matches. Continue in the same shell and disk scratch directory. The water interpreter on daisy used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Figures used Python 3.14.4 and Matplotlib 3.10.7+dfsg1. Binary results and figure bytes can depend on the platform.

Keep one numerical thread, 1,536 MiB address space and 420 s per command. Each grid is a separate foreground command, in sequence. Use the function defined in the [R331 block](../r331/REPLAY.md#commands). It runs each command through GNU time and timeout, saving a log and timing record under the stage name.

```bash
for stage in replay r331 r332 r333 r334 r335; do test "$(cat "$dir/$stage.exit")" = 'verified 0'; done
grep -Fx 'Violations [(62, -1.2390082702040672e-05), (66, -1.2390082702040672e-05)]' "$dir/r330_diagnostic.log"
test "$(awk '/^Ran /{count+=$2}END{print count}' "$dir"/r32*.log "$dir"/r33[0-5]*.log)" = 157
grep -E '^[0-9a-f]{64}  ' "$ev/r336/resources.txt" | sha256sum -c -
water_pressure_step r336_preflight "$wp" -m unittest -v tests.test_water_covariance_rate
for n in 64 128 256; do
    water_pressure_step "r336_$n" "$wp" -u -m physics_first.water_covariance_rate_check "$dir/r336" "$n"
done
for name in controls.json phases.csv; do cmp "$ev/r336/$name" "$dir/r336/$name"; done
water_pressure_step r336_archive "$wp" -m unittest -v tests.test_water_covariance_rate_archive
water_pressure_step r336_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_covariance_rate "$dir/r336" "$dir/r336.png"
cmp "$ev/r336/pressure.png" "$dir/r336.png"
echo 'verified 0' >"$dir/r336.exit"
```

The first command refuses an existing output directory. The later grids require the earlier grid list and matching profile digest. Each creates its own start marker before measurement. Only the last grid produces a decision. Stop at a failed prerequisite, changed or missing production failure, failed independent check, unresolved contradiction or resource limit. Preserve partial outputs, process state, timings and logs.

## Reading the signed profiles

Join [phases.csv](phases.csv) with the [R325 means and exact rates](../r325/phases.csv), [R326 centered rates](../r326/phases.csv) and [R335 Hessian](../r335/phases.csv) by n and phase k. Each phase occurs n times on the n² grid. A horizontal step adds one and a vertical step adds two modulo n. Read the decimal columns before conversion to binary64.

The columns rrr, rrj, rjj and jjj are third derivatives of liquid pressure with respect to mean density R (kg/m³) and shifted internal energy per volume J (J/m³). Their units are Pa divided by the product of the three input units. The remaining measurements are pressure rates in Pa/s.

| Column pattern | Meaning |
|:---|:---|
| exact, centered, transport | Exact boundary rates, centered volume rates, centered minus exact rates |
| full | F from the pressure of a uniform cell |
| hessian, gradient | L from the changing central Hessian and M from the changing neighbor gradients |
| x, y suffixes | Separate spatial terms of L and M, each using the complete transport rate |
| estimate, adjusted | L + M and F + L + M |
| secant | Independent symmetric difference of the corresponding pressure readings. For transport use the centered secant minus the exact secant |
| leading, gap | Independent leading prediction and measured minus predicted rate |

The [controls](controls.json) contain maximum discrepancies, signed budgets, cross terms, extrema and locations, orders and the decision. The archive tests expand the two contractions from neighbor differences with weights 1/96 and 1/48. They use only the standard library. They check the joins, all signed budgets, secants, prediction gaps, signs, orders and decision independently of the driver. Recomputing the underlying thermodynamic derivatives requires the water interpreter.

## Rates and refinement

All rates are in Pa/s. The two extrema give signed rates and their phase indices. Signs count positive, negative and unresolved phases using the 10⁻⁵ Pa/s floor. Each order is log₂ of the preceding RMS divided by the current RMS, provided both are resolved.

### Exact motion

| n | Term | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
|---:|:---|---:|---:|---:|---:|---:|---:|:---|
| 64 | F | −1488.444 | 24 | 1488.444 | 40 | 1041.002 | — | 31 / 31 / 2 |
| 64 | L | −20.82739 | 16 | 20.82739 | 48 | 11.65191 | — | 31 / 31 / 2 |
| 64 | M | −1480.057 | 40 | 1480.057 | 24 | 1029.93 | — | 31 / 31 / 2 |
| 64 | L + M | −1472.315 | 40 | 1472.315 | 24 | 1029.783 | — | 31 / 31 / 2 |
| 64 | S | −16.12917 | 24 | 16.12917 | 40 | 11.22089 | — | 31 / 31 / 2 |
| 128 | F | −373.284 | 48 | 373.284 | 80 | 261.055 | 1.995547 | 63 / 63 / 2 |
| 128 | L | −5.273434 | 32 | 5.273434 | 96 | 2.950273 | 1.981646 | 63 / 63 / 2 |
| 128 | M | −374.2305 | 80 | 374.2305 | 48 | 260.3867 | 1.983819 | 63 / 63 / 2 |
| 128 | L + M | −372.269 | 80 | 372.269 | 48 | 260.3491 | 1.983821 | 63 / 63 / 2 |
| 128 | S | −1.015353 | 49 | 1.015353 | 79 | 0.7060485 | 3.990276 | 63 / 63 / 2 |
| 256 | F | −93.41483 | 97 | 93.41483 | 159 | 65.31412 | 1.998887 | 127 / 127 / 2 |
| 256 | L | −1.323664 | 65 | 1.323664 | 191 | 0.739917 | 1.995413 | 127 / 127 / 2 |
| 256 | M | −93.82292 | 160 | 93.82292 | 96 | 65.27939 | 1.995957 | 127 / 127 / 2 |
| 256 | L + M | −93.3512 | 159 | 93.3512 | 97 | 65.26993 | 1.995957 | 127 / 127 / 2 |
| 256 | S | −0.06363964 | 97 | 0.06363964 | 159 | 0.04420245 | 3.997569 | 127 / 127 / 2 |

### Transport error

| n | Term | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
|---:|:---|---:|---:|---:|---:|---:|---:|:---|
| 64 | F | −4412.203 | 24 | 4412.203 | 40 | 3081.282 | — | 31 / 31 / 2 |
| 64 | L | −0.0834438 | 48 | 0.0834438 | 16 | 0.04674536 | — | 31 / 31 / 2 |
| 64 | M | −5.929322 | 24 | 5.929322 | 40 | 4.131136 | — | 31 / 31 / 2 |
| 64 | L + M | −5.896942 | 24 | 5.896942 | 40 | 4.13119 | — | 31 / 31 / 2 |
| 64 | S | −4418.1 | 24 | 4418.1 | 40 | 3085.41 | — | 31 / 31 / 2 |
| 128 | F | −1117.983 | 48 | 1117.983 | 80 | 780.5598 | 1.98095 | 63 / 63 / 2 |
| 128 | L | −0.005303822 | 95 | 0.005303822 | 33 | 0.002962653 | 3.979861 | 59 / 59 / 10 |
| 128 | M | −0.3756318 | 49 | 0.3756318 | 79 | 0.2614309 | 3.982037 | 63 / 63 / 2 |
| 128 | L + M | −0.3738643 | 49 | 0.3738643 | 79 | 0.2614357 | 3.982029 | 63 / 63 / 2 |
| 128 | S | −1118.356 | 48 | 1118.356 | 80 | 780.821 | 1.982398 | 63 / 63 / 2 |
| 256 | F | −280.461 | 97 | 280.461 | 159 | 195.7843 | 1.995244 | 127 / 127 / 2 |
| 256 | L | −0.0003326496 | 190 | 0.0003326496 | 66 | 0.0001858129 | 3.994967 | 102 / 102 / 52 |
| 256 | M | −0.0235688 | 97 | 0.0235688 | 159 | 0.01639035 | 3.995511 | 127 / 127 / 2 |
| 256 | L + M | −0.02344904 | 97 | 0.02344904 | 159 | 0.01639067 | 3.995509 | 127 / 127 / 2 |
| 256 | S | −280.4845 | 97 | 280.4845 | 159 | 195.8007 | 1.995606 | 127 / 127 / 2 |

### Centered total

| n | Term | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
|---:|:---|---:|---:|---:|---:|---:|---:|:---|
| 64 | F | −5900.647 | 24 | 5900.647 | 40 | 4122.278 | — | 31 / 31 / 2 |
| 64 | L | −20.74395 | 16 | 20.74395 | 48 | 11.60517 | — | 31 / 31 / 2 |
| 64 | M | −1474.128 | 40 | 1474.128 | 24 | 1025.802 | — | 31 / 31 / 2 |
| 64 | L + M | −1466.418 | 40 | 1466.418 | 24 | 1025.655 | — | 31 / 31 / 2 |
| 64 | S | −4434.229 | 24 | 4434.229 | 40 | 3096.628 | — | 31 / 31 / 2 |
| 128 | F | −1491.267 | 48 | 1491.267 | 80 | 1041.613 | 1.984622 | 63 / 63 / 2 |
| 128 | L | −5.268146 | 32 | 5.268146 | 96 | 2.947311 | 1.977297 | 63 / 63 / 2 |
| 128 | M | −373.8553 | 80 | 373.8553 | 48 | 260.1255 | 1.979473 | 63 / 63 / 2 |
| 128 | L + M | −371.8958 | 80 | 371.8958 | 48 | 260.0879 | 1.979474 | 63 / 63 / 2 |
| 128 | S | −1119.371 | 48 | 1119.371 | 80 | 781.5269 | 1.986331 | 63 / 63 / 2 |
| 256 | F | −373.8759 | 97 | 373.8759 | 159 | 261.098 | 1.996156 | 127 / 127 / 2 |
| 256 | L | −1.323332 | 65 | 1.323332 | 191 | 0.7397312 | 1.994327 | 127 / 127 / 2 |
| 256 | M | −93.79939 | 160 | 93.79939 | 96 | 65.26301 | 1.99487 | 127 / 127 / 2 |
| 256 | L + M | −93.32775 | 159 | 93.32775 | 97 | 65.25355 | 1.994871 | 127 / 127 / 2 |
| 256 | S | −280.5481 | 97 | 280.5481 | 159 | 195.8448 | 1.996584 | 127 / 127 / 2 |

## Reinforcement and cancellation

For each sum X + Y the cross term is twice the mean product in (Pa/s)². Add it to the two mean squares to recover the mean square of the sum. The first three counts compare X and Y. The last two compare X and X + Y. In the final two rows of each grid, A denotes exact motion and D denotes the added transport error.

| n | Rule | X + Y | Cross term | Same | Opposite | Unresolved | Reversed in sum | Unresolved in sum |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|
| 64 | Exact motion | L + M | −439.1964 | 32 | 30 | 2 | 30 | 2 |
| 64 | Exact motion | F + (L + M) | −2144012 | 0 | 62 | 2 | 0 | 2 |
| 64 | Transport error | L + M | −0.001738199 | 32 | 30 | 2 | 30 | 2 |
| 64 | Transport error | F + (L + M) | 25437.61 | 62 | 0 | 2 | 0 | 2 |
| 64 | Centered total | L + M | −437.0023 | 32 | 30 | 2 | 30 | 2 |
| 64 | Centered total | F + (L + M) | −8456039 | 0 | 62 | 2 | 0 | 2 |
| 64 | Original | A + D | 6415190 | 62 | 0 | 2 | 0 | 2 |
| 64 | Adjusted | A + D | 69222.27 | 62 | 0 | 2 | 0 | 2 |
| 128 | Exact motion | L + M | −28.29522 | 64 | 62 | 2 | 62 | 2 |
| 128 | Exact motion | F + (L + M) | −135930.9 | 0 | 126 | 2 | 0 | 2 |
| 128 | Transport error | L + M | −6.300422e−06 | 60 | 58 | 10 | 58 | 10 |
| 128 | Transport error | F + (L + M) | 407.7808 | 126 | 0 | 2 | 0 | 2 |
| 128 | Centered total | L + M | −28.26053 | 64 | 62 | 2 | 62 | 2 |
| 128 | Centered total | F + (L + M) | −541819.9 | 0 | 126 | 2 | 0 | 2 |
| 128 | Original | A + D | 407535.1 | 126 | 0 | 2 | 0 | 2 |
| 128 | Adjusted | A + D | 1102.278 | 126 | 0 | 2 | 0 | 2 |
| 256 | Exact motion | L + M | −1.781913 | 128 | 126 | 2 | 126 | 2 |
| 256 | Exact motion | F + (L + M) | −8526.097 | 0 | 254 | 2 | 2 | 2 |
| 256 | Transport error | L + M | −2.410393e−08 | 104 | 100 | 52 | 100 | 52 |
| 256 | Transport error | F + (L + M) | 6.412489 | 252 | 2 | 2 | 0 | 2 |
| 256 | Centered total | L + M | −1.78137 | 128 | 126 | 2 | 126 | 2 |
| 256 | Centered total | F + (L + M) | −34075.01 | 0 | 254 | 2 | 0 | 2 |
| 256 | Original | A + D | 25574.77 | 254 | 0 | 2 | 0 | 2 |
| 256 | Adjusted | A + D | 17.30475 | 252 | 2 | 2 | 2 | 2 |

## Leading predictions

Each entry is the RMS of measured minus predicted, divided by measured RMS, in percent. For L and M the leading prediction uses the point Fourier derivatives. For L + M it uses the negative R325 leading rate. For the two adjusted rates in the last columns it uses the R326 leading transport term.

| n | Exact L | Exact M | Exact L + M | Centered L | Centered M | Centered L + M | Transport S | Centered S |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 1.710992 | 1.506854 | 1.506687 | 2.12068 | 1.91557 | 1.915476 | 1.640014 | 1.271783 |
| 128 | 0.4248894 | 0.3744726 | 0.3744312 | 0.5258369 | 0.4753317 | 0.4753092 | 0.4070087 | 0.316316 |
| 256 | 0.1060447 | 0.09347883 | 0.0934685 | 0.1311903 | 0.1186118 | 0.1186062 | 0.1015664 | 0.07897761 |

## Numerical checks

Maximum absolute discrepancy in Pa/s between the analytic rates and the centered directional differences of the complete reading or its parts. The last row uses the signed difference of secants.

| Rule | F | L | M | L + M | S |
|:---|---:|---:|---:|---:|---:|
| Exact motion | 1.085012e−15 | 1.561408e−21 | 1.581837e−38 | 5.135428e−18 | 1.085012e−15 |
| Transport error | 1.290559e−17 | 1.897604e−23 | 6.334961e−41 | 6.365015e−20 | 1.290578e−17 |
| Centered total | 1.084195e−15 | 1.542542e−21 | 1.575502e−38 | 5.071778e−18 | 1.084195e−15 |

Each secant used fresh liquid inversions at both signs of 10⁻¹⁰ s times the stored rate. For L we changed the center alone and differenced E. For M we changed the four neighbors alone. For S we changed all five inputs and differenced p + E directly. None of the perturbed states was used to advance the flow.

* Repeating at 72 digits changed pressure by less than 1.14 × 10⁻³² Pa and rates by less than 5.91 × 10⁻³⁴ Pa/s. The largest relative discrepancy in second and third derivatives was below 4.04 × 10⁻⁴¹. All 334 distinct mean pairs and every perturbed state passed the liquid checks. Energy residuals stayed below 4.53 × 10⁻²⁶ J/kg. HEOS differed by at most 0.000130 Pa and 0.000060 Pa/s for full pressure and its rate.
* The recomputed R335 Hessians and estimates matched exactly. The R325 pressure discrepancy was below 9.33 × 10⁻²⁴ Pa and the R326 rate discrepancies below 6.02 × 10⁻²⁴ Pa/s. The independent harmonic means agreed within 3.12 × 10⁻¹⁹ kg/m³ and 5.75 × 10⁻¹² J/m³. The corresponding exact rates agreed within 8.28 × 10⁻¹⁸ kg/m³/s and 1.80 × 10⁻¹⁰ W/m³.
* The direct periodic square, both seams, inventories, kinetic split, reversal and energy datum checks passed. Reflection reversed rates within 7.22 × 10⁻³⁴ Pa/s. The largest addition or mean square residual was at most 1.25 × 10⁻⁴⁶ in the corresponding SI units.
* The two independent point predictions for L and M summed to the negative leading R325 pressure rate within 7.65 × 10⁻¹² Pa/s. The corresponding transport projection agreed with R326 within 1.63 × 10⁻¹¹ Pa/s. On 256² cells each of the eight predicted fields agreed in sign with its measurement at all 254 resolved phases. The temperature extrema were unresolved.

## Recorded run

All 179 targeted tests passed, including the 157 prerequisite tests, 15 new preflight tests and seven independent archive checks. The six earlier runs each replayed once with zero exits and 18 byte matches. The R336 commands took 38.44, 75.48 and 154.07 s with peak resident memory of 141732, 154332 and 208180 KiB respectively. Each exited zero. Both measurement files matched the copies in this directory. We inspected the plot, adjusted label placement and reproduced the final figure byte for byte. The full R329 driver, a second R336 measurement and the full historical test suite were skipped.
