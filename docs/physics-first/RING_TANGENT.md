# What happens as the tracing error tends to zero?

**Scientific R392 · Request R411, step 7 · 26 December 2026**

**The two sides still respond differently.** Even for an arbitrarily
small shift along the ring's direction of flight, the facing outline
responds more strongly than the far outline. The difference ranges
from 2.35 to 2.42 mm/s across the ten reconstructed velocity maps.
The mismatch seen in [opposite 1 µm moves](RING_PARITY.md) is already
present in the local slope at the original outlines.

We did this check at the 9 mm release. The time, the velocity readings
and the way we interpolate between them stayed fixed. Moving an outline
changes which part of the flow we measure. The slope describes that
sensitivity, in units of flow per distance. It tells us nothing by
itself about the speed at which the ring moves.

![The local slope clears the circular estimate on ten maps. A worked example has a clear local prediction and a finite response still consistent with zero.](r392/tangent.png)

## Two ways to calculate the slope

Imagine sliding a closed tracing to the right on one velocity map.

1. At each point on the tracing, calculate how the velocity changes
   as we move right. Add up the outward components of those changes
   along the tracing.
2. Picture instead the thin strip added at the right and the strip
   lost at the left. Inside these strips, measure how quickly the
   flow spreads out in the image plane. Subtract the loss from the
   gain per unit shift.

These give the same derivative. The second method uses the divergence
in the image plane. Water can also move across that plane, so its
two-dimensional divergence need not vanish even in incompressible
flow. We checked both formulas, including the points where the outline
crosses the interpolation grid. [Derivation and controls](r392/REPLAY.md)

## A measurable difference in the model

We use a positive response when outward flow falls as we shift a
section forward. Our estimate of slowing uses the far flow minus the
facing flow. For this difference a common shift tests the difference
of the two responses. Changing the separation while keeping their
midpoint fixed tests the average response per unit change of separation.

| Response along flight in mm/s | Central values | Range including numerical allowances | Circular prediction |
|---|---:|---:|---:|
| Facing section | 61.24–61.72 | 61.19–61.78 | 60 |
| Far section | 58.88–59.37 | 58.82–59.43 | 60 |
| Relative position | 60.07–60.54 | 60.01–60.60 | 60 |
| Common position | 2.35–2.42 | 2.24–2.53 | 0 |

Each range covers the ten maps. The numerical
ranges rounds outward. The [circular approximation](RING_FLIGHT.md)
gets close to the relative response. All ten local slopes exceed
60 mm/s even with numerical allowances. Only five finite responses
cleared that comparison. The difference in resolution comes from
evaluating a derivative directly. A finite difference must account
for the measurements at both ends.

The response also has a component perpendicular to flight. It ranges
from 0.24 to 0.31 mm/s for relative position and 0.46 to 0.50 mm/s
for common position. Both are clearly positive on all ten maps.
The far section by itself gives a clear perpendicular component only
on the two Lower maps, point readings and 0.500 mm averaging.
[All four vectors](r392/vectors.csv)

## Predicting the sign of a finite change

Multiply each local slope by the distance moved in its direction.
Combine the two sections with their proper signs. This linear
prediction gave a clear sign in all [3,000 comparisons](r392/comparisons.csv).
It agreed with the sign of all 2,960 resolved changes. The 40 other
changes have central values with the predicted sign but still have
no clear measured sign.

Consider pair **6 to 18** at Narrow with point readings. First both
outlines are 1 µm left of the originals. Then both are 1 µm below the
originals. The move is right and down. The two effects nearly cancel.
In thousandths of a mm²/s the values are

| Far minus facing flow change | Central value | With numerical allowance, rounded outward |
|---|---:|---:|
| Local prediction | −0.208 | −0.360 to −0.055 |
| Finite change | −0.200 | −0.827 to +0.426 |

There is a reason to preserve both intervals. The first covers the
numerical uncertainty in the local prediction. The flow response
may bend over a finite move. The first interval leaves that possibility
out. The second includes the numerical costs of comparing the two
actual displaced tracings.

The largest absolute difference between the two central calculations
was less than 0.0000072 mm²/s. Adding both fourfold numerical allowances
puts every absolute difference below 0.000786 mm²/s under the direct
comparison. At the fixed central calibration this is less than
0.0102 percentage points of the modeled slowing. None of the
differences was distinguishable from zero. These checks apply to
the listed moves. They give no general bound for a new tracing.

[All 200 section changes](r392/sections.csv) · [250 readings versus the original](r392/assignments.csv) · [Three uncertainty calculations](r392/summary.csv)

## What is hardest to do in water?

**Producing the flow.** We still need to know whether the launch
reproduces geometry, circulation and core profiles at a common age.
The difference here persisted even as the tracing error shrank. We
held the launch fixed, so the difference gives no measure of launch
variability. The [9 mm model](RING_SENSITIVITY.md) has slower spreading
in the presence of the partner and the area still grows.

**Measuring the flow.** Keep both positions in a common laboratory
frame. A small differential shift along flight matters more per unit
distance than a common shift. Even with the positions known exactly,
the local response varies between sampling maps. A derivative taken
on a reconstruction can help diagnose a tracing problem. It cannot
certify a finite shift without checking the remainder. The 40 open
comparisons show where that distinction matters most.

This calculation does not isolate the partner's contribution from
curvature, sampling, averaging or the shape of each section. Actual
position errors, velocity calibration and noise, wall optics, timing,
tracer slip and duration remain open.

[Plan](r392/PLAN.md) · [Math and replay](r392/REPLAY.md) · [Checks and timings](r392/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
