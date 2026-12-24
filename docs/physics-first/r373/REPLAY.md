# Differentiating the true square mean under a fixed reconstruction

[Result](../RING_TRUE_WIDTH.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Polynomial and derivative](../../../physics_first/ring_true_width.py) · [Comparison](../../../physics_first/ring_true_width_check.py) · [Resources](resources.txt)

## Two independent widths

Keep the [R372 release, reference E, calibration K and common grid](../r372/REPLAY.md). The grid spacing h is 0.500 mm. The true side w and assumed side a enter independently as λ = (w/h)² and μ = (a/h)² with both in [0,1]. All positions p,q in one cell are allowed. The reported percentage is P = 100[K(F−B)−E]/E for outward flows F and B on the facing and far rims. Its derivative below is per unit **squared true width ratio**, not per millimetre.

On an axis let t be the fractional cell position and let R = 5/2. For an assumed endpoint b in {0,1}, the reconstructed value of local mode k, including the ideal part, is

    Aᵇₖ(t,λ) = Σⱼ [Lⱼ(t)−b L″ⱼ(t)/24] Eᵤ Tₖ((j−t+u√λ/2)/R).

Here u is uniform on [−1,1], j runs through −1,0,1,2, L is the cubic Lagrange basis and T is the Chebyshev polynomial. Only even powers of u survive and E u²ʳ = 1/(2r+1). Use exact rational coefficients in Bernstein form at degrees 34 in t and 16 in λ. The resulting [1,088 rows](coefficients.csv) include the value at the stencil center. The maximum λ degree actually needed is 15. Elevation keeps the R363 convention.

For D = ∂A/∂λ, replace each two adjacent rows in λ by 16 times their difference, before rounding. At each index separately, use two successive midpoint subdivisions in t to obtain [centers and radii](modes.csv), including the rounding of each center. At the true endpoints subtracting the ideal gives exactly the point and full error polynomials. Along μ = λ the results reproduce the R363 matched case.

## Independent derivative at a point sample

The square root in the argument presents no singularity in the average. If f(u) denotes T evaluated at the same argument, integration by parts against (1−u²)/2 gives

    ∂λ E Tₖ = E [(1−u²) T″ₖ] / (16 R²),

where T″ is the derivative in its argument. The right side is valid at zero by polynomial continuity. Use Gaussian integration, independent moment inversion and this weighted second derivative. At 513 positions and seven widths, values and the matched diagonal agree within 10⁻¹² and derivatives within 10⁻¹⁰. A separate [integer check](../../../tests/test_ring_true_width_archive.py) verifies every coefficient polynomial at 35 different rational positions. It constructs 85ᵏ Tₖ(((34j−i)+17u)/85) by integer recurrence at t = i/34 and averages its powers directly.

For a disk of radius r and the velocity (x³,−0.4z³) plus a constant drift, the reconstructed change in velocity is (λ−μ)h²(x,−0.4z)/4. Hence the derivative of outward flux is 0.6πr²h²/4 on either orientation. Verify the analytic value, derivative and absence of phase variation at four true widths. [Disk and geometry controls](controls.json)

## Signed center and remainder

