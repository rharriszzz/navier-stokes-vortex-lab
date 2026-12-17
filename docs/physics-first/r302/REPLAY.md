# Reproduce the two-interval comparison

[Scientific R302](../TWO_INTERVAL.md) resumes R314 on R317–R318. The [staggered flux](../../../physics_first/flux_work.py) and [driver](../../../physics_first/flux_work_check.py) default to zero weight. The flag below selects the exact fraction −1/6 for rational data and its binary64 value on floating arrays. The [figure](transfer.png) uses the [plotter](../../../physics_first/plot_two_interval.py) and the three sets of measurements. The R294 water solver and the R300–R301 archives are unchanged.

Run from the repository root. On daisy the water environment used Python 3.12.16, NumPy 2.5.5, CoolProp 7.2.0 and SciPy 1.17.1. Omit the cache line when SciPy is installed. The long double derivative uses Linux x86_64 extended precision. Plotting used system Python 3.14.4 with Matplotlib 3.10.7. Binary comparisons can depend on platform and package versions.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d /tmp/vortex-r302.XXXXXXXX)
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r302
"$wp" -m unittest -v tests.test_two_interval tests.test_flux_work tests.test_split_work \
  tests.test_tilted_shear tests.test_disk_kinetic tests.test_disk_circulation \
  tests.test_disk_spokes tests.test_disk_staggered tests.test_disk_mass_balance \
  tests.test_rotating_disk tests.test_liquid_imex_2d tests.test_water_shear \
  tests.test_liquid_imex tests.test_water_acoustics
"$wp" -m physics_first.split_work_check "$scratch/r300.json"
cmp docs/physics-first/r300/controls.json "$scratch/r300.json"
"$wp" -m physics_first.flux_work_check "$scratch/r301.json"
cmp docs/physics-first/r301/controls.json "$scratch/r301.json"
"$wp" -m physics_first.flux_work_check --two-interval "$scratch/r302.json"
cmp "$ev/controls.json" "$scratch/r302.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_two_interval \
  "$scratch/r300.json" "$scratch/r301.json" "$scratch/r302.json" "$scratch/transfer.png"
cmp "$ev/transfer.png" "$scratch/transfer.png"
```

## Checks and measurements

- The [seven additional tests](../../../tests/test_two_interval.py) include a rational check that deposits each short and long link directly on the endpoints, tallies the cuts separately and compares both to the implementation. It uses seed 302 on a 5 × 7 periodic rectangle, h = 2/9 and ρ = 5/3. A constant transporting flux yields the fourth-order centered derivative. A second weight tests the independence of the energy identity from the tuning. Other tests check the exact single-wave symbol, mixed harmonics, disturbed energy and stopping on a failed local power check.
- Use the [R301 control definitions and scales](../r301/REPLAY.md#how-to-read-the-archive). The R294 comparison is a zero-weight control. For R302, `cut_mass_i` compares the sum of the signed crossing fluxes with the original dual mass flux for each component, divided by the peak original flux with floor one. Local power uses the same two cuts as momentum. The `corrected` errors compare acceleration with the original R297 rotational formula minus the discrete divergence of [δP](../TWO_INTERVAL.md#which-weight-cancels-the-error) divided by density. This second calculation uses only differences of velocities and sums of adjacent fluxes.
- In [controls.json](controls.json), `shear_levels` records the same (3,4) inputs and signed coefficients as R301. The sine and cosine phases are those of the native faces and corners, respectively. The new order-two prediction vanishes so the measured RMS already gives the residual. Compare with [R301](../r301/controls.json) by profile and grid. Each level includes [R300](../r300/controls.json) for the split and matched control.
- The disturbance directions, base signs and amplitudes use the [R300 recipe](../r300/REPLAY.md#reading-the-evidence). For each base and each signed perturbation the driver holds the density and momentum rates fixed while independently differencing the R294 scalar kinetic sum. It extrapolates the last three of six centered differences as in R301. These evaluations follow a line through one input state and never advance the solution in time.
- Exit 1 records a failed control. A changed input specification, unresolved probe or nonpositive derivative sample raises an error. Exit 0 indicates the static comparison finished. The [timed measurement](resources.txt) took 6.17 seconds, peaked at 206,100 KiB RSS and reported zero swaps. Timing is excluded from the binary comparisons.

All 86 targeted tests passed. The R300, R301 and R302 measurement files and the R302 plot reproduced byte for byte.
