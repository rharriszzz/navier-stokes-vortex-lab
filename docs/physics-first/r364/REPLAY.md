# One enclosure for two free grid phases and one common square width

[Report](../RING_MEAN_RANGE.md) · [Preset plan](PLAN.md) · [Inputs](inputs.sha256) · [Computation](../../../physics_first/ring_mean_range.py) · [Comparison and controls](../../../physics_first/ring_mean_range_check.py) · [Resources](resources.txt)

## Physical quantities

Keep the three [R353 releases](../r353/comparison.csv) with only the gap changing, the original [R352 calibration](../r352/far.csv) K, and the known signed half-circulation outlines at release. At y = 0 use the two components of velocity in the laboratory x,z plane. Call their outward flux integrals on the facing and far rims F and B in mm²/s. The estimate of the effect of the partner is M = K(F−B). The reference E is the change of the facing flux relative to the matched isolated ring. It is negative. The signed percentage error 100(M−E)/E is positive for an overestimate of the slowing.

Put the nodes at h(i+p,j+q) for any real phases p and q, h = 0.5 mm. Periods are one. Use [R362 cubic reconstruction](../r362/REPLAY.md#invert-averaging-on-the-cubic-space) from square means of common full width w, 0 ≤ w ≤ h. Let λ = (w/h)². Both components on both rims share p,q,w.

## Independent directions at one common width

Use the [R363 centered decomposition](../r363/REPLAY.md#centered-decomposition-on-the-rim). The change in signed flux on each rim is the sum of an integrated constant, a horizontal response, a vertical response and a remaining mixed term. In the horizontal response the coefficient vector is C(v+d), in the vertical one Cᵀ(v+d). Call the entries fₖ(θ). C includes the normal with its arc length factor. Let s be the chosen coordinate of the rim in grid units and r its corresponding phase. For each width index j define

    Aⱼ(r) = ∫ Σₖ fₖ(θ) mₖⱼ({s(θ)−r}) dθ.

The braces mean fractional part. mₖⱼ is the cell polynomial in row (k,j) of the [exact degree 34 by 16 Bernstein representation](../r363/coefficients.csv). Modes k = 4,…,31 suffice because the lower modes vanish. The actual one-axis response is Σⱼ bⱼ(λ) Aⱼ(r), where bⱼ are Bernstein basis polynomials of degree 16. The width controls j = 0,…,16 are coefficients. Only the two endpoints necessarily represent actual measurements.

For each j subtract the far response from the facing response at identical phase. Multiply by the interval for 100K/E, which reverses the extrema. The horizontal and vertical phases vary independently, so add their two lower endpoints and their two upper endpoints **at the same j**. Add the R353 ideal signed error and the R363 signed constant. Enlarge both ends by the sum of the two axis allowances and the R363 centered mixed allowance. This last allowance already includes the spatial approximation once for the entire difference. The mixed term can depend on all three variables and may take either sign.

The actual result is enclosed by the lowest lower and highest upper endpoints across the 17 indices. Indeed the weights bⱼ(λ) are nonnegative and sum to one, and the same weights apply to both directions. The constant, direct error and uniform mixed allowance pass through this convex combination unchanged. [All 51 pairs of limits](widths.csv) · [Individual signed ranges](ranges.csv)

## Integrating across every placement

The position has bandwidth m+1 and the fₖ have bandwidth at most (2n−1)(m+1) ≤ 4,095 for source size n = 32 and radius bandwidth m ≤ 64. Compute both spectra at 8,192 angles. The independent calculation samples 16,384 angles displaced by a half step, uses an independent local cosine projection, removes the displacement in Fourier space and shifts the final quadrature by half a step. Keep every supported frequency.

As in [R358](../r358/REPLAY.md#computing-a-full-period), evaluate the spectra at T = 65,536 angles, then assign each mass to the two neighboring bins of P = 32,768 periodic phase knots. At each width index take the circular correlation of the assigned fₖ with mₖⱼ at the phase knots. Use the conjugate of the kernel transform so the argument is position minus phase. Sum over k, invert and scale by 2π/T. Store 64 [sectors](sectors.csv) of 512 entries per differenced response, with extrema, integer locations, starting phase and first value.

Apply the last three [R358 allowances](../r358/REPLAY.md#four-allowances-for-one-axis) to every width control using the uniform [R363 bounds](../r363/modes.csv) on value, slope, curvature and derivative jumps. The periodic seam is continuous even for nonzero width, since the weights match under relabeling of the nodes. The value at the seam can be nonzero. Include all contacts of the strictly convex outline with the grid lines. The trapezoid charge is (2π/T)²/8 times the variation bound including the derivative jumps. The linear assignment charge uses the within-cell second derivative bound divided by 8P². The integral Lipschitz bound times 1/(2P) covers all points between knots. The largest [total per axis per side](charges.csv) was below 0.00005081 mm²/s. Almost all of it came from the distance to the nearest knot.

## Numerical checks and decisions

[Controls](controls.json) repeat R363's geometry and patch checks. Add displaced circles with each orientation, a cubic plus drift, and fourth powers with the exact [quartic error](../r363/REPLAY.md#one-coordinate-error-polynomials). Check all knots at common resolutions for every width coefficient across the [384 settings](budgets.csv), including shifts of the angular rule, source and contour refinements, orders 24, 28 and 32, and three sizes of each mesh. The digests are SHA-256 of the row-major arrays of little-endian doubles, width index first.

At each of eight phase pairs and widths, use a direct split at grid crossings, local cosine projection and Gauss integration of mode means. Compare 8 and 12 Gaussian points per arc, drift and periodicity. The 192 [one-axis probes](probes.csv) include intermediate widths and positions between knots. At a knot omit the between allowance. The largest discrepancy was below 1.88 × 10⁻⁷ mm²/s. Add all absolute last changes, alternate and probe discrepancies to the 0.00002 mm²/s floor per origin. Use the larger subtotal plus the shift between origins. These [sensitivity estimates](uncertainty.csv) check numerical stability separately from the analytic bounds for the representation.

At earlier placements rebuild [96 rim totals](rims.csv) from direct fluxes, the signed constants, both responses and the signed mixed terms saved in R363. The maximum discrepancy was below 8.76 × 10⁻⁹ mm²/s. The [48 corrected measurements](checks.csv) all fit inside the new limits. Keep earlier misses and unresolved signs.

Use outward arithmetic and all corners of products and ratios, including the numerical errors for repeated quantities. Take magnitudes across zero and subtract the larger endpoint magnitude from 1. Require a positive margin with maximum deviation strictly below one quarter its central value. Apply the same test for resolved signs and divisors. At 7 mm the central margin was 0.02072 points with deviation below 0.00288. An inconclusive bound alone cannot establish a miss. [Final intervals](comparison.csv) · [R291 limitations](../r291/PROTOCOL.md)

## Reproduce from the repository root

The script uses the tested daisy environment and local disk scratch. Retain the same numerical and plotting stack for byte comparison.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r364.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..363}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r364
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
prior="$prior tests.test_ring_mixed tests.test_ring_mixed_archive tests.test_ring_offsets"
prior="$prior tests.test_ring_offsets_archive tests.test_ring_transfer tests.test_ring_transfer_archive"
prior="$prior tests.test_ring_average tests.test_ring_average_archive tests.test_ring_windows"
prior="$prior tests.test_ring_windows_archive tests.test_ring_reconstruct tests.test_ring_reconstruct_archive"
prior="$prior tests.test_ring_mean_bound tests.test_ring_mean_bound_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_mean_range_check "$dir/r364"
for name in budgets.csv charges.csv checks.csv comparison.csv probes.csv ranges.csv rims.csv sectors.csv uncertainty.csv widths.csv controls.json; do
    cmp "$ev/$name" "$dir/r364/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_mean_range "$dir/r364" "$dir/mean_range.png"
cmp "$ev/mean_range.png" "$dir/mean_range.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_mean_range tests.test_ring_mean_range_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
