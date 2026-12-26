# Can the change in spacing distinguish two tracings?

**Scientific R400 · Request R413 · 26 December 2026**

**Yes, on all ten modeled maps.** The change in spacing along the
ring’s flight direction separates every pair of tracings with two
accurate estimates from every pair whose estimates disagree too much.
The closest the two groups come is **0.866 µm**. This holds even
before we use circulation. It depends on knowing the positions exactly
and using only the five prescribed choices for each outline.

We want to measure how much a second vortex ring slows the spreading
of the first. We estimate the effect from water flowing **across** two
outlines, one facing the other ring and one on the far side. Two people
can trace the same image differently. The changes in circulation
**around** the outlines can then look identical in two very different
situations. In one, both estimates are within 1% of the modeled
slowing. In the other, no common slowing can put both within 1%.

![The far outline moves up in both examples. The facing outline moves down in just one, separating their projections by 0.866 µm. The two groups have distinct position readings on every map.](r400/separation.png)

## What to keep from the image

Measure how far the facing outline moved along flight from the first
tracing to the second, and subtract the corresponding movement of
the far outline. Call this change P. It needs **no knowledge of where
the correct outlines lie**. Both tracings use the same image, so this
is a difference between readings of one instant.

[Flight points 30° to the right of vertical](RING_FLIGHT.md).
A 1 µm step right contributes +0.500 µm along flight. A step up
contributes +0.866 µm. If x and z are the horizontal and vertical
components of the facing movement minus the far movement, then

    P = (x + √3 z)/2.

Changing the spacing along flight with the midpoint fixed affects
the flow difference [about 25 times as strongly](RING_TANGENT.md)
as moving both outlines together by the same small distance.
The analysis below uses the recorded estimates and their original
numerical allowances throughout.

## One of the closest matches

On the Narrow grid with point readings, the far outline moves 2 µm up
in both records. The facing outline moves 1 µm down in just one.
Both records can give exactly the same changes in circulation on
both sections under [one numerical assignment](r400/REPLAY.md#checking-the-examples).

| Tracings | Facing movement | Far movement | P along flight | Slowing estimates |
|---|---|---|---:|---|
| 3 to 19 | 1 µm down | 2 µm up | −2.598 µm | Incompatible |
| 23 to 24 | Unchanged | 2 µm up | −1.732 µm | Both accurate |

One extra vertical step accounts for the entire gap of √3/2 µm.
These are [tracing numbers](r387/assignments.csv). Each outline
can stay at its original position or move 1 µm left, right, down
or up. Two readings can therefore differ by 2 µm on one outline.

In the [first match as the numerical allowance increases](RING_ALLOWANCE.md#the-first-match),
the far outline starts up in one record and left in the other. Their
changes along flight are +2.732 and +1.366 µm. Those records are
**1.366 µm** apart, farther apart than the closest matches.

## How far apart are the two groups?

**Two tracings, either one first.** Reversing the order changes the
sign of P, so compare magnitudes when using position alone. On
every map the [same limits](r400/levels.csv) hold.

- All **1,023 accurate pairs** have |P| at most √3 µm, about 1.732 µm.
- All **146 incompatible pairs** have |P| at least 3√3/2 µm, about 2.598 µm.

Of 14,925 comparisons between groups on the same map, 172 attain
the smallest gap. **Eight** still attain it when both signed circulation
changes must also agree. Six occur on Narrow and two on Wide. A
reversal must apply to all three readings together. On 109 of the
377 circulation matches, independently choosing the closer sign of
P would understate the distance.

**Known original first.** Now the sign carries information. All
100 missed estimates have negative P. All 138 passes have P at or
above zero. The closest gap is (√3 − 1)/2 µm, about **0.366 µm**,
in 76 of 1,380 comparisons. Among the 49 possible circulation matches,
the closest gap increases to **0.500 µm**, attained three times.
On Narrow, moving only the far outline right gives −0.500 µm and
a miss. Moving both outlines down gives zero and a pass.

## How many matches remain?

A match joins one record from each group. An individual match can
use its own numerical values. For simultaneous matches every use of
a numerical term on one map must agree. Disjoint matches never reuse
a record. Each column gives its own maximum summed over the ten maps.

| Reference | Measurements | Individual | Disjoint among individual | Simultaneous | Disjoint simultaneous |
|---|---|---:|---:|---:|---:|
| Two tracings | Signed circulation changes | 377 | 68 | 274 | 66 |
| Two tracings | Position alone | 0 | 0 | 0 | 0 |
| Two tracings | All three changes | 0 | 0 | 0 | 0 |
| Known original | Signed circulation changes | 49 | 37 | 49 | 37 |
| Known original | Position alone | 0 | 0 | 0 | 0 |
| Known original | All three changes | 0 | 0 | 0 | 0 |

The circulation rows use the full [numerical allowance](RING_ALLOWANCE.md).
At its center there are no signed circulation matches. We checked
[every assignment and upper bound](r400/REPLAY.md#from-individual-to-simultaneous-matches)
and grouped the readings independently. [Counts by map](r400/summary.csv)
· [All circulation matches](r400/links.csv) · [Exact gaps](r400/gaps.csv)

## What the separation cannot tell us

**An unchanged spacing can hide two misses.** Among 180 pairs with
P = 0, both estimates passed in 133, both missed in 40, and seven
had at least one unresolved estimate. The two tracings can share a
bias. The position reading alone cannot establish accuracy.

The [two groups](r395/REPLAY.md#two-disjoint-groups-at-a-time) leave
1,831 of the 3,000 pairs outside this comparison. Four of those give
the same magnitude as the smallest incompatible reading while their
common-value tests remain open. With a known original the two
unresolved estimates both have P = 0. Their decisions stay open.
The gaps between the selected groups describe a finite set of
movements. Intermediate positions and changes in shape remain untested.

## What is hardest to do in water?

**Producing the flow.** I would first check whether the gap, tilt,
circulation and core profiles recur at the same age across launches.
The ten maps all use one release at a 9 mm gap, where the area
[still grows despite the slowing](RING_SENSITIVITY.md).

**Measuring the slowing.** Keep the signed positions of both outlines
with the velocity map and compare independent tracings of the same
image. Their relative movement along flight separated the two groups
here. Keep a common position reference too, because both estimates can
be wrong together. We still need evidence on tracing precision, shape
changes, calibration, timing, sampling, optics, noise, tracer slip and
duration. The gaps give no camera tolerance or experimental error rate.

[Plan](r400/PLAN.md) · [Calculation and replay](r400/REPLAY.md) · [Checks](r400/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
