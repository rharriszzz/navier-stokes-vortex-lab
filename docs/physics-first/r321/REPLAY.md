# Reproduce the three-column pressure constraint

[Scientific R321](../ISOBAR_BUDGET.md) is request R341. First follow [R320 and its prerequisites](../r320/REPLAY.md). Run the R308 and R309 shell blocks together in order, then the blocks for R310 through R320 sequentially, each creating fresh scratch. Stop on any failed control, mismatch or resource limit. The R321 driver verifies the [plan](PLAN.md), inputs and R320 bindings before the exact controls and the water test. It never launches earlier work.

These commands are for PC/WSL2 daisy, from the repository root. The water environment used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and 64 significand bits for long double. Omit the machine-specific PYTHONPATH if SciPy is already available. System Python 3.14.4 with Matplotlib 3.10.7 produced the figure. Byte matches are environment dependent. Use fresh ignored disk space because /tmp is nearly full.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r321.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r321
(
  ulimit -v 1572864
  /usr/bin/time -v -o "$scratch/tests.txt" timeout 180 "$wp" -m unittest -v tests.test_isobar_budget
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 180 "$wp" -m physics_first.isobar_budget_check "$scratch/controls.json"
  cmp "$ev/controls.json" "$scratch/controls.json"
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 180 python3 \
    -m physics_first.plot_isobar_budget "$scratch/controls.json" "$scratch/budget.png"
  cmp "$ev/budget.png" "$scratch/budget.png"
)
```

## Reading the evidence

- The [constraint](../../../physics_first/isobar_budget.py) needs only density, the slope of shifted internal energy density at fixed pressure, pₑ, horizontal speed and spacing. The [checker](../../../physics_first/isobar_budget_check.py) independently computes demand from the EOS differential, the sum over oriented edges and the actual mass and pressure rates of the R320 grid. All cells of the repeated rows are evaluated. The [18 tests](../../../tests/test_isobar_budget.py) include corrupted seam and pressure data, all 512 corner perturbations of a synthetic example, redistribution across rows and a 60-digit decimal reconstruction of the water bounds directly from the [CSV](../r320/isobar.csv).
- In [controls.json](controls.json), A,B,C are 1,2,4 for the three manufactured curves and 18,20,22 °C for water. The grid is n × n for a word of length n. The negative speed case uses ABC with both velocities negated. These are 61 cells per curve before the separate datum checks. Polynomial fractions are strings, RMS and seam readings are numbers. Water values are rounded for storage after exact fraction checks on the printed states. The HEOS checks and R294 solver comparison use binary64.
- The arrays mass, kinetic, demand and weights hold one row of ρ̇, K̇, qρ̇ and ρ/pₑ. The edge term at index i uses the face between i−1 and i, including the seam at index 0. The defect is a sum over one row in W/m³ for water. Multiply by n h² to obtain power_per_depth in W/m. The signed_peak is the uniform rate of minimum absolute peak. The least_squares vector attains the minimum RMS. Both are in Pa/s under the sole global constraint. The [figure](budget.png) uses powers integrated over entire columns.
- Seam values are net receipts on indices {−1,0} in both axes, multiplied by h², per unit depth. The [R320 balance checks](../../../physics_first/water_translation_check.py) compare separate face deposits, storage and exterior transfers. Solver is the largest discrepancy relative to the relevant maximum flux with floor one, divided by h for rates. The pressure perturbation passed to R294 is exactly zero. Water checks list HEOS samples in descending temperature order. The bound comparisons use the same order as each case.
- For independent absolute density errors ε and relative slope and pₑ errors δ, bound the density rate change by z = |u|ε/h. Each term of D changes by at most |qᵢ|[δ|ρ̇ᵢ| + (1+δ)z]. Subtract the sum of these bounds from |D|, clipping at zero. In both denominators increase every weight to (ρᵢ+ε)/[pₑᵢ(1−δ)]. The saved sensitivity values use the ABC order. They quantify robustness to the specified perturbations.

## Checks on daisy

All 313 prerequisite tests passed. All 23 JSON files, ten array archives, one CSV and 16 figures through R320 matched byte for byte. The 18 new tests passed and both new outputs matched byte for byte. The final tests, driver and plot took 1.83, 1.31 and 0.48 s, with at most 140580 KiB resident across those commands. [Resource records](resources.txt) include the combined prerequisite script, initial exact tests, initial driver, tests and plot revisions and final checks with scratch paths abbreviated. No new time evolution or historical full suite.
