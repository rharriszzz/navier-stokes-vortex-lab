# Reproduce the tilted vortex enstrophy comparison

[Scientific R306](../ELLIPTIC_ENSTROPHY.md) is request R323. Run from the repository root. PC/WSL2 daisy used water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Omit the PYTHONPATH line when SciPy is already installed. Plotting used system Python 3.14.4 with Matplotlib 3.10.7. Binary comparisons can depend on platform and package versions.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d "$PWD/.r306.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r306
"$wp" -m unittest -v tests.test_elliptic_enstrophy tests.test_elliptic_torque tests.test_isolated_torque \
  tests.test_circular_transfer tests.test_two_interval tests.test_flux_work \
  tests.test_split_work tests.test_tilted_shear tests.test_disk_kinetic \
  tests.test_disk_circulation tests.test_disk_spokes tests.test_disk_staggered \
  tests.test_disk_mass_balance tests.test_rotating_disk tests.test_liquid_imex_2d \
  tests.test_water_shear tests.test_liquid_imex tests.test_water_acoustics
"$wp" -m physics_first.flux_work_check "$scratch/r301.json"
cmp docs/physics-first/r301/controls.json "$scratch/r301.json"
"$wp" -m physics_first.flux_work_check --two-interval "$scratch/r302.json"
cmp docs/physics-first/r302/controls.json "$scratch/r302.json"
"$wp" -m physics_first.isolated_torque_check "$scratch/r304.json"
cmp docs/physics-first/r304/controls.json "$scratch/r304.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_isolated_torque \
  "$scratch/r304.json" "$scratch/r304.png"
cmp docs/physics-first/r304/torque.png "$scratch/r304.png"
"$wp" -m physics_first.elliptic_torque_check "$scratch/r305.json"
cmp docs/physics-first/r305/controls.json "$scratch/r305.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_torque \
  "$scratch/r305.json" "$scratch/r305.png"
cmp docs/physics-first/r305/torque.png "$scratch/r305.png"
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.elliptic_enstrophy_check "$scratch/controls.json"
cmp "$ev/controls.json" "$scratch/controls.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_enstrophy \
  "$scratch/controls.json" "$scratch/enstrophy.png"
cmp "$ev/enstrophy.png" "$scratch/enstrophy.png"
```

## Reading the evidence

- The [driver](../../../physics_first/elliptic_enstrophy_check.py) runs [R305](../r305/REPLAY.md) first, including R304 and the unchanged R301 and R302 checks. A failed prerequisite, reference or grid control stops the comparison with exit 1. Active margins or discarded faces raise an error. Exit 0 means the static comparison finished. The earlier full reports are also compared independently above.
- The [reference and budget](../../../physics_first/elliptic_enstrophy.py) use SI units. In [controls.json](controls.json), `continuum` contains the analytic result, independent quadrature, fixed scales and residuals. Each case has a signed `z` bias under `relative_z_bias`. The field `z` itself is positive. The circulation is in m²/s and both circulation changes are in m²/s². The terms `advection`, `viscous`, `total`, `dissipation` and the three independent `scalar` derivatives are in m²/s³. The dissipation field carries the sign of the viscous contribution.
- On the finite array the corner loops use u below, v to the right, −u above and −v to the left. The scalar check forms each velocity as (ρu + iεṁ)/(ρ + iερ̇) with ε = 10⁻²⁰ s, recomputes these loops and takes the imaginary part of half the sum of their **squares** divided by ε. The area cancels the squared inverse edge length. Using absolute squares would erase the derivative. Stress contributes ρ times its acceleration to ṁ and zero to ρ̇. This complex perturbation evaluates a derivative and never advances the flow.
- `rate_per_s` uses each measured Zₕ. In `relative_errors`, the first three terms compare integrated changes against the continuum using the magnitude of the exact viscous loss as denominator. The fourth, `fractional`, compares the total rate per Zₕ with D/Z using |D/Z| as denominator. Multiply relative errors by 100 for percentages. `order` compares successive spacings at fixed orientation and rule, omitting advective symmetry zeros. The [figure](enstrophy.png) shows the integrated errors at the original h. The [plotter](../../../physics_first/plot_elliptic_enstrophy.py) uses the stored measurements only.
- The [eight tests](../../../tests/test_elliptic_enstrophy.py) cover the physical integrals and scaling, nonzero face density rates, one compact discrete impulse, signed tilt pairs, normalization, mesh order, rejected faces and margins, and early exits. The [report](../ELLIPTIC_ENSTROPHY.md#checks-fixed-before-the-grid-comparison) gives the precise checks.

The [original timed comparison](resources.txt) including prerequisites took 12.26 s and peaked at 206,612 KiB RSS with zero reported swaps. Timing is excluded from byte comparisons. This replay uses an ignored scratch directory in the checkout because the local temporary filesystem was nearly full.

All 115 targeted tests passed on daisy. The commands above reproduced the R301, R302, R304, R305 and R306 JSON files and all three figures byte for byte.
