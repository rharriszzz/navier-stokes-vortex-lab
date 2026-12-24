# Independent full measurements near the estimated endpoints

[Report](../RING_MEAN_DIRECT.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Node calculation](../../../physics_first/ring_mean_direct.py) · [Measurement and closure](../../../physics_first/ring_mean_direct_check.py) · [Resources](resources.txt)

## Where to look

Use the [R364 model and definitions](../r364/REPLAY.md#physical-quantities). Its signed limits all came from the last width control, the actual endpoint w = h = 0.5 mm. From the [archived sectors](../r364/sectors.csv), for each gap take the highest facing-minus-far contribution in each axis at this width. Pair their locations for the lower prediction, since 100K/E is negative. Take the two minima for the upper prediction. Recompute the locations and require exact equality with the six preset pairs. These give the extremes of the two separate terms at the knots. The mixed term is position dependent. The overall maximum need not occur at one of those positions.

Also check two intermediate widths with both phases between knots at all three gaps. All positions are dyadic fractions so that adding and subtracting full periods preserves the node coordinates exactly. Use the same laboratory grid on both sides.

## Direct square means

Create equally spaced nodes with a full extra cell of padding. Use physical Gauss points and the actual Gaussian line velocities on a tensor product of eight abscissas per coordinate. Do this separately with 128, 256 and 512 samples around each ring. The polynomial velocity field is used only for independent checks on this path.

For an n-point Gauss rule, expand about the center through degree 2n−1. The polynomial mean is exact. By [R357](../r357/REPLAY.md#a-uniform-velocity-approximation-on-each-patch) a bound on the vector remainder throughout the interval is

    R = V₂ₙ (w/2)²ⁿ / (2n)!.

Apply the scalar remainder to each unit vector projection. Both the normalized quadrature and the true average have positive weights of total mass one. The one-dimensional error is at most 2R. Split the tensor difference into the first-coordinate error followed by the exact other average and the second-coordinate error followed by the first quadrature. Neither operator increases the supremum norm. Thus 4R bounds the node error in exact arithmetic. For n = 8 and w = 0.5 mm it is below 1.82 × 10⁻¹⁵ mm/s. Floating point error and source quadrature are checked separately.

Check orders four and six at every fine node, then compare with the [R360 square averages](../r360/REPLAY.md) of the order 32 velocity polynomial by integration of the modes and by their primitives. The largest vector discrepancies for orders four and six relative to eight were below 2.30 × 10⁻⁹ and 1.91 × 10⁻¹³ mm/s. The two polynomial checks were within 5.41 × 10⁻¹³ mm/s. Multiply the sum of the final change and both polynomial discrepancies, and separately the analytic charge, by ΛA². Here Λ bounds perimeter at either origin and A = 5/4 + (w/h)²/6 bounds the one-dimensional value weights. The largest [combined charge](nodes.csv) was below 2.25 × 10⁻¹¹ mm²/s.

## Independent checks along the outlines

Integrate along the known outlines using the [R362 reconstruction and independent moment solve](../r362/REPLAY.md#invert-averaging-on-the-cubic-space). Keep the two origins, Cartesian and trigonometric representations, cell and sign splits, drift, reindexing, area and level checks. Add the [sensitivity estimates](uncertainty.csv) to the [raw integrals](rims.csv), then include the node charges in the [final intervals](charged.csv). Each saved grid digest uses the x and z axes followed by the two-component values as row-major little-endian doubles. [All 528 settings](budgets.csv) · [Controls](controls.json)

Separately integrate the [R363 four-term expansion](../r363/REPLAY.md#centered-decomposition-on-the-rim) at the grid crossings. Use 8 and 12 Gauss points on each arc with independent local projection and direct Gaussian integration of the mode means. Compare to the polynomial implementation. Add the floor and both discrepancies at each origin, take the larger subtotal and add the origin change. Check each signed constant against R363 and each mixed magnitude against its bound. [All terms](terms.csv) · [Rebuilt totals](sides.csv)

Verify each full-width [axis extremum](extrema.csv) with its two numerical errors, angular and assignment allowances. All 12 discrepancies were below 1.28 × 10⁻⁸ mm²/s. Add the measured mixed term to the [signed knot predictions](predicted.csv) and compare to full readings. The largest central difference was below 2.44 × 10⁻⁷ points. The sign of the mixed contribution remains unresolved.

Use all corners of products and quotients, outward intervals, repeated charges and the strict quarter-signal sign and divisor test. For each [direct measurement](comparison.csv) check inclusion in the R364 interval. In [checks.csv](checks.csv), clearance values compare outer endpoints of the observed and enclosing intervals. These are distances between limits. The separately recorded differences above and below propagate both errors and use their own sign tests. Preserve [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the same daisy software stack for byte comparisons. The replay uses a new directory on disk.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r365.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..364}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r365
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
prior="$prior tests.test_ring_mean_range_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_mean_direct_check "$dir/r365"
for name in budgets.csv charged.csv checks.csv comparison.csv extrema.csv nodes.csv predicted.csv rims.csv sides.csv terms.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r365/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_mean_direct "$dir/r365" "$dir/mean_direct.png"
cmp "$ev/mean_direct.png" "$dir/mean_direct.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_mean_direct tests.test_ring_mean_direct_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
