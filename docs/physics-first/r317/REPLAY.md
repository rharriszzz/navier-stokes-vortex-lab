# Reproduce the local transfers

[Scientific R317](../LOCAL_TRANSFER.md) is request R337. Start at the repository root. First repeat [R316 and its prerequisites](../r316/REPLAY.md) through the last figure. Run the R308 and R309 blocks in the same shell, then R310 through R316 in order with their own scratch directories. Stop at any failed control, mismatch or resource limit. The [plan](PLAN.md) fixes the scope. The new commands check inputs and local identities without launching earlier drivers.

On PC/WSL2 daisy the water interpreter is Python 3.12.16 with NumPy 2.5.5 and the local SciPy 1.17.1 path below. Omit the PYTHONPATH line if SciPy is already installed there. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Figure byte equality depends on the environment. Use ignored disk scratch. The commands require fresh output paths.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r317.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r317
(
  ulimit -v 1572864
  timeout 120 "$wp" -m unittest -v tests.test_local_transfer
  /usr/bin/time -v -o "$scratch/construct.txt" timeout 120 "$wp" -m physics_first.local_transfer \
    "$scratch/cuts.json"
  cmp "$ev/cuts.json" "$scratch/cuts.json"
  /usr/bin/time -v -o "$scratch/check.txt" timeout 120 "$wp" -m physics_first.local_transfer_check \
    "$scratch/cuts.json" "$scratch/controls.json"
  cmp "$ev/controls.json" "$scratch/controls.json"
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 120 python3 \
    -m physics_first.plot_local_transfer "$scratch/controls.json" "$scratch/energy.png"
  cmp "$ev/energy.png" "$scratch/energy.png"
)
```

## Reading the files

- [Construction](../../../physics_first/local_transfer.py) checks digests of the [source products](../r315/witness.json), R316 controls and signed archive, and the plan. [cuts.json](cuts.json) contains the additions only. Each row lists two or three (x,y) input offsets from the cut center in half spacings, then the signed coefficient. Multiply the specified velocities once per slot, including repeats. Sum the weighted products and multiply by density. Use **one** xy table for both cross fluxes.
- For the arrays indexed [row,column] place the cell center at (2 column, 2 row). Add (2,0), (1,1), (0,2), (1,0) or (0,1) for the positive xx, xy, yy, kx or ky cut. After applying the saved offsets an odd x selects u and an odd y selects v. Divide both resulting coordinates by two with floor rounding to get the column and row. The rate is minus the backward difference of the fluxes divided by h, summed over directions.
- [Independent verification](../../../physics_first/local_transfer_check.py) imports the earlier rate evaluators and reads the cut file directly. [controls.json](controls.json) gives dimensions, coefficient counts, tests of Q and R301 + Q, signed powers and cross totals. The first two torque entries use loads about (0,0) and (7/3,−5/4). The third subtracts the xy total from yx. Torque and cross totals are omitted as empty lists on periodic data. Density is 3, h is 1/2. Powers include area. Each pair of component entries lists x before y.
- The compact fields are the R304 stream and general examples, the pair u = 1 and v = 2 at index (5,5), and x reflections of all three. The periodic cases use u = (x²+2y+1)/3 and v = (3x+y²−xy)/5 for integer column x and row y. Each reported region uses (5,5), (6,5) and (6,6) in (column,row) order on the compact fields. On periodic data use column zero and the last column's row zero. Further checks use the complement, points with (x+2y) mod 3 unequal to 1, and the entire grid.
- Region sides give signed receipts for west, east, south and north, multiplied by h. Rate is the independent integral over the region. The pair map lists nonzero column, row, value triples for h times each kinetic flux and h² times the cell rate. The [diagram](../../../physics_first/plot_local_transfer.py) reads the map for Q alone.

## Checks on daisy

All 245 prerequisite tests and [16 new tests](../../../tests/test_local_transfer.py) passed. R301, R302 and R304–R313 measurements, six archives, ten figures, both R314 JSON files, both R315 JSON files and figure, and R316 controls, signed archive and figure reproduced byte for byte. The new tests include order independence, prefix signs, midpoint ties, damaged moments, symmetry, placement, missing mass work, changed signs and products, sparse and periodic identities, saved outputs and input digests. No historical full suite or time integration.

[Timings](resources.txt) for construction, independent verification and plotting were 0.03, 2.49 and 0.41 seconds respectively. Maximum resident memory was 134,888 KiB with zero reported swaps. Paths are abbreviated. Timings are outside byte comparisons.
