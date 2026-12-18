# Reproduce the cell energy comparison

[Scientific R318](../CELL_ENERGY.md) is request R338. From the project root first reproduce [R317 and its prerequisites](../r317/REPLAY.md). Run R308 and R309 in the same shell, then R310 through R317 in sequence with separate scratch directories. Stop on a failed control, mismatch or resource limit. The new driver checks input digests and runs the [fixed comparison](PLAN.md). It never launches the preceding drivers.

On PC/WSL2 daisy the numerical environment had Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and 64 significand bits in long double. The SciPy path is local to daisy. Omit the PYTHONPATH export if the package is installed with the interpreter. Plotting used system Python 3.14.4 with Matplotlib 3.10.7. Byte equality depends on that environment. Use ignored checkout scratch to avoid the nearly full /tmp.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r318.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r318
(
  ulimit -v 1572864
  /usr/bin/time -v -o "$scratch/test.txt" timeout 120 "$wp" -m unittest -v tests.test_cell_energy
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 120 "$wp" -m physics_first.cell_energy_check \
    "$scratch/r318"
  for file in controls.json sources.npz; do cmp "$ev/$file" "$scratch/r318/$file"; done
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 120 python3 \
    -m physics_first.plot_cell_energy "$scratch/r318" "$scratch/r318/heating.png"
  cmp "$ev/heating.png" "$scratch/r318/heating.png"
)
```

## Evidence

- The [diagnostic](../../../physics_first/cell_energy.py) computes the original and matched kinetic transfers and differentiates face storage. The [driver](../../../physics_first/cell_energy_check.py) uses the original [R294](../../../physics_first/liquid_imex_2d.py) slow and fluxes routines separately with viscosity and conduction set to zero and a uniform pressure increment. No step is taken.
- [controls.json](controls.json) contains exact values as fractions. In coefficients, each leading row lists three (velocity component, x derivative order, y derivative order) triples and their multiplier. Components 0 and 1 denote u and v. Multiply the three derivatives at the cell center and the coefficient, sum rows and multiply by ρh². The original, stored, residual and matched counts are after collecting products.
- In exact, use the [R317 fields, masks and conventions](../r317/REPLAY.md#reading-the-files). The added 4 × 5 constant field uses the periodic mask. Each map lists nonzero (column, row, h²S) triples. Min, max, net and region values include h². The boundary receipts from the difference of kinetic fluxes include h and follow west, east, south, north order. Max density rate and matched maximum are per volume. The additional column example specializes the coefficients to unit density and spacing with vertical speed one in column zero only and horizontal speed one everywhere. The entries correspond to columns −2 through +2, checked directly on a 3 × 9 periodic grid.
- In waves the values are per volume. The [array archive](sources.npz) uses keys R301_n and R301_plus_Q_n for n = 64, 128, 256. Append _leading for the corresponding h² prediction. Arrays have y rows and x columns, origin at [0,0]. The [figure](heating.png) uses the column example and both 128² arrays. The uniform enthalpy terms cancel analytically in the reported residuals. A second calculation keeps them through the final subtraction.
- The production field is the largest scaled difference in the R294 binary64 checks. Use a floor of one, peak absolute reference kinetic flux per component for the kinetic part and peak absolute returned flux over all entries for the full comparison. Divide the flux scale by h for rates. The wave full_flux_gap uses the peak ambient pressure flux divided by h. The reference_gap compares with the extended-precision cell polynomial in absolute units.

## Checks on daisy

All 261 prerequisite tests and [16 new tests](../../../tests/test_cell_energy.py) passed. The replay reproduced R301, R302 and R304–R313 measurements, six archives, ten figures, R314 and R315 JSON files, the R315 figure, R316 data and figure, both R317 JSON files and figure, and the three R318 outputs byte for byte. Tests include a single active face, a carried shear with signed jumps across the seam, missing density work, mismatched and damaged transfers, closed flux circulation, reflected patches, altered moments, invalid samples, signed wave symmetry and saved outputs. No historical full suite or new time evolution.

An intermediate plot command pointed at an empty scratch directory and exited 1. Its standard error was discarded. The [timing log](resources.txt) retains that exit and the subsequent successful commands with abbreviated paths. The plotting input must be the directory created by the driver. With the verified input, the driver took 3.14 s, the plot 0.45 s and the tests 2.66 s. Peak resident memory was 188,980 KiB with zero reported swaps. Timing varies and is outside the byte comparisons.
