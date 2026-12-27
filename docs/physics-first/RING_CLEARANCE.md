# How close can two different movement readings come?

**Scientific R408 · Request R421 · Step 2 · 27 December 2026**

**A small change in the spacing of the image marks can take the
closest gap from 0.8660 to 0.0671 µm.** These are the closest pairs
whose signed circulation changes can also agree. Keeping more digits
of the final movement matters even when we save both image coordinates.

The question is how much a second vortex ring slows the spreading
of the first. Draw the facing and far outlines twice on the same
image and read how far they moved along the direction of flight.
In one pair of drawings the estimates of slowing cannot both be
within 1% of any common value. In another pair both pass the 1%
test against the modeled value. Could the movements look the same?

The [previous check](RING_COMPONENTS.md) found that at up to 1 µm
between marks, the answers always differ if we save the horizontal
and vertical coordinates first and project exactly. Now measure the
gap on each side and take the larger absolute difference. Both sides
must be close to make this number small.

![The closest gap for pairs approaches 0.0670 µm just above ½ µm between marks. Against a known original the corresponding gap approaches 0.4330 µm. In the Wide example the required horizontal and vertical offsets occupy adjacent intervals.](r408/clearance.png)

## Why the jump at half a micrometre?

The five positions are center and 1 µm left, right, down or up.
At exactly ½ µm between marks, a distance of 1 µm always gives
two steps on either axis. Any offset of the marks cancels when
we subtract positions. At 1 µm between marks one step gives the
same true distance.

Increase the spacing from 0.500 to **0.501 µm**. Now the right
position can be just one step from center. Up can be two steps
from center while down is one. On the Wide grid this lets two
arrows with different directions give nearly the same readings
along flight.

| Facing movement | Horizontal steps | Vertical steps | Along flight (µm) |
|---|---:|---:|---:|
| 13 → 17, right to down | −1 | −1 | −0.6844 |
| 23 → 12, up to right | +1 | −2 | −0.6173 |

On both far sides the arrow goes from down to right. Its reading
is +0.6844 µm. All three averaging widths on Wide allow these
comparisons, including the two signed circulation changes.
[Drawings, offsets and exact readings](r408/REPLAY.md#the-wide-pair)

One vertical step contributes √3 times as much to the reading as
one horizontal step. The extra vertical step nearly cancels the
two-step horizontal difference. This is the closest pair for any
spacing **strictly between ½ and 1 µm**. It needs different offsets
on the two axes. At 0.501 µm, for instance, the horizontal offset
can be 0.2495 µm and the vertical one 0.2515 µm. Each has only
0.002 µm of room. These ranges shrink to zero at ½ µm.

## What if the original outline is known?

Compare each drawing with the same known original. Look for a miss
and a pass that give similar readings. The circulation check now
leaves considerably more room between the groups.

| Closest gap in µm across ten maps | True movements or 1 µm steps | ¾ µm steps | Limit just above ½ µm |
|---|---:|---:|---:|
| Pairs, movements alone | 0.500000 | 0.100481 | 0.066987 |
| Pairs, also circulation | 0.866025 | 0.100481 | 0.066987 |
| Known original, movements alone | 0.366025 | 0.100481 | 0.066987 |
| Known original, also circulation | 0.866025 | 0.649519 | 0.433013 |

Each entry is the best comparison on any one map. Different entries
can use different drawings and offsets. **Every gap is strictly
larger than the exact limit in the last column**, even for arbitrarily
small spacing. [Proof and results for each map](r408/REPLAY.md#how-far-down-to-search)

## How many digits reach the final report?

Imagine that a report may give any value within a closed interval
around each signed movement. If both reports can vary by ±0.033 µm,
the two intervals on at least one side always stay apart. If each
can vary by ±0.034 µm, the example above allows a common report.
The midpoint between the two facing values works. This test lets
each reading vary separately. A single rule for rounding every
number could give a different answer.

## What is hardest to do in water?

**Producing the flow.** I would compare the gap, tilt, circulation
and core profiles of the two rings at a common age over several
launches. The [sensitivity to the initial cores](RING_SENSITIVITY.md)
is still the reason to do this first. Changing how we save the
drawing coordinates supplies no new evidence of repeatability.

**Measuring the slowing.** Follow the coordinates of a fixed pattern
in the filled tank through to the stored movements. Keep the raw
coordinates, the scale, the offsets and the full precision used
in projection. Compare the stored movements with what the final
report displays. The smallest gaps here depend on differences
between the horizontal and vertical offsets. A shared offset
check alone could miss them. Track reference drift separately,
then vary the outlines to see how redrawing affects the sampled
velocities.

These are five ideal positions per side on the same ten maps with
no reference drift and no new velocity error. The intervals give
no camera specification, launch tolerance or failure rate.

[All gaps](r408/summary.csv) · [Look up an increment](r408/REPLAY.md#look-up-an-increment) · [Calculations and replay](r408/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
