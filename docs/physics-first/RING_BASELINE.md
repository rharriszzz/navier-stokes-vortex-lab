# Keep the difference in starting heights

**Scientific R416 · Request R421 · Step 10 · 27 December 2026**

**One additional signed count separates all 56 movement
conflicts on the ten modeled maps.** In the first drawing,
measure the height of each outline in steps from its own
center reference mark. Subtract the far count from the
facing count. Keep that difference with the four signed
movements between drawings.

There is an important condition. The two reference centers
must have the same offset from their respective zero levels,
and both sides must use the same alignment of marks in
those local coordinates.

## What the movement counts leave out

We trace the facing and far outlines on one velocity map
twice. Each drawing gives an estimate of how much the
partner vortex ring slows the spreading. Could the same
movements come from two accurate estimates, or from two
estimates that cannot both be within 1% of any common
slowing?

![Two drawings on Narrow. In either explanation the facing outline moves from −1 to 1. The far outline moves from 0 to −1 or from −1 to −2. Starting differences of −1 and 0 tell the explanations apart.](r416/baseline.png)

In this Narrow example, the facing outline starts one
step below its reference and moves up two steps. The far
outline moves down one. Neither moves horizontally. Both
signed circulation changes can agree as well. Even the
[reference gaps](RING_ORIGIN.md) each take one step in
both explanations.

The far starting heights differ. One is level with its
reference, the other is one step below. That leaves **−1
versus 0** for the facing count minus the far count. A
common shift that moves both center marks by one step
adds the same amount to both readings. It cancels from
their difference.

## How much does the extra count tell us?

With the image spacing known and both grid offsets hidden,
all 56 possible movement conflicts occur strictly between
⅔ and 1 µm per step. These comparisons use one map at a
time. In 36 the starting differences are one step apart.
In 20 they are two steps apart. Reversing both drawings
gives the same separation because their movements agree.

Here is what survives at **0.8 µm per step** if both
explanations must use a common shift of magnitude at most
0.2 µm. Each number counts possible conflicts across the ten
maps. A conflict is counted only once, even when many shifts
work. The last column also imposes the circulation check.

| Starting counts retained | No gap counts | Both gaps | Both gaps and circulation |
|---|---:|---:|---:|
| Neither | 56 | 56 | 3 |
| Facing | 46 | 16 | 0 |
| Far | 46 | 20 | 3 |
| Both | 0 | 0 | 0 |
| Facing minus far | 0 | 0 | 0 |

Knowing the starting height on just the facing side looks
promising in the last column. But the three Narrow conflicts
return as soon as the bound exceeds 0.2 µm. If the explanations
can instead propose different shifts, even a tiny positive
bound admits them. The difference works throughout, including
when those shifts differ. Within each explanation the two
local references must still shift together.

[At spacings up to ⅔ µm and at 1 µm](RING_HIDDEN.md) movements
alone already distinguish the selected groups. With an identified
original, directions suffice for the selected misses and
accurate redraws.

## What is hardest to do in water?

**Producing the flow.** The releases were unchanged. Check
gap, tilt, circulation and core profiles at matched ages across
launches. Even the [initial sign of the area change](RING_SENSITIVITY.md)
can depend on the starting core.

**Measuring the slowing.** Keep the starting positions and
the reference marks. Check the baseline between sides,
then check for drift during repeated readings and compare
independent drawings. The two zero levels need a common
calibration. A raw height difference in the camera image
could include an unknown difference between those levels.

This test concerns five positions per side and selected records
at a 9 mm gap, with no added velocity error. Common errors,
other drawings, contours, optics, noise, sampling, tracer
response, timing and a real two-sided calibration remain
open. It gives no equipment tolerance or experimental error rate.

[Exact conditions and reader](r416/REPLAY.md) · [Six movement patterns](r416/geometry.csv) · [All results](r416/results.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
