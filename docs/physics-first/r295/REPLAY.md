# Reproduce the R295 release stop

Use the repository root and the [R292 field archive](../r292/fields.zip), SHA-256 `1aa725655eb3102e0eface9b4e9559fd403da319cdb9f3904c923858282d062b`. The run on PC/WSL2 daisy used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. The existing water interpreter supplied NumPy and CoolProp. The matching SciPy wheel was already in the local uv cache. The figure used system Python with Matplotlib. [Interpretation](../DISK_STAGGERED_RELEASE.md)

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
# Omit this line if SciPy is installed in the water environment.
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
ev=docs/physics-first/r295
out=$(mktemp -d)
"$wp" -m unittest -v tests.test_disk_staggered tests.test_disk_mass_balance \
  tests.test_rotating_disk tests.test_liquid_imex_2d tests.test_water_shear \
  tests.test_liquid_imex tests.test_water_acoustics
status=0
/usr/bin/time -v -o "$out/resources.txt" "$wp" -m physics_first.disk_staggered_check "$out" || status=$?
test "$status" -eq 1
cmp "$ev/release.json" "$out/release.json"
cmp "$ev/core.npz" "$out/core.npz"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_disk_staggered "$out" "$out/balance.png"
cmp "$out/balance.png" "$ev/balance.png"
```

Exit 1 after writing both data files indicates a failed physical screen. Check that the only false gate in [release.json](release.json) is `midpoint_radial`. The original nodal screen passed. The first measurement printed the larger midpoint RMS alongside it. We added the midpoint gate and force decomposition before any time advance. We also corrected the wall moment quadrature. The same release gave identical radial values on all evaluations. The archived [timing](resources.txt) covers the final release and diagnostics, 8.89 s, 1,336,900 KiB peak RSS and zero reported swaps. A fresh replay reproduced both files and the [figure](balance.png) byte for byte. All 34 targeted tests passed.

[Core archive](core.npz) contains only the initial state diagnostics, with SI units. The first group uses the 173,712 momentum points in 0 < r ≤ 30 mm. The second uses the 3,560 strong cells selected by the R292 quarter-peak mask.

- `point_id` indexes Grid.mid, `xy_m` gives Cartesian coordinates, `area_m2` gives the momentum area and `spoke` identifies internal edges. Project `acceleration_m_s2` on the outward unit radius to reproduce the signed total. The four `radial_` terms pressure, advection, stress and compression sum to that value. Compression denotes the conservative density-rate correction. `radial_smooth_control` is the separate constant-density pressure plus advection control. Each scalar is in m/s².
- `cell_id` indexes Grid.quads. Each `rate_` array is the signed oriented line integral of one acceleration contribution divided by the release circulation, in s⁻¹. `rate_total` uses the unsplit acceleration. `reference_s` gives the smooth constant-property viscous prediction in s⁻¹.

No SU2 executable, restart generator, new time step, or external data download is needed.
