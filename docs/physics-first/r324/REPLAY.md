# Reproduce the smooth translating patch

[Scientific R324](../SMOOTH_MOMENTS.md) is request R344. Follow the [R323 replay](../r323/REPLAY.md) and its prerequisites first. Start R308 and R309 in the same shell and follow the subsequent replay blocks through R323 in order. Stop at a failed prerequisite or independent control, unresolved contradiction or resource limit. The [reference code](../../../physics_first/smooth_isobar.py) checks the [plan](PLAN.md) and prior data and source digests. It does not start earlier runs.

PC/WSL2 daisy used water Python 3.12.16 with NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and long double with 64 significand bits. System Python 3.14.4 with Matplotlib 3.10.7 generated the figure. Run from the repository root. Omit PYTHONPATH if SciPy is installed in the water environment. Use ignored disk scratch because /tmp is nearly full. Byte comparisons depend on the environment.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r324.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r324
(
  ulimit -v 1572864
  /usr/bin/time -v -o "$scratch/tests.txt" timeout 420 "$wp" -m unittest -v tests.test_smooth_moments
  /usr/bin/time -v -o "$scratch/water.txt" timeout 420 "$wp" -m physics_first.smooth_isobar "$scratch/reference.json"
  gzip -dc "$ev/reference.json.gz" > "$scratch/saved.json"
  cmp "$scratch/saved.json" "$scratch/reference.json"
  /usr/bin/time -v -o "$scratch/driver.txt" timeout 420 "$wp" -m physics_first.smooth_moments_check \
    "$scratch/reference.json" "$scratch/controls.json"
  cmp "$ev/controls.json" "$scratch/controls.json"
  /usr/bin/time -v -o "$scratch/plot.txt" env -u PYTHONPATH MPLBACKEND=Agg timeout 420 python3 \
    -m physics_first.plot_smooth_moments "$scratch/controls.json" "$scratch/patch.png"
  cmp "$ev/patch.png" "$scratch/patch.png"
)
```

For an inspection without regenerating the water table, decompress the [archive](reference.json.gz) to reference.json. The driver checks the uncompressed SHA-256. This shortcut omits the water replay. The archive was created with `gzip -n -9`.

## Small-jump precision

The archive contains checks and 531 rows keyed by 2304z. These include the center and the common exterior. Each row gives lower and upper decimal endpoints for density r, shifted energy density G, tangent slope q and the two pressure derivatives pᵣ at fixed e and pₑ at fixed r. The reported max_width array follows this order. The HEOS_gaps entries are absolute differences in density and specific energy, relative differences in pᵣ, pₑ and q, and absolute pressure discrepancies on PT and density-energy flashes. All states passed the liquid checks. Density and specific energy agreed within 6.22 × 10⁻¹¹ kg/m³ and 1.13 × 10⁻⁷ J/kg. The [R320 reference](../r320/isobar.csv) was also checked at 18, 20 and 22 °C. Both implementations use the installed water model.

1. Enclose T using the integer radius and directed decimal intervals. Use [R320](../../../physics_first/water_isobar.py) to find an approximate root c at the midpoint temperature. Evaluate the [R322 interval derivatives](../r322/REPLAY.md#checking-the-continuous-isobar) of specific Helmholtz energy f at c over that temperature interval.
2. The exact density satisfies r = c + [101325 − p(c,T)]/pᵣ(ξ,T) at some intermediate density ξ. Here the derivative holds T fixed. Start with the verified bounds 2.15 to 2.22 MPa per kg/m³. Evaluate the derivatives again on the hull of c and the resulting interval. Intersect with the sharper density enclosure from that hull's pressure derivative. Use the mean value theorem again to transport each derivative of f from c to r, then check that r² fᵣ encloses 101325 Pa. Compute e = f − T f_T, s = e − e₀, G = rs and q = s − r pᵣ/pₑ using the pressure derivatives in density-energy coordinates. The energy datum e₀ has its own enclosure at 20 °C.
3. For each unequal pair use the full unrounded input intervals. Intersect δ = (mean(q) Δr − ΔG)/Δq with [−max|Δr|/2, +max|Δr|/2]. When Δq can include zero, use the bracket alone. The bracket follows from the verified strict sign of G″. Count a sign as unresolved when the interval includes zero. Identical samples have δ = 0.
4. Separately use interval midpoints as exact rational R322 inputs, using the exterior when the entire temperature deficit is below 10⁻¹⁵ K. Compute each [pair](../../../physics_first/isobar_pair.py) exactly, then round its mass and energy for grid arithmetic. Sum the decimal displacements separately by face multiplicity. The grid uses actual long double values at each face.

In [controls.json](controls.json), bounds.face_counts reports unequal faces, unresolved signs, pairs rounded to equality and an absolute bound on the unresolved part of Σδ in each direction. At 0.5 mm on the ellipse the two unresolved contributions are each below 7.93 × 10⁻²⁴ kg/m³. The unrounded intervals cover the entire patch including those faces. The state_bounds entries compare those directed sums with the 56-digit displacement calculation after scaling to the two first moment errors and torque. The integrated entries compare the intervals with the measured results and add the full audit tolerances. The velocity bounds propagate the mass uncertainty through division. These numerical allowances do not estimate uncertainty in physical water properties.

## Independent spatial prediction

The radial integrals use fresh liquid solves at Gauss–Legendre nodes in z. Differentiate the constant-pressure constraint p(r,T(r)) = 101325 three times and G = r(e−e₀) along it. The [implementation](../../../physics_first/smooth_isobar.py) uses Helmholtz derivatives through degree four. For a separate check integrate by parts using L = log(−G″/5000000) with G″ in SI units. With subscripts z for radial derivatives,

```text
C = (π/6) ∫ z r_z L_z dz = −(π/6) ∫ (r_z + z r_zz) L dz.
```

The endpoint product vanishes because z is zero at the center and the profile is flat at the exterior. This second form avoids G‴. The 64 and 112 node mass and coefficient calculations and both coefficient formulas agreed to 4.72 × 10⁻¹³ relative or better. This is a quadrature check. The interval bounds on grid errors are independent of this integral.

## Finite balances

The [diagnostic](../../../physics_first/smooth_moments.py) computes flux differences and independently deposits transfers on interior cuts without wrap. It checks both outer layers against the moving exterior for each field and each cut separately. Each cell center is at ((i−n/2)h,(j−n/2)h) for integer indices 0 through n. Stored momenta are half a spacing farther along their own directions, leaving the perpendicular arms unchanged. Torque is positive counterclockwise. The angular rate uses x times the vertical momentum rate minus y times the horizontal rate. The two cross entries use y momentum crossing x cuts and x momentum crossing y cuts in that order.

For velocity component i use the average of the two adjoining mass transfers on each dual cut. Verify kinetic flux separately from its divergence with weights (1,2,1) times speed squared over eight along each momentum component. Check the derivative of stored face kinetic energy and the independent pressure differential against internal power minus q times density rate. The [driver](../../../physics_first/smooth_moments_check.py) compares both rules on all three shapes and all four spacings. In checks, each inventory pair gives peak local receipt mismatch and absolute integrated rate. The largest absolute integrated mass, component momentum, kinetic and shifted total energy rates were below 1.12 × 10⁻²² kg/(m s), 3.47 × 10⁻²⁴ N/m, 2.17 × 10⁻²⁵ W/m and 1.87 × 10⁻¹⁵ W/m respectively.

Each row's difference, relative_gap and refinement arrays give x and y first moment errors, torque, then x and y center velocity errors. Divide signed measured-minus-leading differences by the signed prediction for relative_gap. The [figure](patch.png) shows the magnitudes of the first three gaps as percentages. A null marks an undefined comparison or unresolved order. The circular torque is such a cancellation. The [plotter](../../../physics_first/plot_smooth_moments.py) checks the signed ratios before drawing.

## Verification

All 373 earlier and 17 [new tests](../../../tests/test_smooth_moments.py) passed. The separate 70-digit sum uses tangent intercepts, a 10⁻¹⁸ K tail cutoff and individual neighbors. It reproduced all 12 coupled excess masses, first moment errors and torques to 10⁻¹⁷ kg/m, 10⁻¹⁹ kg/s and 10⁻²⁰ N respectively. Tests include the original exact R322 assembly on a small block, manufactured derivatives, corruptions of the margin, momentum, pressure, cross sums and a kinetic circulation with zero divergence.

The 56 prior outputs and all three new outputs matched byte for byte, comparing the water JSON uncompressed. [Timings](resources.txt) include prerequisites, reference generation, the initial driver, the added state bounds and outward rounding of the unresolved bound, tests, figure wording revision and replay. All common measurements were unchanged. Final reference, driver and plot took 84.07, 1.34 and 0.41 s with peak RSS below 176000 KiB. No repair search, production change, new time integration or full historical suite.
