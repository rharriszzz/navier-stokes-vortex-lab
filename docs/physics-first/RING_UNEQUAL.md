# What if the two reference centers are misaligned?

**Scientific R417 · Request R421 · Step 11 · 27 December 2026**

**A tiny difference between the two reference shifts can
restore 36 conflicts**, including all three that also fit
the signed circulation changes. This happens even when both
starting heights are saved separately. Recording two reference
gaps on **each side** can prevent those conflicts.

At 0.8 µm between marks the gap counts resolve all conflicts
if the two explanations must use the same pair of shifts.
If we know only a bound and the two explanations can propose
different shifts, the first conflicts appear **just above
0.1 µm per reference**. The bound itself still works.

## Two different meanings of a fixed reference

We trace the facing and far outlines twice on one modeled
velocity map. The drawings estimate how much the partner
ring slows the spreading. Could the same recorded positions
and movements come from either two accurate estimates or
two estimates that cannot both lie within 1% of any common
slowing?

On each side, count the steps from a reference center to
the outline in the first drawing. Then record how far and
in which direction each side moves horizontally and vertically.
[The starting height difference](RING_BASELINE.md) cancels
a common offset when the centers on the two sides are shifted
by the same amount from their respective zero levels.

Here the facing and far reference centers can have **different**
shifts. Both remain stationary during redrawing. If we know
the two shifts, only explanations using that same pair need
to be compared. If we only know a bound on each, a single
report might fit two different pairs of shifts.

![Minimum shift bounds with reference gaps included. One-step conflicts on the left include the signed cases. Two-step conflicts on the right require different possible pairs of reference shifts and disappear at exactly 0.8 µm spacing.](r417/unequal.png)

## How the gaps help

With **0.8 µm** between marks, consider the [Narrow example](r417/REPLAY.md#three-narrow-checks).
Allow each reference center to be off by 0.001 µm. One
pair of shifts gives both explanations the same two starting
heights, one step below the center on the facing side and
level with it on the far side. One explanation has two
accurate estimates. The other has incompatible estimates.
The facing side moves up two steps and the far side down
one in both. Neither moves horizontally.

Now read two adjacent reference gaps of 1 µm on each side.
Each gap occupies a whole number of steps after rounding.

| Possible explanation | Facing gaps in steps | Far gaps in steps |
|---|---|---|
| Incompatible estimates | 1 then 1 | 1 then 1 |
| Accurate estimates | 2 then 1 | 1 then 2 |

Those observations tell the two explanations apart. But
with different possible shift pairs and a bound of 0.101 µm,
the same two records can agree even on the gaps. Both then
give 2 followed by 1 on the facing side and 1 followed by 1
on the far side.

## Which differences can disappear?

Before the two centers are displaced, 36 candidate comparisons
differ by one step in the starting height difference. Another
20 differ by two. The comparisons use one map at a time and
keep all four movements. These are alternative explanations
for one observation. We make no assumption that the errors
occur together or that any shift is more likely than another.

With a common pair of shifts only the one-step differences
can disappear. Reading the gaps rules this out for mark
spacings up through **0.8 µm**. At 0.9 µm spacing the first
match needs a bound above 0.1 µm.

If we know only a bound and allow the explanations to propose
different pairs of shifts, the gaps still help. At 0.9 µm
spacing we first encounter the 36 conflicts above **0.05 µm**
and the other 20 above **0.2 µm**. Only three of the 56
can also fit both signed circulation changes. Those three
are on Narrow and belong to the one-step group.

Keeping **both** starting counts gives the same first bounds
as keeping just their difference in these tests. At or below
⅔ µm spacing, at exactly 1 µm or with the original drawing
identified, the [earlier separation](RING_HIDDEN.md) holds
without these extra readings.

## What is hardest to do in water?

**Producing the flow.** Compare gap, tilt, circulation and core
profiles across launches at the same age. The comparison
leaves the releases unchanged. Small [changes in the starting
core](RING_SENSITIVITY.md) can reverse the initial response.

**Measuring the slowing.** Record how the two reference
centers are located relative to their own zero levels. If we
can establish those levels, keep the two gap readings on
each side. Check separately for drift and compare independent
redraws of the same image. Stability through the redraw is
only one of these checks.

The bounds apply to the five-position test on ten modeled
maps at a 9 mm gap. They give no equipment tolerance or
failure rate. Real contours, shared errors, other drawings,
optics, noise, sampling, timing and tracer response remain
open. No extra velocity error was included.

[Proof, counts and reader](r417/REPLAY.md) · [Narrow records](r417/narrow.csv) · [Conflict sets](r417/groups.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
