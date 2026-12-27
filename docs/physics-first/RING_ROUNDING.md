# Can one ruler hide a difference of a micrometre?

**Scientific R406 · Request R420 · 26 December 2026**

**A ruler marked every ½ µm cannot hide it.** On the ten modeled
velocity maps, no two pairs from opposite groups can give the same
two movements at that increment, wherever the marks fall. The
first possible match comes **just above (1 + √3)/4 µm**, about
0.683013 µm. The exact limit itself fails. When the two signed
circulation changes must also agree, just one comparison approaches
that limit, at all three widths on the Wide grid.

We want to measure how much one vortex ring slows the spreading
of another. Trace the outline facing the other ring and the one on
the far side. Draw both again on the **same image**. The movements
are differences between drawings along the direction of flight.
No time has passed in the water.

In one pair the two estimates of slowing cannot both be within 1%
of any common value. In the other both estimates are within 1% of
the modeled slowing. If the same four changes can come from either
pair, a warning based on those changes alone can miss the difference.

![On Wide, rounding positions at 0.50 µm with zero offset gives facing movements of −1.50 and −0.50 µm. With marks every 0.75 µm and a 0.20 µm offset, both movements are −0.75 µm. The shaded region shows which offsets work between 0.5 and 1 µm.](r406/rounding.png)

## What changes when all the marks belong to one ruler?

[Earlier](RING_FRONTIER.md), we allowed an error up to ¼ µm either
way for each saved coordinate. We could record right ¼ µm low and
both down and up ¼ µm high. Now one increment and one offset apply
to every displacement on both sides of the map. Each position goes
to its nearest mark. An exact tie goes to the higher mark. The
reference stays still.

On Wide, compare **13 → 17** with **23 → 12**. Both far outlines
go from down to right. On the facing side, one goes from right
to down and the other from up to right. For the movements to
agree, the saved right position must sit exactly halfway between
the saved down and up positions.

Down and up start equally far from zero in opposite directions.
After rounding, their midpoint can be at most half a step from
the mark chosen for zero. To land on a mark at all, that midpoint
must be the zero mark itself. At a ½ µm increment, right is always
one whole step above that mark. [All offsets at ½ µm](r406/REPLAY.md#why-the-wide-comparison-fails-at-half-a-micrometre)

**An example that works.** Space the marks 0.75 µm apart and put
one at +0.20 µm. Down, right and up now read −0.55, +0.20 and
+0.95 µm. The two facing movements agree and both far movements
read +0.75 µm. Only the stored positions changed.

| Pair on Wide, point readings | Estimated slowing (mm²/s) | Facing movement before rounding | Facing movement after rounding |
|---|---:|---:|---:|
| 13 → 17, incompatible | 8.298 → 8.121 | −1.366 µm | −0.750 µm |
| 23 → 12, both accurate | 8.321 → 8.211 | −0.366 µm | −0.750 µm |

The offset must be **above 0.125 µm** and **at most 9/8 − √3/2 µm**
(about 0.259 µm) for these two pairs at this increment. As the
marks get closer, this interval narrows. At the [exact lower
limit](r406/REPLAY.md#the-first-phase-interval-on-wide) it closes.
Right then falls halfway between marks and goes to the higher one.

## How much do the circulation changes help?

At the first limit, requiring both signed circulation changes cuts
the list from **118 possible comparisons to three** without changing
the limiting increment. All three compare the same tracings on
Wide, using point readings and averaging squares 0.46875 and
0.500 mm wide. On the point map the circulation changes can agree
at about −308.868 and −704.674 µm²/s within the existing numerical
allowances. These are individual possibilities. Different comparisons
can need different offsets or numerical values.

| Reference across ten maps | Movements alone | Also require both circulation changes |
|---|---:|---:|
| Pairs of drawings | (1 + √3)/4 µm · 118 | (1 + √3)/4 µm · 3 |
| Known original | (√3 − 1)/2 µm · 58 | √3/2 µm · 9 |

Each entry gives a **lower limit and the number of comparisons
that approach it**. None works at exact equality. With a known
original, compare one miss with one pass, both measured from
that original. At a ½ µm increment, 58 comparisons can match the
movements and none can also match both circulation changes. Just
above √3/2 µm, the first nine combined matches all report **zero
movement on both sides**. Distinct drawings can be saved at the
same marks as the original.

| Grid placement | Pairs with circulation | Known original with circulation |
|---|---:|---:|
| Lower | (1 + √3)/2 ≈ 1.366025 µm | √3 ≈ 1.732051 µm |
| Upper | No signed link | No signed link |
| Narrow | √3/2 ≈ 0.866025 µm | √3/2 ≈ 0.866025 µm |
| Wide | (1 + √3)/4 ≈ 0.683013 µm | √3/2 ≈ 0.866025 µm |

A larger increment need not preserve a particular match. At exactly
√3 µm, down and up are **one step apart** for every offset. The
Wide example then fails, although it works just below and above
that increment. Other comparisons can still match there. Use the
[phase lookup](r406/REPLAY.md#look-up-a-phase) to check a particular
increment and offset.

## What is hardest to do in water?

**Producing the flow.** I would check the gap, tilt, circulation and
core profiles at the same age across repeated launches. At the
[9 mm gap](RING_SENSITIVITY.md) the partner slows spreading by
8.281 mm²/s and the area still grows at 0.499 mm²/s. Recording the
same drawings differently gives no new evidence about repeating
the launch or sustaining contraction.

**Measuring the slowing.** I would keep the unrounded positions and
test the saving rule with known displacements through the filled
tank. Use positions on both sides of a rounding boundary and at
the boundary itself. Check whether one increment, offset and tie
rule predict both sets of saved numbers. This can expose a recording
bias that repeated readings of the same outline would reproduce.
Track a fixed mark to measure reference drift separately. Then
redraw independently to see whether the selected velocities change.

These calculations assume the projected displacement is the number
rounded. Actual coordinate storage, image calibration, shape, optics,
sampling, timing, noise, tracer slip, launch variation and duration
remain open. No camera tolerance or failure probability follows.

[Every map](r406/summary.csv) · [First orders](r406/ties.csv) · [Half step](r406/half.csv) · [Patterns and exclusions](r406/bands.csv) · [Exact phases](r406/phases.csv) · [Proof and replay](r406/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
