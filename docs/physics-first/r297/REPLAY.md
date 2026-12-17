# Reproduce the Cartesian circulation test

Run from the repository root. [R297](../DISK_CIRCULATION.md) is a static constant-density test. The [driver](../../../physics_first/disk_circulation_check.py) samples the prescribed profile, evaluates the [edge operator](../../../physics_first/disk_circulation.py) and compares matching arrays to the [R296 archive](../r296/core.npz). It never loads a water restart. The regression suite also reads earlier evidence.

The measured WSL2 environment used Python 3.12.16 with NumPy 2.5.5, CoolProp 7.2.0 and SciPy 1.17.1 from the existing uv cache. Use the installed environment path and omit the cache line if SciPy is already installed. The plot used system Python 3.14.4 with Matplotlib 3.10.7.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
ev=docs/physics-first/r297
out=$(mktemp -d "$HOME/vortex-r297.XXXXXXXX")
export TMPDIR="$out"
"$wp" -m unittest -v tests.test_disk_circulation tests.test_disk_spokes \
  tests.test_disk_staggered tests.test_disk_mass_balance tests.test_rotating_disk \
  tests.test_liquid_imex_2d tests.test_water_shear tests.test_liquid_imex \
  tests.test_water_acoustics
/usr/bin/time -v -o "$out/resources.txt" "$wp" -m physics_first.disk_circulation_check "$out"
cmp "$ev/controls.json" "$out/controls.json"
cmp "$ev/core.npz" "$out/core.npz"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_disk_circulation \
  docs/physics-first/r296 "$out" "$out/angles.png"
cmp "$ev/angles.png" "$out/angles.png"
```

All 50 targeted tests passed. The [measured run](resources.txt) took 0.91 s and 168,836 KiB peak RSS with zero reported swaps. [Measurements](controls.json), [fields](core.npz) and [plot](angles.png) reproduced byte for byte. The timing log is excluded from byte comparisons. Exit 0 records the linear, loop, work, rigid and radial checks. The sign errors and the 0.02 s⁻¹ comparison are diagnostics. The presence of 476 false signs still calls for review. A failed prerequisite exits 1 and skips the smooth calculation.

## Reading the arrays

- The first 28,948 edges are horizontal and the remaining 28,948 vertical. `xy_m` gives their midpoints and `edge_axis` is 0 for x and 1 for y. For both `inviscid` and `total`, the `_native_m_s2` arrays hold the signed stored components and `_radial_m_s2` the radial dot products with a reconstructed perpendicular component. The driver verifies the entire coordinate set against the original R296 edges. All have identical h² weights here.
- The 3,560 `cell_id` values index the same counterclockwise quads as R296. `center_m` and `cell_reference_s` match exactly. Initial `circulation_m2_s` matches to 10⁻¹² relative tolerance with h in place of floating-point coordinate differences. `rate_pressure`, `rate_advection`, `rate_stress` and `rate_total` are signed fractional rates in s⁻¹. The total is computed directly from the sum of the accelerations. Advection splits into `rate_kinetic` and `rate_rotation`.
- Compare `leading_advection_s` to `rate_advection` and compare the sign of `cell_reference_s + leading_advection_s` to that of `rate_total`. The independent [tests](../../../tests/test_disk_circulation.py) use a Taylor series for the predicted error, an explicit perimeter sum, the centered divergence of cell fluxes, the five-point Laplacian, affine advection and a forced prerequisite failure. The [plotter](../../../physics_first/plot_disk_circulation.py) reads the R296 sampled tensor and R297 fields.
