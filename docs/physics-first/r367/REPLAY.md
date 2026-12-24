# A width correction on fixed square averages

[Report](../RING_ASSUMED_WIDTH.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Coefficient calculation](../../../physics_first/ring_assumed_width.py) · [Measurements](../../../physics_first/ring_assumed_width_check.py) · [Resources](resources.txt)

## Fixed readings and reference

At release use the [7 mm gap](../r349/REPLAY.md), core 2 mm, circulation 3,600 mm²/s, tilt 30° per ring and radius 15 mm. Keep the two signed half-circulation outlines on the left ring in the x,z plane. Apply the [R352 calibration](../r352/far.csv) K = 1.0694946641 to the difference of facing and far net outward water fluxes F and B. Compare M = K(F−B) to the facing paired-minus-isolated area rate E = −12.673426795 mm²/s, including viscosity. The signed error P = 100(M−E)/E is positive for too much slowing. Retain the archived intervals for both K and E and the [ideal map](../r353/comparison.csv).

The node centers are h(i,j+1/2) in mm for integers i,j and h = 0.5 mm. Every true average has full width h. Recompute all [R362 node checks](nodes.csv) and require the six [array digests](identity.csv) for both sides at 128, 256 and 512 source points to match the archive. The digests cover both axes and both velocity components. Keep the array object unchanged at each assumed width, even at zero.

