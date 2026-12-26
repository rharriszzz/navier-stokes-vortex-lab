# When does circulation warn us about a disagreement in slowing?

**Scientific R394 · Request R411, step 9 · 26 December 2026**

**A clear change in circulation is common even when both answers are
good.** We can now resolve a change on at least one outline in all
146 pairs of tracings that cannot both meet the 1% goal for any common
slowing. We can also resolve one in **994 of 1,023 pairs where both
estimates are accurate** against the modeled slowing.

These are 3,000 comparisons on ten fixed velocity maps. The slowing
comes from the difference in outward flow **across** the two outlines
of one ring, at release with a 9 mm gap to its partner. Circulation
measures the flow **around** each outline. The new calculation improves
our ability to distinguish two readings on the very same map. It gives
little guidance about which tracing to trust.

![All incompatible pairs show a change in circulation. Most pairs of accurate tracings also show one. A downward move on two point maps illustrates how the local slope and full change can differ.](r394/signal.png)

## A downward move that almost cancels out

Leave the far outline fixed. Move the facing outline down 1 µm. In
the model this puts the estimate **1.6634% low at Lower and 1.6298%
low at Narrow** with point readings. Both miss the 1% goal. Only at
Lower is the change in circulation clear. These are the two cases
on the right of the figure. [Assignment 15](r394/assignments.csv)

| Change in facing circulation in µm²/s | Lower | Narrow |
|---|---:|---:|
| From the local slope | +42.7 | +303.4 |
| Curvature inside grid cells | −300.4 | −300.2 |
| Change of slope at grid lines | −14.7 | −18.1 |
| Full change | **−272.3** | **−15.0** |
| Four times the numerical allowance | 38.1 | 39.8 |

Rows are rounded separately. At Lower the slope suggests an increase,
while the circulation decreases. At Narrow the two effects almost
cancel. The sign of the small balance stays open. The same move also
misses without a clear circulation change on both Narrow maps with
spatial averaging. These are the three remaining misses without a
warning when the original outline is available. The [earlier test](RING_LOOP.md)
left 36 of 100 misses without a warning.

Compare this with the result for [flow across the outlines](RING_REMAINDER.md).
There the local slopes predict all 3,000 signs. For circulation the
remainder is **negative on all 80 individual moves**. In 15 of those
moves the slope and the full change have clear, opposite signs. The
central remainders run from −318.43 to −304.06 µm²/s, rounded to two
places. Their consistency raises a physical question about the profile
of rotation near the outline. [Signed contributions](r394/sections.csv)

## How much does greater numerical precision help?

Our [earlier direct comparison](RING_SECANT.md) found 145 incompatible
pairs. In 30 of them neither circulation change cleared its numerical
allowance. All 30 now show a clear change. One more pair moves from
open to incompatible and already showed a clear change. That gives the
116 and 146 in the figure, using the same 146 pairs for both bars.

| Comparison on one velocity map | Count | Neither circulation change clear | One clear | Both clear |
|---|---:|---:|---:|---:|
| No common slowing can fit both within 1% | 146 | 0 | 37 | 109 |
| Both estimates accurate against the model | 1,023 | 29 | 463 | 531 |
| One accurate, one miss | 1,480 | 52 | 534 | 894 |
| Both miss | 450 | 15 | 215 | 220 |
| All pairs including open cases | 3,000 | 97 | 1,231 | 1,672 |

All 146 incompatible pairs belong to the third row. The groups overlap.
The 97 pairs with neither change clear all allow some common slowing.
Fifteen of those pairs still have **two misses**. A shared error can
survive a second tracing. [Counts](r394/summary.csv) · [Comparisons](r394/comparisons.csv)

### How small can a clear warning be?

Use the Lower map with 0.500 mm averaging. In readings 19 and 23 the
facing outline goes from down to up and the far outline from up to
down. The slowing estimates differ by **2.6793 percentage points** of
the modeled effect. Their changes in circulation are

- Facing, −79.55 µm²/s against a fourfold allowance of 75.88.
- Far, −45.50 µm²/s against a fourfold allowance of 80.97.

The facing change clears zero by only **3.67 µm²/s**. Its central
magnitude is about **0.044 parts per million** of the ideal circulation
of 1,800 mm²/s. This is the smallest such clearance among the 146
incompatible pairs. All 200 single-section differences have central
magnitudes below 1.044 parts per million of that reference. The
physical feasibility of measuring changes that small is unknown.

### The two tests of slowing

The central readings have stayed fixed throughout. The full calculation
integrates how each reading changes, including the curvature and the
effect of crossing interpolation cells. It keeps every numerical cost
of that calculation. This narrows the uncertainty for some differences
while preserving the earlier results. [Transitions](r394/transitions.csv)

- With the [common-value test](RING_AGREEMENT.md), 146 pairs are
  incompatible, 2,850 compatible and four open. At Wide with 0.46875 mm
  averaging, readings 4 and 23 now require an error of more than 1.0005%
  in at least one estimate even at the best common value.
- With the [modeled effect as reference](RING_RETRACE.md), 142 gaps
  clearly exceed two percentage points, 2,852 lie below and six stay
  open. Two earlier open cases move above and two below. All 142 above
  two points also fail the common-value test.

The same velocity data underlie both tracings in the main calculation.
Charging the two readings separately has its own results in the tables.
The assignment counts retain the original accuracy decisions, including
two open estimates. The figure omits the ten unshifted originals from
the 148 accurate assignments when comparing a move with the original.

## What is hardest to do in water?

**Producing the flow.** Check whether both releases reach the intended
gap, tilt, core profile and circulation at a common age, across launches.
Nothing moved in the modeled water during these comparisons. We changed
only where the same map was read.

**Measuring the slowing.** Keep the signed flow across each outline,
the two positions and a common image reference. Circulation can reveal
a tiny difference between tracings that both work well. It can also
stay inconclusive when a displacement matters. Would using the sizes
of both changes help distinguish a serious disagreement from an
accurate pair?

The numerical checks use the same velocity field and interpolation
for both tracings. There is no added velocity error. Launch variation,
timing, calibration, shape error, sampling, tracer slip, wall optics,
noise and duration remain open. These counts give no probabilities or
equipment tolerances.

[Method and replay](r394/REPLAY.md) · [Plan](r394/PLAN.md) · [Checks](r394/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
