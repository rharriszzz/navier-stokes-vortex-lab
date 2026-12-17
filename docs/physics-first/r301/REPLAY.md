# Reproduce the static staggered flux comparison

[Scientific R301, request R313](../FLUX_WORK.md) tests [the spatial transport](../../../physics_first/flux_work.py) and [control driver](../../../physics_first/flux_work_check.py) against [R294](../../../physics_first/liquid_imex_2d.py) and the archived [R300 inputs and measurements](../r300/REPLAY.md). The [plotter](../../../physics_first/plot_flux_work.py) reads both measurement files. The shared [R298 axial profiles](../../../physics_first/disk_kinetic_check.py) were moved into a helper. R294, R297 and R300 operators and evidence are unchanged.

Run from the root on daisy. Water Python 3.12.16 used NumPy 2.5.5, CoolProp 7.2.0 and cached SciPy 1.17.1. Omit the cache line if SciPy is installed. The scalar derivative uses NumPy long double on Linux x86_64. Other platforms may have different precision. Plotting used system Python 3.14.4 and Matplotlib 3.10.7.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d /tmp/vortex-r301.XXXXXXXX)
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r301
"$wp" -m unittest -v tests.test_flux_work tests.test_split_work tests.test_tilted_shear \
  tests.test_disk_kinetic tests.test_disk_circulation tests.test_disk_spokes \
  tests.test_disk_staggered tests.test_disk_mass_balance tests.test_rotating_disk \
  tests.test_liquid_imex_2d tests.test_water_shear tests.test_liquid_imex tests.test_water_acoustics
"$wp" -m physics_first.disk_kinetic_check "$scratch/r298"
cmp docs/physics-first/r298/controls.json "$scratch/r298/controls.json"
"$wp" -m physics_first.split_work_check "$scratch/r300.json"
cmp docs/physics-first/r300/controls.json "$scratch/r300.json"
"$wp" -m physics_first.flux_work_check "$scratch/r301.json"
cmp "$ev/controls.json" "$scratch/r301.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_flux_work \
  "$scratch/r301.json" "$scratch/r300.json" "$scratch/flux.png"
cmp "$ev/flux.png" "$scratch/flux.png"
```

The [timed measurement](resources.txt) took 6.05 s at 210,712 KiB peak RSS with zero reported swaps. Exclude timing from byte comparisons. The [seven new tests](../../../tests/test_flux_work.py) use rational comparisons, an independent interface deposition, trigonometric error coefficients, the R298 sine record, the signed disturbance and stop paths. An initial negative control used just the x face at (0,0), where the density rate happened to vanish. The final test checks the exact missing term at every face, including zeros. Omitting it changes 29 of 35 x components and 33 of 35 y components on this input. The scientific thresholds were unchanged.

## How to read the archive

- [Measurements](controls.json) start with the original R297 prerequisites, exact axial profiles and finite interior checks. The latter use the R297 225² lattice, 0.3125 mm spacing and 30 mm mask for pressure and rigid rotation. The affine density check omits the periodic seam. The 5 × 7 reference uses seed 301 with zero density perturbation, ambient internal energy, two nonsymmetric momentum arrays and zero viscosity and conduction. It compares x and y mass fluxes, then xx, xy, yx, yy momentum fluxes with R294 at zero pressure perturbation. The 225² random power check uses seed 298 and density 998.
- Normalize global conservation by the sum of absolute terms and field errors by peak reference values, with a floor of one. Dual density and local kinetic flux checks use the peak corresponding flux divided by h. The random acceleration identity uses peak acceleration. For nearly canceling smooth forces the scale is peak component speed squared divided by h. Also record absolute differences. The original R297 test retains its own normalizations.
- The dimensionless shears and probes use the [R300 conventions](../r300/REPLAY.md#reading-the-evidence). The R300 grid levels, directions, amplitudes, mode and disturbance norms are checked against the archive. Both signed directions use the R300 sampler and probe code. Each of the eight base states has four signed pairs. The [figure](flux.png) uses the four recorded cosine coefficients of curl on the mixed 512² grid and the original direction's measured net kinetic powers.
- For the scalar derivative use R294's cell kinetic sum at r = 1 ± τ ṙ and m = e ± τ ṁ. These evaluations keep the two tendencies fixed. Use centered differences from τ = 1/128 to 1/4096. For the last three slopes A, B and C use (A − 20B + 64C)/45 to eliminate the order-two and order-four errors. R294's specific kinetic energy involves division by face density. A cubic truncation argument from R300 would be insufficient here.
- Exit 1 stops on a failed prerequisite, shear control, work check or acceleration identity. A mismatched archive or nonpositive derivative sample raises an error. Exit 0 means the static comparison finished. No vortex matrix, release, wall or time step is performed by this driver.

All 79 targeted tests passed. Running the commands above reproduced the R298, R300 and R301 measurements and the R301 figure byte for byte.
