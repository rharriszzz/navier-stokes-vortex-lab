# Reproduce the force and kinetic energy comparison

[Scientific R298](../DISK_KINETIC.md) implements the [R301 proposal](../CIRCULATION_REVIEW.md#revised-next-experiment). The [driver](../../../physics_first/disk_kinetic_check.py) tests the [periodic formulas](../../../physics_first/disk_kinetic.py) and the original finite interior. The [independent tests](../../../tests/test_disk_kinetic.py) assemble small matrices, check both inverses, deposit local contributions directly, integrate face means, verify the energy and double-frequency predictions, and force the stop paths. No disk release file is needed by the experiment. Earlier regression tests read archived evidence.

Run from the repository root on daisy. The measured water environment used Python 3.12.16, NumPy 2.5.5 and cached SciPy 1.17.1. Omit the cache line if SciPy is installed in the environment. The [plotter](../../../physics_first/plot_disk_kinetic.py) used system Python 3.14.4 and Matplotlib 3.10.7.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
ev=docs/physics-first/r298
out=$(mktemp -d "$HOME/vortex-r298.XXXXXXXX")
export TMPDIR="$out"
"$wp" -m unittest -v tests.test_disk_kinetic tests.test_disk_circulation \
  tests.test_disk_spokes tests.test_disk_staggered tests.test_disk_mass_balance \
  tests.test_rotating_disk tests.test_liquid_imex_2d tests.test_water_shear \
  tests.test_liquid_imex tests.test_water_acoustics
/usr/bin/time -v -o "$out/resources.txt" "$wp" -m physics_first.disk_kinetic_check "$out" > "$out/inverse.txt"
cmp "$ev/controls.json" "$out/controls.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_disk_kinetic \
  "$out/controls.json" "$out/shear.png"
cmp "$ev/shear.png" "$out/shear.png"
```

All 60 targeted tests passed. The [measurements](controls.json) and [figure](shear.png) reproduced byte for byte. The [measured driver](resources.txt) took 1.12 s with 187,572 KiB peak RSS and zero reported swaps. [Inverse costs](inverse.txt) are medians of 11 calls after one warmup, with a new multiplier each call. Exclude both timing files from byte comparisons.

## Reading the evidence

- The exact vectors in `shear` are strings in x,y order. The rejected maxima cover the entire periodic domain, including the seam where the quadratic profile repeats. Only the indicated interior midpoint has the prescribed −1/3 value. A missing reference result is a test error. A failed prerequisite skips the wave study and exits 1. Exit 0 records the static prerequisites. No accuracy cutoff was imposed on the tilted wave.
- The work calculation uses a fixed random seed, ρ = 998 kg/m³ and every periodic sample. The power residual uses the sum of absolute edge products for the combined load. For rotation it uses the rotational load alone. Pressure changes and solve residuals use the maximum absolute component relative to that of the input. The open pressure and rigid checks use the R297 masks. The current R297 check does not execute its smooth vortex comparison.
- In each wave record, `energy_error` uses the summed local potential, `mass_energy_error` the independent mass application and `R297_energy_error` the identity mass. Each is a signed fraction relative to direct quadrature with eight Gauss points on each of 32 panels per coordinate. `component_rms` gives x and y separately. `candidate_load` precedes mass inversion and `candidate_acceleration` follows it. `residual_rms` measures the difference from the predicted vector on the staggered grid. All wave data are dimensionless. The face means, modes and grid sizes specify the inputs completely.
- During test development an initial R297 comparison omitted periodic neighbors at the outer endpoints. Extending the reference arrays on all sides fixed the discrepancy. A dense rotation comparison differed by 2.13 × 10⁻¹⁴ at components of magnitude 27 to 40. Its test now allows eight machine epsilons of relative roundoff alongside the original 2 × 10⁻¹⁴ absolute allowance. The prescribed linear, pressure, work and rigid thresholds were unchanged.
