# How much does a calibration interval tell us?

**Scientific R423 · Request R424 · 27 December 2026**

**Keep both endpoints.** With a 0.8 µm grid, a shift anywhere from
0 to 0.2 µm gives **zero conflicts** if we save the lower facing
count and the upper far count. The same holds from −0.2 to 0 µm.
Yet even a very narrow interval from −0.001 to +0.001 µm leaves
**36 possible conflicts**, including **three** that also agree on
both signed changes in circulation. Saving all four counts still
leaves those three.

The comparison uses ten modeled velocity maps at a 9 mm ring gap.
It assumes a stationary grid and allows a small difference between
the two local vertical alignments. The numbers describe possible
matches on these maps. They give no camera accuracy or failure rate.

## What can look the same?

Trace both rings twice on one map. Each drawing estimates how much
the partner ring slows the initial spreading. An accurate pair gives
two estimates within 1% of the modeled slowing. An incompatible pair
cannot put both estimates within 1% of **any** one slowing, even
with the retained numerical allowances. A conflict means these two
kinds of pair could leave the same record.

Record both starting heights and the four signed movements. A
reference on each side has two [1 µm gaps](RING_GAPS.md), one
below its center and one above. Count the image steps in the
gaps we choose to save. The two centers sit at −s relative to their
local zeros. Calibration gives one closed interval for s. The two
explanations may use different values inside it.

![Six equal widths at 0.8 µm spacing. Touching zero leaves no conflicts. Crossing zero leaves 36 position conflicts and three with circulation. An exact shift of −0.3 µm still leaves three with circulation.](r423/intervals.png)

## Why touching zero is different from crossing it

Suppose the allowed difference in vertical alignment is 0.001 µm.
On [Narrow](r423/REPLAY.md#narrow-examples), let the incompatible
pair use s = +0.0005 µm and the accurate pair use s = −0.0005 µm.
Rounding moves one reference across a tie. Both pairs now give
the same starting heights (−1, 0), movements (0, 2, 0, −2) and
gap counts (2, 1) on each side. They can even give the same signed
circulation changes.

Both explanations fit [−0.001, 0.001]. Moving the interval to
[0, 0.002] or [−0.002, 0] rules out every such match with the
two chosen counts. A shift of zero remains possible in either
case. Neither interval reports a strict direction.

The [construction](r423/REPLAY.md#why-four-counts-can-still-agree)
works across zero for **arbitrarily small positive** allowances
on either side and any positive allowance for the difference in
alignment. If the two vertical phases coincide exactly, the
movements and starting heights already distinguish the groups.

## Which intervals give zero conflicts?

For spacing δ strictly between ⅔ and 1 µm, write **w = 1 µm − δ**.
With either known or hidden horizontal alignment, the following
rules apply across the ten maps whenever the allowed difference
in vertical alignment is positive. The entire reported interval
must fit inside **one** listed range. All endpoints count.

| Saved gap counts | Positions alone | Also require both signed changes in circulation |
|---|---|---|
| None | Only [0, 0] | [0, w] |
| Lower facing | [−w, 0] | [−w, 0] or [0, w] |
| Lower facing and upper far | [−w, 0] or [0, w] | [−w, 0] or [0, w] |
| All four | Either central range, sometimes extra ranges farther out | Either central range and extra ranges farther out |

The [exact four-count ranges](r423/REPLAY.md#intervals-with-no-conflicts)
depend on the spacing. Even with all four counts, **w is the
greatest possible width** of a range that leaves no conflicts.
For every positive width up to w, there is both a range that
works and one that fails. At finer spacings through ⅔ µm and at
exactly 1 µm the movements alone distinguish the groups.

**Even an exact shift can leave a conflict.** At 0.8 µm spacing
with all four counts, s = −0.3 µm leaves 20 position conflicts,
including all three Narrow matches. At +0.3 µm there are 16 and
none respectively. Exactly −0.4 and +0.4 µm each leave zero.
Allowing just 0.001 µm back toward the interior brings back the
20 or 16. These counts use hidden horizontal alignment.

At this spacing the two exact half steps are the only extra
possibilities for separation using positions alone. When both
signed circulation changes must agree, any interval contained
in [0.2, 0.4] µm also gives zero conflicts. An interval crossing
0.2 µm, such as [0.199, 0.201], still admits all three Narrow
matches.

[Try an interval in the reader](r423/REPLAY.md#reader) to see
the ranges, counts, disjoint matches and example records for
a particular spacing or map.

## What is hardest to do in water?

**Producing the flow.** Can repeated launches reproduce the gap,
tilt, circulation and core profiles at the same age? At 9 mm the
partner can [slow spreading while the area still grows](RING_SENSITIVITY.md).
The calibration comparison leaves that release question open.

**Measuring the slowing.** Keep the raw positions and both
calibration endpoints. Try recovering known displacements of a
reference pattern through the filled tank, including displacements
on both sides of zero and the rounding boundaries. Check how the
relative alignment of the two views is measured. Check reference
drift and independent redrawing separately. Knowing the horizontal
alignment reduces the 36 conflicts above to 16, but all three
Narrow matches remain.

These tests use five positions per outline on retained maps. Real
contours, shared errors, noise, optics, tracer response, timing
and signal duration remain open. The lengths here set no equipment
tolerance.

[Proof and reader](r423/REPLAY.md) · [Examples](r423/examples.csv) · [Counts and disjoint sets](r423/groups.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
