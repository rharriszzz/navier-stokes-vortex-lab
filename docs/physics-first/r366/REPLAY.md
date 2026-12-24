# A single calibration for nine releases with square velocity readings

[Report](../RING_MEAN_TRANSFER.md) · [Preset plan](PLAN.md) · [Inputs](inputs.sha256) · [Computation](../../../physics_first/ring_mean_transfer.py) · [Resources](resources.txt)

## What is fixed

Use [R353](../r353/comparison.csv) with the [R352 calibration](../r352/far.csv). The nominal geometry has gap 8 mm, core 2 mm, circulation 3,600 mm²/s and tilt 30°. Preserve the ring radius of 15 mm and all other release properties. Recheck all nine parameter tuples and both reference contributions for the six new comparisons. The R364 results for nominal and the 7 and 9 mm gaps pass directly into the [summary](comparison.csv). The other rows change one property at a time. No value is recalibrated.

Let F and B be the outward fluxes on the facing and far signed outlines enclosing half the circulation at release. Keep the sign of the water flux and the orientation of circulation separate. The estimator M = K(F−B) uses the known geometry in the x,z symmetry plane. The reference E for the partner effect is the facing difference between the paired and isolated cases, including viscosity. The signed error is 100(M−E)/E. A positive error means overestimating the slowing. K is positive, E is negative.

## Continuous grid and width ranges

