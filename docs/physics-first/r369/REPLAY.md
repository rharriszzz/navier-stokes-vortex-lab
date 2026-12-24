# Center the two width endpoints separately

[Result](../RING_WIDTH_BOUND.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Modes](../../../physics_first/ring_width_modes.py) · [Bound](../../../physics_first/ring_width_bound.py) · [Checks](../../../physics_first/ring_width_bound_check.py) · [Resources](resources.txt)

## A mismatch leaves a quadratic signal

Keep the [R368 physical quantities](../r368/REPLAY.md#inputs-and-independent-measurements). Let h = 0.500 mm, a the assumed full width, μ = (a/h)² and t the fraction into a cell. The actual squares always have full width h. In local Chebyshev coordinates with reach R = 5/2 cells, write vₖ = Tₖ(0). At assumed endpoint b = 0 or 1 the error on mode k is

    mᵇₖ(t) = Σⱼ [Lⱼ(t) − b Lⱼ″(t)/24] ∫ Tₖ((j−t+s)/R) ds − vₖ

where j runs from −1 through 2, L is the cardinal cubic and s runs from −1/2 to 1/2. At intermediate μ the error is (1−μ)m⁰ + μm¹. For powers of t−s use the even moments 1/[(2r+1)4ʳ] and zero odd moments. The first four errors are exactly **0, 0, 2(1−b)/75, 0**. The third entry follows from T₂(x) = 2x²−1, the variance 1/12 and the second derivative correction. With an accurate width all four vanish.

Convert the polynomials for k = 0,…,31 to [rational degree 34 Bernstein coefficients](coefficients.csv). Apply the [R363 subdivision](../r363/REPLAY.md#exact-simultaneous-bounds) at two levels, for each endpoint separately. Keep the [midpoints d, radii r, amplitudes and derivative bounds](modes.csv) including the rounding error in d. The two endpoint values at the cell seam agree exactly. The power degree is at most 34. The [independent test](../../../tests/test_ring_width_bound_archive.py) checks all 64 identities at 35 distinct rational arguments using Chebyshev antiderivatives. The corrected endpoint agrees exactly with all 32 R363 full-width rows.

## Four terms, three controls

Let C(θ) be the [matrix of local velocity coefficients projected on the oriented normal](../r363/REPLAY.md#centered-decomposition-on-the-rim), including the line element. For each endpoint write Bᵇ = v+dᵇ and Xᵇ(t) = mᵇ(t)−dᵇ. Use the analogous Z for the second cell coordinate. For endpoints i in x and j in z the density of the change from the ideal polynomial is

    constant    (Bⁱ)ᵀ C Bʲ − vᵀ C v
    horizontal  (Xⁱ)ᵀ C Bʲ
    vertical    (Bⁱ)ᵀ C Zʲ
    joint       (Xⁱ)ᵀ C Zʲ

The constant here is independent of both grid phases. Its value depends on the choice of center and can vary with assumed width. The joint term is the only term that depends on both phases. Compute the controls of each expression as the pair (0,0), the average of (0,1) and (1,0), and the pair (1,1). Combine with weights (1−μ)², 2μ(1−μ), μ². Treating the middle control as a measurement at μ = 1/2 would lose the cross terms.

For the constant use the angular mean of C. By Cauchy–Schwarz, the magnitude of the integrated joint term for one endpoint pair is at most

    2π Σₖₗ RMS(Cₖₗ) rⁱₖ rʲₗ.

The middle control uses the mean of the two distinct bounds. Replacing radii by amplitudes gives an alternative bound with d = 0. Keep that version for comparison alone. Include the [R360 spatial remainder](../r360/REPLAY.md#a-polynomial-over-the-entire-footprint) ε once, before splitting the polynomial difference. Each of the three controls has reconstruction norm at most (17/12)². A perimeter upper bound times [1+(17/12)²] ε therefore covers reconstruction and identity together.

The [2,048 mean and RMS pairs](moments.csv) include the low modes. Use 16,384 angles with support through 4,095, enough to integrate squared coefficients exactly in the representation. Independently use cosine projection and 8,192 shifted angles. At both origins keep the [156 settings](budgets.csv) and all [last changes](uncertainty.csv). For each signed constant and each bound use the 0.00002 mm²/s floor plus absolute final changes in source, radial order, angular representation, level digits, spatial order, angular samples and independent result. Take the larger subtotal and add the shift between origins.

Use the signed difference of [rim constants](rims.csv) with the original 100K/E and the sum of the positive rim allowances with 100K/|E|. Keep both errors, all product and ratio corners and outward rounding. For the common width, all three nonnegative Bernstein weights sum to one, so the [largest upper endpoint](overall.csv) covers every width. The [control table](comparison.csv) gives separate bounds for each control. Keep a sign or divisor only when its error is strictly below a quarter of its magnitude. In particular the full-width constant has unresolved sign.

## Independent reconstruction

Use 513 cell coordinates to check every mode by direct Gaussian means and independent cubic moment inversion. For an absolute coordinate x and p(t) = (1+t)t(1−t)(2−t), applying endpoint b to full-width means of x⁴ changes its value by

    (1−b) h² x²/2 + h⁴ [−p(t) + b p″(t)/24 + 1/80 − b/24].

The first term comes from the quadratic part of the expansion at x. For a displaced disk use the product of the reconstructed fourth powers in the two coordinates with both signed orientations and an added drift. Compare each control pointwise and after integration. Repeat the physical geometry, level, source and off-node velocity checks on both rims. [Controls](controls.json)

At all three fixed sites compare the four integrated terms at both origins, using independent local projection and direct mode averages, orders 8 and 12, a constant drift and whole-period relabeling. Add all discrepancies, a floor and the origin shift. [144 terms](probes.csv) · [18 signed integrals](observations.csv) · [Nine estimates](checks.csv). Against R367 and R368 the largest central discrepancies are below 3.36 × 10⁻¹³ mm²/s per side and 6.15 × 10⁻¹³ mm²/s after correction. Their intervals overlap. The [comparison to finite margins](room.csv) evaluates the three controls at exact decimal widths and retains errors on both operands. No inference of total error between placements follows from the joint bound alone. Keep [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use `bash docs/physics-first/r369/replay.sh` in the [recorded environment](resources.txt). The [script](replay.sh) verifies R339–R368, all 102 inputs, 412 prerequisites and 424 final tests. It creates fresh disk scratch and compares the twelve CSVs, JSON and figure byte for byte. Use the same numerical and plotting versions and fonts. WATER_PYTHON and WATER_SCIPY_PATH can point to equivalent local installations.
