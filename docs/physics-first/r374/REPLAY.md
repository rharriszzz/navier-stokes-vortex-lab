# Which actual square width sets the largest bound?

[Result and figure](../RING_SLOPE_AXES.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Calculation](../../../physics_first/ring_slope_axes.py) · [Original driver](../../../physics_first/ring_slope_axes_check.py) · [Independent control](../../../physics_first/ring_slope_control.py) · [Verification](../../../physics_first/ring_slope_verify.py) · [Resources](resources.txt)

## Keep the sign around the outline

Retain the [R368 geometry and signed fluxes](../r368/REPLAY.md#inputs-and-independent-measurements), [R372 endpoint at a full square](../r372/REPLAY.md#all-position-test) and [R373 width polynomials](../r373/REPLAY.md#two-independent-widths). The gap is 7 mm. For the common aligned grid of pitch h = 0.500 mm, let λ = (w/h)² be the squared true width ratio and μ = (a/h)² the independently assumed one. The same shifts p,q apply to both signed half-circulation outlines. For the outward fluxes F,B in mm²/s, the error P = 100[K(F−B)−E]/E is positive for overstated slowing. K is positive and E negative. Retain the full calibration and effect intervals.

Differentiate the represented polynomial with respect to λ at fixed μ,p,q. At an angle θ let C be the translated velocity tensor contracted with the outward normal times arc speed. The integrand on one rim is

    Dₓᵀ C A_z + Aₓᵀ C D_z,

where A is the reconstructed value row and D its derivative. The [degree 15 and 16 product weights](../r373/weights.csv) combine a rate row i and value row j at shared true index i+j. Their sum at each index is one. Average ordered assumed endpoints as 00, (01+10)/2, 11 at the *same* μ. The middle entry is a Bernstein control. It need not equal a measurement at any one assumed width.

Use aⱼ,dᵢ for the [stored centers](../r373/modes.csv) of Aⱼ,Dᵢ, and Xⱼ = Aⱼ−aⱼ, Yᵢ = Dᵢ−dᵢ for departures depending on cell position. In the following expressions the ordered assumed endpoints are implicit. Retain the R373 signed center integral and the bound on the mixed terms. For the terms that vary with only one phase, integrate the following reference functions at λ = 0 with their signs.

    x shift    Y₀ₓᵀ C a₀_z + X₀ₓᵀ C d₀_z
    z shift    d₀ₓᵀ C X₀_z + a₀ₓᵀ C Y₀_z

Their constant extension in λ has the same value at all 32 true indices. The two one-direction sums apply at the same grid positions throughout. Subtract the far series from the facing series before taking extrema.

## Departure from point width

For example, after removing the reference term on the x axis,

    Yᵢₓᵀ C aⱼ_z − Y₀ₓᵀ C a₀_z
        = (Yᵢₓ−Y₀ₓ)ᵀ C aⱼ_z + Y₀ₓᵀ C (aⱼ_z−a₀_z).

Form each row difference exactly in the [R373 integer net](../r373/coefficients.csv) *before* bounding it over all cell positions. For D use 16 times adjacent differences in λ. Subdivide the degree 34 position polynomial twice at midpoints and use all resulting Bernstein controls. Subtract the exact difference of the stored binary64 centers. The [2,112 difference records](differences.csv) include its absolute value rounded up and the resulting centered radius. [Archive tests](../../../tests/test_ring_slope_axes_archive.py) also evaluate the quarter controls directly with binomial weights.

Let rⱼ,sᵢ bound |Xⱼ|,|Yᵢ| component by component. Write Δrⱼ,Δsᵢ for bounds on |Xⱼ−X₀|,|Yᵢ−Y₀|. Put M = RMS(C)+RMS(C)ᵀ. Combining both directions by the symmetry of the endpoint pairing, bound the magnitude of the residual about the signed center by 2π times

    Δsᵢᵀ M |aⱼ| + s₀ᵀ M |aⱼ−a₀| + |dᵢ|ᵀ M Δrⱼ + |dᵢ−d₀|ᵀ M r₀ + sᵢᵀ M rⱼ.

Cauchy–Schwarz bounds the mean absolute value of each coefficient by its RMS. Use shared product weights on every term. At index zero just the mixed term remains. All [384 records](remainder.csv) recover the R373 center, old radius and mixed charge. The largest new radius is below 0.000544 mm²/s. The largest ratio to its old radius is below 0.02362.

The code adds the five arrays in order and takes the next float upward, then rounds each endpoint outward. In 11 records that intermediate radius is below the exact sum of the stored terms by at most 1.02 × 10⁻²⁰ mm²/s. An exact-fraction check verifies that **all 384 pairs of final endpoints** strictly enclose the signed center plus and minus the exact sum. This checks the last addition separately from the numerical sensitivity of the contractions and quadrature. No interval-arithmetic guarantee for every floating operation is assumed.

Compare the [156 settings](refinements.csv) at both origins. To each R373 derivative sensitivity add the larger of the two sums of final changes and the largest change of either residual endpoint between origins. Retain source, radial, angular, level, polynomial order, angular sample and independent projection changes across all true controls. [Accounting by side and index](sensitivity.csv)

## Position, angles and cell boundaries

Use [cyclic correlation](../r370/REPLAY.md#integration-and-all-intermediate-phases) for both centered rows through mode 31, with the derivative and value centers paired in opposite order. Modes zero and one have no departure. The kernel argument is coordinate divided by h minus phase, reduced modulo one. Expand the known position and weighted coefficient functions on 8,192 angles, with supported degree at most 4,095. Repeat via cosine projection on 16,384 displaced angles and an independent grid inversion. Use T = 65,536 angles and N = 32,768 phase knots.

Let U₀,U₁,U₂ bound each coefficient function and its first two derivatives, V,A the speed and acceleration in grid coordinates, and r,b,c,J the centered kernel radius, slope, curvature and seam derivative jump from R373. Sum over modes, value and derivative kernels. With at most 14 grid contacts, the three [charges](charges.csv) for each axis, side, origin and ordered endpoint pair are

    trapezoid    (2π/T)² [2π Σ(U₂r + 2 U₁bV + U₀(cV²+bA)) + 14 V Σ U₀J] / 8
    assignment   2π Σ U₀c / (8 N²)
    between      assignment + L Σ U₀J / (4 N).

Here L bounds the angular length of all arcs that can cross one cell seam over a bin. Use the [R371 convex projection argument](../r371/REPLAY.md#a-uniform-angular-length-even-at-tangency), including tangencies. At knots omit only the between-knot term. Average ordered charges at the middle control. The largest total is below 2.276 × 10⁻⁸ mm²/s.

Repeat the [384 settings](budgets.csv) including changes in T and N. The [336 split comparisons](probes.csv) cover eight earlier pairs, two near turns, the wrap and three original sites. The largest error was below 1.99 × 10⁻¹⁰ mm²/s and below 1.59% of its assigned allowance. On a displaced circle at λ = 0 a fourth power leaves zero one-axis rate. For a sixth power the derivative at a grid node is 5h²/4 times the fourth power. With f(t) = (1+t)t(1−t)(2−t), the residual is 5h⁶/4 times −f(t)+q f″(t)/48 at assumed control q. Integrate with the corresponding normal component on both orientations. [24 disk comparisons](controls.json)

For each origin, add all final refinements, split errors, independent changes, Gaussian order change, drift and integer relabeling changes to 0.00002 mm²/s per side, axis and assumed control. Use the larger subtotal and add the origin difference. [Numerical sensitivity](uncertainty.csv) · [64 sectors per axis and control](sectors.csv) · [Signed extrema and costs](ranges.csv)

## Resolving the zero-width test

The [earlier failure](INTERRUPTED.md) is reproducible. The [verification plan](RECOVERY.md) keeps the original inputs, radius and failed subtraction. It separates integration error from the bound on variation. The original driver, all 19 tables and controls remain byte-identical. The two original test files and their digests are [preserved](interrupted/original-manifest.txt).

For a one-dimensional cubic g in grid units the point-width reconstruction is g(t)−b g″(t)/24, and its derivative with respect to λ is g″(t)/24. This follows by applying the four corrected Lagrange weights to the cubic and to its linear second derivative. On centered powers (j−t)ᵏ, k = 0,…,3, the responses are independent of t. Check all seven rational positions i/6 exactly. The polynomials have degree at most six. Each component of the test field contains a shifted cubic on one axis, so its exact two-direction interaction vanishes with exact centers. The sampled tensor contains small higher coefficients and the stored centers are rounded. The following calculations retain both.

* For the signed center, convert each stored functional to its action on powers yʲ using yʲ = 2⁻ʲ Σ binom(j,l) T_|j−2l|(y). Apply this identity to the expansion of Tₖ(u+5y/13) with u the offset from the patch center divided by H = 3.25 mm. Here 5/13 = 1.25/3.25 is the ratio of local and global half widths. The divergence theorem converts each normal moment to an area integral. For example the x-normal moment of uⁱvʲ is i times the integral of r^(i+j+1) cos^(i−1)θ (−σ sin θ)ʲ divided by (i+j+1)H^(i+j), where σ is the rim orientation. For i = 0 the moment vanishes. Use the analogous z derivative for the other component. Convolve integer Laurent coefficients for the actual stored radius, including the Nyquist term. The constant coefficient gives the integral divided by 2π. All these operations are rational up to the last π factor.
* Compute the complete rate independently at global grid nodes from h² T″/(24H²), by differentiating the Chebyshev recurrence twice and applying the two endpoint stencils. Use the original split angles, replacing the last endpoint by 2π at high precision. Integrate on each arc at 60 decimal digits with 16 and 24 Legendre nodes. At both phases and all three controls, the sum of the five absolute changes is below 2.49 × 10⁻⁴⁴ and the center agrees with the area result within 1.26 × 10⁻⁵⁸. These are convergence checks on the same splits. They do not bound every rounding or cut-location error.
* Subtract the two signed one-axis integrals and the area center from the complete rate. Check this residual and the directly integrated centered products separately. Include the sum of the refinement differences, center difference and decomposition discrepancy on the tested side of each strict inequality. The [six high-precision cases](fixture.csv) use at most 3.76% of the original radii. The [36 local evaluations](integration.csv) use at most 4.03% with both projection methods and 8, 12 and 16 nodes. The largest absolute binary64 error in the complete derivative is below 3.63 × 10⁻¹⁴, within the separate 10⁻¹⁰ check.
* In [the original 12-node failure](interrupted/before_test.txt) at phase (0.03125,0.875), control 0, the raw difference is +1.19904 × 10⁻¹⁴ and the radius 7.97580 × 10⁻¹⁵. The area center exceeds the old center by 9.06169 × 10⁻¹⁵. The complete derivative exceeds its reference by 2.92997 × 10⁻¹⁵. The two axis errors largely cancel. In each record the raw difference equals the accurate residual plus center shift plus full error minus both axis errors plus subtraction rounding. The first accurate residual is +2.59959 × 10⁻¹⁸. The raw comparison still fails for controls 0 and 1 at this phase. Its premise required the analytic variation radius to cover independent integration errors as well.
* Keep the raw test at λ = 0.43 and 1. Replace the cubic by a shifted fourth power in an additional test with a nonzero interaction at all three widths. For the ring itself, the [36 centered products](centered.csv) and reconstructed interactions agree to within 5.23 × 10⁻¹⁴ mm²/s and lie strictly inside the original radii. [Direct tests](../../../tests/test_ring_slope_axes.py)

## Transfer across both widths

Recover all R373 measurement tables, geometry and direct controls in the original driver. Verify all [144 reconstructed derivatives](reconstruction.csv), including both origins. At each true and assumed index subtract opposite limits for the two sides. Multiply by 100K/E, reversing the order. For each assumed control take the extrema of the [32 signed residual intervals](signed.csv). Add the lower or upper phase extrema of both axes and charge both interpolation allowances outward. Individual axis signs can remain unresolved. Keep the full intervals and require the combined sign to clear the strict quarter rule. [Residual extrema](residual_limits.csv) · [Final derivative limits](slopes.csv) · [36 direct contrasts](checks.csv)

| Common assumed control | R373 bound | R374 bound |
|---|---:|---:|
| 00 | [−0.27243, +0.38094] | [+0.04461, +0.06387] |
| (01+10)/2 | [−0.30793, +0.41644] | [+0.04367, +0.06482] |
| 11 | [−0.34370, +0.45219] | [+0.04270, +0.06579] |

Units are percentage points per unit λ. The lower bound stays strictly positive over every μ, λ and common translation. Integrating yields the same bounds on the change from points to full squares in the represented polynomial. The sign does not transfer to the derivative of the unrepresented error.

Use the [R373 value transfer](../r373/REPLAY.md#transfer-from-the-full-square). For full-square limits L,U and derivative limits d,e use 1+L−t e and 1−U+t d with t = 1−λ. Retain every R372 value charge including the uniform spatial allowance **once**, plus [R373 validation](../r373/validation.csv). The spatial term bounds the value used at w, without differentiating it.

For each assumed interval [a₀,h] subdivide the [quadratic margins](margins.csv) at μ₀ = (a₀/h)² using exact fractions of the stored values. For each triple of center m and bounds l,u require both 4l−3m > 0 and 5m−4u > 0. The [96 affine conditions](conditions.csv) need only the endpoints t = 0 and t = 1−(w₀/h)² for each true interval [w₀,h]. Nonnegative Bernstein weights preserve each strict inequality. All 4,008 tests of nested rectangles were rebuilt independently. The controlling inequality is on the upper side at full width. The 0.418 mm lower assumed endpoint has +0.000123646 percentage points of slack. At 0.417 mm it is −0.000037224. [Examples](rectangles.csv) · [All eight intervals](summary.csv)

This covers a single release at initial time. Preserve the [earlier measured misses](../RING_ASSUMED_WIDTH.md), all unresolved cases outside the new sufficient range and the [R291 limits](../r291/PROTOCOL.md). No new measurement quality requirement, release or time evolution follows from these tests.

## Replay

Run `bash docs/physics-first/r374/replay.sh` from the repository root in the [recorded environment](resources.txt). The [script](replay.sh) checks R339–R373, the 41 inputs, the interruption snapshot and 464 prerequisites. It regenerates 22 CSVs, controls and the figure in fresh disk scratch and compares every byte. It runs all 477 targeted tests and checks the final hashes. Equivalent local paths can be supplied in WATER_PYTHON and WATER_SCIPY_PATH.
