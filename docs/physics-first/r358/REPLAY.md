# Enclosing translated grids along each axis

[Report](../RING_OFFSETS.md) · [Preset plan](PLAN.md) · [Input hashes](inputs.sha256) · [One-axis calculation](../../../physics_first/ring_offsets.py) · [Comparison](../../../physics_first/ring_offsets_check.py) · [Resources](resources.txt)

## Keep the signed flux differences

Use the [R357 definitions of the two normals, patches and modes](../r357/REPLAY.md#a-decomposition-on-the-same-rim). All lengths are in mm and times in seconds. The only moving object here is the sampling grid. One real pair p,q, modulo one, specifies both rims’ grid nodes h(i+p,j+q) in laboratory x,z at y = 0, h = 0.5. Both components use the same cubic weights. The paired and isolated releases, both signed contours and the calibrated correction stay fixed.

For one rim the net outward water flux W changes by Aₓ(p) + A_z(q) + D(p,q), where D is the R357 mixed term. Aₓ uses the x interpolant with z held at its actual value and subtracts the original flux. A_z uses the complementary operation. For d equal to x or z let P be the parameterized rim and s(θ) = P_d(θ)/h. Dot the tensor Chebyshev velocity polynomial with the unnormalized outward normal. Expand in local displacement along d in units of 2h, keeping the other displacement zero. Write fₐ(θ) for the coefficient of mode a. The corresponding one-axis response for the polynomial is

    A_d(p) = ∫ Σₐ₌₄ⁿ⁻¹ fₐ(θ) mₐ({s(θ)−p}) dθ.

Braces denote fractional part. The periodic extension of each [mode error](../r357/modes.csv) is continuous because it vanishes at the endpoints. Its derivative can jump. Use the [previous exact rational calculation](../r357/REPLAY.md#local-cubic-errors) to bound the absolute value, first and second derivatives in a cell and jump in the first derivative by aₖ, bₖ, cₖ and Jₖ for mode k. All modes below four are reproduced.

## Computing a full period

If the largest radius harmonic is m, the Cartesian coordinates and normal have bandwidth at most m+1. The normal coefficients have bandwidth at most (2n−1)(m+1) by the same argument as [R357](../r357/REPLAY.md#integrating-an-envelope-for-all-translations). At n = 32 and m = 64 this gives 4,095. Sampling at 8,192 angles recovers those Fourier coefficients in exact arithmetic. Retain every allowed frequency. The largest discarded magnitude was below 7.11 × 10⁻¹⁵. For each k define Fₖⱼ as the sum of the absolute Fourier coefficients of fₖ times |frequency|ʲ, counting both signs and taking the zeroth power as one. This bounds its j-th derivative for j = 0,1,2. Let Rₖ be the square root of the sum of squared coefficient magnitudes, the RMS by Parseval.

Evaluate the spectra on T = 65,536 angles by zero padding. Set H = 32,768 equal subdivisions of one phase period. At an angle with H{s} = i+r put weights (1−r)fₖ and rfₖ on bins i and i+1, wrapping both indices. Add over angles. Circular correlation of these sums with mₖ(j/H) evaluates the weighted sum with kernel mₖ((i−j)/H). Use the conjugate spectrum of the kernel, sum over modes, inverse transform and multiply by 2π/T. This evaluates all H offsets on one axis without a loop over angle and phase pairs. It keeps p and q independent while enforcing the same p and the same q on both sides.

## Four allowances for one axis

In [charges.csv](charges.csv) every amount in the total has units mm²/s. These are analytic bounds for the representation in exact arithmetic. Numerical checks are separate.

1. **Velocity.** The [spatial approximation](../r357/REPLAY.md#a-uniform-velocity-approximation-on-each-patch) has uniform vector remainder εₙ. The absolute weight sum is at most 5/4. With Λ the upper bound on perimeter charge Λ(1+5/4) εₙ.
2. **Angle integration.** Let V and U bound |s′| and |s″| from the Fourier amplitude sums for the path and h. Strict convexity gives at most two contacts with any one grid line. The projection fits a segment of length 2r_max. Bound the number of contacts by C = 2(floor(2r_max/h)+1). The total variation of the first derivative of the integrand is bounded by

       2π Σₖ [Fₖ₂ aₖ + 2 Fₖ₁ bₖ V + Fₖ₀ (cₖ V² + bₖ U)]
       + C V Σₖ Fₖ₀ Jₖ.

   The first line bounds the smooth second derivative by the product and chain rules. The second adds the derivative jumps, including the periodic seam if appropriate. A tangency has zero crossing speed. On each angular interval of length δ the trapezoid rule integrates the linear interpolant. The error kernel for its second derivative measure has absolute value t(δ−t)/2 ≤ δ²/8 for 0 ≤ t ≤ δ. This follows by integrating each ramp (x−t)₊ against the interpolation error. Multiply the variation by (2π/T)²/8. This works with the jumps included.
3. **Linear assignment.** For any phase knot j/H the two neighboring bins interpolate the kernel on an interval of length 1/H with no internal seam. The linear interpolation error is at most cₖ/(8H²). Charge 2π Σₖ Fₖ₀ cₖ/(8H²).
4. **Between knots.** The continuous periodic mode is Lipschitz with constant bₖ. By Cauchy–Schwarz the integral of |fₖ| is at most 2πRₖ. Thus the response is Lipschitz in phase with constant at most 2π Σₖ Rₖ bₖ. The nearest knot is at most 1/(2H) away in circular distance. Charge the product. This uses the integral itself for the between-knot step, so there is no need to assume the binned response is smooth.

The largest total on any individual rim and axis is below 0.00004209 mm²/s. The largest contributions from angular integration, assignment and velocity approximation are below 4.18 × 10⁻⁷, 1.85 × 10⁻⁹ and 5.86 × 10⁻¹¹ respectively. The between-knot allowance dominates.

## Numerical controls and reconstruction

[Controls](controls.json) include the [R353 direct reference](../r353/PLAN.md), geometry and velocity patch checks and polynomial tests on an offset circle with both normals. The quartic in the sampled coordinate gives the known error −h⁴(1+t)t(1−t)(2−t) at fraction t. The reproduced field includes drift. Independently recompute the series using 16,384 angular positions and local cosine projection, shifting the final angle mesh half a step. Vary source, radial quadrature, radius level precision, angular contour resolution, spatial order and both mesh counts as specified in the [plan](PLAN.md). Compare entire arrays on common knots. [Budgets](budgets.csv) store extrema, changes, bandwidth and SHA-256 of each little-endian double array.

[Probes](probes.csv) split the actual angular integral at grid crossings. Use independent Newton interpolation of directly evaluated patch velocities, 8 and 12 Gaussian points per piece, a period shift and a constant drift. Eight phases per axis lie on the R356 knots. Four more lie between R358 knots. At knots charge only the first three analytic errors. Between knots include the fourth. The largest discrepancy at the eight knots was below 6.06 × 10⁻⁹ mm²/s. Every probe passed its specific bound.

[Each numerical sensitivity](uncertainty.csv) adds the floor of 0.00002 mm²/s, absolute final changes, independent discrepancies, quadrature, drift and period checks. Use the larger subtotal over the two origins plus their shift. These charges assess numerical stability including the geometry and source approximations. They do not constitute a floating-point interval proof.

For every earlier position add the signed direct flux, both one-axis changes and the [independently integrated mixed term](../r357/observations.csv). The maximum difference from R356 was below 8.61 × 10⁻⁹ mm²/s [per side](rims.csv) and 1.60 × 10⁻⁸ [for the corrected estimate](checks.csv). All 192 measured error intervals fit inside the new limits. The earlier unresolved interaction signs remain unresolved.

## Final comparison

For each phase take the facing change minus the far change. Retain extrema over all H knots with both errors. The [128 sectors per axis](sectors.csv) include every sector’s start, extrema and their indices. Multiply by 100K/E, where the fixed [calibration](../r352/comparison.csv) K is positive and the partner’s effect against isolation E is negative. This reverses extrema. Use the absolute scale for charges and add both sides. [Signed changes and charges](ranges.csv)

Start from the [R353 signed error](../r353/comparison.csv) 100(K(F−B)−E)/E. Add the two lower signed changes to form one endpoint and the two upper changes for the other. Expand outward by the two axis charges and the [R357 mixed sampling allowance](../r357/comparison.csv) once. The four-term interaction allowance belongs to a different decomposition. Use outward-rounded interval operations with all product and quotient corners, all charges even for repeated inputs and the magnitude across zero.

At 7 mm the central upper knot result is 0.9686913%. The central mixed and single-axis allowances total 0.00819292 points rounded up. The resulting upper endpoint is about 0.9768842% before numerical sensitivity, 0.9794065% with it. For the [decision](comparison.csv) subtract the larger of the two endpoint magnitudes from 1. Require a positive margin with maximum deviation strictly below a quarter of its central value. At 7 mm these are 0.0231158 and 0.0025223 points respectively. Keep the same rule for signs and denominators. An inconclusive bound would require more evidence to establish either outcome. Preserve [R291 limitations](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the recorded daisy environment. The runtime paths identify the tested installations. Run with clean disk scratch on the same numerical stack for byte comparisons including plot rendering.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r358.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..357}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r358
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
prior="$prior tests.test_ring_mixed tests.test_ring_mixed_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_offsets_check "$dir/r358"
for name in budgets.csv comparison.csv controls.json rims.csv uncertainty.csv charges.csv probes.csv ranges.csv sectors.csv checks.csv; do
    cmp "$ev/$name" "$dir/r358/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_offsets "$dir/r358" "$dir/offsets.png"
cmp "$ev/offsets.png" "$dir/offsets.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_offsets tests.test_ring_offsets_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