Independently use [R365 direct square quadrature](../r365/REPLAY.md#direct-square-means) at every node and source count. At the finest source compare orders four, six and eight and both polynomial mean calculations. All 220 nodes agreed with the archived method to within 3.65 × 10⁻¹³ mm/s at every source resolution. [Direct checks](direct_nodes.csv)

## Three coefficients from one set of readings

Write a for the assumed full width, 0 ≤ a ≤ h, and μ = (a/h)². At local coordinate t in a cell let L be the vector of cubic Lagrange weights on −1, 0, 1, 2. For a cubic the interval mean is the center value plus μ/24 times the second derivative in cell units. Its inverse on cubics changes the sign of the derivative term because the fourth derivative vanishes. Thus [R362](../r362/REPLAY.md#invert-averaging-on-the-cubic-space) uses L + μD where

    D(t) = −(1−t, 3t−2, 1−3t, t)/24.

Apply these weights in x and z to each fixed four-by-four block U of means, separately for each velocity component. With row vectors and T denoting transpose, form the powers directly.

    u₀ = L_x U (L_z)ᵀ
    u₁ = D_x U (L_z)ᵀ + L_x U (D_z)ᵀ
    u₂ = D_x U (D_z)ᵀ
    u  = u₀ + μu₁ + μ²u₂

On each oriented outline integrate σ(u_z dx − u_x dz) and u_x dx + u_z dz for each vector coefficient. Here σ = +1 facing and −1 far. The grid cuts and the outlines stay fixed as a varies. The signed integrals are linear, so the same quadratic represents the net flow and circulation. Separating inward and outward flows introduces moving zeros. Only the full reconstructions use those splits.

For each power i compute Mᵢ = K(Fᵢ−Bᵢ). Subtract E for i = 0 only, then multiply each resulting coefficient by 100/E. The [power coefficients](powers.csv) give the central percentage error to the precision shown.

    P(μ) ≈ 1.021755319074 − 0.048210550683 μ − 0.000019397748 μ²

The last coefficient has a sensitivity interval from approximately −0.000358 to +0.000320 points. Even its positive endpoint gives an upper derivative below −0.04723 points per unit μ using the upper linear coefficient. This also independently checks the direction of the change inferred from the controls below. The derivative with respect to a vanishes at a = 0 only.

## Verification before taking a range

Use the [R354 signed geometry](../r354/REPLAY.md) with both origins and all level, source, radial, angular and quadrature checks. Split the trigonometric contours at cell crossings and panel boundaries. Evaluate the signed coefficients at 4, 8 and 12 Gauss points per arc. Independently use a 512-ray Cartesian spline, its own cell intersections, physical axis searches and 12 Gauss points. Solve the [cubic moment systems](../r362/REPLAY.md#invert-averaging-on-the-cubic-space) with two-point Gauss means at zero and full width. The inverse map on each axis is affine in μ. Differencing these two inverse matrices gives its slope. Form all three tensor coefficients again. The largest independent discrepancies were below 8.09 × 10⁻¹⁰ mm²/s for net and 7.96 × 10⁻⁸ mm²/s for circulation.

A displaced disk of radius R tests equal velocity components x³z² in centered coordinates with constant drift. Averaging over h then correcting with a gives (x³+6sx)(z²+2s), with s = h²(1−μ)/24. Integrating the divergence gives πR²(R⁴/8+3R²s+12s²). The circulation is −σ times that expression. This checks the nonzero quadratic in both orientations. Also repeat all R362 polynomial controls, affine controls and direct level checks. [Controls](controls.json)

At every setting convert each signed power triple A, B, C to Bernstein controls A, A+B/2, A+B+C. Their basis weights (1−μ)², 2μ(1−μ), μ² are nonnegative and sum to one. The middle control represents the mean of applying the full correction in x alone and in z alone. It need not be a measurement at any particular width.

For each basis separately compute the same sensitivity from the [raw settings](settings.csv). Charge 0.00002 mm²/s per signed integral, the absolute independent difference, larger drift and all five absolute last changes at each origin. Take the larger subtotal and add the absolute shift between origins. The Bernstein controls are formed before computing these changes, so each change across the entire range is a convex combination of the corresponding signed changes. [Sensitivity](sensitivity.csv) · [Charged integrals](integrals.csv)

The one-axis norms of L and D are bounded by 5/4 and 1/6. Every tensor control is bounded by (17/12)², including the mixed middle control. This also covers each power separately. Use this maximum amplification at all assumed widths and multiply by the perimeter bound. Keep the original [polynomial charges](../r362/REPLAY.md#continuity-and-stability) and direct quadrature charges, both numerical and analytic. Add their sum to each coefficient, below 5.27 × 10⁻⁸ mm²/s per side. The independent full trials each carry their respective node charge.

At each of [eight preset widths](PLAN.md) repeat the entire reconstruction for both sets of readings, including an independent moment solution at that actual assumed width, reindexing, drift, cell and sign splits, root refinement and both contour methods. [704 settings](budgets.csv) · [Uncertainty](uncertainty.csv) · [Raw integrals](rims.csv) · [With node charges](charged.csv). Both endpoint trials also agree with the original R361 and R362 measurements within both sensitivities. The [64 signed comparisons](checks.csv) differed by less than 1.82 × 10⁻¹² mm²/s. The [16 estimates](comparison.csv) agreed with the [continuous calculation](probes.csv) to within 5.23 × 10⁻¹² percentage points. The change from the perfect map and the error against E have separate columns.

## Strict boundaries

Use one common μ. For each [Bernstein control](bernstein.csv) subtract far from facing, apply K, subtract E and normalize using E again. Carry both numerical errors even on repeated terms. Compute all product and quotient corners and round outward. The positive K and negative E clear the strict quarter test. Linearity at fixed K,E permits taking the convex combination of the resulting intervals. The three signed percentage controls are positive with strictly negative successive differences even under the quarter test. The derivative is twice the linear interpolation of those differences. Thus P is positive and decreasing on the whole interval and the magnitude equals P.

For the margin 1−|P|, let m, l and u denote the central, low and high Bernstein polynomials after the outward operations. Set d₁ = m−l and d₂ = u−m. Check both deviations independently.

- A resolved miss requires m+4d₁ < 0 and m+4d₂ < 0.
- A resolved pass requires m−4d₁ > 0 and m−4d₂ > 0.
- All other outcomes are undecided, including equality.

Each of these four polynomials and m has strictly increasing controls with opposite endpoint signs. Evaluate the controls as exact fractions of the stored binary64 numbers. Bisect in a for 44 steps using rational μ. The [five brackets](crossings.csv) each have width below 3 × 10⁻¹⁴ mm. The first of the two miss roots ends the miss region. The last of the two pass roots starts the pass region. In this comparison both active constraints come from d₁. The root of m alone is the crossing of the central 1% target.

| Boundary | Lower bracket in mm | Upper bracket in mm |
|---|---:|---:|
| End of resolved miss | 0.28569844765607 | 0.28569844765611 |
| Central error equals 1% | 0.33584761706123 | 0.33584761706127 |
| Start of resolved pass | 0.37941750088498 | 0.37941750088502 |

The displayed brackets round outward. The digits describe the numerical classification of the represented polynomials. The sensitivity estimates are separate from exact arithmetic and have no interpretation as experimental resolution. Retain the [R291 limits](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the recorded daisy environment and disk scratch. Keep the Python, numerical and plotting versions fixed for byte comparisons.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.r367.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..366}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r367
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
prior="$prior tests.test_ring_mean_transfer tests.test_ring_mean_transfer_archive"
timeout 420 "$wp" -m unittest -v $prior
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_assumed_width_check "$dir/r367"
for name in nodes identity direct_nodes settings sensitivity integrals budgets uncertainty rims charged checks powers bernstein crossings comparison probes; do
    cmp "$ev/$name.csv" "$dir/r367/$name.csv"
done
cmp "$ev/controls.json" "$dir/r367/controls.json"
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_assumed_width "$dir/r367" "$dir/assumed_width.png"
cmp "$ev/assumed_width.png" "$dir/assumed_width.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_assumed_width tests.test_ring_assumed_width_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