Use the [same local normal matrix C](../r369/REPLAY.md#four-terms-three-controls). The derivative of the reconstructed polynomial on the rim is the angular integral of

    Dₓᵀ C A_z + Aₓᵀ C D_z.

For degree 15 derivative row i and degree 16 value row j, their product contributes to true-width index i+j with weight binom(15,i) binom(16,j) / binom(31,i+j). The [272 weights](weights.csv) are nonnegative and sum to one at every output index. Average assumed endpoints as 00, (01+10)/2, 11. Index order is exchanged under this averaging, so center products use the mean of C+Cᵀ. Let a,d denote the two center vectors and r,s their radii for value and derivative. The residual bound for an ordered product, before combining width weights, is

    2π [sᵀ M |a| + |d|ᵀ M r + sᵀ M r],    M = RMS(C)+RMS(C)ᵀ.

This follows by expanding about the centers and applying Cauchy–Schwarz to each element separately. Keep both directional contributions even when the observed flows cancel. Use 16,384 angles for the means and RMS and 8,192 displaced angles with independent local projection. At the peak origin the means and RMS agree exactly with all 2,048 R369 entries. [384 controls](controls.csv)

Compare [156 settings](budgets.csv) on both origins. For each side and assumed index use the largest change in either limit across all 32 true indices for each last refinement. Include source, radial and angular orders, level digits, spatial order, angular samples and independent projection. To the 0.00002 mm²/s floor add these changes, the three split-probe changes and the integrated derivative check. Use the larger subtotal plus the largest shift with origin. [Numerical sensitivity](uncertainty.csv)

At all three earlier sites use the [144 direct probes](probes.csv), including 8 and 12 Gauss points per split interval, the weighted derivative and direct means, local projection, drift and integer shifts. Integrate the derivative from λ = 0 to 1 with 16 Gauss points, exact through degree 31. All [36 comparisons](integrals.csv) agree with endpoint differences within 8.81 × 10⁻¹⁴ mm²/s. Check the full-square measurements and original point result against their prior intervals at both origins. All [40 discrepancies](checks.csv) are below 4.15 × 10⁻¹³ mm²/s. The [additional value charge](validation.csv) includes the endpoint, direct mean, quadrature and drift differences of both sides. It goes on the value margins separately from the derivative sensitivities.

## Transfer from the full square

Form the two differences of opposite limits on the facing and far sides at the same pair of common indices. Multiply by 100K/E, reversing the order because E is negative. Keep all interval corners and outward rounding. Take the union of the [32 true-width index limits](signed.csv) at each assumed control. The [resulting derivative bounds](slopes.csv) extend from about −0.344 through +0.453 percentage points. They leave the sign undetermined.

This derivative applies to the **represented polynomial only**. The R372 endpoint bound was formed as the ideal value plus the change of the polynomial plus a spatial allowance Λ[1+(17/12)²]ε on that change. The same approximation region and norm hold for every w. Transfer only the polynomial part and reserve that one uniform allowance for the value at w. No derivative of a pointwise error bound is taken. No spatial allowance cancels or needs counting twice.

Let L,U denote the R372 error limits at the full square and d,e the lower and upper derivative bounds per control. Put t = 1−λ. The two margins needed to stay inside [−1,1] are bounded below by

    lower side   1 + L − t e
    upper side   1 − U + t d.

Keep the full R372 sensitivities on each [base margin](margins.csv) plus the additional value charge. For any assumed interval [a₀,h], restrict the three controls in μ by de Casteljau subdivision at (a₀/h)². Use exact fractions of all stored floating inputs. For each side with central margin m and endpoints l,u both 4l−3m and 5m−4u must be strictly positive. These tests are affine in t, so test both ends of the interval from 0 to 1−(w₀/h)². The Bernstein weights are nonnegative and sum to one. Testing all restricted controls therefore covers every intermediate a, every intermediate w and every common translation.

The [96 exact conditions](conditions.csv) give the [eight summaries](summary.csv) and all [selected cases](rectangles.csv). The first sufficient true widths in steps of 0.001 mm for minimum assumed widths 0.450, 0.475 and 0.500 mm are 0.496, 0.493 and 0.490 mm. Earlier direct misses and unresolved signs remain in force. Preserve [R291 limits](../r291/PROTOCOL.md).

## Replay

Run `bash docs/physics-first/r373/replay.sh` at the repository root in the [recorded environment](resources.txt). The [script](replay.sh) verifies R339–R372, 45 immediate inputs, 454 prerequisites and all 464 tests. It regenerates 16 CSVs, controls and the figure for byte comparison in fresh disk scratch. WATER_PYTHON and WATER_SCIPY_PATH allow equivalent local paths.
