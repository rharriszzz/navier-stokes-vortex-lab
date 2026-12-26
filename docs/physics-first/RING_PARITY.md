# Why can a common tracing shift change the answer?

The two outlines sample different flow responses. The outline facing
the other ring responds more strongly than the far outline on all ten
velocity maps. If we move both outlines up together, their spacing
stays the same. Subtracting their outward flows still gives a different
answer. The change goes the other way when we move both down.

This matters because our estimate of slowing uses the far flow minus
the facing flow, multiplied by the same positive factor for both
tracings of a map. A common error in locating the two boundaries
can survive that subtraction.

![Facing and far responses on ten maps with uncertainty, and the reversing and unchanged terms for two vertical shifts of a pair of outlines.](r391/parity.png)

## An example with fixed spacing

Use the Narrow placement with point readings of velocity at the
9 mm release. Compare each move with the same original pair of outlines.
The table gives changes in *far minus facing* outward flow in
thousandths of a mm²/s.

| Move of both outlines | Part that reverses | Part that stays the same | Total |
|---|---:|---:|---:|
| Up 1 µm | +1.846 | +0.004 | +1.850 |
| Down 1 µm | −1.846 | +0.004 | −1.842 |

The totals use the unrounded parts. Taking half the difference of
the two totals gives the part that reverses. Taking half their sum
gives the part that stays the same. After including the numerical
allowance, the reversing part has magnitude at least 1.531 in these
units. The unchanged part could have either sign and its magnitude
is below 0.479. The difference between the responses of the two
sides is enough to explain the sign in both directions.

[All equal shifts](r391/common.csv) · [How to read the indices and costs](r391/REPLAY.md)

## Which direction matters?

The [circular model](RING_FLIGHT.md) predicts the same response
along flight on both sides. We can check this without measuring a
new position. On each side take the part that reverses for horizontal
moves and the part that reverses for vertical moves. Change their
signs and divide by 0.001 mm. This gives the two components of a
response vector. A positive component means a decrease in net outward
flow on that side as the trace moves in that direction.

Project these vectors along flight and at right angles to flight.
The values have units of speed because flow per unit depth is divided
by distance. They describe sensitivity to tracing. They do not give
the speed of the ring.

| Response in mm/s | Along flight | Perpendicular | Circular prediction along flight |
|---|---:|---:|---:|
| Facing outline | 61.24–61.72 | 0.47–0.54 | 60 |
| Far outline | 58.88–59.37 | 0.01–0.08 | 60 |
| Change in relative position | 60.07–60.54 | 0.24–0.31 | 60 |
| Common move | 2.35–2.42 | 0.46–0.50 | 0 |

These are rounded ranges of central values over the ten maps. The
[full numerical ranges](r391/vectors.csv) give a more cautious
reading. With the direct comparison, the relative response along
flight clearly exceeds 60 on five maps. The other five leave that
comparison open. The common response along flight is positive on
all ten. A smaller perpendicular response is also clear for both the
relative and common moves on every map. On the far side alone, the
perpendicular component remains unresolved.

The reason the two bottom rows differ is simple. Moving the facing
outline one way and the far outline the other makes their effects on
the difference add. Moving them together makes their effects subtract.
Per unit change in facing-minus-far position, the response is the
**average** of the two vectors. Per unit common move, it is their
**difference**. The remaining terms account for the part of each
response unchanged on reversal.

## How often did the subtraction leave a clear change?

Of [3,000 comparisons](r391/comparisons.csv), 180 kept the relative
position fixed. These include moves between different displaced
tracings as well as moves from the original. In **140 of 180**, the
part that reverses was larger than the unchanged part even after
allowing for uncertainty in both. It gave the sign of the measured
change in all 140. The smallest margin was over 0.000787 mm²/s.

The 40 open comparisons all move both outlines 1 µm horizontally
and 1 µm vertically with opposite signs. The two contributions partly
cancel. In 20 of the 180 comparisons both outlines went from one end
of the same axis to the other. There the unchanged part cancels
exactly by construction. In the other 160 its sign is unresolved.

Recombining the parts recovers every central value exactly. That
identity checks the calculation. The evidence for unequal response
comes from the measured magnitudes and uncertainty tests. With
[direct costs or paired costs through the original](r391/summary.csv),
2,960 of the 3,000 changes were clear both before and after splitting.
Charging the endpoints separately left only 200 clear after splitting,
down from 1,420 before. None of the common moves cleared that wider
allowance.

## What is hardest to do in water?

**Producing the flow.** Reproduce the ring geometry, spacing, tilt,
circulation and core profiles at a common age. Facing and far sections
already differ in the model with the release held fixed. A difference
between them in water would need a comparison at matched ages and
positions before drawing conclusions about launch repeatability.

**Measuring the flow.** Keep a common position reference for both
outlines as well as their separation. Comparing two independent
tracings can reveal differences in both quantities. If both tracers
make the same bias, agreement can still hide it. Here the same
velocity data were used throughout. The comparison gives no measured
distribution of tracing error or tolerance for an apparatus.

The finite shifts cannot tell us how much of the unequal response
comes from the underlying field, interpolation, averaging, section
shape or the size of the move. A useful check is the derivative
at zero shift for the same reconstruction. Launch variation, timing,
calibration, optical distortion, noise, tracer slip and duration
remain open.

[Method and replay](r391/REPLAY.md) · [Plan](r391/PLAN.md) · [Checks](r391/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
