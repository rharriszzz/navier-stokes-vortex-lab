# A sufficient correction for every common translation

[Result](../RING_WIDTH_RANGE.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Phase responses](../../../physics_first/ring_width_range.py) · [Full comparison](../../../physics_first/ring_width_range_check.py) · [Resources](resources.txt)

## Keep the same width in both directions

Retain the [R368 physical definitions](../r368/REPLAY.md#inputs-and-independent-measurements) and [R369 decomposition](../r369/REPLAY.md#four-terms-three-controls). The velocity averages have true full width h = 0.500 mm. The assumed width is a, with μ = (a/h)². The grid shifts p and q in the x,z plane are common to both rims. The signed estimate is K(F−B) for net outward flows F, B and positive K. Its error relative to the negative partner effect E is P = 100[K(F−B)−E]/E. Both K and E retain their full uncertainties.

For the x response at endpoint pair i,j, take fʲ = C Bʲ and use the cell kernel Xⁱ(t) = mⁱ(t)−dⁱ at t = {x/h−p}. For the z response exchange the coordinates and the two endpoints and transpose C. The braces denote fractional part. Form each of the three common controls from the pairs 00, (01+10)/2 and 11. On each axis, the integrated expression is

    Aⁱʲ(p) = ∫ Σₖ fʲₖ(θ) Xⁱₖ({s(θ)−p}) dθ,

where s is the corresponding position in grid units. Modes 0 and 1 vanish. Keep modes 2 through 31 including the constant quadratic contribution treated in R369. The interpolation of the two controls on one axis is affine in μ. Its product with the other direction is quadratic. The same three Bernstein weights must therefore be used on both sides and both axes.

## Integration and all intermediate phases

Use the [R364 cyclic correlation](../r364/REPLAY.md#integrating-across-every-placement) for the four endpoint products. Expand the local normal matrix on 8,192 angles with supported degree at most 4,095. Use the independent cosine projection on 16,384 angles displaced by half a step. Remove this displacement in coefficient space and shift the independent quadrature again. Keep all supported modes. Use 65,536 angles, distribute each mass linearly onto 32,768 phase knots, multiply the discrete transform by the conjugate of the kernel transform, sum over modes and invert. This order gives position minus phase.

For each pair use the [R369 mode bounds](../r369/modes.csv) on centered radius r, slope b, curvature c and seam derivative jump J. Let U₀,U₁,U₂ bound each mode's coefficient and its first two angular derivatives by the sum of absolute Fourier coefficients with the corresponding frequency factors. Let V and A bound the angular speed and acceleration in grid units and N bound contacts with the grid lines by strict convexity. The variation of the angular derivative is bounded by

    2π Σ [U₂ r + 2 U₁ b V + U₀ (c V² + b A)] + N V Σ U₀ J.

Charge this times (2π/65536)²/8 for the periodic trapezoid rule. The seam falls on a bin boundary at each evaluation knot. Linear assignment within a bin costs at most 2π Σ U₀ c / (8·32768²). Between knots use the Lipschitz bound 2π Σ RMS(fʲₖ)bₖ times the distance 1/(2·32768). Average the two full charges in the middle control. The [largest total per control, direction and side](charges.csv) is below 0.00005057 mm²/s. Most of this is the between-knot allowance. The spatial remainder is already in R369 and enters once.

## Verification and sensitivities

For the [displaced-disk controls](controls.json), cubic data have no phase variation even at an incorrect width. The quadratic mismatch shifts the constant. On a fourth power the remaining variation in an axis equals the centered fourth-mode error times (5h/2)⁴/8. Verify both orientations with the independent fourth-power identity.

At both origins and on each side compare source, angular representation, radial order, level digits, spatial degrees and both meshes. The [384 settings](budgets.csv) retain maximum differences at common knots and the SHA-256 of each response in little-endian binary64. The alternate calculation uses shifted angles and the independent local expansion. At each of eight preset phase pairs, including positions between knots, compute all three controls again with contour cuts, integrated mode means and independent moment inversion. Repeat at 8 and 12 Gauss points and with drift and whole-period relabeling. Each of the [192 probe errors](probes.csv) is below the applicable analytic allowance. The largest is below 1.88 × 10⁻⁷ mm²/s.

For each control, direction and side, add the 0.00002 mm²/s floor, independent discrepancy, largest probe difference, quadrature change, drift and all seven last changes. Take the larger subtotal over origins and add the absolute origin change. These [numerical sensitivities](uncertainty.csv) remain separate from the analytic allowances.

## Signed bounds

Subtract the two sides at identical phase before taking extremes. Keep the [64 sectors](sectors.csv) for each signed difference. Apply the interval for 100K/E to the two extrema, reversing their order. Scale the sums of both sides’ deterministic charges by 100K/|E|. Keep outward arithmetic at every corner, repeated errors included. [Axis limits](ranges.csv)

For each common index add the ideal P, the R369 constant and both signed minima or both signed maxima. Widen by both axis allowances and the R369 mixed allowance. This already includes the spatial approximation. The three Bernstein weights are nonnegative with sum one, so the same combination of the three lower or upper control values bounds every phase pair at the common width. Taking extremes at the three controls can be conservative because a single phase pair need not realize all three at once. [Control limits](bounds.csv)

At the three earlier placements, all [36 one-axis integrals](axis_checks.csv) agree within 8.07 × 10⁻⁹ mm²/s. Rebuilding the [18 side controls](rims.csv) and [nine estimates](checks.csv) with the R369 constant and observed mixed term agrees within 1.50 × 10⁻⁸ mm²/s. All intervals overlap. The [ten direct endpoint checks](endpoints.csv) also lie inside the new bounds. At full correction, the new range +0.89387% to +0.98126% fits inside [R364](matched.csv). The differences between the two pairs of endpoints are unresolved under the quarter rule.

## Which widths suffice?

The lower controls are positive and below the upper controls with strict resolution. Thus the upper bound alone determines the sufficient test. For each index compute the central margin m = 1−upper with endpoints l,u. Use exact fractions of the stored outward controls. The three quadratic polynomials with controls m, m−4(m−l) and m−4(u−m) have strictly increasing controls and roots in the cell. Require both latter polynomials to be positive. This is a test on the represented limit, with no assumption that the unknown actual maximum is monotone.

The central upper bound crosses 1% near 0.36711 mm. The later of the two strict roots is in **[0.44265250755918, 0.44265250755922] mm**. Widths strictly greater than that root through 0.500 mm are sufficient. A nonpositive test leaves this bound inconclusive, including equality. Retain the separate direct misses. [Brackets](crossings.csv) · [Exact decimal inputs and decisions](decisions.csv) · [R291 limits](../r291/PROTOCOL.md)

## Reproduce from the repository root

Run `bash docs/physics-first/r370/replay.sh` in the [recorded environment](resources.txt). The [script](replay.sh) checks R339–R369, 126 inputs, 424 prerequisites and the final 435 tests. It regenerates 14 CSVs, controls and the figure in fresh disk scratch for byte comparison. Use the same numerical and plotting environment and fonts. WATER_PYTHON and WATER_SCIPY_PATH allow equivalent local paths.
