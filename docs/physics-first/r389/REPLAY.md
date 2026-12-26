# A direct difference between two displaced outlines

[Report](../RING_SECANT.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Resources](resources.txt) · [Driver](../../../physics_first/ring_secant_check.py)

## Keep both endpoints on their own stencils

Use [the R388 observations](../r388/REPLAY.md), four point repeats and
the same 9 mm release. Zero denotes the original outline. Positions
1 to 4 mean left, right, down, up by 1 µm respectively. Assignment
5f+b uses facing position f and far position b. Compare the second
assignment minus the first. Within a section the table uses increasing
position indices. Reverse signs when the second position index is
smaller. The reversal includes the far change from assignment 19 to 23.

Retain the [R387 paired result](../r387/sections.csv) when one position
is zero. Use exact cancellation for identical positions. Recompute
the uncertainty of the six other changes per side. Two concern opposite
directions on one axis, four involve both axes. Across all comparisons
720 use no new section cost, 1,560 use one and 720 use two.

Let h be the signed change of position in cells and t = |hₓ|+|h_z| =
1/250 on these six pairs. At a given curve parameter let A₀,A₁ be
the two corrected horizontal basis vectors at their actual node
addresses. Let B₀,B₁ be their vertical counterparts. Use the identity

    A₁ B₁ − A₀ B₀ = (A₁−A₀)(B₁+B₀)/2 + (A₁+A₀)(B₁−B₀)/2.

Products are outer products on the common grid. Dividing by t gives
each moving coordinate a signed coefficient hᵢ/t multiplying the
mean derivative along that coordinate. Use the [R383 polynomial
derivative](../../../physics_first/ring_outline_difference.py).
For each interval that crosses a cell edge split the derivative
between the two stencils in proportion to the traversed lengths.
A zero length contributes nothing. On a change of axis, scatter each
of the two transverse basis vectors on its own stencil. Averaging
two local arrays with different node labels would be incorrect.

Integrate this difference on the union of both sets of cuts and
knots with the same oriented normal element. The copies have identical
tangents. This directly gives the divided net weights Q. As in
[R386](../r386/REPLAY.md), the loop weights are σ(Q_z,−Qₓ) with σ =
+1 facing, −1 far. This signed permutation preserves the joint
absolute norm. No third tracing or new velocity sample is used.

[Construction](../../../physics_first/ring_secant.py) · [5,412 node rows](weights.csv) · [Checks on the weights](../../../physics_first/ring_secant_weights.py)

## Coefficient and projection checks

Recheck all [R383 geometry](../r383/support.csv). For every comparison,
both origins and all 13 settings, compare the direct Q with the reverse,
the separate endpoint projection divided by t and the same calculation
with the two endpoints on common quadrature cuts. In the independent
refinement use the actual difference of the Cartesian spline projections
from the inverse moment matrix. Compare tQ with the endpoint change
on native cuts before division as in R383. Preserve the 10⁻⁸ mm tests
on the native change, common-cut divided identity and reversal.

The largest common-cut discrepancy is below 3.779 × 10⁻¹¹ mm and the
largest reversal discrepancy below 3.365 × 10⁻¹³ mm. On native cuts the
largest discrepancy in the change is below 6.898 × 10⁻⁹ mm. Dividing
that by 0.004 can magnify the coarse quadrature difference to about
1.7244 × 10⁻⁶ mm. Charge the full divided amount. On the primary
path the largest absolute coefficient discrepancy in the change
summed over the nodes is below 1.335 × 10⁻¹³ mm. Preserve the exact
endpoint products as central values in every decision.

[1,248 identities](identities.csv) · [Refinements](refinements.csv) · [Constant and affine checks](moments.csv)
The [192 analytic controls](circles.csv) use the [two R387 fields](../r387/REPLAY.md),
all four widths, both orientations, both representations and the six
pairs. Changes computed from tQ differ from analytic changes by less
than 1.033 × 10⁻¹³ mm²/s. The tests also check every tensor monomial
through degree three per axis across simultaneous cell crossings.

## Numerical allowances

For each divided vector keep the [full refinement cost](weight_costs.csv),
including source, radial, angular, root precision, quadrature, independent
method, relabeling, drift, floor and origin change. Take its maximum with
the sum of the two R383 absolute endpoint weight radii. Then add the
maximum common-cut, native divided and reversal discrepancies separately.
The [48 resulting radii](radii.csv) all exceed twice the 0.000020 mm floor.

Write R for this radius, V for the largest absolute velocity component,
η for the velocity uncertainty per component and N for the full node
charge. The divided product charge P and direct section cost are

    P = R V + max(‖Q‖₁ η, 2 N) + R η
    direct = F₀ + F₁ + t P + 2 N + |t Q · u − Δ| + E.

Use Q with the appropriate orientation for each product. F₀,F₁ are
the two full [R383 net forward costs](../r383/uncertainty.csv) or
[R386 circulation forward costs](../r386/uncertainty.csv). E keeps all
[R387 residuals](../r387/sections.csv), including the earlier divided
comparison, separate and common projections, reversal and triangle
closure. Round terms and sums up. Retain all three charges separately
in [sections.csv](sections.csv). Direct costs are below 0.666 of the
through-original net costs and below 0.599 of the through-original
circulation costs. No shared cost is estimated by subtraction.

Keep both strict tests on a signed center m with limits l,u. Resolve
positive only if 4l−3m > 0 and 5m−4u > 0. Resolve negative with the same
tests on −m,−u,−l. For a circulation warning count only a resolved
nonzero change. For [known-effect separation](../r387/REPLAY.md) retain
both full scale intervals, section and residual charges and 48,000
signed corners. For the [common-value check](../r388/REPLAY.md) change
only the difference charge. Keep both absolute reading charges in the
sum, all 12,000 corners and any interior zero. Check against the
unchanged earlier calculations, including separate endpoints.

[All comparisons](comparisons.csv) · [Transitions](summary.csv) · [Calculation](../../../physics_first/ring_secant_compare.py)

## Clean replay

From a clean export run separately and in order.

    bash docs/physics-first/r389/replay.sh maps
    bash docs/physics-first/r389/replay.sh traces
    bash docs/physics-first/r389/replay.sh comparisons

[Driver](replay.sh) · [Shared definitions](../r387/phases.sh). Path
overrides are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON.
Use one numerical thread, disk scratch, 1,536 MiB address space and
420 s per command. Verify 5,496 prior entries, 29 interruption hashes,
367 inputs and 24 result hashes before and after each phase. Run 941
prerequisites. Recover 13 direct tables and all 119 R379–R388 products,
then the ten R389 tables and figure byte for byte on the recorded
stack. Run 972 targeted tests including [method checks](../../../tests/test_ring_secant.py)
and the [independent audit](../../../tests/test_ring_secant_archive.py).
Keep the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
