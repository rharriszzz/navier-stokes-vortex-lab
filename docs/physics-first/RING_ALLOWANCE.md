# How much numerical uncertainty can hide a tracing disagreement?

**Scientific R399 · Request R412 · 26 December 2026**

**Half of the recorded numerical allowance permits 44 disjoint
matches.** In each match, a pair of tracings that disagree too much
about the slowing gives the same two signed circulation changes as a
pair with two accurate estimates. All 44 come from just one of the
four grid placements. With the full allowance the maximum reaches 66.

We want to measure how much a second vortex ring slows the spreading
of the first. The estimate uses water flowing **across** two outlines,
one facing the other ring and one on the far side. Could changes in
circulation **around** those outlines tell us when to distrust the
estimate? Even with the signs preserved and much of the numerical
uncertainty removed, some readings can give either answer.

![The maximum disjoint count rises from zero to 29, 44, 59 and 66 over five equal settings. All 44 at half the allowance come from the Narrow placement.](r399/allowance.png)

## What changes as we allow more room?

One record compares two tracings of the same velocity map. We keep
the [two groups](r395/REPLAY.md#two-disjoint-groups-at-a-time)
fixed. For 146 records, no common slowing can put both estimates
within 1%. For 1,023 others, both estimates are within 1% of the
modeled initial slowing. A match links one record of each kind.
Disjoint matches never reuse a record. They can share a tracing.

The [ten maps](RING_VELOCITY.md) describe one modeled release at a
9 mm gap. Lower, Upper, Narrow and Wide name four **grid placements**.
Each uses a 0.500 mm grid. The reading width specifies how much of
the velocity field is averaged at each point. Each numerical term
has a central value and an allowance extending four times its cost
in either direction. At 25% we allow each term to move by its
cost. At 50% we allow twice that movement. Every use of the same term on a map must agree.

| Share of full allowance | Matches possible individually | Maximum together | Maximum together without reusing records |
|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 |
| 25% | 100 | 100 | 29 |
| 50% | 210 | 178 | **44** |
| 75% | 282 | 241 | 59 |
| 100% | 377 | 274 | **66** |

These are sums of separate maxima on the ten maps. At 50%, the
three Narrow maps contribute 15, 15 and 14 disjoint matches. All
three have already reached their final disjoint counts. The Lower
maps first contribute above 56% and the Wide maps above 67%.
Neither Upper map has a match anywhere in the allowed range.

The grid placement with the least room for error in slowing is a
different one. With the correct outlines, the [Lower point reading](r379/summary.csv)
already underestimates slowing by 0.977185%, close to the 1% limit.
Yet a signed circulation match there requires more than 60% of the
allowance. A small initial margin and a misleading circulation check
are different measurement problems.

In the last quarter, **95 more matches become individually possible**.
The simultaneous count without reuse increases by just seven, all
on the Wide maps. The Wide point reading sets the last two limits.
The sum first reaches 66 disjoint matches at about **91.6142%** and
274 total matches at about **91.7296%**. [Exact changes](r399/steps.csv)
· [All individual thresholds](r399/thresholds.csv) · [Five settings on each map](r399/summary.csv)

## The first match

Use the Narrow placement with 0.500 mm averaging. Compare tracing 13
first with tracing 9 and then with tracing 6. Both comparisons move
the facing outline from left to right. On the far side they end one
micrometre down. The first starts one micrometre up and the second
starts one micrometre left. Here are the central changes from the
first tracing in each row to the second.

| Tracings | Slowing estimates | Facing change, µm²/s | Far change, µm²/s |
|---|---|---:|---:|
| 9 to 13 | Incompatible | +1,107.372 | +143.884 |
| 6 to 13 | Both accurate | +1,107.372 | +152.864 |

The facing changes agree exactly. On the far side the difference
is **8.980482 µm²/s**. After allowing for common terms, the full
range can close as much as **80.973579 µm²/s** of that difference.
At 11% it still falls short by about 0.073389 µm²/s. The first
contact occurs at the ratio of the gap to the available change,
just above **11.09%**.

At that boundary [one assignment](r399/REPLAY.md#reading-the-examples)
makes both readings (+1,107.373, +152.734) µm²/s after rounding.
Three matches hold together, two without reusing a record. Below
this first contact there is no signed match on any map in this test.

## Why count disjoint matches?

A warning using only the two signed changes on a given map has to
give one answer at a common reading. Each disjoint match forces at
least one different record to receive the wrong answer. Counting
all matches can count the same mistake several times.

On that same Narrow map at **12.5%**, one assignment gives the
maximum of 12 matches with only four disjoint. Another gives nine
matches with seven disjoint. No assignment attains both maxima. At the full
allowance a similar trade occurs on the Wide map with 0.500 mm
averaging. Across the ten maps, requiring 274 matches leaves at
most 65 disjoint. Requiring 66 disjoint leaves at most 273 total.
[Constructions and upper bounds](r399/bounds.csv)

With a **known original** the comparison changes. We always subtract
the original first and compare 100 misses with 138 accurate displaced
estimates. The simultaneous maxima at the five settings are 0, 18,
30, 37 and 49 matches. The disjoint maxima are **0, 18, 18, 25 and
37**. From a quarter to half the allowance, twelve additional links
leave the disjoint maximum unchanged.

We [checked the limits](r399/REPLAY.md) with exact assignments,
inequalities and an independent enumeration of 98,594 equation subsets.
The counts describe worst cases within the [shared numerical model](RING_CONSISTENT.md).
Whether a real velocity error can produce these combinations is unknown.
No estimate of how often a warning fails in water follows from them.

## What is hardest to do in water?

**Producing the flow.** I would still measure whether the gap, tilt,
circulation and core profiles recur together at the same age across
launches. At 9 mm the partner [slows spreading while the area still
grows](RING_SENSITIVITY.md). These calculations vary no launch setting.

**Measuring the slowing.** I would keep the positions of both outlines
on the same images alongside the signed circulation changes. In the
first match the two far outlines start in different places. Comparing
their displacement along the [direction of flight](RING_FLIGHT.md)
could help distinguish records. Actual tracing and shape errors,
calibration, sampling, timing, tracer slip, optical distortion, noise
and duration could change the priority. These numerical ranges set
no instrument tolerance.

[Plan](r399/PLAN.md) · [Evidence and replay](r399/REPLAY.md) · [Checks](r399/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
