# Does the reference start in the right place?

**Scientific R415 · Request R421 · Step 9 · 27 December 2026**

**Being on the same grid is insufficient.** Two reference
gaps of 1 µm each can tell us how far an outline moved if
the reference levels and the possible outline positions
start at the same offset. Even a tiny **known** difference
between those origins can take that information away.

On a 0.8 µm grid there is one striking exception. Shift the
reference by exactly **0.4 µm** and it works again. Either
side of that half step, all 56 movement conflicts return
until the next marked exception in the figure.

![At 0.8 µm spacing, saving both reference counts leaves 56 possible movement conflicts except at shifts 0, 0.2, 0.4 and 0.6 µm where the counts are 0, 30, 0 and 26. The signed circulation check leaves three between those shifts.](r415/origin.png)

## Why a reference can be misleading

On a single modeled image we trace the facing and far
outlines twice. Each drawing gives an estimate of how
much one vortex ring slows the spreading of the other.
Could the same movements come from either of these groups?

- In one group the estimates cannot both lie within 1%
  of any common slowing.
- In the other both are within 1% of the modeled slowing.

We know the map, the spacing and the four signed movements
in steps. The original alignment of the marks is hidden.
We also have three reference levels. Like the three possible
vertical outline positions, they are 1 µm apart. We save the
number of steps between them. Both the image and reference
stay fixed through the drawings.

### A difference of 0.001 µm

Consider two possible alignments for [one Narrow observation](r415/REPLAY.md#the-narrow-example).
Offsets repeat every 0.8 µm. Here the reference offset
always equals the outline offset plus 0.001 µm, wrapping
around at 0.8.

| Explanation | Outline offset (µm) | Outline gaps in steps | Reference offset (µm) | Saved reference gaps |
|---|---:|---|---:|---|
| Incompatible estimates | 0.7995 | 1 then 1 | 0.0005 | 1 then 1 |
| Accurate estimates | 0.5995 | 1 then 2 | 0.6005 | 1 then 1 |

In the first explanation the facing outline goes from bottom
to top. In the second it goes from center to top. Either
way it moves up two steps. The far outline moves down one.
Neither moves horizontally. The two signed circulation
changes can agree as well. **The saved reference gives the
same answer in both cases**, even though the gaps between
the possible outline positions differ.

## Why half a step works here

At 0.8 µm spacing, half the possible offsets give equal gaps.
The other half give unequal gaps. Shifting by exactly half
a step swaps the two sets, including the rounding ties.
So we can recover the answer by reversing it. A different
spacing changes those lengths.

For spacings strictly between ⅔ and 1 µm, saving both gaps
resolves every movement conflict at zero shift. The only
other shifts that accomplish that are 0.4 µm for 0.8 µm
spacing and 0.25 or 0.5 µm for 0.75 µm spacing. At 0.75 µm
the ordered gap counts tell us more than their equality.
At spacings up to ⅔ µm and at 1 µm, [movement counts alone](RING_HIDDEN.md)
suffice for the selected groups. Knowing the original
drawing also separates the selected misses from passes.

## What is hardest to do in water?

**Producing the flow.** The comparison keeps the releases
fixed. We still need to check gap, tilt, circulation and
core profiles together at the same age across launches.
[The core can change the sign of the response](RING_SENSITIVITY.md).

**Measuring the slowing.** Check where the reference starts
relative to the levels being measured. Save the original
alignment information too. A stationary reference can
still give the wrong gap pattern for the outlines. Test
reference drift and independent redraws separately.

This is a conditional result for five positions on each of
ten modeled maps at a 9 mm gap. It gives no experimental
failure rate or equipment tolerance. Establishing the
outline levels, real contour errors, common errors, noise,
optics, sampling, timing, tracer motion and other records
remain open. There is no added velocity error here.

[Exact conditions and reader](r415/REPLAY.md) · [All offset cases](r415/results.csv) · [Narrow examples](r415/narrow.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
