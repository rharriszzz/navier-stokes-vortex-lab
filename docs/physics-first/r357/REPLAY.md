# Bounding two-axis interaction for translated cubic grids

[Report](../RING_MIXED.md) · [Rules set before measurement](PLAN.md) · [Inputs](inputs.sha256) · [Polynomial and bounds](../../../physics_first/ring_mixed.py) · [Evaluation](../../../physics_first/ring_mixed_check.py) · [Resources](resources.txt)

## A decomposition on the same rim

Keep [R354 geometry](../r354/REPLAY.md) and [R355 cubic interpolation](../r355/REPLAY.md). The paired left ring meets y = 0 twice, σ = +1 facing and −1 far. Each known rim encloses half the release circulation. Use mm and seconds. For the trigonometric path P(θ) = c + r(θ)(cos θ,−σ sin θ), write N = σ(−z′,x′). Then the signed water flux W(u) = ∫ N·u(P) dθ. The path, N and the [correction K](../r352/comparison.csv) are fixed while the grid translates. The grid spacing h = 0.5 mm. The two components of velocity use identical linear operators.

Let Xₚ interpolate at x using the four neighboring x readings with phase p, and Zq similarly in z. Identity is denoted by 1. On a tensor grid these commute. In particular

    Xₚ Zq − 1 = (Xₚ − 1) + (Zq − 1) + (Xₚ − 1)(Zq − 1).

Call the last term the mixed sampling error. If instead we begin from two already sampled axes, the interaction between changing p′ to p and q′ to q is

    Xₚ Zq − Xₚ Zq′ − Xₚ′ Zq + Xₚ′ Zq′ = (Xₚ − Xₚ′)(Zq − Zq′).

