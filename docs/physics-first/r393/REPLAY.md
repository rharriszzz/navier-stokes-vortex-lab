# Exact remainder over the recorded tracing moves

[Report](../RING_REMAINDER.md) · [Plan](PLAN.md) · [Frozen inputs](inputs.sha256) · [Driver](../../../physics_first/ring_remainder_check.py) · [Resources](resources.txt)

## The local slope and two finite terms

Keep the [original laboratory frame and assignments](../r391/REPLAY.md).
The measurement N is net outward flow in mm²/s with the same velocity
samples and the same full-square correction. The grid pitch H is
0.500 mm. Each move from the original has t = ±1/500 in cell coordinates
on one of the two axes. We calculate it from the original tracing,
including when both endpoints of a comparison are displaced. There
is no new diagonal position. The two traces have independent offsets
with indices 5f+b, facing index f and far index b.

At a fixed parameter on the outline let y be the original local
coordinate in the moving direction. Let C be a corrected cardinal
cubic on its actual node addresses. Write the path coordinate
y+s t, with 0 ≤ s ≤ 1. Taylor's formula integrated once on each
piece of the continuous field gives

    C(y+t) − C(y) = t C′(y) + (t²/2)(A + B)
    A = ∑pieces 2∫ (1−s) C″(y+s t) ds
    B = ∑crossings 2(1−f) [C′after − C′before] / t.

The local coordinate in the next cell is adjusted by one. At most
one line can be crossed in one of these moves. For a crossing at
s = f, the new slope applies for the remaining distance t(1−f).
That gives B including its sign on a negative step. At f = 1 the
crossing term is zero. An exact start on an edge uses the same
one-sided derivative as the selected original cell and includes
any immediate change at f = 0. Isolated edge points have zero arc
measure. See the [continuity and derivative argument](../r392/REPLAY.md).

For L = a y³ + b y² + c y + d, C = L − L″/24. Its second derivative
is 6a y + 2b. On a subinterval [l,r] integrate against the moments

    m₀ = (r−l)(2−r−l)
    m₁ = (r−l)[r+l−2(r²+rl+l²)/3]

to get (6a y + 2b)m₀ + 6a t m₁. Multiply by the unchanged transverse
basis and the signed normal element. Integrate along the outline on
the union of both sets of grid contacts and knots. Accumulate both
stencils on the original grid, adding signed contributions at each
node before applying the recorded velocities.

## Five readings at a grid line

The difference between the right and left slopes at a knot annihilates
every cubic in the node values. It therefore has to be a multiple
of the fourth difference on the five neighboring nodes. Indeed,
differentiate the outermost right cardinal cubic (y³−5y/4)/6 at 0
to obtain the coefficient −5/24. The right slope minus the left is

    −(5/24) (u₋₂ − 4u₋₁ + 6u₀ − 4u₁ + u₂).

For decreasing steps the ordering of the two slopes reverses.
Use |t| in the denominator with the right-minus-left formula. In
two dimensions the u values above include the transverse correction.
This identity explains why a continuous reconstruction can give a
nonzero crossing term even for a very small displacement.

The [primary calculation](../../../physics_first/ring_remainder.py)
uses two separate one-sided derivatives and analytic moments. The
alternate projection uses the fourth difference, two-point Gaussian
integration along each piece and transverse monomials from the
antiderivative matrix of square means. Its integral is exact in
the step coordinate for the quadratic integrand in s. Integrate in
the outline parameter on both the trigonometric representation and
the independent Cartesian spline. In the forward calculation form
the polynomial from the velocity array with a separately constructed
moment matrix and difference the five rows of data successively.
No integrated weights enter the forward value.

## Independent checks

