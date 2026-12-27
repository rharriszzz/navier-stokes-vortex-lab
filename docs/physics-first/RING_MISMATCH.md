# How closely must the two centers track each other?

**Scientific R418 · Request R421 · Step 12 · 27 December 2026**

At **0.8 µm between marks**, knowing that the two reference
shifts differ by at most **0.2 µm** resolves all 56 possible
conflicts, even if either center can be off by 0.4 µm.
This requires saving the two gap readings on **each** side.
Without them, even a tiny mismatch can leave 36 conflicts.

The test asks what we could infer from two drawings of the
same outlines on one velocity map. Do the readings distinguish
two accurate estimates of slowing from two estimates that
cannot both be within 1% of any common slowing? On the ten
modeled maps a few comparisons can agree even on both signed
circulation changes.

## What to record

Keep all four movements and both vertical starting heights,
counted in steps from local reference centers. The signed
difference between the starting heights works equally well
here. For each center, also count the steps across the 1 µm
gap below it and the 1 µm gap above it, in that order.

Establish two bounds. How far can either reference center
be from its own zero level? How much can the two offsets
differ? Both centers stay fixed during the two drawings.
Each possible explanation must obey both bounds.

![Conflicts by alignment bounds for 0.7, 0.8 and 0.9 µm mark spacings. At 0.8, a bound of 0.1 µm per center or 0.2 µm on their difference each suffices. At the other spacings shown the first bounds are 0.05 and 0.1 µm.](r418/mismatch.png)

## Reading the diagram

The two explanations can propose **different** shifts if
only the bounds are known. Start at the lower left of each
panel. To reach the shaded region with more conflicts,
**both** bounds have to exceed the values in the table.
At equality use the smaller count. Both numbers in a cell are in µm.

| Spacing in µm | 36 conflicts, each / difference | All 56, each / difference |
|---|---|---|
| 0.7 | 0.05 / 0.1 | 0.3 / 0.4 |
| 0.8 | 0.1 / 0.2 | Never |
| 0.9 | 0.05 / 0.1 | 0.2 / 0.2 |

The first 36 comparisons begin one step apart in the
difference of starting heights when both centers are
correctly placed. The other 20 begin two steps apart.
Three of the first 36 also fit both signed circulation
changes, all on Narrow. None of the other 20 do.

At 0.8 µm between marks, a bound of 0.1 µm on each center
already limits the difference to 0.2 µm. The second check
earns its place when the first bound is looser. For example,
allow 0.101 µm per center. Limiting their difference to
0.2 µm still suffices. At 0.201 µm the [two Narrow records](r418/REPLAY.md#narrow-at-the-boundary)
can give the same readings. Both start one step down on the
facing side and level on the far side. Both move up two
steps and down one. Both show 2 then 1 steps across the
facing gaps and 1 then 1 on the far side.

If the **same** two signed shifts must work in both
explanations, the gaps already resolve all conflicts through
0.8 µm spacing. At 0.9 µm spacing the first 36 require
more than 0.1 µm per center and more than 0.2 µm on the
difference. None of these counts measures a frequency.
The [exact conditions](r418/REPLAY.md#first-bounds) cover
the other mark spacings and the case without gap readings.

## What is hardest to do in water?

**Producing the flow.** Compare the gap, tilt, circulation
and core profiles across launches at matched ages. This
analysis keeps the release fixed. The [area still grows](RING_SENSITIVITY.md)
in the 9 mm example even though the partner slows spreading.

**Measuring the slowing.** Check how the local zero levels
are established and whether the two center offsets track one
another. Record the gaps on the same image as the outlines.
Check drift and independent redrawing separately. A common
translation can cancel out of the difference of starting
heights. A [small unequal shift](RING_UNEQUAL.md) can move
just one reference across a mark boundary.

This comparison uses five positions per outline and exact
mark spacing on each modeled map. It gives no physical
tolerance. Other displacements, actual outlines, calibration,
optics, noise, sampling, tracer response, timing, shared
errors and duration remain open. No additional velocity
error enters.

[Proof and reader](r418/REPLAY.md) · [All bounds](r418/bounds.csv) · [Counts](r418/groups.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
