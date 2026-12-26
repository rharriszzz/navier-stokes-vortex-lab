# Can the same two circulation changes fit opposite decisions?

**Scientific R396 · Request R411, step 11 · 26 December 2026**

**Yes, within the separate numerical intervals.** Keeping the signs
distinguishes all of the exact central readings across the two groups.
Allow for the uncertainty of each reading and the groups still overlap
on every map. This limits what *any* rule using just the two reported
changes can guarantee, even one that is free to [ignore their ordering](RING_ORDER.md).

Each pair consists of two tracings of the same velocity map. We use
circulation around the facing and far outlines as a possible warning
about a disagreement in slowing. The estimates of slowing come from
[flow across the outlines](RING_SIGNAL.md). The release has a 9 mm gap.
We compare the same 146 incompatible pairs with the same 1,023 pairs
that give two accurate estimates. We use the [1% goal](RING_AGREEMENT.md)
throughout.

![On the Narrow point map the far change reverses for one pair, separating two readings with equal magnitudes. Another pair of rectangles overlaps around the point (+300,+50).](r396/ambiguity.png)

## When a sign settles the question

On the Narrow grid placement with point readings, move the facing
outline from 1 µm down to 1 µm up. Either move the far outline the
opposite way or move it together with the facing outline.

| Tracings | Facing change, µm²/s | Far change, µm²/s | Gap in slowing, percentage points |
|---|---:|---:|---:|
| 19 to 23, incompatible | −606.8 ± 79.9 | +150.3 ± 81.2 | 2.6998 |
| 18 to 24, both accurate | −606.8 ± 79.9 | −150.3 ± 81.2 | 0.0477 |

The sizes match exactly before rounding. The opposite directions
on the far side separate the signed readings. A different order for
the two readers reverses **both** signs. It cannot reverse only one.
The table and figure include four times the numerical allowance.

Across all maps there are 71 exact matches in the two magnitudes
between incompatible and accurate pairs. All 71 use the same two
individual section moves with one reversed. Keeping signs separates
all 71 centers. With numerical allowances, signs still separate 53
of those 71. The other 18 overlap.

## When both signs still leave a choice

Use the same map and keep the reader order shown here. These two
comparisons have no individual section move in common.

| Tracings | Facing change, µm²/s | Far change, µm²/s | Gap in slowing, percentage points |
|---|---:|---:|---:|
| 9 to 21, incompatible | +250.9 ± 77.7 | −9.1 ± 81.3 | 2.1379 |
| 18 to 12, both accurate | +271.2 ± 77.5 | +10.2 ± 81.4 | 0.0449 |

A facing change of **+300** and a far change of **+50** lie inside
both rectangles. At that input a warning would also flag the accurate
pair. Silence would also be possible for the incompatible pair.
A rule that must give the right answer everywhere in each rectangle
has no choice that satisfies both.

This example uses the reverse of the stored 12 to 18 comparison.
Both changes reverse. The absolute gap in slowing stays the same.
[All common readings](r396/contacts.csv) · [Source tracings](r395/readings.csv)

## How often do the ranges overlap?

First compare only pairs on the same map. There are 14,925 ways to
choose one pair from each group with this condition. A given pair
can appear in many overlaps. The two right columns count distinct
pairs within each group.

| Information available | Overlaps | Incompatible pairs involved, of 146 | Accurate pairs involved, of 1,023 |
|---|---:|---:|---:|
| Exact magnitudes | 71 | 71 | 71 |
| Exact signed changes | 0 | 0 | 0 |
| Magnitudes with allowances | 1,026 | 133 | 342 |
| Signed changes with allowances | **594** | **89** | **241** |

Keeping signs removes 432 of the 1,026 overlaps. Of the remaining
594, 411 share an area and 183 share a segment or point. In 352
overlaps no displaced section move is reused. We can select
[82 overlaps with no pair repeated](r396/certificates.csv). At
least 82 pairs must lose a guarantee of correct classification over
their full intervals. This counts lost guarantees. The actual number
of wrong central classifications can be zero.

Use one common rule across all ten maps and there are 149,358
comparisons. With signs, 4,332 overlap under the numerical allowances,
involving 130 incompatible and 587 accurate pairs. Without signs,
6,400 overlap. [Comparison counts](r396/summary.csv) · [Individual counts](r396/degrees.csv)

With a **known original** as reference, subtract the original from
the moved reading every time. The direction now matters even for
a simultaneous reversal. Among 100 misses and 138 accurate displaced
estimates, same-map overlaps fall from 54 to 49 when we keep signs.
Those 49 involve 43 misses and 37 accurate estimates. The ten fixed
originals and two open estimates stay separate.

## What is hardest to do in water?

**Producing the flow.** Launches need to reproduce the gap, tilt,
circulation and core profiles at a common age. These ten maps describe
one modeled release. They cannot show whether launches repeat.

**Measuring the slowing.** Record both signs with a consistent order
of subtraction. Keep the original velocities and tracing positions.
An overlap concerns two sets of allowed readings. It does not establish
that the same numerical errors on one velocity map could make two
actual comparisons coincide. Repeated positions, derivatives and
curvature terms share information. Checking that dependence could
narrow the ambiguity.

The numerical intervals contain no added sensor noise. The results
give no experimental probability or camera tolerance. Timing, image
distortion, calibration, shape errors, sampling, tracer slip, launch
variation and duration remain open.

[Calculation and replay](r396/REPLAY.md) · [Plan](r396/PLAN.md) · [Checks](r396/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
