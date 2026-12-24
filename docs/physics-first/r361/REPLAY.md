# Interpolate the averages at their actual grid locations

[Report](../RING_WINDOWS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Calculation](../../../physics_first/ring_windows.py) · [Resources](resources.txt)

## Order of operations

Use the [R355 sixteen-node rule](../r355/REPLAY.md#interpolating-at-a-rim-point) on laboratory grid centers h(i+p,j+q) in x,z, where h = 0.5 mm and p and q take all four combinations of zero and 1/2. Use a common pair for both sides of the left ring, both velocity components and all widths in a comparison. The grid orientation stays fixed. Use the known half-circulation levels of the two original signed rims at y = 0. The area used for a reading can cross the outline. It is never clipped.

Let S_w be the [uniform square average](../r360/REPLAY.md#a-centered-square) with full width w. Let G be the tensor cubic interpolant from a grid of center readings. Evaluate G(S_w u) on the rim. In particular the input to each of the sixteen weights is the mean at one node. Averaging the interpolated field about a rim point would be a different operation. The widths 0, 0.5, 0.25 and 0.125 mm vary independently of h. At w = h the squares meet at their edges. At smaller positive w there are gaps.

## Controls at every node

Retain both [R360 polynomial operations](../r360/REPLAY.md#a-polynomial-over-the-entire-footprint), the enlarged half width of 3.25 mm and the 3 mm inner square. Check the full node array for each rim against the latter, including every outer stencil point. The least clearance is over 0.2692 mm. For each positive width independently integrate the Gaussian line velocity with 4 × 4 and 6 × 6 Gauss rules in the physical square. For zero width use direct velocities. Use the Euclidean norm of each velocity difference. Repeat for 24, 28 and 32 Chebyshev roots per axis, verify the separate primitive calculation and reindex each grid by integer periods.

Over [10,836 node checks](nodes.csv), 8,127 of them positive-width readings, the largest direct discrepancy was below 7.70 × 10⁻¹³ mm/s. The largest quadrature change was below 2.32 × 10⁻⁹ mm/s. The last spatial order change was below 1.10 × 10⁻¹² mm/s.

The cubic absolute-weight sum on the tensor grid is at most (5/4)². The maximum error in a line integral is bounded by this times the largest vector error times the perimeter upper bound Λ, taking the larger Λ across origins. This applies to either normal or tangential flux. Positive and negative parts of the normal flux are also 1-Lipschitz in its value. For each integral charge

    B_num = Λ (5/4)² (d_direct + d_quadrature + d_primitive + d_order)
    B_rep = Λ (5/4)² ε₃₂.

The first estimates numerical sensitivity and uses the maxima in the node table. The second is the analytic spatial allowance with the [enlarged R360 remainder](../r360/REPLAY.md#a-polynomial-over-the-entire-footprint). The largest sum was below 4.18 × 10⁻⁸ mm²/s. Repeat the release source, radius, level, angular, quadrature and origin checks on each full grid, including both contour descriptions and independent interpolation. Retain all circulation, root, drift and one-way flux checks. [Budgets](budgets.csv) · [Integration sensitivity](uncertainty.csv) · [Rim estimates](rims.csv) · [Rims after adding both node charges](charged.csv)

[Polynomial controls](controls.json) use both orientations and all 16 width and placement combinations. A cubic in one coordinate x averages to x³+w²x/4. Thus cubic nodal interpolation should reproduce the averaged cubic exactly. Compare to analytic disk integrals as well as the velocities. For the zero-width controls require agreement with all four R355 flux and circulation terms per rim and the corrected estimate. The largest [rim discrepancy](repeats.csv) was below 9.10 × 10⁻¹³ mm²/s. All corrected repeats were within 4.00 × 10⁻¹³ mm²/s.

## Separate the signed effects

Let M_w denote the corrected difference K(F−B) using the grid, and U_w the same estimate on continuous outlines with the averaging square centered at each rim point. Take U_w from [R360](../r360/comparison.csv). E is the [reference against isolation](../r353/comparison.csv). Then

    M_w − E = (U₀ − E) + (M₀ − U₀) + (U_w − U₀) + J
    J = (M_w − M₀) − (U_w − U₀).

The four terms are the original bias, point-grid change, isolated change from averaging and interaction. Compute the same changes [by side](changes.csv), and check their signed difference times K against each change in the estimate. Convert to percentage points by multiplying by 100/E including the negative sign. Keep those intervals separate from the direct error 100(M_w−E)/E, which does not require cancellation between repeated terms. The [signed percentage contributions](effects.csv) close to within 2.23 × 10⁻¹⁶ percentage points. The largest central interaction among positive-width trials is less than 0.00149 points in magnitude. Its sign is unresolved at every position and width.

[Decisions](comparison.csv) use the original quarter-signal test on signs, denominators and the margin from the absolute error to 1%. Use both uncertainties, full outward-rounded product and quotient intervals and the magnitude across zero. At 7 mm with p = 0, q = 1/2 and w = 0.5 mm, the margin is about −0.0217553 points and maximum deviation about 0.0015032. This resolves a miss. At p = q = 1/2 the margin is about +0.0077657 points and the deviation about 0.0015029, a resolved pass. Other positions remain unsampled. This comparison preserves the [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the recorded daisy numerical stack and disk scratch. Byte comparisons include the nine CSVs, controls and rendered plot.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r361.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..360}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r361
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
prior="$prior tests.test_ring_average tests.test_ring_average_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_windows "$dir/r361"
for name in budgets.csv changes.csv charged.csv comparison.csv effects.csv nodes.csv repeats.csv rims.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r361/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_windows "$dir/r361" "$dir/windows.png"
cmp "$ev/windows.png" "$dir/windows.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_windows tests.test_ring_windows_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