The special case p′ = q′ = 0 gives the [R356 interaction](../r356/REPLAY.md#is-one-axis-enough-to-predict-the-other). Denote the two signed fluxes from the rightmost products by D and I, respectively.

## A uniform velocity approximation on each patch

Center a square of half width L = 3 mm on the geometric line. Check the constant coefficient of r plus the sum of all other harmonic amplitudes, the offset from the geometric line and 2h = 1 mm of stencil reach. Their sum is smaller than L in each coordinate. This includes all positions of the grid, for both choices of origin.

For the [Gaussian line field](../../../physics_first/ring_strain.py) take the Fourier transform with kernel exp(−ik·x) and inverse factor (2π)⁻³. The normalized Gaussian of width a has transform exp(−a²|k|²/4) by three one-dimensional Gaussian integrals. The velocity is the curl of the inverse negative Laplacian of the smoothed line vorticity. Its multiplier is ik×/|k|², with operator norm 1/|k|. Equivalently integrating the Gaussian over a ball of radius r gives the normalized incomplete gamma of order 3/2 used in the radial kernel. The unsmoothed line source has Fourier norm at most Γℓ, where Γ = 3,600 mm²/s and ℓ = 4πR is the combined length of both rings, R = 15 mm. This total-variation bound also holds for the source sum with the same total lengths.

For a unit direction d, n derivatives multiply by (ik·d)ⁿ. The integral of |cos θ|ⁿ over the unit sphere is 4π/(n+1). Integrating the remaining kⁿ⁺¹ exp(−a²k²/4) from zero to infinity gives a uniform vector bound

    Vₙ = Γℓ (2/a)ⁿ⁺² Gamma((n+2)/2) / [4π²(n+1)].

Use n first-kind Chebyshev roots per axis. Their monic nodal polynomial on [−L,L] is 2(L/2)ⁿ Tₙ(x/L). The one-dimensional interpolation remainder is at most 2(L/2)ⁿ Vₙ / n! by projection onto any unit vector. A cosine transform of bounded data gives a constant coefficient bounded by the data maximum and the remaining n−1 coefficients bounded by twice it. The interpolation operator norm is thus at most 2n−1. Split the tensor error as (1−A)u + A(1−B)u with A,B the two polynomial interpolants. Use the uniform spatial remainder

    εₙ = 2n · 2(L/2)ⁿ Vₙ / n!.

For n = 32 and a = 2 mm this is below 2.29 × 10⁻¹² mm/s. This bound assumes exact values at the nodes. It does not bound floating-point roundoff or angular source quadrature. Check both separately. The fine interpolant differed from the evaluated velocities by less than 8.25 × 10⁻¹³ mm/s at 673 other positions per rim. Represent the square edges by the nearest points inside the domain when addition of the center rounds outward.

## Local cubic errors

At each θ expand the spatial polynomial dotted with N in the two local coordinates ξ,η. Their unit of length is 2h = 1 mm. The expansion over the displaced stencil is

    N·uₙ(P + 2h(ξ,η)) = Σ cₐᵦ(θ) Tₐ(ξ) Tᵦ(η).

Translate and scale each Chebyshev factor by the three-term recurrence, multiplying by the local variable with 2ξTₖ = Tₖ₊₁ + Tₖ₋₁ for k ≥ 1 and ξT₀ = T₁. Independently evaluate and project on n roots in each local coordinate. Both give the same coefficients within numerical sensitivity.

For a fractional cell position t from 0 to 1 and the [four Lagrange weights](../r355/REPLAY.md#interpolating-at-a-rim-point) wⱼ, the action of the interpolation error on a local mode is

    mₐ(t) = Σⱼ wⱼ(t) Tₐ((j−t)/2) − Tₐ(0),       j = −1,0,1,2.

This vanishes identically for a = 0,1,2,3. For a = 4 it equals −(1+t)t(1−t)(2−t)/2 with magnitude at most 9/32. For all 32 modes construct power coefficients with rational arithmetic. Convert a degree d polynomial with coefficients bₖ to Bernstein coefficients Σₖ≤ᵢ bₖ binom(i,k)/binom(d,k). Since the Bernstein basis is nonnegative and sums to one, the coefficient range encloses the values. Subdivide exactly three times by taking successive midpoints, and combine the eight ranges. Intersect with the bound from the 5/4 absolute weight sum and |Tₐ| ≤ 1. Convert the bounds outward. Let Aₐ be maximum absolute value and Sₐ the upper minus lower endpoint of this enclosure. [Mode limits](modes.csv) also records first and second derivative bounds inside a cell and the size of the periodic derivative jump.

## Integrating an envelope for all translations

Each mixed contribution has factors mₐ and mᵦ. For interaction they become the differences of the corresponding modes between two phases. Only a,b ≥ 4 remain. At most n−1 powers occur along each axis of the spatial polynomial. With m the largest radius harmonic, the Cartesian position and tangent have bandwidth at most m+1. The normal coefficients therefore have angular bandwidth at most d = (2n−1)(m+1) = 4,095 on the fine rim. The mean square has bandwidth at most 2d. Uniform periodic sampling with more than 2d angles integrates it exactly in exact arithmetic since each nonconstant retained Fourier mode sums to zero. Use 16,384 angles and compare 8,192, also checking the independent transform on a shifted angular mesh.

Set Rₐᵦ = sqrt(mean cₐᵦ²). Cauchy–Schwarz bounds the absolute integral by 2π Rₐᵦ. Bound the rim length by Λ = 2π times the Fourier upper bound for r plus |r′|, using amplitude sums. The two interpolation operators have norms at most 5/4. Thus each difference from identity has norm at most 9/4 and each difference between phases has norm at most 5/2. The bounds in mm²/s are

    |D| ≤ 2π Σ Rₐᵦ Aₐ Aᵦ + Λ (9/4)² εₙ
    |I| ≤ 2π Σ Rₐᵦ Sₐ Sᵦ + Λ (5/2)² εₙ.

These inequalities cover all phases for the represented geometry and the exact evaluations of its velocity model. They take no credit for cancellation. [All 4,704 terms](terms.csv) show the contributions on the six peak-centered rims. Mode (4,4) accounts for about 56% of the polynomial part of the interaction bound.

## Checks against the finite measurements

[Budgets](budgets.csv) vary each resolution separately, including the four direct axes from [R353](../r353/PLAN.md). The [sensitivity](uncertainty.csv) on a bound adds the floor, absolute final changes and independent discrepancy. Use the larger subtotal over the two origins and add their shift. One term has a 0.00002 mm²/s floor. The four-estimate interaction uses four such charges. The largest shift of either bound between origins was below 2.89 × 10⁻⁷ mm²/s. The last order change was below 1.15 × 10⁻⁷. Source changes and the independent transform contributed less than 1.17 × 10⁻¹² and 5.87 × 10⁻¹⁶ respectively. These empirical checks on the release and floating point are separate from the analytic interpolation remainder.

For the test field (x⁴z⁴ + 3x, −0.4x⁴z⁴ − 2z), each univariate quartic error has the signed factor −h⁴(1+t)t(1−t)(2−t). Compare the product with both implementations on a displaced circle and both normals. This nonzero test checks the signs, scale and angular integration. [Polynomial and direct controls](controls.json)

For every earlier placement independently integrate D by splitting at the grid crossings. Use 8 and 12 Gaussian nodes per piece, both origins and both local expansions. Their signed values are in [observations.csv](observations.csv). Form the four-term difference of D, which eliminates the one-axis parts exactly. Check against the corresponding four measured nets in [R356](../r356/rims.csv) with all interval endpoints and all four errors, even at repeated positions. The largest discrepancy was below 9.08 × 10⁻¹³ mm²/s [by side](checks.csv) and 1.26 × 10⁻¹² mm²/s [after taking the corrected difference](interactions.csv). All prior interaction signs remain unresolved.

In the [summary](comparison.csv) combine both [side bounds](rims.csv) by addition, K and 100/|E|. E is the negative partner effect measured against isolation. Use the full intervals with outward rounding, every ratio and product corner, and the strict quarter-signal rule on margins and signs. Subtract each allowance separately from the smallest observed R356 margin. Retain the difference as positive only if the largest endpoint deviation is less than a quarter of its magnitude. These differences measure room within an observed margin. They do not bound unsampled one-axis changes. Retain the [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use [these versions](resources.txt) and adjust the two local paths. Use disk scratch and preserve partial results on failure. Platform differences can affect bytes. Prior studies need only hashes and tests.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r357.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..356}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r357
sha256sum -c "$ev/inputs.sha256"
prior="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius"
prior="$prior tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections"
prior="$prior tests.test_ring_concentration tests.test_ring_snapshots tests.test_ring_snapshots_archive"
prior="$prior tests.test_ring_balance tests.test_ring_balance_archive tests.test_ring_material"
prior="$prior tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive"
prior="$prior tests.test_ring_exchange tests.test_ring_exchange_archive tests.test_ring_spin"
prior="$prior tests.test_ring_spin_archive tests.test_ring_partition tests.test_ring_partition_archive"
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape"
prior="$prior tests.test_ring_shape_archive tests.test_ring_sensitivity tests.test_ring_sensitivity_archive"
prior="$prior tests.test_ring_onset tests.test_ring_onset_archive tests.test_ring_sides"
prior="$prior tests.test_ring_sides_archive tests.test_ring_far tests.test_ring_calibration"
prior="$prior tests.test_ring_calibration_archive tests.test_ring_map tests.test_ring_map_archive"
prior="$prior tests.test_ring_grid tests.test_ring_grid_archive tests.test_ring_cubic"
prior="$prior tests.test_ring_cubic_archive tests.test_ring_phase tests.test_ring_phase_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_mixed_check "$dir/r357"
for name in budgets.csv comparison.csv controls.json rims.csv uncertainty.csv modes.csv terms.csv observations.csv checks.csv interactions.csv; do
    cmp "$ev/$name" "$dir/r357/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_mixed "$dir/r357" "$dir/mixed.png"
cmp "$ev/mixed.png" "$dir/mixed.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_mixed tests.test_ring_mixed_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
