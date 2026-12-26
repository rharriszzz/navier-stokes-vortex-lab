# Comparing two tracings of a single velocity map

[Report and figure](../RING_RETRACE.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Checks and timings](resources.txt) · [Driver](../../../physics_first/ring_retrace_check.py)

## What a comparison means

Keep the [R385 case](../r385/REPLAY.md) at release with the 9 mm gap,
30° tilt, 2 mm core scale and 3,600 mm²/s circulation per ring. Each
original outline encloses 1,800 mm²/s in the ideal field. As before,
displacing a tracing translates a copy without changing its size or
the velocity readings. Use the [ten observations](../r375/direct_observations.csv)
at four placements, including the four [point repeats](../r376/direct_observations.csv).
Keep 902 grid addresses, 2,266 pairs of velocities, 60 source digests,
native square widths, 0.500 mm pitch and fixed full-square inverse.

For each outline the five choices numbered 0 to 4 are fixed, left,
right, down and up, each move 1 µm. Each [assignment](assignments.csv)
has index 5f+b for facing position f and far position b. Use all pairs
i < j. In [comparisons.csv](comparisons.csv) subtract assignment i
from j, including for the positive slowing estimate. In [sections.csv](sections.csv)
subtract the lower **position** index from the higher. Reverse its
sign when the position index decreases from i to j. In particular,
going from assignment 19 to 23 reverses the far difference between
positions 3 and 4. An identical position on one side contributes
zero directly, with zero uncertainty on that difference.

Rebuild the [R385 summaries](../r385/summary.csv), charges and strict
margins and retain the [R386 comparison](../r386/pairs.csv) against
the original trace. The zero assignment appears first in 24 of the
300 comparisons per map. Require all their circulation signs including
fixed sides to reproduce R386.

## Two paths to the change

Recheck the [960 support rows](../r383/support.csv), sampling footprints,
signed weights, orientations, velocities and both sets of costs.
For locations a and b on one patch compute the difference of the
outward weight vectors before applying the readings u at common
addresses. Also form the signed divided difference

    W_b − W_a = t_b Q_b − t_a Q_a.

Here each t is the signed displacement along that move's own axis
in cells, 0 or ±1/500. Q is the [integral of a divided cubic](../r383/REPLAY.md#checking-cancellation-before-integration).
Use the same check for the local loop weights σ(W_z,−W_x) and the
corresponding Q components, with σ = +1 facing, −1 far. A clockwise
circulation on both sections instead would reverse all far loop signs.

At both origins and on the angular and Cartesian spline paths compare
the exact products of stored numbers with integrals of the [independent
inverse cubic](../../../physics_first/ring_opposite_forward.py).
Subtract the separately computed integrals on native arcs, then
interpolate and subtract velocities at equal parameters on the union
of both sets of cuts. Verify the reverse order and the identical-path
case. Keep the drift, integer-label and matched translation checks.
Reproduce the earlier source, level, contour, quadrature and window
refinements in the clean replay. [All 1,600 projections](projections.csv)

Require exact additive closure for each of the [1,600 three-position
checks](triangles.csv) on both the products and the separately integrated
endpoint readings, using fractions before subtracting. The maximum
closure error from integrating on the combined cuts stays below
1.766 × 10⁻¹⁴ mm²/s. The common-arc and separate differences agree with
the products to within 4.736 × 10⁻¹³ mm²/s. The largest divided
coefficient and product discrepancies stay below 1.333 × 10⁻¹³ mm
and 3.418 × 10⁻¹³ mm²/s respectively.

Use both [R386 polynomial fields](../r386/REPLAY.md#two-independent-examples)
on the unit disk. Subtract the analytic integrals retaining squared
terms, which can cancel for opposite displacements but survive a
change of axis. The signed example for a move from left to up on
the asymmetric field has net change −0.002π and clockwise loop change
0.006003π in mm²/s. Check each orientation, both projections and all
four sampling widths. No error in the [320 examples](circles.csv)
reaches 10⁻¹² mm²/s.

## Uncertainty and the two-point test

Use R383 for [flow across](../r383/uncertainty.csv) and R386 for
[flow around](../r386/uncertainty.csv) each path. On each differing
section form the following costs independently for the two quantities.

- **Paired.** Add the two full costs of the changes from the original
  position. By subtraction this bounds their difference even when
  the original position has a numerical error in common. Its charge
  can be included twice. The position is a numerical reference for
  the uncertainty. The reading difference itself comes from a and b.
- **Separate.** Add the full absolute endpoint costs at a and b.

To both add the divided-product residual and the largest discrepancy
over origins and projections for each of the following comparisons.
Check subtraction of separate readings, subtraction on common arcs,
reversal on common arcs and the worst closure involving this edge.
This total added cost stays below 1.067 × 10⁻¹² mm²/s. No original
floor, node, velocity, weight or product charge is removed. Sum
nonnegative terms with outward rounding. Test each local circulation
difference in both directions. Keep a fixed side distinct from an
unresolved change.

Let ΔF and ΔB be the signed changes in outward flow. Use the original
[scale intervals](scales.csv), with K positive and E negative. For
central ΔN = ΔF − ΔB compute

    change in positive slowing = −K ΔN                 (mm²/s)
    change in percentage error = (100 K/E) ΔN          (points).

For either signed scale with center S and limits L,U, net section
charges A and B, and common-arc contrast ΔN′, use the absolute sum

    max(|L|,|U|) (A+B)
      + max(S−L,U−S) (|ΔF|+|ΔB|)
      + |S| |ΔN−ΔN′|.

Check both K and E endpoints, all section corners and the saved
assignment estimates. With uncertainty radius r on the percentage
change p set m = |p|−2, l = m−r and u = m+r. Require 4l−3m > 0 and
5m−4u > 0 for a separation above two points. Check both on
(−m,−u,−l) for a separation below. The symmetric cost also bounds
a change of absolute value when the sign is uncertain. Apply these
same strict tests centered on each signed circulation difference
to resolve either direction. No fitted detection threshold enters.

The [summary](summary.csv) keeps the six unordered outcome combinations
for each budget. In each group with neither circulation difference
resolved, report the largest central absolute percentage-point gap.
For a fourfold numerical envelope of the maximum take the maximum of
all the lower limits and the maximum of all the upper limits. Different
pairs can supply those limits. For a pass versus a miss under paired
charges, the maximum is between 2.68740 and 2.71222 points on this
criterion. There is no assertion about other shifts, experimental
precision or the ranking of nearly tied central values.

## Clean replay

From a fresh export on the recorded stack run these three commands
separately, in order. Each verifies all inputs and result hashes
before and after, and writes into its own new directory on disk.

    bash docs/physics-first/r387/replay.sh maps
    bash docs/physics-first/r387/replay.sh traces
    bash docs/physics-first/r387/replay.sh comparisons

[Driver](replay.sh) · [Phase definitions](phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override the numerical
interpreter, SciPy location and plotting interpreter. Use disk scratch,
one numerical thread, 1,536 MiB address space and 420 s per command.
Byte identity depends on the stack. Verify 4,780 cumulative entries,
29 interruption hashes, 328 frozen inputs and 22 result hashes.
Run 878 prerequisites, then recover the 13 direct tables and the
54 R379–R382 files. Rebuild the 51 R383–R386 files. Compare the
eight new tables and figure byte for byte. Run 911 targeted tests
including [method checks](../../../tests/test_ring_retrace.py) and
the [standard-library audit](../../../tests/test_ring_retrace_archive.py).
Keep the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
