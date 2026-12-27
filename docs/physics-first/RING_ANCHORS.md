# What did two saved steps mean?

**Scientific R412 · Request R421 · Step 6 · 27 December 2026**

**Check whether two equal reference distances still occupy
equal numbers of steps after saving the image.** With the
spacing known, that one answer tells us whether a vertical
move covered 2 µm in this five-position model. Checking just
the lower gap or just the upper gap can leave two possibilities.

We are measuring how much one vortex ring slows the spreading of
another. Trace the facing and far sides twice on the same image.
A change between drawings can alter the estimate. The vertical
coordinate of either outline in these tests can be −1, 0 or
+1 µm. Read both movements in steps and take the larger absolute
vertical count. Does it represent a full move from one extreme
to the other?

![With 0.8 µm spacing a true 2 µm move and a true 1 µm move can take two steps on different grids. When both records use one grid, their maximum step counts differ.](r412/anchors.png)

## Read the reference on the same grid

In the diagram, the open circles show the three true levels.
The filled circles show where they land on the grid. The left
grid saves a 2 µm move as two steps. The right grid saves a
1 µm move as two steps. Both recorded lengths are **1.6 µm**.
The lower reference distance takes one step in both examples.
So measuring it alone would miss the difference.

The [midpoint test](RING_VERTICAL.md) showed that spacing up to
⅔ µm preserves the distinction. At exactly 1 µm it also works.
In between, the two adjacent gaps can cover one step each, or
one step and two steps in either order.

- **Equal gaps.** The whole span takes two steps. A count of
  two means the outline moved 2 µm.
- **Unequal gaps.** The whole span takes three steps. A count
  of two means a 1 µm move in the wider saved gap.

The same reference must pass through the same grid at the same
offset as the positions under study. We can test this condition
using the existing three modeled levels. Whether an observer
could establish it in water is open.

## What can we tell without that check?

Keep **yes, no and uncertain** as different answers to the 2 µm
question. Also save the direction of each horizontal and vertical
change, including no change. Within one map on one grid, the
result separates every tested pair of incompatible estimates
from every pair with two accurate estimates.

In the first group the estimates cannot both be within 1% of
any common slowing. In the second, both are within 1% of the
model value. Only [66 comparisons agree on directions](RING_ARROWS.md).
In all 66 the incompatible pair contains a full move and the
accurate pair does not. When the grid has equal gaps of one
step, the two answers are uncertain and no. With unequal gaps
of one and two steps, they are yes and either uncertain or no.

**A single record can still be ambiguous.** At the top of the
diagram, the incompatible record from the left and the accurate
record from the right share the same signs and maximum count.
Looking at one record in isolation, we may not know which grid
produced it. The table at the bottom puts the two records on
one grid at a time.

The first two columns below count **records** whose distance can
be uncertain at some offset. The last two count **opposite-group
comparisons** that can agree on one grid when we force a binary
answer. Each row uses all ten maps. Comparisons never cross maps.

| Reference supplied | Uncertain of 146 incompatible | Uncertain of 1,023 accurate | Matches if uncertain means no | Matches if uncertain means yes |
|---|---:|---:|---:|---:|
| None | 146 | 818 | 66 | 66 |
| Lower gap | 136 | 530 | 66 | 56 |
| Upper gap | 136 | 522 | 66 | 56 |
| Gaps equal or unequal | 0 | 0 | 0 | 0 |
| Full span | 0 | 0 | 0 | 0 |

Three matches in each nonzero comparison column also allow both
signed circulation changes to agree. All three come from Narrow,
one at each averaging width. If the original is known, neither
side can move 2 µm from center and the directions alone already
separate the groups.

## What is hardest to do in water?

**Producing the flow.** I would still check how well gap, tilt,
circulation and core profiles repeat at a common age. Even
the [sign of the area change](RING_SENSITIVITY.md) can depend
on the starting conditions. This test holds them fixed.

**Measuring the slowing.** Keep the coordinates and both reference
gaps. A report of “uncertain” can carry useful information.
A large move alone would make a poor warning because **85 pairs
of accurate estimates also contain a 2 µm move**. Check reference
drift separately before comparing independent drawings on the
same image.

This is a conditional comparison of five positions, ten maps
and selected groups. No registration change or extra velocity
error enters it. Other pairs, common errors, real contours,
alignment of a reference, timing, optics, noise, sampling and
tracer motion remain unresolved. No equipment tolerance or
experimental failure rate follows.

[Interpret a saved count](r412/REPLAY.md#read-one-count-or-compare-records) · [Exact ranges and controls](r412/REPLAY.md) · [All readings](r412/readings.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
