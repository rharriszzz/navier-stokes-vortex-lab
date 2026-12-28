# When does measuring the exact grid offset help?

**Scientific R425 · Request R426 · 28 December 2026**

At a grid spacing of 0.8 µm, changing the measured offset from
**+0.2005 to +0.201 µm** takes us from three unresolved comparisons
even with all four reference counts to **none with two counts**.
Both offsets have the same sign. Both results include the two
signed changes in circulation.

There is a separate question if we must choose the counts **before**
we see the offset. Across the ten maps, saving the exact value
never reduces a minimum that already worked with the sign. It
can make **four counts sufficient where the sign failed**.

## Which readings can look the same?

On each of ten modeled maps at a 9 mm ring gap, trace two rings
twice. Each drawing gives an estimate of how much the partner
slows the initial spreading. In an accurate pair, both estimates
are within 1% of the modeled slowing. An incompatible pair cannot
put both within 1% of any one slowing, even with the retained
numerical allowances. A match means these two kinds of pair can
give identical saved readings on the same map.

Keep both starting heights and four signed movements. A reference
on each side has a [1 µm gap](RING_GAPS.md) below its center
and another above it. We can save no step counts, just the
**lower facing** count, that count and **upper far**, or all four.

There are two calibration readings.

- The centers lie at −s from their local zeros. Each explanation
  can use its own shift s in the same [closed interval](RING_INTERVALS.md).
- The two vertical grids may differ in alignment. Call the far
  phase minus the facing phase **λ**, wrapped to the nearest step.
  A half step counts as negative. This time both explanations
  must have the same exact λ. With [just its sign](RING_LAG_SIGN.md)
  they could use different magnitudes.

## If we already know the offset

Take the 0.8 µm grid with s between −0.001 and +0.001 µm.
The three comparisons that can also agree on circulation are
on Narrow, one at each of three averaging widths.

![For the circulation comparison, two or four reference counts leave three conflicts from −0.400 through just below −0.200 µm, strictly between +0.200 and +0.201 µm, and strictly between +0.399 and +0.400 µm. At the wrap use −0.400.](r425/exact_lag.png)

**Why a third decimal can matter.** At +0.2005 µm the
[incompatible and accurate records](r425/REPLAY.md#narrow-examples)
can both start at (−1, 0), move by (0, 2, 0, −1) and count
(2, 1, 1, 2) steps. At +0.201 µm no pair of explanations can
agree on even the two chosen counts. Two suffice all the way
through +0.399 µm. At +0.3995 µm the three matches return.

**Horizontal alignment matters for positions alone.** The table
gives the fewest counts that separate every comparison. A failure
means a match survives all four. The number in parentheses gives
how many. The last column works with either known or unknown
horizontal alignment.

| Exact λ in µm | Positions, horizontal unknown | Positions, horizontal known | Also require circulation |
|---|---:|---:|---:|
| −0.400 | Fail (36) | Fail (16) | Fail (3) |
| −0.200 | Fail (20) | 0 | 0 |
| −0.001 | 4 | 0 | 0 |
| −0.0005 | Fail (20) | 0 | 0 |
| 0 | 0 | 0 | 0 |
| +0.001 | 2 | 1 | 1 |
| +0.200 | 1 | 1 | 1 |
| +0.2005 | Fail (36) | Fail (16) | Fail (3) |
| +0.201 | 2 | 2 | 2 |

Of the 36 and 16 matches, at most 30 and 10 respectively can
share no record. **All 20** of the position matches at −0.0005 µm
can be disjoint. All three circulation matches can be disjoint too.

## If we have to choose the counts first

Suppose the spacing is still 0.8 µm, but calibration now gives
**−0.35 ≤ s ≤ −0.25 µm** and the magnitude of λ is at most
**0.25 µm**. We will learn λ when we read the record. Can we
choose one set of counts now that will work for every answer?

**Save all four** if horizontal alignment is known or the two
signed circulation changes are required. Recording the sign
alone leaves three circulation matches. Recording the value
rules them all out. Moving either endpoint out by 0.001 µm,
or raising the offset bound to 0.251 µm, brings all three back.
With positions alone and unknown horizontal alignment, ten
matches survive even with the exact reading.

The [general result](r425/REPLAY.md#choosing-before-reading-the-offset)
allows this improvement only for spacings **above ¾ through
⅚ µm**. With hidden horizontal alignment, positions alone never
gain a smaller minimum in advance. For the small interval around
zero in the figure, a bound of 0.001 µm still calls for two counts
with circulation. Knowing in advance that the reading will be
exact cannot guarantee the favorable value +0.001 µm.

The distinction between a single measured value and a bound cuts
both ways. At 0.7 µm spacing with s in [−0.001, +0.001] µm, two
counts separate all circulation comparisons for **every common
negative λ** of magnitude at most 0.31 µm. If we record just the
negative sign, two explanations can use −0.05 and −0.305 µm.
Then even four counts fail.

[Use the reader](r425/REPLAY.md#reader) to check a map, compare
the four choices, or find every offset at which a match survives.
The [exact rules](r425/REPLAY.md#exact-conditions) also cover
zero, both half shifts, the wrap, and intervals as narrow as desired.

## What is hardest to do in water?

**Producing the flow.** I would still check launch repeatability
first. Compare gap, tilt, circulation and core profiles at a common
age. A partner can [slow spreading while area still grows](RING_SENSITIVITY.md).
More precise calibration cannot tell us how well successive
launches reproduce those initial conditions.

**Measuring the slowing.** Can known displacements of a reference
through the filled tank establish a range for the relative grid
offset? Include both sides of zero and the half-step wrap. Keep
raw positions and both calibration endpoints. Check drift,
horizontal alignment and independent redrawing separately. A small
change near the wrap can reverse the sign while leaving the same
three conflicts. Near +0.201 µm it can change the answer without
changing the sign.

Exact λ is a model limit. Five positions per outline and one
stationary grid per explanation give no experimental accuracy,
failure probability or equipment tolerance. Real contours, shared
errors, optics, noise, tracer response, timing and signal duration
remain open.

[Proof and reader](r425/REPLAY.md) · [Examples](r425/examples.csv) · [Least counts](r425/minimum.csv) · [Choices in advance](r425/planning.csv) · [Disjoint sets](r425/groups.csv) · [Next task](../../SESSION_HANDOFF.md#next-task)
