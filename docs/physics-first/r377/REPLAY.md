# A fixed full-square correction across nine releases

[Report](../RING_FIXED_TRANSFER.md) · [Frozen plan](PLAN.md) · [Immediate inputs](inputs.sha256) · [One release](../../../physics_first/ring_fixed_transfer.py) · [Combined checks](../../../physics_first/ring_fixed_check.py) · [Resources](resources.txt)

## Quantity and scope

For the nominal pair and the eight [single changes](../r366/comparison.csv), let E be the initial rate of change of the facing area with the partner minus that in isolation. Use the same signed half-circulation contours, the same two velocity components at y = 0 and the original K = 1.069494664134831 with its [numerical interval](../r353/comparison.csv). All nine E intervals are negative. With outward fluxes F and B on the facing and far sections in mm²/s, use

    P = 100 [K(F−B)−E] / E,     S = 100 K / E.

For each release the nodes are h(i+p,j+q), h = 0.500 mm, with arbitrary p,q modulo one. Both sections and both components share p,q and the actual width w. Set λ = (w/h)² in [0,1]. The assumed width stays at h. The [cubic inverse](../r362/REPLAY.md#invert-averaging-on-the-cubic-space) uses full squares along both axes even for point readings. Positive P overstates the slowing. We test P at the instant of release using exact model readings and known outlines. The numerical sensitivities assess the representation and integration. They are separate from physical measurement errors.

## Full-square starting limits

At w = h the full-square and matched inverses coincide. For each of the seven 8 mm releases, recover the [nominal](../r364/widths.csv) or [changed](../r366/axis_widths.csv) control at matched index 16. The [endpoint reconstruction](../../../physics_first/ring_fixed_endpoint.py) checks the calibration, reference, ideal percentage, constant signed term, interaction allowance and both axis ranges. It recovers the high-mode means and root mean squares from the same order 32 patch. The 28 by 28 block on each side uses modes 4 through 31. Each axis uses 64 sectors spanning 32,768 phase knots, with separate angular quadrature, assignment and between-knot charges. Facing and far contributions share the phase. Multiplication by the negative S exchanges their extrema.

Recover the cost at each origin, its 0.00002 mm²/s floor, the larger subtotal and the origin shift. Compare each stored reduction with the exact sum of the binary64 inputs. Cover any shortfall and the absolute rounding error of signed scalar sums before applying the upper magnitude of S. Keep the original interval operations. The added guard is below 2.093 × 10⁻¹⁹ percentage points. [Seven endpoints](endpoint.csv) · [56 cost records](endpoint_costs.csv)

For each side retain the original patch centered on its own core, with 3.25 mm half-width. Its uniform velocity error ε enters the value bound once as Λ[1+(17/12)²]ε, with Λ the perimeter bound and the stencil norm rounded up. The term covers the difference between the reconstructed and ideal velocity for **any** requested width. It is already in the mixed allowance. Only the represented polynomial changes in the transfer below. No derivative of ε or second copy of this allowance enters.

## Signed derivative at the fixed correction

Use the [R373 construction](../r373/REPLAY.md#signed-center-and-remainder). In that representation the full assumed inverse on both axes is index 2, the product of endpoint 1 on each axis. This differs from the matched endpoint index 16. The value has degree 16 in λ and its derivative degree 15. Combining derivative row i and value row j at shared true index k = i+j gives the exact weight

    binom(15,i) binom(16,j) / binom(31,k).

Let a,d denote the value and derivative centers, r,s their radii and C the local coefficient matrix projected onto the oriented normal with the curve Jacobian included. In units of mm²/s per unit λ, the signed center and the bound on the three remaining products are

    center = 2π dᵀ [mean(C)+mean(C)ᵀ] a
    radius = 2π [sᵀ M |a| + |d|ᵀ M r + sᵀ M r]
    M = RMS(C) + RMS(C)ᵀ.

The [independent contraction](../../../physics_first/ring_fixed_rate.py) converts each binary matrix to integers over a common power of two. Sum the integer products and binomial numerators at each k before division. Retain the floating center and add its full discrepancy plus the effect of rounding 2π upward. Keep the larger of each previous unsigned term and its upward-rounded rational evaluation using the upper turn. Round their exact sum with the center guard outward, retain at least the former radius and round both endpoints outward. Check strict containment of the exact totals for 32 indices at each of 364 settings, 11,648 pairs of endpoints. The largest component check was below 3.470 × 10⁻¹⁷ mm²/s. This controls the sums of the represented inputs. Projection, angular sampling and spatial approximation still need their own checks. [896 fine controls](controls.csv) · [Refinements](refinements.csv)

Use 16,384 angular samples and check 8,192 displaced samples with an independent projection. At each origin take the larger change in either endpoint over all indices for each original and protected refinement. Keep source, radial and angular resolution, level digits, order, samples and independent projection. Add the final changes to the 0.00002 mm²/s floor and the split and integral changes. Take the larger subtotal across origins and add the maximum endpoint change between origins. The largest origin shift is below 0.00001647 mm²/s and each [complete side sensitivity](uncertainty.csv) is below 0.00003647 mm²/s.

At each k subtract the far upper from the facing lower and the far lower from the facing upper. Apply S to the two differences in reversed order with all interval corners. Only then take the minimum and maximum across k. Positivity and partition of unity of the Bernstein basis give [derivative limits d,e](slopes.csv) for all λ from the [224 signed controls](signed.csv). Here d,e are limits on the scalar percentage derivative. All seven intervals span zero. No monotonicity is required.

## Direct readings and independent probes

[Recover the matched cases](../../../physics_first/ring_fixed_readings.py) before changing any inverse. The four nominal [R365 grids](../r365/comparison.csv) use two full squares and widths 0.1875 and 0.46875 mm. Each [changed release](../r366/samples.csv) uses the four point placements in {0,½}² and the full square at (0,½). Reproduce the original [R359 point comparisons](../r359/samples.csv), including their alternate interpolation. Recheck prior side budgets, sensitivities, integrals and all 34 [matched estimates](matched.csv).

Use [direct Gaussian velocities](../r365/REPLAY.md#direct-square-means), with 128, 256 and 512 source samples and 4, 6 and 8 Gauss points per coordinate for square means. Verify that axes and velocity arrays are identical objects across the inverse change and retain their digests at all three resolutions. On the [7,948 grid nodes counted across sides and cases](nodes.csv), use 17/12 rounded up per axis even at zero width. Keep the previous numerical and analytic charges if larger. The maximum combined node charge is below 3.502 × 10⁻¹¹ mm²/s. Retain the two contour descriptions, the [1,496 integration records](direct_budgets.csv), [544 sensitivities](direct_uncertainty.csv), [raw integrals](direct_rims.csv) and [charged integrals](charged.csv). Include the shortfall of any rounded net sensitivity. The eight full-square comparisons preserve their central estimates and cover their prior intervals.

At four distinct phase pairs per release and both origins, split each contour at grid lines. Use λ = 0, ¼, ½, 1, two independent evaluation paths, 8 and 12 Gauss points per interval, constant drift and integer grid relabeling. Compare [448 probes](probes.csv) with the derivative polynomials and check the [224 signed contrasts](checks.csv). The [112 derivative integrals](integrals.csv) use 16 Gaussian points in λ, exact through degree 31. They agree with square minus point values to within 1.008 × 10⁻¹³ mm²/s. Also evaluate the two intermediate nominal widths at their actual phases. All [136 side values](values.csv) agree with the direct readings to within 5.543 × 10⁻¹³ mm²/s.

For each side take the largest alternate, quadrature and drift with relabeling changes on **values**, plus the largest difference from the direct integrals. Sum both sides and multiply by the upper magnitude of S. Add this [separate validation cost](validation.csv) of less than 2.676 × 10⁻¹¹ percentage points and the endpoint rounding guard to each starting limit with zero center. Keep derivative validation on the derivative alone.

Repeat [156 earlier circulation checks](../r366/scaling.csv) including the separate viscous contribution. Check the two changed strengths against nominal on centers and both endpoints at all true indices, origins and sides before division by E. Only the two changed strengths share all five direct grids, so compare the ten side measurements to each other. All [934 discrepancies](scaling.csv) include zero and have central magnitudes below 5.649 × 10⁻¹³ mm²/s. [Manufactured controls and geometry](controls.json) · [Implementation](../../../physics_first/ring_fixed_controls.py)

## The two strict tests

For limits L,U at full width and t = 1−λ, integrating the derivative at fixed p,q gives L−te ≤ P ≤ U−td, with the single value allowance described above. Form both signed margins

    lower margin = 1 + L − t e
    upper margin = 1 − U + t d.

For each margin with center m and limits l,u require 4l−3m > 0 and 5m−4u > 0. This is equivalent to m > 4 max(m−l,u−m). All three values and both tests are affine in t. Test t = 0 and t = 1 using exact fractions of the rounded input intervals. Equality leaves the result open. The [28 conditions](conditions.csv) include four negative central margins at λ = 0. For the 1.8 mm core they are −0.24578 and −0.14882 points, at 25° the upper is −0.02095, and at 35° the lower is −0.04362. A bound extending beyond 1% is inconclusive. A measured miss requires a resolved negative margin on an actual measurement. All [34 measured intervals](observations.csv) pass and [fit their own width limits](comparison.csv).

For 7 mm rebuild the [R374 affine margins](../r374/conditions.csv) at assumed minimum 0.500 mm, including the original R373 value validation. For 9 mm the [R376 positive derivative](../r376/REPLAY.md#why-the-two-endpoints-suffice) permits the direct point lower and full-square upper. Keep the three earlier 7 mm observations and ten 9 mm observations. Check K, E, signed estimates and strict margins again. The wider R375 lower bound remains inconclusive on its own. The [75% contour miss](../RING_MAP.md), [three bilinear misses and one unresolved result](../RING_GRID.md), [full squares treated as points](../RING_WINDOWS.md) and [undecided 0.375 mm assumption](../RING_ASSUMED_WIDTH.md) remain attached to their original rules. [Nine releases](summary.csv) · [Seven new transfers](transfer.csv)

## Replay

From a repository root on the recorded Linux environment run

    bash docs/physics-first/r377/replay.sh

The [script](replay.sh) uses a fresh disk directory, one numerical thread, 1,536 MiB address space and a 420 s timeout for each command. It uses the prior Python and plotting environments. Set `WATER_PYTHON`, `WATER_SCIPY_PATH` or `WATER_PLOT_PYTHON` to supply equivalent local paths. Byte identity depends on the recorded numerical and plotting stack. The script leaves its evidence and timings in the printed directory.

Check the 2,471 earlier entries, 29 interruption hashes, [157 immediate inputs](inputs.sha256) and 41 result hashes. Run the 526 earlier tests and the independent controls. Compute each 8 mm release in a separate process. Combine them with the two gap controls, regenerate the [figure](fixed_transfer.png) and compare 24 CSVs, one JSON file and one PNG byte for byte. Run 556 targeted tests, including [13 method tests](../../../tests/test_ring_fixed_transfer.py) and [17 standard-library archive checks](../../../tests/test_ring_fixed_transfer_archive.py), then check the hashes again. Any discrepancy stops the script.

This comparison stops with the three open cases. No release, calibration, grid placement or outline was selected from these results. The [R291 limits](../r291/PROTOCOL.md) and all prior stops remain in force.
