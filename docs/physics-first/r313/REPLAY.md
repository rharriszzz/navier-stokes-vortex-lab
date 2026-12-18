# Reproduce the integrated work and torque checks

[Scientific R313](../TRANSPORT_BALANCES.md) is request R333. Run from the repository root. First reproduce [R312](../r312/REPLAY.md) and its linked predecessors. The R308 block covers the earlier checks required through that point. For R309 reuse its scratch directory. Give each subsequent driver a fresh output directory. The [R313 driver](../../../physics_first/transport_balances_check.py) checks the digests of the R305 measurements and R312 measurements and signed fields. It does not run the earlier drivers.

On daisy the numerical environment used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and a 64-bit long double significand. The SciPy path is local to this machine. Omit that export when SciPy is installed in the same environment. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Byte equivalence depends on the environment. Checkout scratch space avoids the nearly full /tmp on daisy.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r313.XXXXXXXX.out")
export scratch TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r313
"$wp" -m unittest -v tests.test_transport_balances
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.transport_balances_check "$scratch/r313"
cmp "$scratch/r313/controls.json" "$ev/controls.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_transport_balances \
  "$scratch/r313" "$scratch/r313/balances.png"
cmp "$scratch/r313/balances.png" "$ev/balances.png"
```

## Read the signed budgets

[controls.json](controls.json) contains nine periodic cases, four continuum integrations and twelve compact geometries with both weights in each grid budget. A failed prerequisite or control stops the driver with exit 1. Use only a complete report. The [plotter](../../../physics_first/plot_transport_balances.py) selects the positive 22.5° tilt at 0.3125 mm and the two 64² triads.

Each vector has x force, y force and power, followed by torque only for the finite vortex. Periodic entries are dimensionless averages. Compact grid entries use N/m, N/m, W/m and N. The [calculation](../../../physics_first/transport_balances.py) forms signed differences on the actual momentum faces before summing.

- In `point`, the periodic `continuum` vector uses the unaveraged fields. The eight R312 terms are coefficients **before** multiplication by h², contracted with point velocities. In `integrals` the corresponding compact `coefficients` include density and likewise omit h². Divide grid units by m² for these coefficients. The independent predictions are `spectral` for sampled power, `limit_N_m2` for the two-interval torque coefficient and `averaging_work` for the first work coefficient.
- In `stored`, `sample` uses the exact transverse accelerations. All eight leading terms **include** h² and use the stored velocities for work. R301 is averaging + interpolation + short. R302 is R301 + long, also curvature + covariance. Read the entries at full precision before rounding.
- For each method M, `M_grid` is the conservative total including the mass derivative. Check `M_grid` = `sample` + `M_error` + `M_density`. The second identity is `M_error` = M + `M_remainder`. The density term in the power split is positive one-half times the integrated Wᵢ²ṙᵢ. Here `M_error` measures the acceleration difference times density. The exact continuum integral vanishes.
- `checks` gives maximum absolute discrepancies with the [stated scalings](../TRANSPORT_BALANCES.md#checks-fixed-before-comparison). The periodic divergence is unscaled and checked separately against 64 N machine epsilons in each precision. For the compact grids use the R305 scales ρW²a, ρW³a and ρW²a² for force, power and torque with peak speed W and major semiaxis a. Orders are log₂ ratios of successive magnitudes. No order is assigned to a symmetry zero.

## Checks on daisy

The [new tests](../../../tests/test_transport_balances.py) cover independent wave quadrature and projections, exact rational moments, reversal, shear, the density sign on divergent data, finite moment arms, clipped segments, finite-cut torque, nonzero intermediate work, and rejection of insufficient margins, aliased inputs, wrong signs and altered evidence. The combined 201 tests passed. R301, R302 and R304–R312 measurements, six array archives and nine figures replayed byte for byte. The R313 measurements and figure also replayed byte for byte. The [timed comparison](resources.txt) took 6.62 s with peak RSS 381,328 KiB and zero reported swaps.

The [first run](initial-check.json) used the same driver command with a separate output directory. It stopped during the +22.5° integral before the compact grid comparison. The reference had erroneously set the two D terms to zero. The [independent radial calculation](../TRANSPORT_BALANCES.md#why-two-intermediate-work-terms-survive) evaluates the signed D from the original table. Verified all four continuum cases against that formula and added a regression test. No gate changed. The partial report preserves the failure and is excluded from the successful replay.

Direct periodic and compact budget discrepancies were below 3.27 × 10⁻¹⁷ absolute and 1.29 × 10⁻¹⁶ scaled respectively. Compact precision and reflection differences were below 7.55 × 10⁻¹⁷ scaled. The maximum normalized torque coefficient discrepancy between the compact faces and polar integrals was below 1.24 × 10⁻¹⁴. The largest endpoint versus integrated velocity discrepancy was 2.25 × 10⁻¹⁵ m/s or less.
