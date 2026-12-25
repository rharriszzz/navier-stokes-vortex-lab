# Sensitivity to errors in individual velocity readings

[Report and figure](../RING_VELOCITY.md) · [Plan](PLAN.md) · [Frozen inputs](inputs.sha256) · [Driver](../../../physics_first/ring_velocity_check.py) · [Timings and checksums](resources.txt)

## Recover the measurement first

Keep the [R375 release](../r375/REPLAY.md#keep-the-physical-reference-fixed).
The gap is 9 mm, the core scale 2 mm, the circulation 3,600 mm²/s and
the tilt 30° per ring. Use the two known signed outlines enclosing half
the initial circulation on the left ring. The velocity components are
laboratory x and z. At grid points h(i+p,j+q), h = 0.500 mm, use the
original point readings or square means, always with the full-square
correction. The phases are the exact stored fractions of a grid cell.

| Placement | p | q | Actual widths (mm) |
|---|---:|---:|---|
| Lower | 17082/32768 | 32254/32768 | 0, 0.500 |
| Upper | 752/32768 | 16020/32768 | 0, 0.500 |
| Narrow | 10001.5/32768 | 26431.25/32768 | 0, 0.1875, 0.500 |
| Wide | 31937.75/32768 | 16955.5/32768 | 0, 0.46875, 0.500 |

F and B are the facing and far outward fluxes in mm²/s. The signed
reference E is the paired rate minus the isolated rate. The nominal
factor K remains positive. The signed percentage error and its scale are

    P = 100 [K(F−B)−E] / E,      S = 100 K / E < 0.

Use the [original intervals](../r375/endpoint.csv) for K, E and S.
The centers are 1.0694946641, −8.2812598011 mm²/s and −12.9146372632
percentage points per mm²/s. Rebuild [both sets of direct measurements](../../../physics_first/ring_velocity_readings.py).
Compare all seven R375 and six R376 byte streams, including the matched
controls, the 528 and 176 respective integration records and every
numerical charge. All [1,066 rows](recovery.csv) match. The four point
checks belong to the ten. Check each interval against the [all-position
result](../r376/summary.csv) separately. The following margins come
from the [ten direct intervals](../r375/direct_observations.csv).

Recompute the fine arrays on the original axes using the 512-source
Gaussian line velocity and 8 × 8 square quadrature or its point limit.
The [2,266 node readings](velocities.csv) reproduce all 20 R375 digests,
including the order of axes and both velocity components. Keep the
earlier 128, 256 and 512 source comparisons, signed level and geometric
checks, 0.00002 mm²/s net floors, all direct node costs and decisions.

## From an outline integral to weights

For each rim use its original orientation σ, +1 facing and −1 far.
Its outward normal times length is σ(−dz,dx). On a grid cell, let
Lₐ(t) be the cubic cardinal polynomial on offsets −1,0,1,2. Correct
a full-square reading on each axis by Cₐ = Lₐ − Lₐ″/24. Integrate the
two-component vector

    Cₐ(tₓ) Cᵦ(t_z) σ (−dz,dx)

into the coefficient of node (i+a,j+b), with (i,j) the lower cell
corner. The [angular calculation](../../../physics_first/ring_velocity_weights.py)
uses the trigonometric radius, split at grid lines and angular knots.
For net flow the integral is signed throughout, so moving a zero of
the normal velocity does not require moving a weight.

Independently intersect the 512-piece periodic Cartesian spline with
the grid. Integrate monomials on each split arc, then apply the inverse
of the mean matrix with rows (1,r,r²+1/12,r³+r/4) at r = −1,0,1,2.
On an arc the two cubic coordinates give degree at most 18, and the
tangent adds two. A 12-node Gauss rule covers degree 23 in exact
arithmetic. This check changes both the curve and the integration.

Combine every contribution to a node before subtracting far from
facing at the same integer address. Take magnitudes only after this
subtraction. Shared addresses would require identical readings. In
these four placements the patches are disjoint. The [902 node rows](weights.csv)
include zero coefficients, the two individual rims, the signed
difference W, both origins, the spline results and the extremal signs.
Within a placement these weights are independent of the actual averaging
width because the inverse and outlines are fixed.

For a spatially constant vector c, the tensor weights reproduce c.
The integral of (−dz,dx) vanishes around each closed outline. The
largest stored |Σ Wₓ| + |Σ W_z| is below 2.081 × 10⁻¹⁶ mm. For
|eᵢⱼ,c| ≤ b on every component, linearity gives

    |Δ(F−B)| ≤ b N,      N = Σᵢⱼ (|Wᵢⱼ,x| + |Wᵢⱼ,z|).

The sign of each coefficient realizes this norm at b = 1 mm/s. Its
negative realizes the other extreme. A positive change in F−B lowers
P because S is negative. The [forward tests](extrema.csv) interpolate
those prescribed unit fields on both curves and both origins. All 32
agree to within 1.556 × 10⁻⁹ mm²/s. These tests evaluate the linear
functional without simulating measurement noise.

## Numerical sensitivity of the response

The [controls](../../../physics_first/ring_velocity_controls.py) include
a [displaced disk](disk.csv) in both orientations at all four phases.
For coordinates X,Z relative to its center, use velocity
(X³+3X−2Z³, Z³+2Z+X³) plus constant drift. Integrating its divergence
over a disk of radius R gives πR²(5+1.5R²). With R = 1.24 mm, errors
stay below 2.926 × 10⁻⁹ mm²/s. Check the [earlier affine and geometry
controls](controls.json) and each rim's [constant and affine moments](moments.csv).
Each component integrates a constant to zero and the four gradient
entries give the area times the identity. The maximum affine discrepancy
is below 5.57 × 10⁻¹⁰ mm².

Use the sum of absolute **coefficient differences** for every change.
A norm alone can stay fixed even if some coefficients change sign.
For each side and origin retain [13 calculations](refinements.csv).
Vary the source count 128/256/512, radial order 8/12/16, angular
count 32/64/128, level precision 5/9/14 and Gauss order 4/8/12 along
one axis at a time. Add each last change to the independent projection,
the (3,−2) integer relabeling and the larger constant response among
the three fine checks. Use a floor of 0.00002 mm per side, equivalent
to the earlier net floor for a 1 mm/s component bound. Add the change
between origins to the larger subtotal. Use the sum R of the two
[side sensitivities](uncertainty.csv) for the combined vector. The
largest independent change is below 3.986 × 10⁻⁹ mm. R stays below
0.000040015 mm.

The [80 signed products](products.csv) recover the archived fine
and independent fluxes within 1.829 × 10⁻¹³ mm²/s, including both
origins. Adding (250,−125) mm/s changes the products by less than
4.015 × 10⁻¹³ mm²/s. The [ten global products](contrast.csv) use
exact fractions of the stored coefficients and velocities. They
agree with the original contrasts within 5.184 × 10⁻¹⁴ mm²/s.

Write s = |S| for the central scale magnitude. Let s_max and Δs
be its upper limit and larger numerical deviation. The [gain and
sensitivity](gains.csv) in percentage points per mm/s are

    G = s N,      D = s_max R + Δs N.

D bounds the change in the entire scaled coefficient vector in the
same norm, by adding and subtracting the perturbed scale times the
original vector. The use of s_max includes the product of the two
uncertainties. Round positive costs upward. Retain exact fractions
for N and G in the decisions. The reported numerical sensitivities
depend on refinements and floors. Exact arithmetic on stored numbers
does not certify all prior quadratures.

## Why the cutoff is open

Check both signed margins 1+P and 1−P. For each, keep the central
value m and outward limits l,u, including the archived 1−|P| on
the nearer side. For any allowed pattern, the central margin can
decrease by at most G b. Its two numerical deviations can each
increase by at most D b. The worst central change is a deterministic
bias. Only the uncertainty of that response joins the earlier numerical
cost. A sufficient test for every pattern is

    m − G b > 4 (m − l + D b)
    m − G b > 4 (u − m + D b).

Thus both 4l−3m and 5m−4u must exceed (G+4D)b for both signs. Use
the smallest of the four left sides divided by G+4D as an **open**
cutoff T. For positive T the reported inclusive bound is
(ceil(10⁸ T)−1)/10⁸ mm/s. This also subtracts one reporting step when
T itself falls exactly on the decimal grid. Equality cannot pass.

For point readings at the lower placement, the strict room is
0.01546614426 percentage points. G is 434.34322 and D is below
0.006267 percentage points per mm/s. The open cutoff is about
35.60606 nm/s. At **35.60 nm/s**, the deterministic shift is below
0.01546262 points and the extra numerical sensitivity is below
0.000000224 points. The smaller strict remainder exceeds 0.000002633
points. At 35.61 nm/s this sufficient test no longer resolves the
case. No measured failure follows.

The [20 signed margins](conditions.csv) retain exact fractions of the
inputs, costs and remainders. All 40 inequalities pass at the [reported
bounds](summary.csv). The [decision code](../../../physics_first/ring_velocity_margins.py)
and [independent archive checks](../../../tests/test_ring_velocity_archive.py)
also distinguish a bound from the excluded equality. The all-position
slack from R376 does not enter these ten decisions.

## Replay

From the repository root, on the [recorded stack](resources.txt), run

    bash docs/physics-first/r379/replay.sh

The [script](replay.sh) creates a fresh disk directory. Set
`WATER_PYTHON`, `WATER_SCIPY_PATH` and `WATER_PLOT_PYTHON` if needed.
Keep one numerical thread, 1,536 MiB address space and 420 s per
command. Verify 2,926 prior entries, 29 R374 interruption hashes,
108 inputs and 30 result hashes. Run 587 prerequisite tests, rebuild
the readings and weights, reproduce the [figure](velocity.png)
from the [outlines](outlines.csv), weights and summary, and compare
all 14 CSVs, one JSON and one PNG byte for byte. Run 622 targeted
tests and recheck hashes. Byte identity depends on the stack.

The [17 method tests](../../../tests/test_ring_velocity.py) include
shared sensors, cancellation, tangencies, impulses, a displaced
ellipse, an exact tie and all sign patterns on a small box. The 18
archive tests use the standard library to reconstruct the digests,
products, gains, strict tests and rounding without the study code.

Stop at these measurements. Keep the [R291 limits](../r291/PROTOCOL.md)
and previous physical and resource stops. The [next task](../../../SESSION_HANDOFF.md#next-task)
is separate.
