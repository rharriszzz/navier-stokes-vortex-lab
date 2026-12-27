# Which way did the outline move?

**Scientific R410 · Request R421 · Step 4 · 27 December 2026**

**Keep left, right or still on both sides of the ring.** Adding
these two directions to the two movement readings saved to 0.1 µm
separates all 14,925 comparisons between opposite groups on the ten
modeled maps. If we also use the two signed circulation changes,
the horizontal direction on the facing side alone suffices.

We are trying to measure how much one vortex ring slows the spreading
of another. Two people trace the facing and far outlines of the
same ring on the **same image**. The arrows compare drawings at
one instant. Each person gets an estimate of the slowing from the
flow across their outlines.

In one pair of drawings the estimates cannot both be within 1% of
any common slowing. In a second pair both estimates pass the 1%
test against the model. We want to tell such pairs apart using
measurements a warning could actually see.

![On Wide, arrows pointing down and left and down and right can give identical readings along flight. On Narrow both arrows point up, but one travels twice the distance.](r410/arrows.png)

## Direction resolves one case

Look at the facing outline on **Wide**. In 13 → 17, it moves down
and **left**. In 23 → 12, it moves down and **right**. The far
outline moves up and right in both pairs.

Save positions at marks 0.54 µm apart, with the horizontal marks
offset by 0.23 µm and the vertical ones by 0.31 µm. Measure along
flight. As [the decimal comparison](RING_DISPLAY.md) showed, both
pairs can now report −0.7 µm on the facing side and +0.7 µm on
the far side. Even the signed circulation changes around the
outlines can agree within their numerical allowances. The horizontal
direction still distinguishes the two facing arrows.

## Distance resolves another

On **Narrow**, start the facing outline at the bottom or at
center and finish at the top. The far outline always goes from
center to bottom. All four directions agree. Both signed circulation
changes can agree too.

| Pair on the Narrow point map | Facing movement | Far movement | Estimated slowing, first → second (mm²/s) |
|---|---|---|---|
| 15 → 23, incompatible | Up 2 µm | Down 1 µm | 8.1463 → 8.3150 |
| 0 → 23, both accurate | Up 1 µm | Down 1 µm | 8.2032 → 8.3150 |

A vertical displacement contributes √3/2 of its length along
flight. At 1 µm between marks the facing readings display as
+1.7 and +0.9 µm. The size of the move resolves a difference
the signs miss. [The same example at all three widths](r410/REPLAY.md#what-the-shared-directions-hide)

## What do we need to save?

For each axis record whether the second drawing moved in the
positive direction, stayed still or moved in the negative
direction. The possible coordinate values on that axis are −1,
0 and +1 µm. Through 1 µm between image marks they always occupy
different marks, in that order. The direction survives rounding,
even if the size of the move changes.

The table counts opposite-group comparisons between pairs of
drawings whose retained readings can agree. Each comparison uses
one map and one grid for both sides. The circulation columns
also require agreement of both signed changes.

| Directions retained | Directions only | Also circulation | With tenths display | With tenths and circulation |
|---|---:|---:|---:|---:|
| None | 14,925 | 377 | 19 | 3 |
| Horizontal on facing side | 7,410 | 359 | 9 | 0 |
| Horizontal on far side | 7,408 | 103 | 10 | 3 |
| Horizontal on both sides | 2,763 | 85 | 0 | 0 |
| All four | 66 | 3 | 0 | 0 |

Without movement sizes, **all four directions still leave 66
matches**. In every one, a vertical move of 2 µm in the incompatible
pair becomes a move of 1 µm in the same direction in the accurate
pair on at least one side. Three survive the circulation test.
Those three are on Narrow. The three matches with the tenths
display and circulation are on Wide instead.

**With a known original**, compare a miss and a pass. All four
directions alone identify the positions of the two outlines.
With tenths retained, one direction on each side suffices. Either
axis works on each side. With tenths and circulation the groups
are already distinct. At hundredths the two movement readings
separate the groups for either reference.

## What is hardest to do in water?

**Producing the flow.** I would compare the gap, tilt, circulation
and core profiles across launches at a common age. The sensitivity
to [initial core size](RING_SENSITIVITY.md) makes this a priority
even if repeated tracings agree closely.

**Measuring the slowing.** Keep the original and redrawn positions
on both sides, including their signed horizontal and vertical
changes. Check a known vertical move of one and then two units
through the recording process. The direction can survive even
when the size becomes unreliable. Track a fixed reference for
drift before asking a second person to redraw the outlines.

This is a distinction between two selected groups with five
possible positions on each side. Two drawings can share an error.
Many other comparisons remain unclassified here. Real outlines,
drift, calibration, optics, noise, timing, sampling and tracer
motion could change the result. It gives no equipment tolerance
or experimental failure rate.

[All 16 selections](r410/summary.csv) · [Smallest sufficient records and examples](r410/REPLAY.md) · [Reader](r410/REPLAY.md#look-up-the-matches) · [Next task](../../SESSION_HANDOFF.md#next-task)
