# Can one decimal place hide a disagreement?

**Scientific R409 · Request R421 · Step 3 · 27 December 2026**

**Yes. Two pairs of drawings can both report −0.7 µm on the facing
side and +0.7 µm on the far side.** In one pair the estimates of
slowing disagree too much for both to be accurate. In the other
pair both pass. Even the changes in circulation around the two
outlines can agree within their numerical allowances.

We want to measure how much a second vortex ring slows the spreading
of the first. Each movement compares two tracings of a single image.
The question here is what happens when the last step in recording
the movements keeps only one or two decimal places in micrometres.

![Two facing readings land on opposite sides of a display boundary when 0.0671 µm apart. Both round to −0.7 µm when 0.0723 µm apart. The lower scale shows all three ranges of image increments that can give identical reports.](r409/display.png)

## A larger gap can be easier to hide

Use the Wide map. Compare drawings 13 → 17 against 23 → 12. On
the facing side, one arrow points down and left, the other down
and right. Both arrows on the far side go from down to right.

First save each position on a grid with the same distance between
marks on both axes. The horizontal and vertical offsets can differ.
Use the same grid for both sides and every drawing. Then measure
along flight and round the signed movement once more for the final
report. Zero always displays as zero. On an exact halfway tie
in the **final** report the last digit goes to the even choice.

| Image increment | Horizontal and vertical offsets | Facing readings before final rounding | One decimal | Two decimals |
|---|---|---|---|---|
| 0.501 | 0.2495, 0.2515 | −0.6844, −0.6173 | −0.7, −0.6 | −0.68, −0.62 |
| 0.540 | 0.23, 0.31 | −0.7377, −0.6653 | **−0.7, −0.7** | −0.74, −0.67 |
| 0.540 | 0, 0 | −1.4753, −0.3953 | −1.5, −0.4 | −1.48, −0.40 |

All entries are in µm. The pre-display values are shown to four
decimals here. The actual calculations use exact projections.
The far readings agree within each row. [All eight examples](r409/wide.csv)

The first row has the [smaller gap](RING_CLEARANCE.md), yet the
numbers straddle −0.65. One rounds to −0.7 and one to −0.6.
In the second row both sit between −0.75 and −0.65. The last
row shows how checking only a grid centered on zero can miss
the effect.

## Which image increments allow a match?

Keeping one decimal place, the two Wide pairs can give the same
movement readings in just three ranges. These hold for all three
averaging widths. The right offsets are necessary.

| Between image marks, approximately (µm) | Endpoints | Facing display | Far display |
|---|---|---:|---:|
| 0.527576 to 0.549038 | Both excluded | −0.7 | +0.7 |
| 0.608741 to 0.622243 | Both included | −0.8 | +0.8 |
| 0.689907 to 0.695448 | Both excluded | −0.9 | +0.9 |

In the middle range a magnitude of 0.75 or 0.85 goes to 0.8.
The endpoint decisions apply to the [exact limits](r409/REPLAY.md#the-three-pair-ranges).
Use the [reader](r409/REPLAY.md#read-a-specific-report) to try
a particular increment and offsets.

## How many comparisons does this affect?

For pairs of drawings we compare incompatible estimates with two
estimates that both pass the 1% test. With the original known, we
compare a miss with a pass. Each comparison uses a single map.
The counts below allow any one shared grid for each comparison,
with more than zero and at most 1 µm between image marks.

| At one decimal place | Close enough to consider | Same movements on both sides | Also agree in signed circulation |
|---|---:|---:|---:|
| Pairs, out of 14,925 comparisons | 38 | 19 | 3 |
| Original known, out of 1,380 comparisons | 58 | 58 | 0 |

**At two decimal places every comparison stays distinct.** The
smallest possible gap exceeds 0.06698 µm on at least one side.
Numbers that round to the same hundredth can differ by at most
0.01 µm. Even at one decimal place, none of the matches works if
the horizontal and vertical offsets are equal.

## What is hardest to do in water?

**Producing the flow.** I would first check whether the two rings
repeat the gap, tilt, circulation and core profiles at the same
age. The [sensitivity to release conditions](RING_SENSITIVITY.md)
remains a separate risk. Changing the number of stored digits
leaves the flow untouched.

**Measuring the slowing.** Keep the image coordinates and the
signed movements before formatting for display. Test the entire
recording sequence with known displacements and unequal offsets
in a filled tank. Track drift with a fixed reference and redraw
the outlines independently. The opposing horizontal directions
in this example are visible in the image even when the displayed
numbers coincide. It is worth checking how much of that directional
information we need to keep.

Two decimal places describe storage here. They establish no such
accuracy in a camera. The conclusions depend on five prescribed
positions, shared image marks, exact projection, a stable reference
and the ten modeled maps. Shape, calibration, noise, sampling,
tracer slip and timing remain open. No failure rate follows.

[Every map](r409/summary.csv) · [All matches and ties](r409/REPLAY.md) · [Checks](r409/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