[192 analytic controls](circles.csv) · [Code](../../../physics_first/ring_remainder_controls.py)
The unit disks have four original grid tangencies and two on each
translated copy. Both orientations, all four recorded widths and
two representations give A = 6πH² and B = 0 for the polynomial in
[R383](../r383/REPLAY.md#manufactured-translations), after normal
integration. The width affects only a constant part of the divergence.

A second control places the only nonzero velocity readings in
the column at x = 1 mm or the row at z = 1 mm. For the horizontal
case use uₓ = 1 on that column. In the disk of radius b = 0.375 mm
the reconstructed uₓ vanishes for x < 0. For x > 0 it is the outer
cardinal cubic above with y = x/H. The vertical case interchanges
the axes. The crossing term is nonzero for moves along the active
axis. Integrate the shifted cubic times b cos θ from −α to α, where
α = arccos(−Ht/b). Subtract the original flux and t times its first
derivative b[4(b/H)²−5/2]/6. For the jump alone integrate the
remaining distance beyond the knot on the crossed strip, using
the signed normal. With h = |Ht| its contribution in flow units is

    sign(t) (5/12) ∫₀ʰ (|t|−x/H) x / √(b²−x²) dx.

The factor of two for the two arcs is included. Compare the
antiderivatives with independent composite Simpson integration.
The largest discrepancy in either normalized component on the
disks is below 2.69 × 10⁻¹⁰ mm²/s per squared cell coordinate.

[Geometry and identities](identities.csv) · [Weights](weights.csv) · [Moments](moments.csv) · [Refinements](refinements.csv)
Recover the original stencil and [R392 derivative](../r392/weights.csv)
before forming the two terms. Check all node vectors including the
zero entries. Constant and affine fields give zero in both terms.
The direct and independent weights differ in absolute sum by less than
5.01 × 10⁻¹⁴ mm per squared cell coordinate. Using identical quadrature
cuts, the sum agrees with twice the difference between [the R383
divided vector](../r383/REPLAY.md#checking-cancellation-before-integration)
and the original derivative, divided by t, within 4.60 × 10⁻¹¹ in the
same units. Both computations retain the original orientation.

On the separate native cuts compare W(t)−W(0)−tQ₀ with t²(A+B)/2.
Here W is the absolute vector, Q₀ the original derivative with respect
to the grid coordinate and A,B now denote integrated vectors. For
the spline use the independent endpoint and divergence projections.
The maximum absolute sum of the difference is below 3.563 × 10⁻⁹ mm.
Division by t²/2 multiplies this by 500,000. Keep the full amplified
difference including the four-point quadrature, which accounts for
the largest discrepancy. The primary nodal residual in actual flow
is below 6.41 × 10⁻¹⁴ mm²/s.

## Numerical allowances

[Weight costs](weight_costs.csv) · [Radii](radii.csv) · [Construction](../../../physics_first/ring_remainder_weights.py)
For each component of the remainder, keep the full refinement charge
in its natural units per squared grid coordinate. The absolute weight
floor is 0.000020 mm. Add the last source, radial, angular, contour
precision, quadrature, independent projection, label and drift changes.
Take the larger subtotal across origins plus the difference at the
two origins. As a further minimum use the sum of both original weight
radii and the derivative radius in grid units. Add the maximum
direct versus independent projection discrepancy for this component.

[Forward results](forward.csv) · [Charges](changes.csv) · [Product budgets](uncertainty.csv) · [Calculation](../../../physics_first/ring_remainder_measure.py)
Retain a full 0.000020 mm²/s floor and the corresponding refinements
on each forward velocity component. Add the original full node cost
to each and sum the two costs. Independently use radius ρ, largest
absolute velocity component V, velocity sensitivity e and full node
charge b for the weight calculation on vector W. Use the larger of
the forward cost and

    ρV + max(‖W‖₁e, 2b) + ρe.

Add both maximum forward product discrepancies. Multiply each cost
by t²/2 to convert to flow. Keep upward rounding throughout. The
largest component difference between the forward and weight routes
is below 6.07 × 10⁻¹³ per squared grid coordinate. The largest drift
change is below 2.19 × 10⁻¹³ in the same units.

The [joint check](moves.csv) acts on the sum. Add the largest
common-cut and amplified native discrepancies, multiply by V+e,
then by t²/2. Also add the absolute discrepancy in the actual primary
flow. Add this joint charge to both component costs taken together.
Use the exact recorded endpoint change minus the exact recorded
linear prediction as the center. This reconciles the last digits
with the already recorded arithmetic. No cancellation of independent
costs is assumed.

## What each interval covers

In [the two-direction averages](even.csv) the two linear terms
cancel identically. The average remainder exactly recovers the
[R391 unchanged part](../r391/components.csv). Elsewhere add the
entire R392 slope allowance to the new full remainder allowance.
Combine signed contributions by position before adding costs. An
identical position used with opposite signs cancels exactly. Check
both strict tests for each direction, which requires clearing four
times a symmetric charge.

[200 section changes](sections.csv) · [250 assignments](assignments.csv) · [3,000 comparisons](comparisons.csv) · [Summary](summary.csv) · [Code](../../../physics_first/ring_remainder_compare.py)
The larger column tests |smooth|−|jump| with both individual costs.
Positive favors smooth. The part_gap column gives the lower limit.
The full_gap column also subtracts four times the joint discrepancy
cost. This extra cost concerns the reconstruction of the sum. The
slope_gap column bounds |linear|−|remainder| after all charges and
the combined_sign column tests the full finite change. The direct,
paired and separate columns preserve the original costs and the
original endpoint and residual tests without any reduction. The neither column
includes fixed identities in the summary, counted separately under
fixed as well. The sign calculations concern a particular modeled
measurement. There is no statistical sampling or verified bound on
measurement error in water.

## Clean replay

Run separately in order from the repository root of a clean export.

    bash docs/physics-first/r393/replay.sh maps
    bash docs/physics-first/r393/replay.sh traces
    bash docs/physics-first/r393/replay.sh comparisons

[Replay](replay.sh) · [Definitions](../r387/phases.sh). Path overrides
are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON. Disk scratch,
one numerical thread, 1,536 MiB address space and 420 s per command.
Verify 7,189 previous entries, 29 interruption hashes, 461 inputs and
31 result hashes before and after each phase. Match 13 direct tables
and 162 prior R379–R392 outputs. Regenerate 16 new tables and one
figure byte for byte. Run 1,057 prerequisites and 1,088 targeted
tests including [method checks](../../../tests/test_ring_remainder.py)
and [independent recovery](../../../tests/test_ring_remainder_archive.py).
Preserve the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
