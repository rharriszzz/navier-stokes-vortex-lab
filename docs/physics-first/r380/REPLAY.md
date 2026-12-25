# Constant velocity gains on two laboratory axes

[Report and figure](../RING_GAIN.md) · [Plan](PLAN.md) · [Frozen inputs](inputs.sha256) · [Driver](../../../physics_first/ring_gain_check.py) · [Resources and hashes](resources.txt)

## Keep the measurement fixed

At the [9 mm release](../r375/REPLAY.md#keep-the-physical-reference-fixed),
the core scale is 2 mm, circulation is 3,600 mm²/s per ring and tilt
is 30° per ring. Use the signed outlines enclosing half the original
circulation on the facing and far sections of the left ring at release.
Grid nodes are h(i+p,j+q) in the x,z laboratory plane. Keep h = 0.500 mm,
the [four recorded phase pairs](../r379/REPLAY.md#recover-the-measurement-first),
the ten actual widths and the 0.500 mm square correction. Keep the
[8 mm calibration K](../RING_CALIBRATION.md) and the 9 mm effect E
fixed when multiplying velocities. No information about the gains is
fed back into the measurement.

The [replay](replay.sh) first rebuilds all seven R375 direct tables
and six R376 point tables, with all 1,066 rows and their original costs.
The four point rows repeat observations from the ten. Reproduce the
[R379 data](../r379/REPLAY.md), including both geometries, the direct
fluxes, 902 signed weight rows, 2,266 node readings, 208 refinement
records, projections, drift, disk, affine, integer and extremal checks.
Compare all 16 generated files byte for byte.

The [new input checks](../../../physics_first/ring_gain_inputs.py) also
reconstruct both outlines, each point value or square average from
the Gaussian line velocity and [all 60 grid digests](nodes.csv) at
128, 256 and 512 sources. A square uses eight Gauss points per axis.
Use the input decimals as round-trip binary64 values, including the
two shortened phase coordinates. Check each address and its velocity
against R379. Shared addresses would need identical readings. None
are shared on these four grids.

## Signed changes and extrema

Let F and B be the two outward fluxes in mm²/s. For component c in
{x,z}, subtract the far weight from the facing weight at each common
integer address i,j. The [signed products](components.csv) give

    Cc = Σᵢⱼ (wᶠᵢⱼ,c − wᵇᵢⱼ,c) uᵢⱼ,c,       Cx + Cz = F − B.
    P = 100 [K(F−B) − E] / E,                  S = 100 K/E.
    X = S Cx,                                    Z = S Cz.

K = 1.069494664134831, E = −8.281259801078473 mm²/s and S is negative.
P measures the signed error as a percentage of the initial slowing.
Use exact fractions for products, sums and 100 K/E from the stored
centers. The binary64 scale in the table retains the [original
interval](../r375/endpoint.csv). Its endpoints cover all K,E corners.

Replace each velocity u_c by (1+g_c) u_c on **both** sections. The
outlines and correction are fixed, so the change in percentage points is
exactly linear.

    ΔP = X g_x + Z g_z.
    Shared,   g_x = g_z = g, |g| ≤ b.       |ΔP| ≤ |X+Z| b.
    Separate, |g_x|, |g_z| ≤ b.              |ΔP| ≤ (|X|+|Z|) b.

Call the factor multiplying b in each bound G. On the diagonal,
ΔP = g(P+100). This is exact for the weighted P. The sum of the
weights times velocities agrees with the original F−B within
5.184 × 10⁻¹⁴ mm²/s. The largest difference between X+Z and the
original P+100 is below 6.693 × 10⁻¹³ points. Retain this difference
in the uncertainty. Verify the sign of X, Z and X+Z separately by
requiring the magnitude to exceed four times the joint numerical cost.

All ten have X positive and Z negative. The most negative change uses
both scales low for a shared gain and x low, z high for separate gains.
Reverse both signs for the most positive change. The ratio of the
central responses runs from 11.5091 to 11.5394 rounded outward.
The figure uses the lower point reading with g_x = −10⁻⁵ and g_z
equal to −10⁻⁵ or +10⁻⁵. The black and gray arrows give the respective
contributions to **−ΔP**, the additional underestimate.

## Independent forward checks

The [forward integration](../../../physics_first/ring_gain_forward.py)
sets one velocity component to zero, applies the original full-square
interpolation to the other and integrates σ(−u_x dz + u_z dx), with
σ = +1 facing and −1 far. Split at grid intersections and rim knots.
The signed net needs no extra splits at zeros of the normal flow.
The earlier one-way flow and circulation checks retain their original
splits. Use both the peak and geometric-line origins. The independent
route uses the Cartesian spline with a cell polynomial fit to means.
Compare the [80 signed results](products.csv) to their respective
angular or spline weight products. All discrepancies are below
2.683 × 10⁻¹³ mm²/s. Also verify that the two components together
recover each original section flux on its own origin and curve.

For each reported b, apply (1+g_x,1+g_z) to the actual maps at each
of the two shared and four separate extremes of the input ranges.
Use the two original curves and both origins. The [240 comparisons](corners.csv)
subtract the unmodified R375 flows from the scaled measurements and
test them against the forward component integrals and the signed
prediction. The largest linearity discrepancy is below 1.937 × 10⁻¹³
mm²/s. The change in P agrees with the peak prediction within
1.167 × 10⁻¹¹ points. Verify both diagonal signs against the original
estimate and g(P+100) and both extremal sign patterns against the
measured changes. These are deterministic scale changes.

## Two checks on numerical sensitivity

The [calculation](../../../physics_first/ring_gain.py) accounts for
uncertainty in the change due to the gains separately from the original
numerical sensitivity of P. Do not cancel errors between axes, between
the sections or between K and E.

**Products on one section.** Let N be the sum of absolute component
weights there. R is the [R379 bound](../r379/uncertainty.csv) on the
change of the entire weight vector in that norm, including its
0.00002 mm floor. U is the largest absolute velocity component on that
section. V is the maximum component change from 256 to 512 sources,
plus the final averaging refinement, primitive and projected comparisons,
quadrature remainder and full-correction relabeling check. Keep the
[R375 full node charge](../r375/direct_nodes.csv) A on each component.
By expanding (w+δw)(u+δu), a bound on the sum of the two absolute
changes in component flux is

    R U + max(N V, 2 A) + R V.

The last term covers the product of both errors. The joint R covers
both components together. The velocities can be large even when the
net flow is small.

**Forward integration on one section.** For each component keep the
[refinements](forward.csv) in source count 128/256/512, radial order
8/12/16, angular count 32/64/128, level digits 5/9/14 and Gauss order
4/8/12. Add the absolute last change of each to the 0.00002 mm²/s floor,
the alternate integration change, the integer shift (3,−2) with the
independent interpolator and the larger drift response over the two
representations. Use a drift of (250,−125) mm/s. Drift and relabeling
stay below 3.162 × 10⁻¹³ mm²/s, the independent integration change
below 1.442 × 10⁻⁹ mm²/s. Take the larger [origin subtotal](changes.csv)
and add the origin shift, peak product discrepancy and A. Add the two
component totals.

Take the largest of the product bound, forward bound and radius needed
to cover the original charged section interval about the weighted net.
They estimate uncertainty in the same measurement. The product bound
is largest on all [20 section maps](uncertainty.csv). Add both sides
to get T. For the original scale interval let s_max be its largest
magnitude and δs the larger deviation from S. Bound the change in
the scaled response vector by

    D = s_max T + δs (|Cx|+|Cz|) + |X+Z−(P+100)|,

retaining at least the original P sensitivity. The use of s_max
includes the scale × flux uncertainty. Keep this same cost for both
gain models, even though the original P interval also provides a
direct check for a common gain. D is below 0.136916 points per unit
fractional gain. The sensitivity estimates use numerical refinements
and floors. Exact arithmetic on the stored inputs does not certify
the underlying field or every quadrature.

## How the open cutoffs work

For each original [signed margin](../r379/REPLAY.md#why-the-cutoff-is-open)
1+P and 1−P keep center m and outward limits l,u. At a specified gain
the central margin can decrease by at most G b. Either deviation from
that shifted center can grow by at most D b. Reserve four times the
numerical cost. The two sufficient strict tests on **each** margin are

    4l − 3m > (G + 4D)b,          5m − 4u > (G + 4D)b.

The [conditions](conditions.csv) retain exact fractions for the original
and reduced margins. The reduced endpoints describe the numerical
deviations about the worst central shift on that side. They do not
span every possible deterministic shift. Use the least of the four
left sides divided by G+4D as the open cutoff t. Round costs upward,
and report the inclusive value (ceil(10⁸ t)−1)/100 in ppm. This removes
one step even if t is exactly on the reporting grid.

For the lower point reading, the least left side is 0.01546614425761
points. Its two [decisions](summary.csv) illustrate the difference
between deterministic shift and the numerical sensitivity of that shift.

| Gains | Open cutoff (ppm, approximate) | Inclusive (ppm) | G b (points, upper) | D b (points, upper) | Strict remainder (points, lower) |
|---|---:|---:|---:|---:|---:|
| Shared | 155.328615 | 155.32 | 0.015380224 | 0.000021266 | 0.0000008577 |
| Separate, per axis | 13.528791 | 13.52 | 0.015448690 | 0.000001852 | 0.0000100503 |

All 80 strict inequalities pass at the reported values. For each of
the 20 bounds, at least one inequality ceases to pass at the next
0.01 ppm step. This establishes the rounding of a sufficient bound.
The amount of error a real instrument introduces remains unknown.

## Replay

Run from the repository root on the [recorded stack](resources.txt).

    bash docs/physics-first/r380/replay.sh

The [script](replay.sh) uses fresh disk scratch, a single numerical
thread, 1,536 MiB address space and 420 s per command. Override
WATER_PYTHON, WATER_SCIPY_PATH or WATER_PLOT_PYTHON if necessary.
Verify all 3,064 R339–R379 checksum entries, the 29 R374 interruption
hashes, 138 inputs and 22 result hashes before and after the run.
Run 622 prerequisite tests, rebuild R379, then compare all nine new
CSVs and the [figure](gain.png) byte for byte. Run 657 targeted tests.
Byte equality depends on the stack.

The [19 method tests](../../../tests/test_ring_gain.py) include exact
ties, shared nodes, a cubic disk with opposing signs, cross terms and
unresolved cases. The [16 archive tests](../../../tests/test_ring_gain_archive.py)
use the standard library alone to check both representations, source
digests, exact products, calibration corners, numerical charges, scale
changes, unmodified diagonal intervals and all strict cutoffs.

Stop at these ten readings. Keep the [R291 restrictions](../r291/PROTOCOL.md)
and historical stops. The [next task](../../../SESSION_HANDOFF.md#next-task)
is separate.
