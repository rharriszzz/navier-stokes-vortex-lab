# Bounding the two ends of the reading-width interval

[Result and figure](../RING_GAP_POINT.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_gap_point_check.py) · [Arithmetic](../../../physics_first/ring_gap_point.py) · [Point controls](../../../physics_first/ring_gap_point_control.py) · [Moments and shifts](../../../physics_first/ring_gap_point_axes.py) · [Prior evidence and readings](../../../physics_first/ring_gap_point_readings.py)

## Keep the calibration and change only the reading

Use the [same 9 mm release](../r375/REPLAY.md#keep-the-physical-reference-fixed), with 2 mm cores, 3,600 mm²/s circulation and 30° tilt per ring. On the left ring take the facing and far signed outlines enclosing half the starting circulation. Sample the two plane components on the shared grid h(i+p,j+q), where h = 0.500 mm and p,q range independently over one cell. Apply the [full-square inverse](../r362/REPLAY.md#invert-averaging-on-the-cubic-space) at every width w. This study recomputes readings only at w = 0.

Let F and B be the two outward fluxes in mm²/s. Keep the calibration K = 1.069494664134831 from the 8 mm gap and E = −8.281259801078473 mm²/s, the change in facing area rate due to the partner. Check both against the [original estimates](../r353/comparison.csv) and the [pair and isolated rates](../r349/rates.csv). The signed percentage and scale are

    P = 100 [K(F−B)−E] / E
    S = 100 K/E < 0.

Negative P means we underestimate the slowing. Retain all interval corners, including uncertainties on repeated inputs. Rebuild the [R364 full-square endpoint](../r375/endpoint.csv) and the [R375 validation](../r375/validation.csv), both signed limits, both strict tests and the comparisons with all ten observations.

## Point polynomials and independent controls

Let t be the position in a cell, Tₖ a Chebyshev polynomial, R = 5/2 and Lⱼ the cubic Lagrange basis at j = −1,0,1,2. With true squared width λ = (w/h)² = 0 and assumed endpoint 1 on **each** axis, the reconstruction error for mode k is

    mₖ(t) = Σⱼ [Lⱼ(t)−L″ⱼ(t)/24] Tₖ((j−t)/R) − Tₖ(0).

The product of these two assumed endpoints uses index 2. Compare the [32 exact rows](coefficients.csv) of degree 34 to the [R373 value polynomials](../r373/coefficients.csv) at true index zero after removing Tₖ(0). Independently solve for the point weights from the moments 1, t, t²−1/12, t³−t/4. Evaluate Tₖ by the binomial formula at 35 rational positions. Equality at all 35 determines each polynomial. Subdivide each cell twice, retaining the rounding of its center in its radius. Recompute [value, slope, curvature and seam bounds](modes.csv). For Bernstein entries aᵢ the signed derivative jump is 34(a₁−a₀−a₃₄+a₃₃). It equals −128/125 for mode 4 and +1792/625 for mode 6. Reusing full-square jumps would change the latter.

The first four mode errors are 0, 0, −2/75, 0. In absolute coordinates the inverse applied to point values of x³ gives x³−h²x/4. For fourth powers, cubic interpolation subtracts h⁴p(t) with p(t) = (1+t)t(1−t)(2−t). Applying the second-derivative correction to the interpolant gives

    q(t) = −p(t) + p″(t)/24
    reconstructed x⁴ = x⁴ − h²x²/2 + h⁴q(t)
    m₄(t) = 8q(t)/R⁴ + 8/(12R²).

For a displaced disk, check the constant cubic change in flux and absence of phase variation. Integrate each fourth power and the product x⁴z⁴ with drift and both normal orientations. The [controls](controls.json) also include 32 fourth-power comparisons, 24 circular strip lengths and eight affine checks. At 513 positions the largest mode difference from independent moment inversion is below 2.23 × 10⁻¹⁵.

## A signed constant and a small joint remainder

On each rim let C(θ) be the [local velocity coefficients contracted with the signed outward normal times arc speed](../r369/REPLAY.md#four-terms-three-controls). With vₖ = Tₖ(0), d the centers of the point errors, r their radii, b = v+d and u = m−d, the flux change relative to the ideal map integrates four terms

    bᵀ C b − vᵀ C v,     uₓᵀ C b,     bᵀ C u_z,     uₓᵀ C u_z.

The first integrates to 2π Σ mean(Cᵢⱼ)(dᵢvⱼ+vᵢdⱼ+dᵢdⱼ). The last has magnitude at most 2π Σ RMS(Cᵢⱼ) rᵢ rⱼ by Cauchy–Schwarz. Form these products and sums as exact fractions of the stored numbers. Round the signed constant once, include its rounding error and use upward rounding for costs. Keep the larger of each positive cost and its original floating reduction. Include the discrepancy between contractions in the sensitivity.

Compute [4,096 mean and RMS pairs](moments.csv) at order 32 on 16,384 angles with the peak and line origins. A second local projection on 8,192 displaced angles differs by less than 5.69 × 10⁻¹⁴. Both resolve the products needed for the degree 4,095 spectrum. Retain [52 settings](moment_budgets.csv) across the two sides and origins, [projection checks](projection.csv), [numerical sensitivities](moment_uncertainty.csv) and [signed side results](rims.csv). The allowance for the interaction includes the single spatial term described below.

## Covering every shift

Compute the two signed terms involving a single shift by [cyclic correlation](../r370/REPLAY.md#integration-and-all-intermediate-phases) with the point polynomials centered at d. Resolve the angular coefficients on 8,192 angles. Compare with the independent projection on 16,384 displaced angles. Use 65,536 angles and M = 32,768 phase knots for each direction, rim and origin. Retain the [128 settings and response hashes](budgets.csv) and compare refinements at common knots.

For each mode bound its angular coefficient and first two derivatives by U₀,U₁,U₂. Sum absolute real and imaginary parts of each Fourier coefficient with frequency weights 1, k, k² and double the positive frequencies. For cell radius r, slope s, curvature c and jump magnitude j, with speed and acceleration bounded by V and A in cell units, form

    H = 2π Σ [U₂ r + 2 U₁ s V + U₀(c V² + s A)]
    J = Σ U₀ j
    Q = 2π Σ U₀ c / (8M²).

Use V = R₀+D₁, A = R₀+D₂ from the [radius harmonics](harmonics.csv) and [projection bounds](geometry.csv), with R₀ the constant radius in cells. There are at most N = 2(1+floor(2(R₀+D₀))) contacts, 14 for the peak origin and 16 for the line origin. The angular trapezoid costs at most (2π/65536)²(H+NVJ)/8. Allow Q for linear assignment. Keep the larger of the new and R370 reductions, both evaluated for point data. Between knots charge Q again for smooth interpolation and LJ/(4M) for the [seam](../r371/REPLAY.md#why-a-derivative-jump-costs-at-most-one-quarter-of-a-bin). The [strip length bound](../r371/REPLAY.md#a-uniform-angular-length-even-at-tangency) L is below 0.02556 radians. The largest of [24 split lengths](lengths.csv) is below 0.00728 radians. The [total per side and direction](charges.csv) is below 8.244 × 10⁻⁷ mm²/s. [Individual modes](mode_charges.csv)

For each side and origin split the outline at the grid lines for eight preset phase pairs, two near turns, one at wrap and the four frozen sites. Recompute [all four terms](parts.csv) by direct mode inversion, alternate projection and order 8 and 12 Gaussian rules. Check drift, integer relabeling and both together. Of the [120 axis comparisons](probes.csv), 48 lie on knots and 72 between them. The largest chord discrepancy is below 7.562 × 10⁻⁹ mm²/s and no comparison uses more than 1.802% of its allowance. Also test the nearest knot with its own limit and retain the larger discrepancy.

Keep the 0.00002 mm²/s floor per term, direction and side, every absolute last change, the independent projection and split checks. Take the larger subtotal over origins and add the origin shift. Keep [numerical sensitivities](uncertainty.csv) separate from analytic costs. Subtract the far series from the facing series at the same phase before taking extrema over [64 sectors per direction](sectors.csv). Apply S with reversed endpoint order and scale the two sides’ costs by |S|. [Signed ranges](ranges.csv)

## Check the four point observations

Recompute the velocity directly at the [902 nodes](direct_nodes.csv) of the four shared placements on both sections using the [Gaussian line calculation](../r365/REPLAY.md#direct-square-means) at source counts 128, 256 and 512. Use the full 17/12 norm on each axis for the correction. The largest node allowance is below 3.304 × 10⁻¹¹ mm²/s. Check digests, reindexing, [176 integration records](direct_budgets.csv), [64 sensitivities](direct_uncertainty.csv), [raw integrals](direct_rims.csv), [charged integrals](direct_charged.csv) and [four observations](direct_observations.csv) against the R375 point rows.

At both origins reconstruct all [16 side fluxes](values.csv) from the ideal and the four split changes. They lie inside the direct intervals. Differences are below 3.75 × 10⁻¹³ mm²/s from the direct velocities and 2.02 × 10⁻¹³ mm²/s from the earlier reconstruction. Check the signed constant, mixed allowance and each phase response [by side](components.csv). Combining the interpolated axes with the integrated mixed term changes the calibrated contrast from the direct result by less than 2.064 × 10⁻⁸ mm²/s. [All four signed intervals](comparison.csv) agree with the earlier observations and fit inside both sets of point bounds.

For each side take the maximum of each complete flux discrepancy and each alternate, quadrature, drift, relabeling and combined change. Scale the sum by the upper magnitude of S. Add this zero-centered uncertainty to the R375 validation, giving [less than 4.272 × 10⁻¹¹ points](validation.csv) at point width. The full-square limit keeps its original validation. The observations are independent checks of the phase calculation. No observation selects an extremum.

## Why the two endpoints suffice

At a fixed placement, λ appears only in the polynomial for the true square mean. The correction, ideal map and signed reference are fixed. Verify the [R375 rate](../r375/REPLAY.md#rate-with-respect-to-squared-width) by checking the exact sum of five residual costs for each of the [128 fine rows](../r375/remainder.csv), the 32 signed controls, the two axis extrema and charges from the original sectors and sensitivities, and the final [derivative intervals](../r375/slopes.csv). Both rate limits pass both strict tests. The signed derivative of the represented percentage lies between +0.02329 and +0.05863 percentage points per unit λ, rounded outward. The point polynomial identity above ties this derivative to the same value at λ = 0. The original full-square endpoint uses the same representation at λ = 1.

For the polynomial part at each fixed p,q it follows that

    P_poly(p,q,0) ≤ P_poly(p,q,λ) ≤ P_poly(p,q,1).

Only this ordering is needed. The [spatial velocity remainder](../r360/REPLAY.md#a-polynomial-over-the-entire-footprint) ε is uniform on the patch. Any allowed average has norm one and the reconstruction norm is at most (17/12)². Allow Λ[1+(17/12)²]ε once per side on a **value**, where Λ bounds perimeter. Both endpoints already carry this allowance for the requested width. We verify that the new spatial charge covers the earlier one on each side. No derivative of the remainder is assumed. Keep the point lower limit and full-square upper limit, each with its own sensitivities. The ordering need not hold for individual numerical errors.

## Check the strict decision

The central terms in the [new point calculation](bounds.csv) give the following lower limit, in percentage points. The signed subtractions use exact sums of the stored binary numbers with outward rounding. Numerical sensitivities remain separate.

| Contribution | Central value |
|---|---:|
| Ideal map | −0.882888790 |
| Constant | −0.039344172 |
| Lowest x contribution | −0.052356559 |
| Lowest z contribution | −0.002542763 |
| Total at knots before allowances | −0.977132283 |
| Joint term including spatial allowance | −0.004641637 |
| Both axis allowances | −0.000032924 |
| Lower limit | −0.981806844 |

For margins 1+lower and 1−upper with center m and endpoints l,u, require **4l−3m > 0** and **5m−4u > 0**. This accounts for asymmetry and excludes equality. Check both with exact fractions of the stored numbers. The [eight tests](conditions.csv) give the following smaller differences, rounded to six decimals.

| Scope | Lower side | Upper side |
|---|---:|---:|
| Earlier point transfer | −0.022609 | +1.820060 |
| Direct point bound | +0.002461 | +1.845026 |
| Full square | +0.041511 | +1.802253 |
| Every width | +0.002461 | +1.802253 |

The first row uses the outward-rounded point intervals stored in R375. The [original test](../r375/conditions.csv) used the exact difference of the stored full limit and rate before rounding that difference. Rebuilding the original test gives the original entries exactly. Retesting its rounded point intervals changes the reported slack by less than 1.2 × 10⁻¹⁵ points, with the same decision.

The [overall bounds](summary.csv) cover all ten earlier direct intervals. This is a sufficient test for the represented model with numerical sensitivity checks. It settles the previous inconclusive lower test. Retain the [R291 restrictions](../r291/PROTOCOL.md), all earlier results with other inverses and the distinction between model calculations at release and instrument errors.

## Two checks during development

* The first direct comparison reported a changed point budget. In 176 rows, 352 fields were absent and 1,568 held Python None. Both serialize to blank fields. The original in-memory comparison used the string “None” or omitted the key. Compare every archived cell as written by the CSV writer, reject extra fields, and require identical row counts and order. All six direct files match the R375 point subset. Regression tests reject a number in a blank, an extra field, a missing row and a one-unit change in the last place.
* A new floating-point unit test of the constant quadratic mode at 43 positions from 0 to 1 in steps of 1/42 exceeded 3 × 10⁻¹⁷ at six positions. The largest difference was 5.205 × 10⁻¹⁷ rounded up. The 35 rational coefficients all equal −2/75. Exact evaluation at the same 43 binary abscissas gives that constant. Rounded Bernstein weights need not sum to one. Computing their sum as a rational gives a contribution of at most 5.079 × 10⁻¹⁷ and a remaining product difference below 8.104 × 10⁻¹⁸. Retain this [diagnostic](controls.json), test the product against the actual weight sum and keep the original 3 × 10⁻¹⁷ test against the constant at all 57,344 operational phase knots across the three meshes. Their maximum is below 2.082 × 10⁻¹⁷. All 31 CSVs were unchanged by adding this diagnostic. The 513-position control and the scientific gates were unchanged.

## Replay

From the repository root run `bash docs/physics-first/r376/replay.sh`. The [script](replay.sh) creates a fresh disk directory. Use the [recorded versions](resources.txt) and fonts, with WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON available to specify equivalent local paths. It checks 2,309 earlier entries, the 29 R374 interruption hashes, 115 immediate inputs and 499 prerequisites. It rebuilds the 31 CSVs, JSON and [figure](gap_point.png) and compares all 33 byte for byte. It then runs all 526 targeted tests and checks 47 result hashes. [Method tests](../../../tests/test_ring_gap_point.py) · [Independent archive checks](../../../tests/test_ring_gap_point_archive.py)
