# Two periodic grid translations in the same integral

[Result](../RING_JOINT_SHIFTS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Correlation and bounds](../../../physics_first/ring_joint_shifts.py) · [Comparison](../../../physics_first/ring_joint_shifts_check.py) · [Resources](resources.txt)

## Signed block and remaining modes

Retain the [R369 split](../r369/REPLAY.md#four-terms-three-controls), its centering, K, E, and the [R371 limits on each direction](../r371/REPLAY.md). The true square width and pitch h are 0.500 mm. Use both signed outlines at a 7 mm gap. At common grid phases p,q in cells and assumed width a, the interaction for an ordered pair of endpoints i,j is

    ∫ Σₖₗ Cₖₗ(θ) Xⁱₖ({x/h−p}) Zʲₗ({z/h−q}) dθ.

Here C includes the outward normal and line element. The two periodic functions are the centered errors in the corresponding Chebyshev modes, where braces denote fractional part. For μ = (a/h)², the three common Bernstein controls use 00, (01+10)/2, 11. Each step below uses this same pairing.

Integrate the block 4 ≤ k,l ≤ 8 explicitly. The other 999 pairs, including the low modes, keep the bound 2π Σ RMS(Cₖₗ) rⁱₖ rʲₗ with the [R369 radii](../r369/modes.csv). Add the original spatial allowance Λ[1+(17/12)²]ε once, where Λ bounds the perimeter. The block RMS bound plus the complement and spatial allowance reproduce the entire [R369 budget](../r369/budgets.csv) within 2.72 × 10⁻²⁰ mm²/s. The [complement](tails.csv) alone costs less than 1.33 × 10⁻⁷ mm²/s per side and control before the spatial term.

Compute signed Fourier coefficients for the block on 8,192 angles, with normal bandwidth at most 4,095. Compute RMS for every mode at the same time. Check Parseval on the block. The independent calculation uses the local cosine projection, 16,384 angles displaced by a half step and a phase rotation. Keep the two position series. Interpolate the supported series spectrally onto T = 65,536 angles.

## Joint cyclic correlation

Place each angular mass at the four surrounding nodes of a periodic P by P array with P = 256. Use the two linear weights in each direction. Transform the array and multiply by the conjugate transforms of the two centered kernels. The conjugates give position minus phase on both axes. Sum modes and form the three controls before inverse transformation. Use angle weight 2π/T. Check both directions of correlation, the two distinct crossed products and wrapping against a [single nonzero mode pair and a second signed contribution](../../../tests/test_ring_joint_shifts.py).

For a given angle the assigned value at a grid knot is bilinear interpolation of a product of cell polynomials within one cell. For phases between knots, interpolate the exact angular integral separately in each phase as in [R371](../r371/REPLAY.md#why-a-derivative-jump-costs-at-most-one-quarter-of-a-bin). Each one-dimensional interpolation is a convex combination. Thus its operator norm in maximum magnitude is one. A telescoping sum bounds the tensor interpolation error by the two directional errors, with no assumption of independence between phases.

## Analytic charges

For each mode pair let r,s denote the centered radii, b,e the slope bounds, c,f the curvature bounds and d,g the derivative jump bounds in x,z respectively. Define

    R = r s        B = b s + r e
    D = c s + r f  J = d s + r g.

Let U₀,U₁,U₂ bound the signed coefficient and its two angular derivatives using the sums of absolute Fourier amplitudes weighted by powers of frequency. Let V,A bound speed and acceleration in cell units. Strict convexity permits at most N contacts with one family of seams. The angular derivative variation is bounded by

    2π Σ [U₂ R + 2 U₁ V B + U₀ (A B + V²(D+2 b e))] + N V Σ U₀ J.

The product rule supplies the mixed derivative 2 b e. The sum over J already pays for both families of seams, including simultaneous contact. Multiply the variation by (2π/T)²/8 for the trapezoid charge. Bilinear mass assignment costs at most 2π Σ U₀ D / (8P²). The additional chord charge is that assignment value again plus L Σ U₀ J / (4P), using the [projected bin length bound](../r371/REPLAY.md#a-uniform-angular-length-even-at-tangency) at this P. Average the two ordered charges at the middle control. All [block charges](charges.csv) are below 4.65 × 10⁻⁷ mm²/s per side and control.

## Independent verification

A displaced circular disk sees no joint response to a cubic. For the field (1,−0.4) x⁴z⁴ plus drift the only phase-dependent joint mode is 4,4. Its coefficient is (5h/2)⁸/64 times the projection of the constant vector. Use the independent [fourth-power identity](../r369/REPLAY.md#independent-reconstruction) to evaluate each centered fourth mode. Check both orientations at a knot and two interior points, including wrap. The [18 comparisons](controls.json) cover both projections and the independent split integration. Require the same archived geometry, net-flow and field checks.

At both origins and both sections compare the [192 settings](budgets.csv) using all common phase knots. Save digests of the C-order little-endian doubles. The [168 probes](probes.csv) include the eight R370 phase pairs, the two turn pairs, the wrap and all three direct sites. Split the outline at the grid lines. Repeat integration with 8 and 12 Gauss nodes, direct uniform means and moment inversion, cosine projection, a drift and integer relabeling. For the block, every discrepancy is below the applicable analytic charge and the maximum is below 3.15 × 10⁻⁹ mm²/s. Each directly measured omitted contribution is below its own RMS bound.

Keep the full R369 numerical uncertainty, including the 0.00002 mm²/s floor, for each complete per-side mixed allowance. Add absolute final changes in source, radial order, angular representation, level digits, spatial order, angular mesh, phase mesh, independent expansion and the four probe discrepancies. Include changes in the complement and spatial remainder. Use the larger new subtotal over origins and add the full shift of the grid and tail. [Sensitivities](uncertainty.csv)

## All-position test

Subtract the surfaces at identical positions and retain extremes in [64 tiles per control](sectors.csv). Enlarge the largest magnitude by both sides’ deterministic charges and both remaining tails. Carry the uncertainty of both sides on this whole allowance. Scale by 100K/|E| using all interval corners. For all three [controls](interaction.csv) the indicated magnitude is below its own numerical uncertainty. No inference depends on its sign. The largest upper endpoint is below 0.000407 percentage points. Nonnegative weights summing to one extend the allowance to all assumed widths.

Keep R371’s entire signed knot range and both axis charges. Only replace the interaction in the [limits](bounds.csv). Rebuild [18 side controls](rims.csv) using the bilinear value and its allowance in place of the earlier direct mixed term. All [nine estimates](checks.csv) agree with R367–R368 within 1.47 × 10⁻⁸ mm²/s and the intervals overlap. Retain all [ten endpoint checks](endpoints.csv) and [matched comparison](matched.csv).

Use the [strict two-sided gate](../r370/REPLAY.md#which-widths-suffice). The later root is in **[0.41723160270146, 0.41723160270150] mm**. Widths strictly above it through 0.500 mm suffice. The [crossings](crossings.csv), [501 decisions](decisions.csv) and [changes since R371](comparison.csv) concern this bound. Earlier direct misses or unresolved signs remain in force. Preserve [R291](../r291/PROTOCOL.md).

## Replay

Run `bash docs/physics-first/r372/replay.sh` in the [recorded environment](resources.txt) at the repository root. The [script](replay.sh) verifies R339–R371, 75 immediate inputs, 444 prerequisite tests and the final 454 tests. It regenerates 15 CSVs, controls and the figure for byte comparison in fresh disk scratch. WATER_PYTHON and WATER_SCIPY_PATH allow equivalent local paths.
