# A fixed correction at the larger gap

[Report and figure](../RING_GAP_WIDTH.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_gap_width_check.py) · [Endpoint and transfer](../../../physics_first/ring_gap_width.py) · [Residual arithmetic](../../../physics_first/ring_gap_remainder.py) · [Direct observations](../../../physics_first/ring_gap_readings.py)

## Keep the physical reference fixed

Use the gap_high release with a 9 mm gap, 2 mm core, 3,600 mm²/s circulation per ring and 30° tilt per ring. On each of the two known sections of the left ring, take the signed outline enclosing half its original circulation. Let F and B denote the outward flux in mm²/s on the facing and far sections. The same nodes h(i+p,j+q) supply both plane components on both sections, with pitch h = 0.500 mm and arbitrary common phases p,q. A reading is the mean over a centered aligned square of side w, including its point limit. Apply the [full-square inverse weights](../r362/REPLAY.md#invert-averaging-on-the-cubic-space) throughout, even at w = 0.

The signed error as a percentage of the partner’s effect is

    P = 100 [K(F−B)−E] / E.

The calibration K = 1.069494664134831 comes from the nominal 8 mm gap. The 9 mm reference E = −8.281259801078473 mm²/s is the facing area rate with the partner less the isolated rate. Check the [R353 transfer](../r353/comparison.csv) against the pair and isolated rates and the original calibration. Keep all interval corners, including uncertainties on repeated terms. The scale 100K/E is negative and reverses the order of limits. Negative P means too little slowing.

## Rebuild the starting value

At w = h the matched and fixed corrections coincide. Start with the last [R364 width control](../r364/widths.csv), index 16. Reconstruct its [two signed limits](endpoint.csv) using the ideal map error, the R363 signed constant, the 64 sectors per axis and the R364 per-side uncertainties and angular, assignment and between-knot charges. Keep the R363 mixed term including its spatial charge. All five stored intervals for the knot extrema, total allowance and final endpoints agree exactly. The lower central value is −0.9427633821%, including a total analytic allowance of 0.0083331480 points. Its numerical sensitivity is 0.0039314230 points.

The R364 calculation away from this endpoint changes the correction with w. Here only the actual width changes. The [R363 spatial error](../r363/budgets.csv) for the reconstructed value minus the ideal map is at most Λ[1+(17/12)²]ε per side, where Λ bounds perimeter and ε bounds the velocity error on the patch. The 17/12 norm holds for the full correction and averaging any smaller square still has norm one. All stencils remain on the same patch. Transfer only the polynomial part in w, reserving the **one** spatial charge for the value at the requested width. Neither the rate nor the direct validation uses an additional copy of that endpoint charge.

## Rate with respect to squared width

Write λ = (w/h)². At fixed phases and correction the represented flux derivative integrates

    Dₓᵀ C A_z + Aₓᵀ C D_z,

where C includes the projected velocity coefficients and outward normal times arc speed. The [value and rate rows A and D](../r373/REPLAY.md#two-independent-widths) have respective Bernstein degrees 16 and 15 in λ. Rebuild all [coefficients](../r373/coefficients.csv), [bounds](../r373/modes.csv), [product weights](../r373/weights.csv) and [differences](../r374/differences.csv). The vector routines form three controls in squared assumed width. Only index 2, the product of the two full-correction endpoints, enters the 9 mm decision. The common true index ranges from 0 through 31.

1. Compute the [signed center and initial variation](initial_controls.csv) from angular means and RMS on 16,384 angles. Use both peak and line origins. Repeat with independent local cosine projection on 8,192 displaced angles and with the [source and contour refinements](initial_budgets.csv). The [first signed contraction](initial_signed.csv) gives [limits](initial_slopes.csv) spanning zero.
2. Retain the center, integrate each single-direction departure at λ = 0 with its signs and bound the remaining changes as in [R374](../r374/REPLAY.md#departure-from-point-width). The [five contributions](remainder.csv) cover changes in each centered row and the other row’s center, plus the mixed product. The [original binary64 sum](original_sums.csv) missed one endpoint by 2⁻⁷¹ mm²/s. [Exact addition](ROUNDING.md) repairs the implementation without changing any contribution. Checked 32 endpoint pairs at each of [52 settings](refinements.csv), including all 128 fine pairs. Keep the [initial rate sensitivity](initial_uncertainty.csv), the larger of the prior and corrected changes for every refinement, and the larger shift between origins. [Residual sensitivity](sensitivity.csv)
3. Use [R374 signed correlations](../r374/REPLAY.md#position-angles-and-cell-boundaries) through mode 31. Resolve the supported spectrum on 8,192 angles and check it by the alternate projection on 16,384 displaced angles. For each origin use 65,536 angles and 32,768 phase knots. Retain all [128 settings](budgets.csv) and [eight analytic budgets](charges.csv). Each includes the angular trapezoid bound with derivative jumps at up to 14 contacts, linear assignment, and the between-knot chord cost including a seam. Check the [projected strip bound](geometry.csv) against [24 split lengths](lengths.csv) at turns and wrap. The largest total charge per side and direction is below 2.251 × 10⁻⁸ mm²/s.
4. At eight earlier pairs, three turn and wrap trials and the four R365 sites, use [120 split integrals](probes.csv) with the independent mode means, alternate expansion, quadrature change, constant drift and integer relabeling. Include the chord cost off knots. The largest discrepancy is below 1.834 × 10⁻¹⁰ mm²/s and below 1.491% of its allowance. Keep the floor of 0.00002 mm²/s per axis and side, all absolute final changes, the larger subtotal over origins, and the origin shift. [Axis sensitivities](uncertainty.csv)
5. Subtract the far contribution from the facing one at common phases **before** taking the [axis extrema](ranges.csv) over the [sectors](sectors.csv). For each true index subtract opposite [residual limits](signed.csv) and multiply by the negative scale. Add the [extreme residual endpoints](residual_limits.csv) and the axis contributions with both analytic allowances. The separate axis signs remain unresolved. The [combined derivative](slopes.csv) clears the strict sign check at both ends, giving +0.0232971265 through +0.0586283437 percentage points per unit λ, rounded outward. That sign applies to the represented polynomial.

## Independent comparisons

The [manufactured controls](controls.json) retain both orientations, the cubic disk, fourth and sixth powers, the affine test, mode identities, geometry and independent patch evaluations. At all four sites, two origins and two sides, compare the [64 complete split derivatives](initial_probes.csv) at λ = 0, 1/4, 1/2 and 1 to the [reconstructed rates](reconstruction.csv). At λ = 0 integrate the [16 small centered products](centered.csv) directly with each local expansion. They agree with the subtraction to within 4.04 × 10⁻¹⁴ mm²/s. Check each [signed contrast](checks.csv) and all [16 integrals of the derivative](initial_integrals.csv) from zero to one. A 16-point Gaussian rule integrates the degree 31 polynomial exactly in real arithmetic. The largest discrepancy from the endpoint difference is below 7.28 × 10⁻¹⁴ mm²/s.

Independently evaluate the [R365 Gaussian line velocities](../r365/REPLAY.md#direct-square-means) on the four frozen grids. Use points and full squares at each, and the two original intermediate widths at their own sites. The [2,266 node readings](direct_nodes.csv) include checks at source counts 128, 256 and 512 and, for squares, 4, 6 and 8 Gaussian abscissas per coordinate. Repeat the primitive and projected averages and integer relabeling. Reproduce each archived grid digest and all [four matched results](direct_matched.csv). Only the two intermediate controls require a separate matched correction. The fixed-correction test uses the same arrays.

Use the full 17/12 stencil norm on both axes for all fixed-correction node errors. A preliminary arithmetic check with the exact norm and a single rounding came out one last-place unit below three stored full-square charges. Retain the larger of the original and upward-rounded full-norm contributions separately for numerical and truncation errors. The [node allowances](direct_nodes.csv) remain below 3.304 × 10⁻¹¹ mm²/s. Retain [528 direct integration settings](direct_budgets.csv), [192 sensitivity records](direct_uncertainty.csv) including every floor, the [raw results](direct_rims.csv) and [charged totals](direct_charged.csv).

For each of [40 comparisons](values.csv) verify the independently reconstructed value against its direct interval. The largest discrepancy is below 3.17 × 10⁻¹³ mm²/s. Take the largest discrepancy per side, add the largest changes from each of the alternate split, quadrature and drift checks, and scale the sum by the upper magnitude of 100K/E. Apply the [extra 2.474 × 10⁻¹¹ points or less](validation.csv) to both endpoint limits. Every [direct measurement](direct_observations.csv) passes and [fits its width-specific limits](comparison.csv).

## Decision with two error limits

For t = 1−λ and full-square limits L,U including validation, integrate the derivative limits d,e at fixed position. The lower and upper signed values are enclosed by L−te and U−td. This pairs bounds that can occur at different placements. In particular, an extreme of the phase response for the value need not coincide with an extreme for the rate.

For each margin 1+L−te and 1−U+td with center m and endpoints l,u, require 4l−3m > 0 **and** 5m−4u > 0. These expressions are affine in t, so their values at the two endpoints suffice. Evaluate both conditions with exact fractions of the stored interval entries. [All conditions](conditions.csv)

| Error limit | True width | Central margin | Smaller strict margin (points) |
|---|---:|---:|---:|
| −1% | 0 | +0.000439 | −0.022609 |
| −1% | 0.500 mm | +0.057237 | +0.041511 |
| +1% | 0 | +1.843106 | +1.820060 |
| +1% | 0.500 mm | +1.817979 | +1.802253 |

The [all-position result](summary.csv) is inconclusive. The loss of margin concerns the lower limit at point width. There is no measured miss. The analytic bounds apply to the represented outlines and field with separate numerical sensitivity checks. Keep the [R291 restrictions](../r291/PROTOCOL.md). No search, new calibration, other release, measurement noise, time evolution or solver qualification enters this result.

## Replay

Run `bash docs/physics-first/r375/replay.sh` at the repository root. The [script](replay.sh) uses new disk scratch and the [recorded environment](resources.txt). Equivalent executables and the SciPy import directory can be set through WATER_PYTHON, WATER_PLOT_PYTHON and WATER_SCIPY_PATH. Check R339–R374, the interruption snapshot, 58 immediate inputs and 477 prior tests. Rebuild 24 files at 7 mm and 40 files at 9 mm, compare all bytes, run all 499 targeted tests, then verify the resource hashes. [Method tests](../../../tests/test_ring_gap_width.py) · [Archive checks](../../../tests/test_ring_gap_width_archive.py)
