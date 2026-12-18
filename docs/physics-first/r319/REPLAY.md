# Reproduce pressure work with varying density

[Scientific R319](../PRESSURE_WORK.md) is request R339. From the repository root first reproduce [R318 and its prerequisites](../r318/REPLAY.md). Run the R308 and R309 shell blocks together, then R310 through R318 in sequence, each with its own scratch directory. Stop at a failed control, byte mismatch or resource limit. The R319 driver verifies digests before the [planned comparison](PLAN.md). It does not launch earlier experiments.

On PC/WSL2 daisy we used water Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and a long double with 64 significand bits. Omit the daisy-specific PYTHONPATH export if SciPy is installed directly. Plotting used system Python 3.14.4 with Matplotlib 3.10.7. Byte equality depends on the environment. Use ignored disk scratch because /tmp is nearly full. The driver and plotter require new output paths.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r319.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r319
(
  ulimit -v 1572864
  /usr/bin/time -v -o "$scratch/test.txt" timeout 120 "$wp" -m unittest -v tests.test_pressure_work
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 120 "$wp" -m physics_first.pressure_work_check \
    "$scratch/r319"
  for file in controls.json sources.npz; do cmp "$ev/$file" "$scratch/r319/$file"; done
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 120 python3 \
    -m physics_first.plot_pressure_work "$scratch/r319" "$scratch/r319/pressure.png"
  cmp "$ev/pressure.png" "$scratch/r319/pressure.png"
)
```

## Reading the evidence

- The [diagnostic](../../../physics_first/pressure_work.py) evaluates both total rates, advective and full kinetic power, dual continuity, the reference internal energy advection and compression. Positive rates mean gains. The [driver](../../../physics_first/pressure_work_check.py) compares independent signed deposits and calls the unchanged [R294 solver](../../../physics_first/liquid_imex_2d.py) with zero viscosity and conductivity. It supplies a manufactured pressure increment s/2. The original enthalpy comparison replaces the work arrays with the matched kinetic flux and uses the solver's returned mass, momentum and total fluxes. The second path assembles the split pressure and advection separately. There is no time advance.
- In [controls.json](controls.json), excess_coefficients gives the coefficient of w ρᵢ (p/ρ)ⱼ for the excess across one positive cut, with rows i and columns j in left, right order. The rational cases use unscaled units, apart from row_over_p0. Min, max and split_peak are rates per volume. Net, kinetic, compression and seam entries include cell area or boundary length. Seam covers rows and columns −1 and 0. The column array starts at the dense column, index zero. Positive x points right and positive y up.
- Smooth powers are divided by p₀ throughout. Source uses the original enthalpy. Split uses speed times mean pressure. Remainder subtracts the leading prediction from the signed source before taking norms. Orders are base-two logarithms of successive coarse-to-fine norm ratios. Means lists domain averages of total and exchange rates. Reference_gap is the peak difference between the binary64 source and separately sampled long-double jump calculation. In [sources.npz](sources.npz) use keys of the form translation_128_source or compression_256_split. Each case and size also has a leading array. Rows index y, columns x, with the origin at [0,0]. The [figure](pressure.png) closes the y = 0 slice by repeating the first sample at 2π.
- Production is the largest scaled difference from the solver checks. Use the peak absolute pressure, mass, momentum or energy flux as applicable, with floor one and division by h for rates. The energy scale includes peak absolute pressure times peak speed. Dual_gap and transport_gap use mass and advective kinetic flux scales separately. The largest production difference was below 9.75 × 10⁻¹⁶. The advective kinetic and dual mass checks stayed below 6.06 × 10⁻¹⁶.

## Test correction and replay

The planned exact controls and smooth driver passed. An additional unit test first asserted K̇ᵢ = ρ̇ᵢ/2 for the translating column. It failed in 12 of 21 cells. Column 1 gave 1/8 versus 1/4 expected. Column 2 gave 1/16 versus zero. This assertion had assigned the kinetic energy directly to the cell density. At unit rightward speed the two face shares give

```text
Kᵢ = (ρᵢ₋₁ + 2ρᵢ + ρᵢ₊₁)/8.
```

The corrected test checks the derivative of this formula, retains the discrepancy with ρ̇ᵢ/2, and checks the mass rates. A separate test applies the solver's linear storage map at unit speed to the density perturbation about a uniform base. Its result agrees exactly. The diagnostic, measurements and tolerances stayed unchanged.

All 277 prerequisite tests and [16 new tests](../../../tests/test_pressure_work.py) passed. Replayed 21 JSON files, eight array archives and 14 figures through R318, then the three new outputs byte for byte. [Timings](resources.txt) retain the first failing assertion's exit status and the subsequent corrected checks. The final replay took 1.96 s for tests, 1.03 s for the driver and 0.59 s for plotting. Peak resident memory across new commands was 182,948 KiB with zero reported swaps. Paths are abbreviated. Resource logs are outside the byte comparisons. No full historical suite or new time integration.
