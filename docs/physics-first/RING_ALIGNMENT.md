# How precisely do we need the alignment?

**Scientific R414 · Request R421 · Step 8 · 27 December 2026**

**A very small uncertainty can matter if the reported alignment
falls at a rounding boundary.** On a grid with 0.8 µm between
marks, consider the three Narrow conflicts that survive a
circulation check. At a reported vertical offset of 0.6 µm,
any positive uncertainty admits all three. At zero offset,
uncertainty below 0.2 µm rules them all out.

## What the observer knows

Draw the facing and far outlines of a vortex ring twice on
one velocity map. Each drawing gives an estimate of how much
the partner ring slows the spreading. In one group the two
estimates cannot both lie within 1% of any common slowing.
In the other both meet the 1% goal for the modeled slowing.

We know the map and how many image marks each outline moved,
horizontally and vertically, including direction. The vertical
alignment of the marks comes with a stated uncertainty.
Could a record from each group still give us the **same**
observation? Where available, we can also check the two
signed changes in circulation.

![With spacing 0.8 µm and alignment uncertainty 0.05 µm, movement conflicts occur for reported offsets just above 0.15 through 0.25 and just above 0.55 through 0.65 µm. The circulation check leaves three conflicts in the second range.](r414/alignment.png)

Each possible explanation has **one fixed grid** for both
drawings. The observer knows that grid only to within the
reported uncertainty. Offsets repeat after one mark spacing,
so 0.6 µm is only 0.2 µm from zero on this grid.

## Why a tiny uncertainty can matter

Use the [Narrow example](RING_HIDDEN.md). Three possible
vertical positions are 1 µm apart. Each goes to the nearest
mark, with ties going up. We do not supply the gap sizes to
the observer.

- At offset **0.6005 µm**, the two gaps occupy one step each.
  The facing outline can move from bottom to top in two steps.
- At offset **0.5995 µm**, the upper gap occupies two steps.
  Moving from center to top now gives the same count.

In both cases the far outline goes down one step, and neither
moves horizontally. Both explanations fit a report of 0.6 µm
with uncertainty 0.001 µm. They also allow the same signed
circulation changes on each of the three Narrow maps. At
exactly 0.6 µm, only the second gap pattern is possible.
Any interval reaching to its right also admits the first.

At a report of zero with uncertainty **exactly 0.2 µm**,
offsets 0 and 0.6 suffice. There are 30 conflicts from movements
alone. As soon as the uncertainty exceeds 0.2 µm the count
rises to 56. Only three survive the circulation check in
either case.

## What holds across spacings?

For every spacing strictly between ⅔ and 1 µm, **only exact
alignment guarantees separation for every vertical report**
when we have the four signed movements alone. Adding the
circulation check still leaves this issue on Narrow.
Knowing the horizontal offset removes 20 of the 56 possible
conflicts, including none of those three.

At spacings up to ⅔ µm and at 1 µm, even [unreported
alignment](RING_HIDDEN.md) suffices for the selected groups.
Identifying the original drawing also changes the question.
In that comparison, the directions alone separate all
selected misses from accurate redraws at every spacing here.

## What is hardest to do in water?

**Producing the flow.** Repeated launches need to give the
right gap, tilt, circulation and core profiles together at
the same age. A [small change in the core](RING_SENSITIVITY.md)
can reverse initial shrinkage. This test held the flow fixed.

**Measuring the slowing.** Keep both the alignment and its
uncertainty with the image. Check whether the allowed range
crosses a relevant rounding boundary. Saving [both marked
reference gaps](RING_ANCHORS.md) could give a separate check
if the reference uses the same alignment. Check for drift
over time and compare independent drawings separately.

These are individual possibilities on ten modeled maps at a
9 mm gap. They use five positions per side, specified numerical
allowances and no added velocity error. Neither a failure rate
nor an equipment tolerance follows. Other pairs, shared errors,
noise, refraction, sampling, tracer response, timing and
establishing a common reference in water remain open.

[Exact bounds and reader](r414/REPLAY.md) · [Narrow examples](r414/narrow.csv) · [Counts and certificates](r414/states.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
