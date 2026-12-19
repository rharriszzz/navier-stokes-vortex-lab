# Reproduce the fourth-order translation comparison

[Report](../WATER_FOURTH.md) · [Fixed plan](PLAN.md) · [Transfers and predictions](../../../physics_first/water_fourth.py) · [Moment checks](../../../physics_first/water_fourth_moments.py) · [Driver](../../../physics_first/water_fourth_check.py) · [Preflight](../../../tests/test_water_fourth.py) · [Archive tests](../../../tests/test_water_fourth_archive.py) · [Figure](../../../physics_first/plot_water_fourth.py) · [Timings and digests](resources.txt)

## Run in order

Start at the repository root. Follow the [R336 replay](../r336/REPLAY.md#run-in-order) once, including its R330 through R335 prerequisites. Leave the full R329 driver stopped. Require all 179 tests, successful exits, 21 byte matches and the same two negative production violations. Stay in that shell and disk scratch directory. The [R331 commands](../r331/REPLAY.md#commands) define the function, interpreter and paths. Use one numerical thread, 1,536 MiB address space and 420 seconds per foreground command.

On daisy the water interpreter used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Figures used system Python 3.14.4 and Matplotlib 3.10.7+dfsg1. Binary results and plot bytes can depend on the platform.

```bash
for stage in replay r331 r332 r333 r334 r335 r336; do test "$(cat "$dir/$stage.exit")" = 'verified 0'; done
grep -Fx 'Violations [(62, -1.2390082702040672e-05), (66, -1.2390082702040672e-05)]' "$dir/r330_diagnostic.log"
test "$(awk '/^Ran /{count+=$2}END{print count}' "$dir"/r32*.log "$dir"/r33[0-6]*.log)" = 179
grep -E '^[0-9a-f]{64}  ' "$ev/r337/resources.txt" | sha256sum -c -
water_pressure_step r337_preflight "$wp" -m unittest -v tests.test_water_fourth
for stage in moments points 64 128 256; do
    water_pressure_step "r337_$stage" "$wp" -u -m physics_first.water_fourth_check "$dir/r337" "$stage"
done
for name in controls.json phases.csv points.csv; do cmp "$ev/r337/$name" "$dir/r337/$name"; done
water_pressure_step r337_archive "$wp" -m unittest -v tests.test_water_fourth_archive
water_pressure_step r337_plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_water_fourth "$dir/r337" "$dir/r337.png"
cmp "$ev/r337/pressure.png" "$dir/r337.png"
echo 'verified 0' >"$dir/r337.exit"
```

The first stage requires a new output directory. The point calculation follows the exact moment checks. The grid commands require the stored point digest, the ordered list of preceding grids and any previous phase digest. Each grid creates a separate start marker. Stop at a verified incompatibility, changed or missing production failure, failed prerequisite or independent control, unresolved contradiction or resource limit. Preserve partial outputs, logs and timing records.

## Reading the data

[points.csv](points.csv) gives one half of the even R320 wave on 256 points, including the endpoints. It contains density and shifted internal energy per volume, two pressure slopes and three Hessian entries at each **point**. The last three columns are odd. They give the fifth phase derivatives of density and energy and the phase derivative of the adjusted pressure coefficient C. The wave phase is in radians. We reevaluated the cosines at 56 digits because fifth derivatives amplify rounding. The original printed series supplies the separate check at finite spacing using the square filter and the symbol (8 sin z − sin 2z)/(6h) for each phase increment z.

Join [phases.csv](phases.csv) to the [R325 means](../r325/phases.csv), [R326 slopes](../r326/phases.csv), [R335 Hessians](../r335/phases.csv) and [R336 derivatives](../r336/phases.csv) on n and phase. The phase at cell (i,j) is (i + 2j) modulo n and occurs n times. Use decimal values before taking differences.

| Name | Meaning |
|:---|:---|
| exact, centered, fourth | Exact boundary motion, second-order centered volume transport and fourth-order centered transport |
| baseline, added | Centered minus exact and fourth minus exact respectively |
| rho, J, total | Density rate in kg/m³/s, shifted internal and shifted total energy rates in W/m³ |
| full, adjusted | Uniform-cell and five-cell pressure rates in Pa/s |
| hessian, gradient, estimate | Pressure rates due to changing Hessian, changing gradients and their sum |
| hessian_x, gradient_y and similar | Spatial direction of the pressure estimate, using the complete transport rate |
| added_x_full, added_y_adjusted and similar | Transport direction, including both spatial directions of the estimate where applicable |
| added_density, added_energy | Two parts of the added full pressure rate projected in the original energy datum |
| secant | Independent centered difference at both signs of 10⁻¹⁰ s times the supplied rate |
| leading, gap | Independent leading term and measured minus predicted field |

[controls.json](controls.json) records the exact fractions, liquid checks, numerical discrepancies, signed sums, cross terms, RMS, sign counts, orders and decisions. The independent archive tests use only the standard library. They rebuild the cuts, scalar rates and both pressure readings. They also reconstruct the harmonics using half-angle identities, without the driver’s trigonometric series.

## Signed rates and refinement

Each minimum and maximum has a phase index. Signs count positive, negative and unresolved positions. The order is log₂ of preceding RMS divided by current RMS when both are above the floor. The density rate floor is 10⁻¹¹ kg/m³/s. Energy and pressure rate floors are 10⁻⁵ W/m³ and 10⁻⁵ Pa/s respectively. The decimal pressure floor is 10⁻⁷ Pa.

### Density

Rates in kg/m³/s. Both errors use the same exact motion.

| n | Rate | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 64 | Exact rate | −3.252542 | 15 | 3.252542 | 49 | 2.290027 | — | 31 / 31 / 2 |
| 64 | Second-order error | −0.01390405 | 51 | 0.01390405 | 13 | 0.009355439 | — | 31 / 31 / 2 |
| 64 | Fourth-order error | −0.0001324944 | 54 | 0.0001324944 | 10 | 7.687517e−05 | — | 31 / 31 / 2 |
| 128 | Exact rate | −3.257611 | 30 | 3.257611 | 98 | 2.293506 | −0.002190302 | 63 / 63 / 2 |
| 128 | Second-order error | −0.003489016 | 103 | 0.003489016 | 25 | 0.00234603 | 1.995584 | 63 / 63 / 2 |
| 128 | Fourth-order error | −8.375736e−06 | 108 | 8.375736e−06 | 20 | 4.855503e−06 | 3.984825 | 63 / 63 / 2 |
| 256 | Exact rate | −3.258879 | 60 | 3.258879 | 196 | 2.294377 | −0.0005474548 | 127 / 127 / 2 |
| 256 | Second-order error | −0.0008733884 | 205 | 0.0008733884 | 51 | 0.0005869568 | 1.998895 | 127 / 127 / 2 |
| 256 | Fourth-order error | −5.25044e−07 | 215 | 5.25044e−07 | 41 | 3.042726e−07 | 3.996184 | 127 / 127 / 2 |

### Shifted internal energy per volume

Rates in W/m³. Both errors use the same exact motion.

| n | Rate | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 64 | Exact rate | −6.547311e+07 | 48 | 6.547311e+07 | 16 | 4.629613e+07 | — | 31 / 31 / 2 |
| 64 | Second-order error | −262522.4 | 16 | 262522.4 | 48 | 185619.1 | — | 31 / 31 / 2 |
| 64 | Fourth-order error | −1716.778 | 16 | 1716.778 | 48 | 1213.262 | — | 31 / 31 / 2 |
| 128 | Exact rate | −6.557183e+07 | 96 | 6.557183e+07 | 32 | 4.636593e+07 | −0.002173417 | 63 / 63 / 2 |
| 128 | Second-order error | −65810.48 | 32 | 65810.48 | 96 | 46531.89 | 1.996054 | 63 / 63 / 2 |
| 128 | Fourth-order error | −107.8171 | 32 | 107.8171 | 96 | 76.1936 | 3.993078 | 63 / 63 / 2 |
| 256 | Exact rate | −6.559652e+07 | 192 | 6.559652e+07 | 64 | 4.638339e+07 | −0.0005432151 | 127 / 127 / 2 |
| 256 | Second-order error | −16463.88 | 64 | 16463.88 | 192 | 11640.93 | 1.999014 | 127 / 127 / 2 |
| 256 | Fourth-order error | −6.747721 | 65 | 6.747721 | 191 | 4.767815 | 3.99827 | 127 / 127 / 2 |

### Shifted total energy per volume

Rates in W/m³. Both errors use the same exact motion.

| n | Rate | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 64 | Exact rate | −6.547311e+07 | 48 | 6.547311e+07 | 16 | 4.629613e+07 | — | 31 / 31 / 2 |
| 64 | Second-order error | −262522.4 | 16 | 262522.4 | 48 | 185619.1 | — | 31 / 31 / 2 |
| 64 | Fourth-order error | −1716.778 | 16 | 1716.778 | 48 | 1213.262 | — | 31 / 31 / 2 |
| 128 | Exact rate | −6.557183e+07 | 96 | 6.557183e+07 | 32 | 4.636593e+07 | −0.002173417 | 63 / 63 / 2 |
| 128 | Second-order error | −65810.48 | 32 | 65810.48 | 96 | 46531.89 | 1.996054 | 63 / 63 / 2 |
| 128 | Fourth-order error | −107.8171 | 32 | 107.8171 | 96 | 76.1936 | 3.993078 | 63 / 63 / 2 |
| 256 | Exact rate | −6.559652e+07 | 192 | 6.559652e+07 | 64 | 4.638339e+07 | −0.0005432151 | 127 / 127 / 2 |
| 256 | Second-order error | −16463.88 | 64 | 16463.88 | 192 | 11640.93 | 1.999014 | 127 / 127 / 2 |
| 256 | Fourth-order error | −6.747721 | 65 | 6.747721 | 191 | 4.767815 | 3.99827 | 127 / 127 / 2 |

### Uniform-cell pressure

Rates in Pa/s. Each total is the exact-motion reading plus the corresponding transport error at that phase.

| n | Rate | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 64 | Exact motion | −1488.444 | 24 | 1488.444 | 40 | 1041.002 | — | 31 / 31 / 2 |
| 64 | Second-order error | −4412.203 | 24 | 4412.203 | 40 | 3081.282 | — | 31 / 31 / 2 |
| 64 | Second-order total | −5900.647 | 24 | 5900.647 | 40 | 4122.278 | — | 31 / 31 / 2 |
| 64 | Fourth-order error | −145.896 | 24 | 145.896 | 40 | 100.1406 | — | 31 / 31 / 2 |
| 64 | Fourth-order total | −1634.34 | 24 | 1634.34 | 40 | 1141.113 | — | 31 / 31 / 2 |
| 128 | Exact motion | −373.284 | 48 | 373.284 | 80 | 261.055 | 1.995547 | 63 / 63 / 2 |
| 128 | Second-order error | −1117.983 | 48 | 1117.983 | 80 | 780.5598 | 1.98095 | 63 / 63 / 2 |
| 128 | Second-order total | −1491.267 | 48 | 1491.267 | 80 | 1041.613 | 1.984622 | 63 / 63 / 2 |
| 128 | Fourth-order error | −9.317066 | 49 | 9.317066 | 79 | 6.385988 | 3.970974 | 63 / 63 / 2 |
| 128 | Fourth-order total | −382.5953 | 48 | 382.5953 | 80 | 267.4388 | 2.093161 | 63 / 63 / 2 |
| 256 | Exact motion | −93.41483 | 97 | 93.41483 | 159 | 65.31412 | 1.998887 | 127 / 127 / 2 |
| 256 | Second-order error | −280.461 | 97 | 280.461 | 159 | 195.7843 | 1.995244 | 127 / 127 / 2 |
| 256 | Second-order total | −373.8759 | 97 | 373.8759 | 159 | 261.098 | 1.996156 | 127 / 127 / 2 |
| 256 | Fourth-order error | −0.5859374 | 97 | 0.5859374 | 159 | 0.4011358 | 3.992747 | 127 / 127 / 2 |
| 256 | Fourth-order total | −94.00077 | 97 | 94.00077 | 159 | 65.71512 | 2.024912 | 127 / 127 / 2 |

### Pressure with the four neighbors

Rates in Pa/s. Each total is the exact-motion reading plus the corresponding transport error at that phase.

| n | Rate | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 64 | Exact motion | −16.12917 | 24 | 16.12917 | 40 | 11.22089 | — | 31 / 31 / 2 |
| 64 | Second-order error | −4418.1 | 24 | 4418.1 | 40 | 3085.41 | — | 31 / 31 / 2 |
| 64 | Second-order total | −4434.229 | 24 | 4434.229 | 40 | 3096.628 | — | 31 / 31 / 2 |
| 64 | Fourth-order error | −145.9342 | 24 | 145.9342 | 40 | 100.1675 | — | 31 / 31 / 2 |
| 64 | Fourth-order total | −162.0634 | 24 | 162.0634 | 40 | 111.3873 | — | 31 / 31 / 2 |
| 128 | Exact motion | −1.015353 | 49 | 1.015353 | 79 | 0.7060485 | 3.990276 | 63 / 63 / 2 |
| 128 | Second-order error | −1118.356 | 48 | 1118.356 | 80 | 780.821 | 1.982398 | 63 / 63 / 2 |
| 128 | Second-order total | −1119.371 | 48 | 1119.371 | 80 | 781.5269 | 1.986331 | 63 / 63 / 2 |
| 128 | Fourth-order error | −9.317683 | 49 | 9.317683 | 79 | 6.386415 | 3.971265 | 63 / 63 / 2 |
| 128 | Fourth-order total | −10.33304 | 49 | 10.33304 | 79 | 7.092389 | 3.97317 | 63 / 63 / 2 |
| 256 | Exact motion | −0.06363964 | 97 | 0.06363964 | 159 | 0.04420245 | 3.997569 | 127 / 127 / 2 |
| 256 | Second-order error | −280.4845 | 97 | 280.4845 | 159 | 195.8007 | 1.995606 | 127 / 127 / 2 |
| 256 | Second-order total | −280.5481 | 97 | 280.5481 | 159 | 195.8448 | 1.996584 | 127 / 127 / 2 |
| 256 | Fourth-order error | −0.585947 | 97 | 0.585947 | 159 | 0.4011425 | 3.99282 | 127 / 127 / 2 |
| 256 | Fourth-order total | −0.6495867 | 97 | 0.6495867 | 159 | 0.4453402 | 3.993292 | 127 / 127 / 2 |

### What changes the transport error?

Fourth order minus exact motion in Pa/s. The first two rows on each grid give the full pressure contribution of each scalar in this datum. The following three describe the change in the estimate.

| n | Rate | Minimum | Phase | Maximum | Phase | RMS | Order | + / − / ? |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 64 | Density | −292.3837 | 54 | 292.3837 | 10 | 169.5274 | — | 31 / 31 / 2 |
| 64 | Internal energy | −187.2355 | 15 | 187.2355 | 49 | 131.7927 | — | 31 / 31 / 2 |
| 64 | Hessian | −0.0005541068 | 47 | 0.0005541068 | 17 | 0.0003071557 | — | 26 / 26 / 12 |
| 64 | Gradients | −0.0392797 | 25 | 0.0392797 | 39 | 0.02731779 | — | 31 / 31 / 2 |
| 64 | Estimate | −0.03909732 | 25 | 0.03909732 | 39 | 0.02733479 | — | 31 / 31 / 2 |
| 128 | Density | −18.48339 | 108 | 18.48339 | 20 | 10.7076 | 3.984811 | 63 / 63 / 2 |
| 128 | Internal energy | −11.75866 | 30 | 11.75866 | 98 | 8.276567 | 3.993094 | 63 / 63 / 2 |
| 128 | Hessian | −8.80113e−06 | 93 | 8.80113e−06 | 35 | 4.877345e−06 | — | 0 / 0 / 128 |
| 128 | Gradients | −0.0006231239 | 50 | 0.0006231239 | 78 | 0.0004333016 | 5.978325 | 62 / 62 / 4 |
| 128 | Estimate | −0.0006202177 | 50 | 0.0006202177 | 78 | 0.0004335861 | 5.978276 | 62 / 62 / 4 |
| 256 | Density | −1.158514 | 216 | 1.158514 | 40 | 0.6709989 | 3.996181 | 127 / 127 / 2 |
| 256 | Internal energy | −0.7358007 | 60 | 0.7358007 | 196 | 0.5179048 | 3.998274 | 127 / 127 / 2 |
| 256 | Hessian | −1.382016e−07 | 187 | 1.382016e−07 | 69 | 7.651634e−08 | — | 0 / 0 / 256 |
| 256 | Gradients | −9.773266e−06 | 100 | 9.773266e−06 | 156 | 6.795824e−06 | — | 0 / 0 / 256 |
| 256 | Estimate | −9.727634e−06 | 100 | 9.727634e−06 | 156 | 6.800346e−06 | — | 0 / 0 / 256 |

## How often the two contributions reinforce

For the sum X + Y the cross term in (Pa/s)² is twice the mean of the local products. Adding it to the two mean squares gives the mean square of the total. The first three counts compare X with Y. The last two compare X with the total. The fourth-order error is the transport rate minus the exact rate for the same reading.

| n | X + Y | Cross term | Same | Opposite | Unresolved | Reversed in sum | Unresolved in sum |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 64 | Density + energy | −36080.71 | 18 | 44 | 2 | 12 | 2 |
| 64 | Hessian + gradients | 8.349503e−07 | 28 | 24 | 12 | 24 | 12 |
| 64 | Full error + estimate change | 5.396011 | 60 | 2 | 2 | 0 | 2 |
| 64 | Exact + error, uniform cell | 208427.2 | 62 | 0 | 2 | 0 | 2 |
| 64 | Exact + error, neighbors | 2247.694 | 62 | 0 | 2 | 0 | 2 |
| 64 | Uniform-cell total + estimate | −2350131 | 0 | 62 | 2 | 0 | 2 |
| 64 | Horizontal + vertical error, neighbors | 1125.281 | 62 | 0 | 2 | 0 | 2 |
| 128 | Density + energy | −142.3734 | 36 | 90 | 2 | 26 | 2 |
| 128 | Hessian + gradients | 2.228921e−10 | 0 | 0 | 128 | 0 | 128 |
| 128 | Full error + estimate change | 0.005454002 | 120 | 4 | 4 | 0 | 2 |
| 128 | Exact + error, uniform cell | 3333.035 | 126 | 0 | 2 | 0 | 2 |
| 128 | Exact + error, neighbors | 9.017187 | 126 | 0 | 2 | 0 | 2 |
| 128 | Uniform-cell total + estimate | −139254.7 | 0 | 126 | 2 | 0 | 2 |
| 128 | Horizontal + vertical error, neighbors | 4.530598 | 126 | 0 | 2 | 0 | 2 |
| 256 | Density + energy | −0.5575549 | 74 | 180 | 2 | 50 | 2 |
| 256 | Hessian + gradients | 5.56318e−14 | 0 | 0 | 256 | 0 | 256 |
| 256 | Full error + estimate change | 5.372147e−06 | 0 | 0 | 256 | 0 | 2 |
| 256 | Exact + error, uniform cell | 52.38113 | 252 | 2 | 2 | 0 | 2 |
| 256 | Exact + error, neighbors | 0.03545876 | 254 | 0 | 2 | 0 | 2 |
| 256 | Uniform-cell total + estimate | −8578.442 | 0 | 254 | 2 | 2 | 2 |
| 256 | Horizontal + vertical error, neighbors | 0.01783186 | 254 | 0 | 2 | 0 | 2 |

## Predictions from the point harmonics

Each percentage is the RMS of the signed gap divided by the RMS of the measured field. The final three counts compare the prediction with the measurement at 256².

| Rate | 64² (%) | 128² (%) | 256² (%) | Same | Opposite | Unresolved |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact motion, neighbors | 0.9039282 | 0.2252267 | 0.05625958 | 254 | 0 | 2 |
| Pressure error, uniform cell | 2.72404 | 0.6739241 | 0.1680423 | 254 | 0 | 2 |
| Pressure error, neighbors | 2.696284 | 0.6671599 | 0.166362 | 254 | 0 | 2 |
| Horizontal pressure error | 1.328412 | 0.3302647 | 0.08245191 | 254 | 0 | 2 |
| Vertical pressure error | 2.812542 | 0.6954808 | 0.1733965 | 254 | 0 | 2 |
| Fourth-order total, neighbors | 2.515695 | 0.6231578 | 0.1554318 | 254 | 0 | 2 |
| Density error | 1.70734 | 0.4261572 | 0.106496 | 254 | 0 | 2 |
| Density error along x | 0.8419779 | 0.210239 | 0.05254369 | 254 | 0 | 2 |
| Density error along y | 1.761833 | 0.4396777 | 0.1098696 | 254 | 0 | 2 |
| Internal energy error | 0.6420243 | 0.1601149 | 0.04000433 | 254 | 0 | 2 |
| Internal energy error along x | 0.3163018 | 0.07897165 | 0.01973643 | 254 | 0 | 2 |
| Internal energy error along y | 0.6624522 | 0.1651907 | 0.04127134 | 254 | 0 | 2 |

## Exact mechanics

The [R323 controls](../r323/controls.json) supply the two-cell water and cubic benchmarks. We used the printed [water states](../r320/isobar.csv) as fractions at phases 128, 64 and 0. The water spacing was 1 cm. The cubic control uses densities 1, 2 and 4, speed components 1 and 1/2, and unit spacing. The rejected tangent rule gave torques −9.2798866207 × 10⁻⁹ N per unit depth in water and −8/45 in the cubic example. The fourth-order rule gave exactly zero for both first moment errors and torque on every pattern.

Each set contains the original pair, a displaced pair, exchange of the two axes and velocities, reverse travel, reverse horizontal velocity only, axial translation, one isolated cell and a uniform state. We padded the displaced pattern by two unchanged cells on each side for the wider stencil. Two exterior layers stayed undisturbed. We deposited the excess transfers without wrapping, shifted the origin by (7/3,−5/4) cell widths and checked the periodic arrays separately by rolling the original pattern across both seams. The archives report the exact rational first moments and two cross transfers before subtracting one from the other.

## Numerical checks

* The 129 point states agreed with R320 to within 4.46 × 10⁻²⁰ kg/m³ and 9.68 × 10⁻¹³ J/m³. Relative slope discrepancies were below 1.49 × 10⁻¹⁶. The largest discrepancy in Hq′ = c′ was below 1.54 × 10⁻²³. The finite-spacing Fourier prediction agreed with the fourth-order rates within 2.83 × 10⁻¹⁸ kg/m³/s and 6.08 × 10⁻¹¹ W/m³.
* All 334 distinct stored pairs and all perturbed states passed the liquid checks. The energy residual stayed below 4.53 × 10⁻²⁶ J/kg. Repeating at 72 digits changed the pressure and rate by less than 1.14 × 10⁻³² Pa and 5.91 × 10⁻³⁴ Pa/s. The largest relative derivative discrepancy was below 4.04 × 10⁻⁴¹. HEOS differed by less than 0.000130 Pa and 0.000060 Pa/s for full pressure and rate.
* The R335 Hessians, R336 third derivatives and prior signed rate components matched exactly. Symmetric differences of the five-cell pressure agreed with the analytic fourth-order total to within 1.09 × 10⁻¹⁵ Pa/s and the transport error to within 2.07 × 10⁻²⁴ Pa/s. Each perturbed state was used only for differentiation.
* Both periodic seams, face receipts, reversal, reflection, energy datum, uniform states, mixed terms, kinetic splits and inventory checks passed. Local addition residuals were at most 10⁻⁴⁸ and mean square residuals at most 3 × 10⁻⁴⁰ in the corresponding SI units.
* The fourth-order transport change to the neighbor estimate had RMS 6.80035 × 10⁻⁶ Pa/s at 256². Even the peak magnitude of 9.72764 × 10⁻⁶ Pa/s was below the 10⁻⁵ Pa/s floor. The last order is blank. The false flag for added_estimate in the decision means that both required orders could not be resolved. All twelve predictions on the finest grid met the 1% criterion.

## Recorded run

All 200 targeted tests passed, including 179 prerequisites, 12 new preflight tests and nine independent archive checks. R330 through R336 each replayed once with all 21 byte matches. The exact checks took 1.65 s and the point calculation took 19.44 s. The three wave commands exited zero in 38.46, 79.45 and 155.47 s. Peak resident memory was 224444 KiB. Both CSV files and the JSON matched the saved measurements. The figure was inspected and reproduced byte for byte. The full R329 driver, a second R337 measurement and the full historical suite were skipped.
