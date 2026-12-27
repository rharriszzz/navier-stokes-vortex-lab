# Which reference gaps should we save?

**Scientific R422 · Request R423 · 27 December 2026**

**Keep the lower count on the facing side and the upper count on
the far side.** These two numbers do the job of four on the ten
maps at a 9 mm ring gap, through the same limit on the center shift.
If we also have **both signed changes in circulation**, just the
lower count on the facing side suffices.

This works at **0.8 µm per step with up to 0.2 µm of common center
shift**. Keep both starting heights, the four signed movements and
which way the centers shifted. The two sets of local levels can
differ in alignment by as much as half a step.

## What are we counting?

Trace the facing and far outlines twice on one velocity map. Each
drawing estimates how much the partner ring slows the initial
spreading. A conflict means the same record could come from two
estimates within 1% of the modeled slowing, or from two estimates
that cannot both be within 1% of **any** one slowing.

Each outline has a center reference. Count the image steps in the
1 µm interval below it and in the 1 µm interval above it. Rounding
can make those equally long intervals occupy different numbers of
steps. Decide what to save on each side **before** seeing the marks
or learning the direction of the shift.

![Two columns of reference marks show the lower facing gap and upper far gap. Of 25 choices, four preserve separation with positions alone, ten with both signed changes in circulation. The boxed minima use two counts and one count.](r422/gaps.png)

## Why these two?

A small displacement can take just one center across a rounding
tie. That changes a starting height by one step while leaving the
movement unchanged. The direction tells us which gap can expose
the change.

- **Centers above their local zeros.** The lower gap on the
  facing side can distinguish one step from two. Without that
  count, 20 comparisons can still match.
- **Centers below their local zeros.** The upper gap on the far
  side plays the same role for 16 other comparisons.

These counts assume unknown horizontal alignment and positive
allowances for both the common center shift and the difference in
local alignment. Knowing the horizontal alignment reduces the two
counts to 10 and 6. The same two gap readings still matter.

**Saving just “equal” or “unequal” on both sides leaves all 36
conflicts possible.** In [one Narrow example](r422/REPLAY.md#narrow-example)
the facing gaps read **1 then 2** in one explanation and **2 then 1**
in the other. Both say “unequal.” Both also agree on the two signed
circulation changes. The lower count separates them.

Among the 25 fixed choices, the four that work with position alone
all include the lower facing count and upper far count. Either side
can also keep its other count. Only three comparisons survive the
circulation test as well, all on Narrow and all in the first group.
Any of the ten choices containing the lower facing count handles
those. This counts **answers saved**. Measuring equality still
involves both gaps, even if the answer occupies one bit.

## Where does the distinction fail?

For spacing δ strictly between ⅔ and 1 µm, the center shift limit
is **1 µm minus δ**, including equality. The following counts use
0.8 µm spacing, a hidden horizontal alignment and a reported center
direction. Only the direction of the center shift is known. The
difference in local alignment can have either sign.

| Center shift bound | Alignment difference bound | Two chosen counts | All four counts | Also require circulation, either choice |
|---:|---:|---:|---:|---:|
| 0.200 µm | 0.400 µm | 0 | 0 | 0 |
| 0.201 µm | 0.001 µm | 46 | 36 | 3 |
| 0.201 µm | 0.201 µm | 66 | 36 | 3 |

The extra readings can help **above** the limit. Even all four
leave the [three Narrow matches](r422/circulation.csv) possible
as soon as the center allowance exceeds 0.200 µm and any positive
difference in alignment is allowed. The [exact conditions](r422/REPLAY.md#exact-conditions)
cover all spacings, zero allowances and individually specified
directions. The counts describe possibilities on the retained maps.

## What is hardest to do in water?

**Producing the flow.** Compare gap, tilt, circulation and core
profiles at the same age across repeated launches. This calculation
does not change the release. At 9 mm the partner can
[slow spreading while area still grows](RING_SENSITIVITY.md).

**Measuring the slowing.** I would keep the unrounded positions
where available. For these rounded records the choice of gap matters
more than the number of answers. Check the displacement of a reference
pattern through the filled tank, especially near a rounding tie.
Can calibration tell whether the centers moved up or down? A sign
we cannot resolve must stay unknown. A measured zero has a different
meaning. Check reference drift and independent redrawing separately.

Five positions per outline, one stationary grid per explanation and
the retained numerical allowances give no experimental accuracy,
failure rate or equipment tolerance. Actual contours, shared errors,
noise, optics, tracer response, timing and duration remain open.

[Proof and reader](r422/REPLAY.md) · [All choices](r422/choices.csv) · [Counts and disjoint sets](r422/groups.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
