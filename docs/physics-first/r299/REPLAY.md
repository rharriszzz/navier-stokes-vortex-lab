# Reproduce the tilted shear compatibility checks

[Scientific R299](../TILTED_SHEAR.md) is a static analysis of two prescribed profiles. The [driver](../../../physics_first/tilted_shear_check.py) uses the unchanged [R298 stencils](../../../physics_first/disk_kinetic.py). The [five new tests](../../../tests/test_tilted_shear.py) check two exact harmonic coefficients, the quiet-region energy gap, face integrals, axial cancellation, the mass eigenvalue calculation, the original R298 acceleration and the predicted refinement behavior. The quiet-region lower bound is analytical. The numerical driver runs the two trigonometric profiles only.

Run from the repository root. The water environment used Python 3.12.16, NumPy 2.5.5 and cached SciPy 1.17.1 for earlier tests. The new calculation itself needs only NumPy and the standard library. The [plot](../../../physics_first/plot_tilted_shear.py) used Python 3.14.4 and Matplotlib 3.10.7. Omit the cache line when SciPy is installed.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d "$HOME/vortex-r299.XXXXXXXX")
export TMPDIR="$scratch"
ev=docs/physics-first/r299
"$wp" -m unittest -v tests.test_tilted_shear tests.test_disk_kinetic \
  tests.test_disk_circulation tests.test_disk_spokes tests.test_disk_staggered \
  tests.test_disk_mass_balance tests.test_rotating_disk tests.test_liquid_imex_2d \
  tests.test_water_shear tests.test_liquid_imex tests.test_water_acoustics
"$wp" -m physics_first.tilted_shear_check "$scratch/controls.json"
cmp "$ev/controls.json" "$scratch/controls.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_tilted_shear \
  "$scratch/controls.json" "$scratch/offset.png"
cmp "$ev/offset.png" "$scratch/offset.png"
```

All 65 targeted tests passed. [JSON](controls.json) and [figure](offset.png) reproduced byte for byte. The [timed driver](resources.txt) took 0.28 s at 108,472 KiB peak RSS with zero reported swaps. Timing varies between runs.

## Measurement conventions

- Each case uses mode (3,4) on the periodic unit square. The amplitude field multiplies the second sine. The arrays store exact face means evaluated in double precision. The grid sizes resolve all four output harmonics.
- The global control adds the measured mass energy minus the primitive’s grid average. The local diagnostic adds the analytic profile expression from the report. Each sum error is the potential’s grid mean minus the mass energy. The local expression agrees through order two. A finite error at order four remains.
- RMS combines both native edge components with weight h². The first and third harmonic entries are twice the weighted inner product with the unit longitudinal sine divided by κ(κh)². Each sine has mean square ½. The vector residual subtracts the predicted field before taking the RMS. The original RMS uses R298’s own potential.
- Extrapolated entries use the last two grids. The sign and amplitude predictions follow from the exact product expansion. No fitted coefficients, pressure projection or time integration enter this comparison.
