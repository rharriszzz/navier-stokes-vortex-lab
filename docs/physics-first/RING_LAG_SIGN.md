# Can the sign of the alignment difference resolve a match?

**Scientific R424 · Request R425 · 27 December 2026**

**Yes, if we know the horizontal alignment or can also measure
both signed changes in circulation.** In the example below,
recording the sign and **two** reference counts separates every
tested pair. Without the sign, even **four** counts leave three
conflicts that agree on circulation. With positions alone and
unknown horizontal alignment, **20** conflicts survive both the
sign and all four counts.

## What could look the same?

Trace two rings twice on one of ten modeled maps at a 9 mm ring
gap. Each drawing gives an estimate of how much the partner slows
the initial spreading. In an accurate pair both estimates are
within 1% of the modeled slowing. An incompatible pair cannot put
both estimates within 1% of any one slowing, even with the retained
numerical allowances. A conflict means the two kinds of pair can
give the same saved readings.

Always save both starting heights and four signed movements.
On each side a reference has two [1 µm gaps](RING_GAPS.md), one
below its center and one above. Count grid steps in the gaps.
Our two chosen counts are **lower facing** and **upper far**.

Two different calibrations matter here.

- The centers lie at −s from their local zeros. Calibration gives
  [one closed interval](RING_INTERVALS.md) for s. Each explanation
  can use a different shift inside it.
- The vertical grids on the facing and far sides may differ in
  alignment. Take the far phase minus the facing phase, wrapping
  to the nearest step. Call this difference λ. A half step counts
  as negative. If the sign is saved, both explanations must agree
  on **negative**, **zero** or **positive**. Their magnitudes can
  still differ. An uncertain sign leaves the direction open.

![At 0.8 µm spacing a positive alignment difference can leave the lower facing count unchanged while the upper far count differs. Saving both counts and the sign rules out all circulation conflicts through a 0.200 µm allowance.](r424/lag_sign.png)

## A small interval across zero

Use a 0.8 µm grid. Let s range from −0.001 to +0.001 µm and
allow an alignment difference of at most 0.001 µm. The [previous
Narrow example](r423/REPLAY.md#narrow-examples) used **opposite**
signs. Recording the sign rules out that explanation.

Could a different pair of alignments work? [Example 7337](r424/REPLAY.md#narrow-examples)
gives two **positive** differences. Both records start at (−1, 0),
move by (0, 2, 0, −1) and give two steps below the facing center.
Above the far center one gives a single step and the other gives
two. This is why the second count matters even with circulation.

| What is saved | Positions, horizontal unknown | Positions, horizontal known | Also require circulation, either horizontal case |
|---|---:|---:|---:|
| Four counts, sign hidden | 36 | 16 | 3 |
| Sign and lower facing count | 36 | 16 | 3 |
| Sign and both chosen counts | 20 | 0 | 0 |
| Sign and all four counts | 20 | 0 | 0 |

Each entry counts different comparisons across the ten maps.
Of the first 36, at most 30 share no record. **All 20 remaining
matches can be disjoint.** These need different horizontal
alignments and negative λ. A measured zero rules out every match
even without gap counts. A positive answer here needs two counts
with any of the three measurement choices.

## When to save two counts and when to save four

For spacing δ strictly between ⅔ and 1 µm, let **w = 1 µm − δ**.
Suppose the sign is saved and the allowed magnitude of λ is
positive and at most w. Use known horizontal alignment **or**
require both signed changes in circulation. Read down the table
and take the first row that contains the entire calibration
interval for s. This gives the least count among the four choices
that works **whatever sign is reported**.

| Counts to save | Positions, horizontal known | Also require circulation, either horizontal case |
|---|---|---|
| None | Exact zero | [0, w] |
| Lower facing | [−w, 0] | [−w, 0] |
| Lower facing and upper far | [−w, w] | [−w, w] |
| All four | Full allowed range [−δ/2, δ/2] | Full allowed range [−δ/2, δ/2] |

All endpoints count. At δ = 0.8 µm the two counts handle a
crossing of zero as wide as [−0.2, 0.2] µm. A much narrower
crossing of +0.2 µm, say [0.199, 0.201], requires all four.
The same holds for a crossing of −0.2 µm.

**The cutoff is sharp.** In the small example across zero, a
bound of 0.200 µm still excludes the three circulation matches
with two counts. At 0.201 µm all three return even with four
counts. Each admits either sign. Counting each comparison once
gives three.

If the allowance exceeds w, or if only positions with unknown
horizontal alignment are available, the [earlier choices](RING_INTERVALS.md#which-intervals-give-zero-conflicts)
still give the minimum for a record that must work with any sign.
Across the ten maps, saving the sign never reduces a minimum that
already worked without it. It can make separation possible where
all four counts previously failed. **A particular sign can save
more.** For example, with negative λ, 0.7 µm spacing, s in
[0.2, 0.25] µm and a 0.001 µm allowance, the lower facing count
alone suffices even with unknown horizontal alignment. Allowing
either sign requires two.

The [exact rules](r424/REPLAY.md#exact-conditions) cover each sign,
exact shifts, both half steps and arbitrarily narrow reports. The
[reader](r424/REPLAY.md#reader) also gives the matches, the maximum
number sharing no record and an example for a chosen map.

## What is hardest to do in water?

**Producing the flow.** Can repeated launches reproduce the gap,
tilt, circulation and core profiles at the same age? At 9 mm the
partner can [slow spreading while the area still grows](RING_SENSITIVITY.md).
Saving more calibration information leaves this production
question open.

**Measuring the slowing.** Can a reference moved by known amounts
through the filled tank establish which vertical alignment leads?
Test both sides of zero and of the half-step wrap, where a small
change reverses the reported sign. Keep raw positions, both
calibration endpoints and the horizontal alignment. Check drift
and independent redrawing separately. Record uncertainty explicitly.
An unresolved direction cannot justify a claim of zero difference.

The comparison uses five positions per outline and one stationary
grid per explanation. Real contours, shared errors, optics, noise,
tracer response, timing and signal duration remain open. These
lengths imply no experimental accuracy, probability or equipment
tolerance.

[Proof and reader](r424/REPLAY.md) · [Least counts](r424/minimum.csv) · [Examples](r424/examples.csv) · [Disjoint sets](r424/groups.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
