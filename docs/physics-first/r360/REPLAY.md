# Separating spatial averaging from sampling

[Report](../RING_AVERAGE.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Polynomial average and integrals](../../../physics_first/ring_average.py) · [Comparison](../../../physics_first/ring_average_check.py) · [Resources](resources.txt)

## A centered square

The known curves stay at the [R353](../r353/REPLAY.md) half-circulation levels. Use mm and seconds. At any planar point P take the mean of the two velocity components over P + [−w/2,w/2]². There is no weighting by vorticity or distance from the geometric line and no clipping at a contour. Define the zero-width reading by continuity. The paired velocity field stays the same. This operation changes only the reading.

If S is uniform on [−w/2,w/2], all odd moments vanish and E[S²ʲ] = (w/2)²ʲ/(2j+1). The two offsets are independent. Taylor expansion gives

    mean_w u = u + (w²/24) (∂xx + ∂zz) u + O(w⁴).

The coefficient is half the second moment along one axis. The two fourth derivatives along a single axis have coefficient w⁴/1920 each, and the mixed ∂xxzz derivative has coefficient w⁴/576. The first correction is exact for cubics. The [quadratic prediction](changes.csv) evaluates the second-order term of the represented polynomial. We evaluate the full square mean separately, retaining all degrees in the representation. The higher terms can have either sign.

## A polynomial over the entire footprint

On each of the six rims, repeat the [R357 approximation and remainder](../r357/REPLAY.md#a-uniform-velocity-approximation-on-each-patch) with half width L = 3.25 mm. The inner half width B = 3 mm permits all three square widths, including a center on its edge. Check that the represented rims fit. The reference value at each first-kind cosine node is computed from the same physical velocity field. The enlargement changes the order-n velocity remainder by (3.25/3)ⁿ. An average is a positive normalized integral, so its operator norm is one. The enlarged remainder therefore also bounds the error of the averaged polynomial everywhere in the inner square.

Construct a matrix A for each width. Column i represents the mean of Tᵢ((x+S)/L) in the basis Tⱼ(x/B). Evaluate at n first-kind roots for x/B. With t in [−1,1] substitute S = wt/2. The integrand is a degree-i polynomial in t. A Gauss rule of ceil(n/2) nodes divided by two for normalization integrates every i ≤ n−1 exactly in exact arithmetic. Independently construct the Chebyshev primitive of Tᵢ and difference it at the two normalized endpoints, multiplying by L/w. At w = 0 evaluate Tᵢ directly. Transform with a cosine projection. Entries above the permitted degree or of the wrong parity are zero by symmetry. For each velocity component apply A C Aᵀ to its source coefficient matrix C. This includes mixed moments. The secondary method shares source data with the primary method.

For the leading prediction differentiate the zero-width polynomial twice along each physical coordinate by the Chebyshev recurrence. Scale the sum by 0.5²/24 for the largest width and by (w/0.5)² thereafter. This is an exact operation on the polynomial. The field remainder for values is **not** used as a bound on derivatives of the underlying release. Consequently the leading prediction is a numerical diagnostic only. All 1% decisions use the full means and their own remainders.

## Boundary and area checks

Keep the [signed parameterization](../r357/REPLAY.md#a-decomposition-on-the-same-rim) P(θ) = c + r(θ)(cos θ,−σ sin θ) with σ = +1 on the facing side and −1 on the far side. Use N = σ(−z′,x′). The two line integrals are ∫ N·u dθ for net outward flux and ∫ P′·u dθ for circulation. The corresponding area integrals by Green’s theorem are

    ∫∫ (∂x u_x + ∂z u_z) dx dz
    ∫∫ σ(∂z u_x − ∂x u_z) dx dz.

These quantities have the same units and different meanings. The flux estimates the partner effect. The circulation measures the smoothing of rotation on fixed outlines and is never used to correct the flux.

For a radius of bandwidth m and spatial order n the line integrands have bandwidth at most d = (2n−1)(m+1). Use 16,384 points and compare 8,192, both larger than d = 4,095. Exact means of the finite trigonometric polynomials require more than d equally spaced samples. The independent area calculation evaluates c + t(P−c), 0 ≤ t ≤ 1. The Jacobian is t r². The differentiated polynomials have total degree at most 2n−3, so the integrand has degree at most 2n−2 in t and angular bandwidth at most (2n−3)(m+1)+2m. Integrate with n radial Gauss nodes and 8,192 angles offset by 3/8 of a step. In exact arithmetic both quadratures are exact for the representation. For either line integral the deterministic spatial charge is the velocity remainder times the Fourier upper bound on perimeter. Use the larger charge over origins. Its largest value was below 3.37 × 10⁻¹⁰ mm²/s.

[Controls](controls.json) include affine drift, displaced disks and cubic velocity fields with analytic square averages. Additional tests verify even powers, tensor monomials, the fourth-order remainder and a noncircular contour. At 12 shifted positions on each rim and origin evaluate the actual Gaussian velocity with tensor rules of 4, 6 and 8 nodes per coordinate. [All 576 probes including point controls](probes.csv) agreed with the computed average within 4.84 × 10⁻¹³ mm/s. The last quadrature change was below 2.14 × 10⁻¹³ and the primitive discrepancy below 7.11 × 10⁻¹³ mm/s. These are independent numerical checks at the tested points.

## Accounting and decisions

[Budgets](budgets.csv) repeat each origin, source, radial, contour and level refinement, spatial orders 24, 28 and 32 and the angular refinement. The primitive check uses a shifted angle lattice. For each integral and origin add a 0.00002 mm²/s floor, absolute last changes, drift, primitive and area discrepancies, and the last three velocity check discrepancies times the perimeter bound. The area versus line discrepancy stayed below 2.05 × 10⁻¹² mm²/s. The [sensitivity](uncertainty.csv) uses the larger subtotal plus the origin shift. The deterministic remainder is a separate column. Keep the two charges even when subtracting two observations derived from common inputs. The nominal zero-width calculation and both gap controls must agree with R353 and 1,800 mm²/s within two floors and combined sensitivity.

From the [two rims](rims.csv) calculate M(w) = K(F(w)−B(w)), with B(w) here the far flux, and signed error 100(M(w)−E)/E. E is the negative effect of the partner against isolation. The isolated averaging change is 100(M(w)−M(0))/E. Check closure against the difference of the changes by side. Scaling the quadratic terms for F and B gives a prediction for that change. Retain full product and quotient corners with outward rounding, the magnitude across zero and the strict quarter-signal condition. [Decisions](comparison.csv)

At 7 mm and 0.5 mm width the margin is about 0.0075661 percentage points, with maximum endpoint deviation about 0.0015022. The positive margin passes the strict rule. Five of the nine signed averaging shifts are resolved and positive. The other four shifts and every discrepancy from the quadratic prediction in the corrected estimates have unresolved sign. No interpolation has been applied to these means. The [R291 limits](../r291/PROTOCOL.md) continue to apply.

## Reproduce from the repository root

Use the recorded software versions on daisy and disk scratch. The replay compares all data and the rendered figure byte for byte on the same installations.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r360.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..359}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r360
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
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_average_check "$dir/r360"
for name in budgets.csv changes.csv comparison.csv probes.csv rims.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r360/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_average "$dir/r360" "$dir/average.png"
cmp "$ev/average.png" "$dir/average.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_average tests.test_ring_average_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
