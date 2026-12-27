# Can two camera coordinates preserve a difference that one ruler loses?

**Scientific R407 · Request R421 · Step 1 · 27 December 2026**

**Yes. At ¾ µm between marks, rounding the two image coordinates
first keeps the movements distinct on all ten modeled maps.**
[Rounding along the direction of flight](RING_ROUNDING.md) at the
same increment can give two pairs of drawings exactly the same
readings. The order of those two operations matters.

We want to measure how much a second vortex ring slows the spreading
of the first. We trace an outline facing the other ring and one
on the far side. Then we trace them again on the **same image**.
A movement here is a difference between drawings. No time has passed
in the water.

In one pair the estimates of slowing cannot both be within 1% of
any common value. In the other pair both estimates are within 1% of
the modeled slowing. We ask whether their two movements along flight
can agree. We also check whether both signed circulation changes can
agree at the same time, within the existing numerical allowances.

![Facing outline movements on Wide. At 0.75 µm steps they read −1.674 and −0.275 µm in the example. At 1.25 µm steps both can read −1.083 µm.](r407/components.png)

## What happens to the two arrows?

On the Wide grid, compare **13 → 17** with **23 → 12**.
Both far outlines go from down to right. On the facing side
one goes from right to down and the other from up to right.
The five possible positions are the original and a displacement
of 1 µm to the left, right, down or up.

First round each horizontal and vertical displacement to the nearest
mark, sending exact ties up. Use the same grid for both outlines and
every drawing on the map. Then measure along flight without further
rounding. The original mark can be offset differently on each axis.

| What we save at ¾ µm steps | 13 → 17 facing | 23 → 12 facing | Difference |
|---|---:|---:|---:|
| [Along flight](r406/REPLAY.md#the-first-phase-interval-on-wide), offset +0.20 µm | −0.750 | −0.750 | 0 |
| Image coordinates, both offsets +0.20 µm | −1.674 | −0.275 | 1.400 |
| Image coordinates, closest possible, offsets 0 and +0.50 µm | −1.025 | −0.924 | 0.100 |

*Movements in µm. Differences use unrounded values. The far readings
agree within each row.* [All offsets for the image coordinates](r407/wide.csv)

At this increment the right position must lie at least one mark
to the right of center. One arrow points left and the other right.
The vertical difference can bring the readings closer. It cannot
quite cancel the horizontal difference. The [smallest gap](r407/REPLAY.md#the-wide-example)
for this comparison is 3(2 − √3)/8 µm, about 0.100481 µm.

At 1¼ µm steps, put a vertical grid line at +½ µm. The right
position and center both land on that line. With zero vertical
offset the two saved arrows point straight down by 1¼ µm.
Both read −1.083 µm along flight. Both far readings are +1.083 µm.
The [signed circulation changes](r405/REPLAY.md#the-half-shift-example)
can still agree, too. The actual outlines and velocities have
stayed fixed.

## Why does 1 µm matter?

The only possible values on either axis are −1, 0 and +1 µm.
At increments up to **and including** 1 µm these occupy three
distinct marks, even if one or more values land exactly halfway.
Crossing two gaps always takes more steps than crossing either
one. We can therefore tell a two-unit movement from a one-unit
movement, and keep its sign.

The direction of flight gives vertical steps √3 times the weight
of horizontal steps. No whole number of horizontal steps can cancel
a nonzero whole number of vertical steps exactly. Equal readings
would require identical component movements. [The exact movements](RING_SEPARATION.md)
already distinguish the groups. This argument depends on equal
increments on both axes and exact projection.

## How many comparisons approach that limit?

**Just above 1 µm** all ten maps allow a match on the movements.
At exactly 1 µm none does. We count each comparison once, even when
both directions of the second pair work. Different comparisons
can need different offsets.

| Across ten maps | Movements alone | Also require signed circulation |
|---|---:|---:|
| Pairs of drawings | 1,806 of 14,925 | 106 of 14,925 |
| Each drawing against a known original | 550 of 1,380 | 33 of 1,380 |

With both circulation changes required, **16 of the 106 pairs of
records still report movement on both sides**. The Wide example
is one. Another 60 report movement on just one side and 30 report
none. Ignoring readings where the two drawings appear to coincide
would leave many possible matches.

With the original known, compare a drawing that misses the 1%
target with one that passes. On the Narrow grid, for example,
drawings 7 and 8 have the same facing position. On the far side
one is displaced right and the other down. With the right and
down positions each saved as center, both drawings report a
leftward change on the facing side and zero on the far side.
[The offsets and the earlier decisions](r407/REPLAY.md#first-matches-on-each-map)

The two Upper maps lack a possible circulation match at any
increment. On Lower, with the original known, the relevant drawings
require up and down to share a mark. This takes **more than 2 µm**.
A larger increment can also make a match disappear. At exactly
2 µm the Wide example fails. It works again above 2 µm, with
both movements recorded as zero.

## What is hardest to do in water?

**Producing the flow.** I would still check the gap, tilt, circulation
and core profiles at the same age across repeated launches. At the
[9 mm gap](RING_SENSITIVITY.md), the partner slows spreading by
8.281 mm²/s and the area still grows at 0.499 mm²/s. Saving the
drawings differently cannot tell us whether the launch repeats.

**Measuring the slowing.** I would keep both unrounded coordinates
and follow them through the recording software. Put known horizontal
and vertical displacements just below, at and above a rounding
boundary in a filled-tank calibration image. Compare the saved
components and the final movement with predictions for each order
of operations. A rounding step at the very end could still hide a
small gap. Track a fixed reference to measure drift separately.
Then redraw the outlines independently to see how the selected
velocities change.

The five positions and equal grid increments are model assumptions.
A real recording rule, outline shape, optics, calibration, noise,
sampling, timing, tracer slip, launch variation and duration could
change the priorities. These results give no equipment tolerance or
experimental failure rate.

[Every map](r407/summary.csv) · [First orders](r407/ties.csv) · [Phase lookup](r407/REPLAY.md#look-up-the-phase-intervals) · [Proof and replay](r407/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
