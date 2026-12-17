# Reproduce the constrained spoke controls

Run from the repository root. The [R296 report](../DISK_SPOKES.md) explains why the expected scientific exit is **1**. The driver generates the R295 geometry and analytic fields locally. It never opens the archived water release. The regression tests read the [R295 core](../r295/core.npz) and the existing acoustic and shear evidence.

The PC/WSL2 run used the water interpreter with Python 3.12.16, NumPy 2.5.5 and CoolProp 7.2.0, plus SciPy 1.17.1 from the existing uv cache. Only the plot used system Python 3.14.4 and Matplotlib 3.10.7. Substitute the installed interpreter paths if needed. Omit the cache line if the water environment already includes SciPy.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
ev=docs/physics-first/r296
out=$(mktemp -d "$HOME/vortex-r296.XXXXXXXX")
export TMPDIR="$out"
"$wp" -m unittest -v tests.test_disk_spokes tests.test_disk_staggered \
  tests.test_disk_mass_balance tests.test_rotating_disk tests.test_liquid_imex_2d \
  tests.test_water_shear tests.test_liquid_imex tests.test_water_acoustics
status=0
/usr/bin/time -v -o "$out/resources.txt" "$wp" -m physics_first.disk_spokes_check "$out" || status=$?
test "$status" -eq 1
cmp "$ev/controls.json" "$out/controls.json"
cmp "$ev/core.npz" "$out/core.npz"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_disk_spokes "$out" "$out/signs.png"
cmp "$ev/signs.png" "$out/signs.png"
```

The checks require the files as well as the exit code. The only false entry in [controls.json](controls.json) under `gates` is `pressure_circulation`. The code reports the location and torque defects separately. The [measured run](resources.txt) took 3.51 s and 691,900 KiB peak RSS with zero reported swaps. Timing is excluded from byte comparisons.

## Reading the fields

The [core archive](core.npz) contains two groups in SI units. Coordinates, point and cell IDs, areas, spoke flags and the center reference match R295 exactly. The velocity data here come from the smooth constant-density control.

- For 173,712 midpoints with 0 < r ≤ 30 mm, `point_id` indexes Grid.mid. Use `xy_m`, `spoke` and `area_m2` to form the two RMS values. The signed `sampled_radial_m_s2` and `transferred_radial_m_s2` each contain pressure plus advection after the constrained solve. Add `radial_stress_m_s2` to either before squaring for the corresponding total RMS.
- For 3,560 strong quadrilaterals, `cell_id` indexes Grid.quads. The coordinates are `center_m`. Each rate is a signed counterclockwise edge integral of acceleration divided by `circulation_m2_s`, in s⁻¹. Add `rate_pressure`, `rate_stress` and either `sampled_rate_advection` or `transferred_rate_advection`. Compare to the corresponding `_rate_total` computed from the combined vector. The [figure](signs.png) uses the sampled tensor and the integrated `cell_reference_s`. The older center estimate is `reference_s`.

The [tests](../../../tests/test_disk_spokes.py) compare the mass solve and variable-density projection to independent dense minimizations. They also check the closed-loop counterexample along both axes, wall impulse and moment, Gaussian area quadrature, the historical mask, signed closure and failure status.

One initial coarse-grid test expected a maximum rigid-rotation vector below 10⁻¹⁰ m/s² throughout the 30 mm core at eight intervals per peak radius. It measured 3.84 × 10⁻⁸ m/s² at Ω = 3 s⁻¹. The skew junction lies four grid intervals beyond the core there. The restricted **load** cancels locally, but the inverse mass couples the core to that junction. The test now checks the cancellation, the observed finite coarse residual for both rotation signs, the unchanged 0.001 m/s² radial ceiling, and the 10⁻¹⁰ vector check on the full 32-interval control. No operator or acceptance threshold changed to fit the coarse result.
