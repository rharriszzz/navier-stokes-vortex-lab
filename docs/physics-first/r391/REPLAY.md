# Reversing a finite displacement on two laboratory axes

[Report](../RING_PARITY.md) · [Plan](PLAN.md) · [Frozen inputs](inputs.sha256) · [Resources](resources.txt) · [Method](../../../physics_first/ring_parity.py) · [Driver](../../../physics_first/ring_parity_check.py)

## Finite identity on five positions

Each outline has positions 0 original, 1 left, 2 right, 3 down,
4 up. Each shift from 0 has length h = 0.001 mm. A reading has
index 5f + b with f the facing position and b the far position.
An ordered change goes from first to second. Each distinct pair is
listed once with increasing indices. Assignment 0 to itself is also
saved. Use the signed outward flow N through each outline, per unit
depth in mm²/s. On each axis define

    O = (N₊ − N₋)/2
    E = (N₊ + N₋)/2 − N₀

so that at a position p with coordinates in units of h the change
from zero is O · p + E · |p|, using componentwise absolute values.
Only one entry of any listed p can be nonzero. This is exact at
the listed points. There is no assumption about a diagonal position
or any interpolation between moves. The [27 polynomial examples](examples.csv)
cover offsets, pure linear, quadratic and combined responses, signs
and numerical zeros.

Define S = −O/h in mm/s. Use X = N_b − N_f, u and v the changes
of position of the facing and far outlines, and g and k the changes
of their absolute coordinates. Define

    R = (S_f + S_b)/2,     M = S_f − S_b
    ΔX = h R · (u − v) + h M · (u + v)/2 + E_b · k − E_f · g.

The first term responds to the relative displacement and the second
to the mean displacement. Their sum equals h (S_f · u − S_b · v).
Both reverse if every position in both tracings is reflected through
the original. The last two terms stay the same. Reversing the *order*
of the tracings instead changes the signs of all terms.

[Components](components.csv) · [Independent paths](paths.csv) · [Vectors](vectors.csv)
The primary products come from the peak origin and fine path on the
[original velocity nodes](../r379/velocities.csv). Compare with the
[forward integrals](../r383/integrals.csv) at both origins on both
paths. Both half differences and half sums minus the original agree
within 2 × 10⁻¹³ mm²/s with forward integration on their own path.
The largest change between paths and the primary product is below
3 × 10⁻¹² mm²/s. These checks retain earlier numerical floors.

## Projection and comparison

For vectors use a = (1,√3)/2 along flight and p = (√3,−1)/2 across
flight in laboratory x,z. Positive perpendicular points radially
outward at the facing side and inward at the far side. These are
projections of the two finite axis measurements. We never move an
outline along either inclined axis. The circular prediction for the
flight component is 60 mm/s except for M, whose prediction is zero.
All perpendicular predictions are zero. In vectors.csv the x and
z rows compare only with zero. The center is rational. For projections
replace √3 by the midpoint of its [two rational bounds](../r390/REPLAY.md).
In (A+√3 B)/2 the cost is (e_A+H e_B+δ |B|)/2 for upper root bound H
and bracket half-width δ. This includes the product of uncertainties.
Check all eight corners separately.

Use the [direct, paired and separate](../r389/REPLAY.md) numerical
costs. For O take half the cost of the opposite-position difference.
For E use half the sum of the two full costs relative to 0. All
other costs use absolute coefficients. An identical term with zero
net coefficient cancels exactly. Charge the relative and mean terms
in full when recombining. Also record the reversing term with a
single charge from the two sections. This can be tighter if the two
terms reuse a section with opposing signs. There is no independence
assumption.

Use both strict tests of [R386](../r386/REPLAY.md) in both directions.
For symmetric cost e, positive requires center > 4e, negative requires
center < −4e. A fixed identity has both zero center and zero cost.
Round displayed lower and upper bounds for the fourfold allowance
outward. A term dominates only if its magnitude exceeds the other
by more than four times the sum of both costs. The gap in common.csv
is reversing magnitude minus unchanged magnitude. For the same
relative position the relative term and its cost vanish. The mean
term and its cost then equal the direct section combination.

[250 assignments](assignments.csv) · [3,000 comparisons](comparisons.csv) · [Equal changes on both sides](common.csv) · [Resolution counts](summary.csv)
Unqualified cost and sign columns in assignments and comparisons use
the direct model. Each observed column uses the corresponding original
[R390 uncertainty](../r390/sections.csv), each restored column the
sum of the new contributions. The original decisions, band, outcomes,
two percentage point test and loop resolution are carried through.
No classification of slowing is derived from a fitted sensitivity.

## Clean replay

From a clean export run these commands separately in order.

    bash docs/physics-first/r391/replay.sh maps
    bash docs/physics-first/r391/replay.sh traces
    bash docs/physics-first/r391/replay.sh comparisons

[Script](replay.sh) · [Shared phases](../r387/phases.sh). Path overrides
are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON. Each command
has one numerical thread, disk scratch, 1,536 MiB address space and a
420 s limit. Verify 6,298 earlier entries, 29 interruption hashes,
412 inputs and 19 result hashes before and after. Match 13 direct
tables and 137 R379–R390 products. Regenerate eight tables and the
figure. Compare all files byte for byte. Run 1,000 prerequisites
and 1,026 targeted tests, including [method checks](../../../tests/test_ring_parity.py)
and [independent recovery](../../../tests/test_ring_parity_archive.py)
of the original node products, signs, charges, reversal identities,
labels and counts. Keep the [stops](PLAN.md).
[Next task](../../../SESSION_HANDOFF.md#next-task)
