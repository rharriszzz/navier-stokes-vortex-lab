# Map the initial gain and loss of rotation

[Report and map](../RING_PARTITION.md) · [Preset checks](PLAN.md) · [Inputs](inputs.sha256) · [Measurement](../../../physics_first/ring_partition.py) · [Driver](../../../physics_first/ring_partition_check.py) · [Plot](../../../physics_first/plot_ring_partition.py) · [Tests](../../../tests/test_ring_partition.py) · [Archive tests](../../../tests/test_ring_partition_archive.py) · [Timings and hashes](resources.txt)

## Definitions

Take the [R339 left component](../r339/REPLAY.md#why-one-component-and-one-level-suffice) of signed w = ωᵧ at y = 0. Reuse the [R345 levels](../r345/budgets.csv) including both origins and every release and quadrature setting. The selected level encloses f Γ₀ at release. Use a = 2 mm and define X along the outward radial and Y along the flight axis, both in units of a from the geometric line. Y is the negative of the second [section coordinate](../../../physics_first/ring_sections.py). Both axes lie in the symmetry plane. Keep +ŷ as the physical normal throughout. Positive planar area in the chart uses counterclockwise traversal in X,Y.

With s = ∂ᵧuᵧ and d = ∂ₓuₓ + ∂zu_z the local rates are

```text
T = Dₜw = w s + ν (∂ₓₓw + ∂ᵧᵧw + ∂zzw)
Dₜ(dA) = d dA     d = −s
```

Compute s and d separately. The two shares are ∫₊1 dA / A and ∫₊w dA / C, where A and C are the marked area and signed circulation, and + denotes T > 0. Because w is positive on the whole component, the second quantity is also the proportion of the starting circulation on the gaining side. The two surfaces in different releases can contain different water.

For the [mean-rate check](../r345/REPLAY.md#what-the-mean-follows), write G = ∫₊T dA, H = ∫₋T dA, W = ∫w d dA. The minus subscript selects T < 0, so H is negative. Check each of G and H separately, their sum against the unsplit integral, and then

```text
Ċ = G + H + W = ν ∫ Δw dA
Ȧ = ∫ d dA
ṁ/m = (G+H)/C + (W/C − Ȧ/A)
```

The final parentheses account for the changes in normalized area weights. Comparing (G+H)/C alone to the derivative of the mean would neglect them. The new weighted result agrees with the R345 mean to within 5 × 10⁻¹⁴ s⁻¹ at both origins. Stretching, area weighting and the two signs can be much larger than the remaining signal.

## Locating the sign change

Sample the Gaussian line kernel, its analytic velocity Jacobian and its full spatial Laplacian at the extrema of degree 32 Chebyshev polynomials on each axis of the square ±1.25. Interpolate w, T, d, wd and νΔw. Check degrees 16 and 24. Independently interpolate w and T at degree 28 using the Bessel vorticity, fourth-order Cartesian second differences along all three axes and a fourth-order first difference of normal velocity along y. The second method shares the velocity source kernel. Both keep the off-plane curvature.

For each interpolant check the **whole square** on a 300 × 300 grid of cells. For any polynomial p on a cell, take the range of its corner values and expand both ends by

```text
h² ( ‖p_XX‖∞ + ‖p_YY‖∞ ) / 8 + 10⁻⁹ .
```

This follows by applying the one-dimensional linear interpolation remainder in each direction. Linear interpolation has sup norm one. Bound each derivative by the sum of absolute Chebyshev coefficients after rescaling to X,Y. Apply the same rule to first derivatives themselves. The additive term allows for numerical evaluation. These checks bound the interpolated geometry. The sensitivity of the interpolant to the field calculation is estimated separately.

1. The whole outer square is below the smallest marked level. Levels are between 0.24 and 0.76 of the isolated line value. Near Y = ±0.25 every X has opposite signs, with T positive forward. Check the outer strips for the same signs wherever w could reach the lowest level.
2. In every central-strip cell that could meet the T uncertainty band, ∂T/∂Y is positive. Its lower bound exceeds 393 s⁻² per unit Y. Thus every vertical line crosses the band once. Any extra crossing would need a nonpositive derivative. The zero set is a graph Y = g(X), with g′ = −T_X/T_Y.
3. For |X| ≤ 0.35 the graph lies above all selected w levels. Outside that interval, wherever a selected level could meet the graph, bound the outward decay of w along the graph by bounding w_X − w_Y T_X/T_Y with cell intervals. Outward decay exceeds 150 s⁻¹ per unit X. Hence the graph meets each rim once on either side, transversely. Contact displacements between methods are below 3.6 × 10⁻¹⁰ core radii.
4. Solve w = λ and T = 0 together for the two contacts. Use implicit differentiation for the graph and for the polar radius along the rest of the boundary. Check the exact source field and the differenced field directly on the 129 saved graph points including the contacts and on 256 rim points. The maximum absolute source tendency on the graph is below 5.2 × 10⁻¹² s⁻². The direct derivative discrepancy is below 7.2 × 10⁻⁷ s⁻². The direct rim residual is below 2.0 × 10⁻¹³ of the isolated line value.

## Two integrations

Each subregion has one rim arc and the intervening graph traversed in the opposite direction. For each directed edge p(t), let b = p − o with origin o at the fitted peak or at the geometric line. Integrate a field F using

```text
a² ∫ det(b,p′) ∫₀¹ q F(o+q b) dq dt .
```

Sum with the sign of the determinant, including where a ray sweeps backward. The formula follows from the area Jacobian or Green's theorem. The graph cancels for the unsplit integral. Use composite Gauss quadrature with 128 nodes in four panels on each arc, 64 in two panels on the graph and 16 on each radius. Angular variations scale both edge counts together. The marked levels retain the R339 polar Gauss and periodic variations as well.

For the independent derivatives and independently located contacts, use the vertical primitive P(X,Y) = ∫₀ʸ F(X,v) dv. Integrate −a² ∮ P dX by exact Chebyshev integration in Y and 96 Gauss nodes per arc, 48 along the graph. This removes the radial quadrature. Both methods use the same initial level. The largest discrepancy for either side was below 4.4 × 10⁻¹⁰ mm² for area, 1.2 × 10⁻⁷ mm²/s for circulation and 7.7 × 10⁻⁷ mm²/s² for integrated tendency. The R345 comparison uses its original independent interior and moving-loop checks.

## Controls and numerical uncertainty

- In a straight Gaussian column w = w₀ exp(−X²−Y²), prescribe local axial strain 2Y − νΔw/w in s⁻¹ to give T = 2Yw at release. The positive side has half the area and circulation. At radius R = √(−log(1−f)) its integrated gain is a²w₀ [√π erf(R) − 2R exp(−R²)] with the factor of 1 s⁻¹ understood. Check the viscous integral and weighting separately. Also run the actual two derivative routines on the [uniform stretch column](../r345/REPLAY.md#controls-and-sensitivity) at 2 s⁻¹.
- For a nearly balanced cut T = 100(Y − b) s⁻², b = 10⁻⁷, use the exact circular segment area a² [R² arccos(b/R) − b√(R²−b²)] and first moment 2a²(R²−b²)³ᐟ²/3. Keep both signs despite the tiny sum. Test missing, reversed and multiple branches and extrapolation refusal. Adding the R339 uniform drift to both the Eulerian rate transformation and parcel motion changes T by less than 1.2 × 10⁻¹¹ s⁻².
- Follow [the numerical plan](PLAN.md). Sum the w and T point floors and the coefficient norm differences from degree, source count, independent field and last offset change. Include drift in T. For the contour also add the largest R345 level uncertainty for that release. With half-band δT, minimum forward slope m and square half-width L, charge the whole possible sign strip of area 4La²δT/m. At the rim charge 2π(1.4)a² times the two-sided displacement 2δw/(0.02w₀) from the R339 radial descent bound. The charges stay below 0.000103 and 0.0000248 mm², respectively.
- Bound circulation in either band with the coefficient norm of w plus its sensitivity. For T in the sign strip use 2δT. Include the integrand uncertainty across the entire patch. At each origin sum the floor, archive and independent discrepancies and absolute last changes. Use the larger subtotal plus the origin shift and field charges as recorded in [uncertainty.csv](uncertainty.csv). Each quotient x/y receives (δx + |x/y|δy)/(y − δy) with a positive lower bound required. Add both errors for a difference. Require four times the error strictly below the magnitude, including for a share minus 0.5. The errors describe numerical sensitivity at fixed inputs. They are neither experimental tolerances nor bounds on the physical model.

## Files

[Budgets](budgets.csv) records 312 determinations. The green columns report the independent primitive calculation on fine and derivative-offset rows. Blank entries mean that calculation was omitted. The saved columns subtract R345. Area is in mm², circulation and area rate in mm²/s, integrated T, weight and diffusion in mm²/s², mean rate and level in s⁻¹. Centers use core radii. [Curves](curves.json) gives X,Y already converted to mm relative to the geometric line. [Direct checks](checks.csv) use core radii for contacts and normalized w for the rim residual. [Controls](controls.json) gives field sensitivities in the order w, T, d, wd, νΔw, with only the first two for independent derivatives.

[Shares](shares.csv) reports fractions, distances from one half and pair minus matched isolation, including the sign decision for every column. Parcel and reweight are the two terms of the fractional mean rate. Balance compares the two signs with the unsplit integral. The diffusion difference in this reconstruction is unresolved at 50% for both gaps. The tighter direct R345 circulation-rate measurement stands.

## Reproduce from the repository root

Use fresh disk scratch. The interpreter and SciPy path refer to daisy. Use the versions recorded in [resources.txt](resources.txt) for byte comparisons. Preserve partial outputs and stop if a prerequisite or independent check fails.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.partition.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in 339 340 341 342 343 344 345 346; do
    ev=docs/physics-first/r$r
    sha256sum -c "$ev/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
done
prior="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections tests.test_ring_concentration tests.test_ring_snapshots tests.test_ring_snapshots_archive tests.test_ring_balance tests.test_ring_balance_archive tests.test_ring_material tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive tests.test_ring_exchange tests.test_ring_exchange_archive tests.test_ring_spin tests.test_ring_spin_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_partition
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_partition_check "$dir/r346"
for name in budgets.csv checks.csv shares.csv uncertainty.csv curves.json controls.json; do
    cmp "$ev/$name" "$dir/r346/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_partition "$dir/r346" "$dir/partition.png"
cmp "$ev/partition.png" "$dir/partition.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_partition tests.test_ring_partition_archive
```
