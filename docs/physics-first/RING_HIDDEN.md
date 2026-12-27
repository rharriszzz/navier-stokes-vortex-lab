# What if the grid offset went unrecorded?

**Scientific R413 · Request R421 · Step 7 · 27 December 2026**

**Even all four signed movement counts can leave two explanations
for one record.** With 0.8 µm between marks, the record can say
“up two steps on the facing side, down one on the far side,
no horizontal change.” That fits both an incompatible pair
of estimates and a pair of accurate estimates on Narrow.
Both signed circulation changes can agree too.

The two explanations require different alignments of the marks.
Each uses one fixed grid throughout. No reference moves between
drawings.

## One observation, two explanations

We want to measure how much one vortex ring slows the spreading
of another. A record compares two drawings of the facing and far
outlines on the **same image**. Each drawing gives an estimate
of the slowing. In the incompatible group, the estimates cannot
both be within 1% of any common slowing. In the accurate group,
both are within 1% of the value in the model.

Suppose we know the map and mark spacing. We received the
movement counts, but the starting offsets of the marks went
unrecorded. Could either group have produced the observation?

![On the Narrow point map, six pairs of explanations share three accurate records. One match survives the circulation check. With a different vertical offset, two steps can give the same movement for a true change of one or two micrometres.](r413/hidden.png)

Take the marked levels in the [previous diagram](RING_ANCHORS.md).
The vertical levels are bottom, center and top, 1 µm apart.

- **15 → 23.** At zero offset, each adjacent gap occupies one
  step. Bottom to top takes two steps up. Center to bottom takes
  one step down.
- **0 → 23.** At offset 0.5 µm, the upper gap takes two steps.
  Center to top now takes two steps up. Center to bottom still
  takes one step down.

Both explain the same record. A warning given only that information
would have to give the same answer. **Knowing the vertical offset
rules out one explanation.** The [common-grid result](RING_COMPONENTS.md)
still holds. If both records have to use one grid, the facing
move from bottom to top always takes more steps than the move
from center to top.

## How many conflicts remain?

Each conflict compares an incompatible and an accurate record on
one map. Keep all four directions. Count each comparison only once,
however many alignments work. These counts hold at every spacing
**strictly between ⅔ and 1 µm**. They fall to zero at both ends
and at all smaller positive spacings.

| Movement information retained | Conflicts | Disjoint conflicts | Also require circulation | Also require circulation and upper gap |
|---|---:|---:|---:|---:|
| Larger vertical count | 66 | 30 | 3 | 3 |
| Both vertical counts | 56 | 30 | 3 | 0 |
| All four counts | 56 | 30 | 3 | 0 |

Disjoint means no record is used twice. On the Narrow point map,
each of the six links in the diagram touches one of just three
accurate records. No more than three can be disjoint. The three
solid links show that three are possible. The same maximum holds
on each of ten maps. These counts describe alternative explanations.
They do not predict how often errors occur or assume that all
conflicts can coexist on one grid.

**Which gap we record matters.** With all four counts, knowing
the lower reference gap leaves 30 conflicts, including all three
with circulation. Knowing the upper gap leaves 26 but removes
all three with circulation. Keeping just whether the two gaps
occupy equal numbers of steps resolves every conflict here,
even without circulation.

Saving exact projections of the two movements along flight gives
the same conflicts as all four counts. The [previous distinction
between projecting and rounding](RING_COMPONENTS.md) remains
important. This result assumes exact projection after saving the
positions. If the original is identified, the four directions
already separate the groups.

## What is hardest to do in water?

**Producing the flow.** Compare gap, tilt, circulation and core
profiles across launches at the same age. A [change in the
starting core](RING_SENSITIVITY.md) can change whether the core
shrinks. The recording comparison held every release fixed.

**Measuring the slowing.** I would keep the alignment and the
two reference gaps with the image. Separately check for drift
by tracking a fixed reference during repeated readings, then
compare independent drawings. Even perfect stability does not
recover an alignment that was never saved.

The three reference levels must follow the same grid as the
drawings. Establishing that in water is open. The calculation
uses five positions on each side, selected groups and no added
velocity error. Other pairs, common errors, shape, calibration,
optics, noise, sampling, timing and tracer motion remain unresolved.
No equipment tolerance or failure rate follows.

[Exact offset ranges and reader](r413/REPLAY.md) · [Conflict list](r413/conflicts.csv) · [Counts and certificates](r413/summary.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
