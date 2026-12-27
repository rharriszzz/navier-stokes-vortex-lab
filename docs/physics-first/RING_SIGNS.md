# Would knowing the direction of each offset help?

**Scientific R421 · Request R422 · 27 December 2026**

**Yes, if we also save the reference gaps.** At 0.8 µm per
image step, save both starting heights and the number of steps
below and above each center. If we know which way the two
centers were displaced together, a displacement bound of
**0.2 µm or less** separates all the pairs tested here. The
difference in local mark alignment can still be unknown by
as much as half a step.

**Without those gaps, even both directions can leave 36
possible conflicts** at arbitrarily small positive allowances.
Three of them also agree on both signed changes in circulation
on the Narrow maps.

## Which records could we confuse?

Draw the facing and far outlines twice on one velocity map.
Each drawing gives an estimate of how much the other vortex
ring slows the initial spreading. A conflict means we can get
the same record from two accurate estimates and from two that
cannot both be within 1% of any one slowing. These are comparisons
on the same [ten maps at a 9 mm gap](RING_VELOCITY.md).

Always keep the signed horizontal and vertical movement of
each outline. Measure its starting height in steps relative
to its local center mark. We can save both heights or only
their difference. Each reference also has two 1 µm gaps,
one below the center and one above. Rounding can give different
step counts for the two equal lengths.

Suppose calibration tells us which way the centers moved
relative to their local zeros, or which way the two sets
of local levels differ in alignment on the same grid.
Each answer can be negative, zero or positive. A sign
says nothing about the magnitude. These answers stay fixed
through redrawing.

![At 0.8 µm spacing with all four gaps, allowing 0.15 µm for each offset leaves 36 conflicts with neither sign, 20 with both signs and only the starting difference, and zero with both signs and both heights.](r421/signs.png)

At the dots, two starting counts of **(1, 1)** and **(0, 0)**
would both give a difference of zero. This is [how one of the
20 matches works](r421/REPLAY.md#why-save-both-heights).
Saving the counts individually rules out that explanation.
Knowing the horizontal alignment also removes these 20.

## Which direction matters more?

At **0.8 µm** spacing, keep all four gaps and allow **0.15 µm**
for each offset. Count a comparison once if any common set of
reported answers permits a match. The horizontal alignment is
unknown.

| Calibration information | Starting difference | Both heights |
|---|---:|---:|
| Neither direction | 36 | 36 |
| Center direction | 20 | **0** |
| Alignment direction | 20 | 20 |
| Both directions | 20 | **0** |

Here the center direction alone suffices with both heights.
The alignment direction adds protection when the center bound
is larger. With both directions and both heights recorded, the
following rules cover **all** spacings strictly between ⅔ and
1 µm. Let **w** be 1 µm minus the spacing. Call the center
bound **ρ** and the alignment bound **ν**. Both are positive
and at most half a step. Add each row whose condition holds.

| Additional possible conflicts | Condition with all four gaps saved |
|---:|---|
| 20 | ρ > w and horizontal alignment unknown |
| 16 | ρ > w and ν > w |
| 30 | ρ > 2w and ν > 2w |

Only the group of 16 contains the three matches that also fit
circulation. At 0.8 µm spacing and **0.201 µm on both bounds**,
[the Narrow records can agree](r421/REPLAY.md#narrow-example)
even when both offsets have the same reported directions.
At **0.200 µm** on either bound those three matches disappear.

If either bound is zero, or a reported offset is exactly zero,
the starting difference suffices with the four movements.
Through ⅔ µm spacing, at 1 µm or against an identified original,
the movements alone separate the groups. Counts describe
individual possibilities. Some reuse the same drawings.

## What is hardest to do in water?

**Producing the flow.** Check whether the gap, tilt, circulation
and core profiles repeat at the same age after launch. This
calculation changes no flow. At 9 mm, the partner can
[slow spreading while area still grows](RING_SENSITIVITY.md).

**Measuring the slowing.** Keep both starting heights and the
four reference gap counts. Check whether calibration can tell
which way the center marks are displaced, including when
the answer is indistinguishable from zero. An uncertain sign
must stay uncertain. Check mark alignment, drift and independent
redrawing separately.

These limits concern five positions per outline, a fixed grid
and the retained numerical allowances. They give no equipment
tolerance or failure probability. Real contours, noise, optics,
tracer response, timing and duration remain open.

[Exact rules and reader](r421/REPLAY.md) · [Counts and certificates](r421/groups.csv) · [Examples](r421/examples.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
