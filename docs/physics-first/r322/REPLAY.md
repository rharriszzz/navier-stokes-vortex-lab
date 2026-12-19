# Reproduce the coupled transfer test

[Scientific R322](../ISOBAR_PAIR.md) is request R342. Follow [R321 and its prerequisites](../r321/REPLAY.md) first. Run the R308 and R309 shell blocks together, then the R310 through R321 blocks in order. Stop at a failed prerequisite, independent control, unresolved contradiction or resource limit. The [driver](../../../physics_first/isobar_pair_check.py) checks digests of the [plan](PLAN.md), data and prior code. It never launches prior work.

Run from the repository root on PC/WSL2 daisy. Water Python 3.12.16 used NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and 64 significand bits in long double. Omit PYTHONPATH if SciPy is available there. System Python 3.14.4 with Matplotlib 3.10.7 produced the figure. Byte matches depend on the environment. Use fresh ignored disk scratch because /tmp is nearly full.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r322.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r322
(
  ulimit -v 1572864
  /usr/bin/time -v -o "$scratch/tests.txt" timeout 180 "$wp" -m unittest -v tests.test_isobar_pair
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 180 "$wp" -m physics_first.isobar_pair_check "$scratch/controls.json"
  cmp "$ev/controls.json" "$scratch/controls.json"
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 180 python3 \
    -m physics_first.plot_isobar_pair "$scratch/controls.json" "$scratch/pair.png"
  cmp "$ev/pair.png" "$scratch/pair.png"
)
```

## Reading the pair checks

The [construction](../../../physics_first/isobar_pair.py) evaluates the symmetric formula with fractions. The [controls](controls.json) store polynomial results as strings. Water entries are rounded for display after exact checks. The decimal intersection instead uses the [R320 table](../r320/isobar.csv) slope from two nearby isobar solves and the two tangent intercepts. The single-face pressure discrepancy is |J − G − q(M − r)| pₑ |w|/(rh) with that separate q. The [tests](../../../tests/test_isobar_pair.py) also recover the fraction of the density jump using the secant slope. The phase index goes from hot (0) to cold (128).

For water, pairs.extremes gives the value and first pair attaining it. The displacement is δ = M − mean density. The four sign_lost lists give pairs with nonpositive computed δ. The first two calculations independently round each of r, G, q to binary64. The third rounds the exact jumps ΔG and Δr before using binary64 slopes. The last uses the separate HEOS r, s and q values with the same equation of state. Its displacement uses its own mean. HEOS_energy_gap compares J with the two implementations' ambient energy references.

For the perturbation test let a = 10⁻⁸ kg/m³, b = 10⁻⁶ J/kg and e = 10⁻⁸ (|q_L|+|q_R|)/2. The change in Δq is at most 2e. The change in N = q̄ Δr − ΔG is bounded by

```text
e |Δr| + 2a (|q̄|+e) + Σ over L,R [a |s| + b (r+a)].
```

Count the sign as resolved only when both |Δq| and |N| exceed their bounds. This is a conservative test for independent numerical errors. It assigns no experimental uncertainty to the model.

## Checking the continuous isobar

The [interval evaluator](../../../physics_first/isobar_curvature.py) reuses the [Helmholtz expression](../../../physics_first/liquid_helmholtz_check.py) with the decimal coefficients supplied by the installed library. For density r and absolute temperature T, let f = R T α(r/r_c, T_c/T). Then p = r² fᵣ and e = f − T f_T. Subscripts below are ordinary independent partials in (r,T). Along a constant-pressure curve,

```text
T′ = −pᵣ / p_T
T″ = −(pᵣᵣ + 2 pᵣT T′ + p_TT T′²) / p_T
G″ = 2(eᵣ + e_T T′) + r(eᵣᵣ + 2 eᵣT T′ + e_TT T′² + e_T T″).
```

The shift disappears on differentiating twice. The code propagates bivariate Taylor coefficients through degree five and multiplies by the two factorials to recover derivatives. Terms above that degree cannot affect these derivatives. Values are decimal intervals at 36 digits. Widen rounded additions, products, reciprocals, logarithms and exponentials by one representable neighbor on each side. Enclose the rounded gas constant, reducing density and critical exponent too. The power series uses the binomial recurrence around a positive constant term, with the square handled by multiplication.

For each box evaluate derivatives over the box and again at its center. Starting from order four, intersect each direct bound with its center value plus the two coordinate offsets times bounds for the next derivatives. The mean value theorem on a segment to the center justifies each intersection. Subdivide boxes until the signs are strict or depth eight is reached. No polynomial interpolation of the isobar enters this test.

Eight boxes cover 997.7–998.7 kg/m³ and 291.15–295.15 K. Throughout, pᵣ at fixed T exceeds 2.15 MPa per kg/m³, p_T exceeds 384 kPa/K and cᵥ exceeds 4123 J/kg/K. At the low density and highest T the computed pressure is below −60 kPa. At the high density and lowest T it exceeds 321 kPa. Monotonicity therefore brackets exactly one 101325 Pa solution at every T in the interval. These corner evaluations only bracket the liquid branch. The continuous claim concerns the installed model on this branch. The 48-digit analytic derivatives at 18, 20 and 22 °C agreed with the isobar slopes differenced at ±0.001 K to within 5.25 × 10⁻⁹ relative in G″.

## Periodic storage and replay

The six R321 cases use repeated rows. The mixed case uses ABC / CAA / BCB in increasing row order. Each curve has 70 cells before the second datum. Cases store density, kinetic and internal rates on one representative row or the entire mixed array, plus integrated receipts on the 2 × 2 patch straddling both seams. The pressure rate and net inventories must vanish exactly. The old_dual_peak is the largest absolute component of acceleration with only the momentum cuts left on the old mass. The [plotter](../../../physics_first/plot_isobar_pair.py) uses the R320 curve, R321 required powers and R322 intersection and powers. It subtracts the chord through the two endpoint states from the curve and both tangents.

All 331 prerequisite tests passed. The 52 earlier outputs and the two new files matched byte for byte. The 22 new tests include changed inputs, parallel lines, transposition, both seams, constant flux corruption, a pressure perturbation with zero sum, interval checks and R294 storage and momentum routines. The final tests, driver and plot took 3.52, 21.38 and 0.60 s respectively with peak RSS at most 139700 KiB. [Timings](resources.txt) include the combined prerequisite script, polynomial and interval checks, first and expanded measurements, figure revisions and replay. The expanded records add individual sign losses and independent curvature checks. Verified all common results unchanged. No general momentum design, production edit, new time integration or full historical suite.
