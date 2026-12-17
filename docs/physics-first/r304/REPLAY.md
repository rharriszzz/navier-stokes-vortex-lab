# Reproduce the isolated torque check

[Scientific R304](../ISOLATED_TORQUE.md) is request R321. Run from the repository root. PC/WSL2 daisy used the water Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1 and CoolProp 7.2.0. Omit the cache line if SciPy is installed. The plot used system Python 3.14.4 with Matplotlib 3.10.7. Byte comparisons can depend on the platform and package versions, especially the earlier floating-point measurements and the figure.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d "$PWD/vortex-r304.XXXXXXXX")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r304
"$wp" -m unittest -v tests.test_isolated_torque tests.test_circular_transfer \
  tests.test_two_interval tests.test_flux_work tests.test_split_work \
  tests.test_tilted_shear tests.test_disk_kinetic tests.test_disk_circulation \
  tests.test_disk_spokes tests.test_disk_staggered tests.test_disk_mass_balance \
  tests.test_rotating_disk tests.test_liquid_imex_2d tests.test_water_shear \
  tests.test_liquid_imex tests.test_water_acoustics
"$wp" -m physics_first.flux_work_check "$scratch/r301.json"
cmp docs/physics-first/r301/controls.json "$scratch/r301.json"
"$wp" -m physics_first.flux_work_check --two-interval "$scratch/r302.json"
cmp docs/physics-first/r302/controls.json "$scratch/r302.json"
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.isolated_torque_check "$scratch/controls.json"
cmp "$ev/controls.json" "$scratch/controls.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_isolated_torque \
  "$scratch/controls.json" "$scratch/torque.png"
cmp "$ev/torque.png" "$scratch/torque.png"
```

All 100 targeted tests passed. R301, R302 and R304 measurements and the [figure](torque.png) reproduced byte for byte. The [timed run](resources.txt) including prerequisites took 12.11 s and peaked at 205,920 KiB RSS with zero reported swaps. Timing is excluded from the byte comparisons.

## Reading the evidence

- The [driver](../../../physics_first/isolated_torque_check.py) repeats the [R301](../r301/REPLAY.md) and [R302](../r302/REPLAY.md) prerequisites, shears and disturbed work comparisons with their original limits. It reads the R300 input specification. The [JSON](controls.json) records gate summaries. The commands above also check both full reports against the archives.
- The compact examples use exact fractions with h = ρ = 1, pressure 3 everywhere and no stress. The 13 rows and 15 columns increase with y and x. Array entries are indexed from zero. The relative origin of both examples in the report is at index (5, 5). Sparse triples in the JSON list **x index, y index, value**. The last entry is an exact fraction string. The u and v entries are at the positive x and y faces. The corner contributions are at (x+½, y+½).
- The [budget](../../../physics_first/isolated_torque.py) requires a four-index zero margin on every input side and checks the outermost rates and fluxes for zero. The [original rates](../../../physics_first/flux_work.py) use periodic indexing. The separate finite tally never wraps. Each signed link contributes mass q, momentum q(l+r)/2 and kinetic flux qlr/2 for endpoint velocities l and r on every cut crossed. Local errors compare cut mass to the original dual mass flux and the three negative flux differences to the face density, momentum and kinetic rates. Every error must vanish exactly.
- In each cross direction, `total` must equal `short + 2*long_once`. The first direction letter identifies the momentum component and the second the direction of transport. The integrated difference is `torque_cuts`. Compare it with `torque_rates`, the shifted-origin result, the sum of `torque_by_corner` and the [second-difference prediction](../ISOLATED_TORQUE.md#when-the-two-contributions-cancel). The reflected field reverses x about column 7. For u, reverse the sign and send column i to 13−i. For v, send i to 14−i. All eight measurements include exact mass, linear momentum and power checks.
- A failed control stops the comparisons with exit 1. An inadequate margin raises an error. Exit 0 means the measurements completed, including the counterexamples. The [seven new tests](../../../tests/test_isolated_torque.py) cover signed lever arms, nonunit scaling, a general rectangular input, boundary rejection, a missed long crossing, nonzero density work and forced stops. The [plotter](../../../physics_first/plot_isolated_torque.py) reads the saved stream velocities and corner torques only.
