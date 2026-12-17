# Reproduce the smooth vortex torque comparison

[Scientific R305](../ELLIPTIC_TORQUE.md) is request R322. Run from the repository root. PC/WSL2 daisy used water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Omit the PYTHONPATH line when SciPy is already installed. Plotting used system Python 3.14.4 with Matplotlib 3.10.7. Binary comparisons can depend on platform and package versions.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d /tmp/vortex-r305.XXXXXXXX)
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r305
"$wp" -m unittest -v tests.test_elliptic_torque tests.test_isolated_torque \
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
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.elliptic_torque_check "$scratch/controls.json"
cmp "$ev/controls.json" "$scratch/controls.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_torque \
  "$scratch/controls.json" "$scratch/torque.png"
cmp "$ev/torque.png" "$scratch/torque.png"
```

## How to read the measurements

- The [driver](../../../physics_first/elliptic_torque_check.py) first runs [R304](../r304/REPLAY.md) including R301 and R302 with all original limits. The [measurements](controls.json) contain the earlier gate summaries and R304 stop reason. The commands above also compare the three earlier full reports and the R304 plot. Exit 1 stops the driver at a failed numerical control. An active margin raises an exception. Exit 0 means the comparison completed.
- The [sampler](../../../physics_first/elliptic_torque.py) centers the 113², 225² and 449² lattices at the origin. The positive x and y face velocities use backward differences of corner ψ with signs − and + in y and x respectively. The width of each normal-velocity average is h. The zero margin makes the extra positive faces outside the last centers inactive. The outer square is a computational patch with no physical wall.
- In each case, `angular_momentum` is the moment of the face momenta and `stream_moment` comes from summing ψ. Compare with `continuum_kg_m_s`. All three are angular momenta per depth. The direct `torque_rates` uses conservative momentum rates with the center of the square as origin. The second origin for `torque_shifted` is its lower left center. The [shared budget](../../../physics_first/isolated_torque.py) now accepts real or exact rational arrays. R304 keeps the sparse corner list. Here `torque_corner_sum` sums those contributions before writing.
- Each integrated cross flux in `cuts` includes both crossings of a long transfer. Subtracting xy from yx gives `torque_cuts`. The independent `prediction.torque` applies undivided second differences to the two corner velocities. These are predictions of the **discrete** torque in N at the given spacing. The separate `limit_N_m2` comes from the continuum integral and applies to T/h². For the two tilted R302 cases per grid, `relative_coefficient_error` is the measured coefficient divided by its signed limit minus one. The order uses consecutive torque magnitudes.
- `divergence` is the peak absolute cell density rate divided by density. `power.net` includes the contribution from changing face density. `local_errors` compares finite cut fluxes with the mass flux and local density, momentum and kinetic rates. The [fixed normalizations](../ELLIPTIC_TORQUE.md#comparison-fixed-before-measurement) give `scaled_errors`. Reflection compares −22.5° to +22.5° at fixed positive spin. `relative_to_diffusion` is the signed fractional rate divided by ν/A² for the R303 Gaussian width A. Multiply by 100 for the [figure](torque.png). The [plotter](../../../physics_first/plot_elliptic_torque.py) draws schematic streamlines from the semiaxes and plots the measured rate ratios.
- The [seven tests](../../../tests/test_elliptic_torque.py) integrate the velocity and the Cartesian Hessian product independently on the disk, check the central vorticity and face samples, compare torque signs, symmetry and magnitudes, and exercise failed checks including incomplete long transfers and inadequate margins.

The original [timed comparison](resources.txt), including prerequisites, took 11.79 s with 206,628 KiB peak RSS and zero reported swaps. Timing is excluded from byte comparisons.

All 107 targeted tests passed. The documented replay reproduced the R301, R302, R304 and R305 measurements and both torque figures byte for byte on daisy.
