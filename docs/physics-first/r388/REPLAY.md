# Existence of a common value for two positive readings

[Report and figure](../RING_AGREEMENT.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Resources](resources.txt) · [Driver](../../../physics_first/ring_agreement_check.py)

## Observations and the unknown calibration

Use the [same release and observation maps](../r387/REPLAY.md). Keep the
9 mm gap, 30° tilt, 2 mm core scale and circulation of 3,600 mm²/s per
ring. The 0.500 mm pitch, full-square correction and all ten native
widths and placements stay fixed. Include the four repeated point
cases. Each position index in 0,1,2,3,4 means original, left, right,
down, up respectively. Translate by 1 µm on each nonzero choice.
Assignment 5f+b selects facing position f and far position b. All
differences are second minus first for assignment indices i < j.

For a reading, form X = B−F in mm²/s from the far and facing signed
net integrals. Use the [primary R383 products](../r383/integrals.csv),
origin peak, method fine, and exact binary input values. Check all
four origin and projection combinations. The largest difference
from the primary X stays below 5 × 10⁻¹⁰ mm²/s. Sum the two entire
[R383 endpoint costs](../r383/uncertainty.csv) for its radius eX.
All 250 values have X−4eX > 7.525 mm²/s. [Readings](readings.csv)

Suppose true slowing S > 0, calibration K > 0 and T = S/K. Then
|KX/S−1| ≤ 0.01 exactly when T is in [100X/101, 100X/99]. For readings
X,Y write H = max(X,Y), L = min(X,Y). Their intervals intersect exactly
when the signed gap G = 100H/101 − 100L/99 is nonpositive. Equivalently

    (9999/100) G = 99H − 101L
                 = max(99Y − 101X, 99X − 101Y)
                 = 100 |D| − U,        D = Y−X, U = X+Y.

This is the interval calculation before numerical allowances. When T
is below U/2 the larger reading has the larger absolute relative
error, H/T−1. This falls with T. Above U/2 the smaller one has the
larger error, 1−L/T. This rises with T. At U/2 they coincide, giving
the minimum possible maximum error p = 100 |D|/U percent. A shared
positive scale changes all flow values, distances and charges together.
Neither feasibility nor p changes. Unrelated calibration factors could
even take 90 and 100 to the same estimate, for example with 10/9 and 1.
There is no cancellation of arbitrary additive biases.

## Strict tests under both uncertainty calculations

Compute D a second way from the [R387 differences](../r387/sections.csv),
reversing signed changes when position indices decrease. Require exact
agreement and check the common-arc subtraction. Define eD as the sum
of costs on the two section changes. For the paired calculation keep
the entire route through the original position, including any double
charge. For the separate calculation retain both full endpoints of
each changed side. Both keep all residuals. A fixed position contributes
zero to D and eD. In both calculations use eU = eX+eY without removing
any fixed contributions. These are absolute sums of exact rational
representations of the saved binary64 charges.

Each signed linear margin and their maximum m has radius
r = 100 eD + eU by the triangle inequality. Let l = m−r, u = m+r.
Test 4l−3m > 0 and 5m−4u > 0. Require both for incompatibility.
Apply both tests to (−m,−u,−l) for compatibility. A tie or incomplete
clearance stays open. Test the two linear margins separately as well.
One positive margin suffices for incompatibility. Both must be negative
to certify compatibility.

The larger rectangle U±4eU, D±4eD can include combinations unattainable
on the saved data. Check U−4eU > |D|+4eD for positive readings throughout.
The range of the best simultaneous error over that rectangle is

    100 max(0, |D|−4eD) / (U+4eU)  to  100 (|D|+4eD) / (U−4eU).

The lower endpoint includes D = 0 when the interval crosses zero.
The comparison with 1% agrees with the strict margin test. Check the
two intervals and both signs at all 24,000 corners, and reverse and
scale by 13/7. The independent audit uses 97/61, all original node
products, costs, ratios and corners. Keep the decision in exact
arithmetic and round displayed numerical limits outward. A strict
compatibility result means that each realization in the rectangle
permits some common value. That value can vary with the realization.

[36 analytic examples](examples.csv) · [All tests of the 3,000 pairs](comparisons.csv) · [Grouped counts](summary.csv)
The exact lower and upper columns delimit possible T for central
values. Lower greater than upper denotes an empty intersection.
The signed margin limits strict_low and strict_high have units mm²/s.
The percent columns describe p. Only after the decision attach
[R385 verdicts](../r385/summary.csv), circulation counts and the
[R387 two-point result](../r387/comparisons.csv). The figure overlays
the modeled S/K only to explain the independent check of accuracy.

## Clean replay

From a clean export on the recorded stack run separately, in order.

    bash docs/physics-first/r388/replay.sh maps
    bash docs/physics-first/r388/replay.sh traces
    bash docs/physics-first/r388/replay.sh comparisons

[Driver](replay.sh) · [Phase definitions](../r387/phases.sh). Use
WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for path overrides.
One numerical thread, disk scratch, 1,536 MiB address space and
420 s per command. Each phase verifies 5,130 cumulative entries,
29 interruption hashes, 351 inputs and 15 result hashes before and
after. Run 911 prerequisites. Recover all 13 direct tables, 114
R379–R387 products, the four new tables and the figure byte for byte
on the recorded stack. Run 941 targeted tests including [method
checks](../../../tests/test_ring_agreement.py) and the [independent
audit](../../../tests/test_ring_agreement_archive.py). Keep the
[stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