Put the measurement centers at h(i+p,j+q) with h = 0.5 mm and arbitrary phases modulo one. A reading of either component is a uniform mean over an aligned square of full width w, 0 ≤ w ≤ h. Both sides and both components use one common p,q,w. Use the [R362 mean reconstruction](../r362/REPLAY.md#invert-averaging-on-the-cubic-space) with these actual widths. At w = 0 it reduces to the [R355 point rule](../r355/REPLAY.md).

1. Recompute the [R363 centered expansion](../r363/REPLAY.md#centered-decomposition-on-the-rim) for each rim. The mode polynomials are unchanged. The velocity field and outlines must be recomputed. Use the release's own core and strength in the [R357 derivative bound](../r357/REPLAY.md#a-uniform-velocity-approximation-on-each-patch) and the 3.25 mm half width in the spatial interpolation remainder. Apply the latter once to the entire reconstruction minus identity. Retain the signed constant, and both mixed allowances as alternatives. Only the centered allowance enters the final test. [9,408 terms](joint_terms.csv) · [Settings](joint_budgets.csv) · [Numerical charges](joint_uncertainty.csv) · [Each rim](joint_rims.csv)
2. For the integrated constants subtract far from facing and multiply by 100K/E. For the positive mixed allowances add the two sides and multiply by 100K/|E|. [Signed and unsigned quantities](limits.csv)
3. Compute both [R364 one-axis responses](../r364/REPLAY.md#integrating-across-every-placement) for every degree 16 Bernstein control in squared width. Use 65,536 angles and 32,768 phase knots. Include angular variation, derivative jumps, assignment and between-knot terms. Compare alternate expansions, contours, origins, angular and phase resolutions and the independent split integrals. [Numerical settings](axis_budgets.csv) · [Analytic charges](axis_charges.csv) · [Numerical charges](axis_uncertainty.csv) · [Probes](axis_probes.csv)
4. Subtract the sides at common phase before forming extrema. Use the reversed sign of 100K/E. Sum the two directional limits at a common width index before applying the convex hull of the control values across width. Add the ideal error and signed constant. Widen each end by the combined directional allowances and the centered mixed allowance. [13,056 sectors](axis_sectors.csv) · [204 ranges](axis_ranges.csv) · [102 pairs of limits](axis_widths.csv) · [Six new results](axis_comparison.csv)

At every step retain both numerical errors, use all quotient and product corners and round outward. Take absolute values across zero. A positive margin to 1% is sufficient if its maximum numerical deviation is strictly below a quarter of its central magnitude. Use the same rule for resolved signs and divisors. An inconclusive bound alone would leave the existence of a miss open. These analytical enclosures refer to the represented paths and fields in exact arithmetic. The checks on numerical sensitivity are separate.

## Checks on actual readings

First use all 24 [previous point measurements](../r359/samples.csv) on grids with each phase equal to zero or half a cell. Verify the identity of the zero-width rule by rebuilding the signed flux on both sides. Then use the full square width at phases 0, 1/2 for each of the six releases. Use [R365 direct tensor quadrature](../r365/REPLAY.md#direct-square-means) on all 1,408 nodes, including source orders 128, 256 and 512, with the actual release parameters in the Gaussian derivative estimate. The analytic error and numerical charges on these readings cost below 2.47 × 10⁻¹¹ mm²/s per rim. Keep the same contour, level, integration, reindexing, drift and independent inversion checks. [Node charges](grid_nodes.csv) · [Grid settings](grid_budgets.csv) · [Numerical sensitivity](grid_uncertainty.csv) · [Rim measurements](grid_rims.csv) · [Charged values](grid_charged.csv)

Independently split the two integrals at every grid crossing. Use both origins and both expansions with 8 and 12 Gauss points per arc as in R365. Reconstruct the 60 side fluxes on two paths. One uses all four [independently integrated changes](grid_sides.csv). The other starts with the signed [constant and two axis values](checks.csv) from the all-position calculation and adds the signed mixed change from the independent integral. The largest discrepancy for a one-axis response was below 8.12 × 10⁻⁹ mm²/s. The signed mixed terms remain unresolved. At knots omit the between-knot allowance on the individual responses. The complete [30 measurements](samples.csv) agreed with the two reconstructions within 7.59 × 10⁻¹³ and 1.90 × 10⁻⁸ mm²/s respectively. All direct error intervals fit inside the corresponding endpoint control as well as the overall enclosure. [All signed terms](grid_terms.csv) · [Manufactured and geometry controls](controls.json)

## What should scale with circulation?

At fixed geometry the initial velocity and vorticity scale by the circulation ratio g. The outline enclosing half the circulation is unchanged. The flux of velocity through it scales by g, as do the signed constant, directional extrema and mixed bound. The viscous contribution to the vorticity rate and the corresponding rate of the contour level both scale by g. Dividing their difference by the normal vorticity gradient, which also scales by g, gives the same contribution to boundary speed and area rate. Use the [R359 separation of the two parts](../r359/REPLAY.md). The reference E includes both, so the signed percentage errors need not be identical.

For each changed strength, compare the facing flow and viscous differences, the two ideal nets, two full-width nets, two signed constants, two mixed bounds and 68 directional extrema with the corresponding nominal quantities. Use scale one for the viscous difference and g otherwise. All 156 [scaling checks](scaling.csv) agreed within sensitivity and 1.64 × 10⁻¹³ mm²/s. Each keeps the uncertainties from both releases. Preserve the [R291 limits](../r291/PROTOCOL.md), earlier misses and unresolved comparisons.

## Reproduce from the repository root

Use the recorded daisy environment with local disk scratch. Keep the numerical and plotting installations fixed for byte comparisons. The [run index](RUN.md) also links each earlier study to its separate replay.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r366.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..365}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r366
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
prior="$prior tests.test_ring_mean_bound tests.test_ring_mean_bound_archive tests.test_ring_mean_range"
prior="$prior tests.test_ring_mean_range_archive tests.test_ring_mean_direct tests.test_ring_mean_direct_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_mean_transfer "$dir/r366"
for name in axis_budgets.csv axis_charges.csv axis_comparison.csv axis_probes.csv axis_ranges.csv axis_sectors.csv axis_uncertainty.csv axis_widths.csv checks.csv comparison.csv grid_budgets.csv grid_charged.csv grid_nodes.csv grid_rims.csv grid_sides.csv grid_terms.csv grid_uncertainty.csv joint_budgets.csv joint_rims.csv joint_terms.csv joint_uncertainty.csv limits.csv samples.csv scaling.csv controls.json; do
    cmp "$ev/$name" "$dir/r366/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_mean_transfer "$dir/r366" "$dir/mean_transfer.png"
cmp "$ev/mean_transfer.png" "$dir/mean_transfer.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_mean_transfer tests.test_ring_mean_transfer_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
