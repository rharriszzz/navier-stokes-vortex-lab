# Which circulation matches can hold at the same time?

**Scientific R398 · Request R411, step 13 · 26 December 2026**

**One consistent set of numerical terms per map can give 66 disjoint
matches across the ten maps.** This is the exact maximum in the
[model of shared terms](RING_CONSISTENT.md). Each match forces a
choice between two opposite answers at the same signed reading.
Counting every match, including repeated uses of the same record,
gives a different maximum of **274**. The two maxima can require
different choices of numerical terms.

We trace two cross sections of a vortex ring, one facing its partner
and one on the far side. Changes in circulation measure flow around
each outline. The [estimate of initial slowing](RING_SIGNAL.md) uses
flow across them. Can the two circulation changes warn us when the
slowing estimates disagree too much?

- A **record** compares two tracings of one velocity map. There are
  146 incompatible records, where no common slowing can put both
  estimates within 1%. In 1,023 accurate records both estimates are
  within 1% of the modeled slowing.
- A **match** links an incompatible record and an accurate record
  that give the same two signed changes. Switching reader order
  reverses both signs together. Disjoint matches never reuse a record.

![On the Wide point map any two of three conditions can be zero, but their signed sum stays above zero. The maximum number of disjoint matches falls from four to three on two maps.](r398/coexist.png)

## When two at a time is misleading

On the Wide point map take the following three matches. Each table
entry gives two tracing numbers in the order of subtraction, second
minus first. The far changes in each row already agree. The facing
changes must also agree.

| Match | Incompatible tracings | Accurate tracings | Facing condition |
|---|---|---|---|
| A | 4 to 23 | 24 to 3 | A = 0 |
| B | 7 to 23 | 12 to 23 | B = 0 |
| C | 13 to 17 | 3 to 12 | C = 0 |

For the facing outline write dᵢⱼ for the change in circulation going
from position i to position j. Positions 0 to 4 are the original,
left, right, down and up. The four moves from the original are 1 µm.
The two facing moves in A are reverses, so they can agree only at
zero. The three conditions use

    A = d₀₄
    B = d₁₄ − d₂₄
    C = d₀₂ − d₂₃.

Any two can hold together. The [example values](r398/ranges.csv)
on the left of the figure use a different consistent assignment in
each row. To see why the third condition always fails, form **A + B − C**.
Both translation slopes cancel. The remaining difference of positional
remainders and edge discrepancies is centered at **10.834 µm²/s**.
Even four times the full remaining cost gives only **2.931 µm²/s**
of room. The lower endpoint is above **7.903 µm²/s**. All three zeros
would require zero in this interval.

This is one of [four strict exclusions](r398/exclusions.csv) on two
Wide maps. Pairwise checks alone would allow four disjoint matches
on each. Both maps can actually support three. On the Wide point map,
one [simultaneous assignment](r398/readings.csv) gives these three
disjoint matches with changes rounded to 0.001 µm²/s.

| Incompatible tracings | Accurate tracings | Facing change | Far change |
|---|---|---:|---:|
| 4 to 23 | 24 to 23 | 0 | +1,170.841 |
| 7 to 23 | 12 to 3 | +314.285 | +704.674 |
| 9 to 13 | 24 to 3 | 0 | +1,170.841 |

## What the counts mean

Of the [377 individually possible matches](r398/links.csv), take
any two on the same map. Of 18,135 [such comparisons](r398/pairs.csv),
11,251 can hold together. Among the 16,490 comparisons with four
distinct records, 10,177 can hold together. We also tested larger
sets, checking the numerical values in the original expressions
and proving upper bounds by covering every feasible set.

| Limit summed over ten maps | All matches | Disjoint matches |
|---|---:|---:|
| Test each match individually | 377 | 68 |
| Require agreement for every two matches | 274 | 68 |
| Require one set of values for all matches on a map | **274** | **66** |

Each number in the final row has an [explicit construction and an
upper bound](r398/bounds.csv). On the Wide map with 0.500 mm averaging
we can attain four matches with two disjoint, or three with three
disjoint. No choice attains both maxima on that map. These are sums
of separate maxima. We assign terms independently by map in this
calculation, including for the point repeats.

For the **known original** comparison, keep the direction of
subtraction fixed. All 49 signed matches between 100 misses and 138
accurate displaced estimates can coexist within their respective
maps. There are 37 disjoint matches. [Counts by map](r398/summary.csv)

## A limit on any warning that uses only these changes

For a given consistent numerical assignment, two records at the
same signed reading must receive the same warning decision. One
member of each disjoint match must then receive the wrong answer.
In the worst allowed assignments, even choosing the best rule for
each resulting map leaves **66 mistakes** in total among the two
groups. This bound is sharp for those finite groups. It follows from
the [matchings and covers](r398/REPLAY.md#why-both-counts-are-exact).
A rule fixed before the numerical assignment faces a different
question. The [guarantees over separate intervals](RING_AMBIGUITY.md)
also remain unchanged.

Keeping all terms at their central values gives **zero signed
matches**. Neither 66 nor 274 estimates an observed error rate.
The fourfold numerical allowances can include combinations that no
physical velocity map produces.

## What is hardest to do in water?

**Producing the flow.** The release has a 9 mm gap. The ten maps
cannot establish whether the gap, tilt, circulation and core profiles
can be reproduced together at matched ages. That requires evidence
from repeated launches.

**Measuring the slowing.** Multiple tracings of one frame reuse
the same velocity data. Check their signed displacements and compare
their relative positions independently of circulation. Even if every
pairwise check agrees, a larger set can demand contradictory values
for the same slope. A useful next test is how much of the numerical
allowance is needed for several misleading matches at once. This
still leaves timing, sampling, shape changes, optical distortion,
calibration, tracer slip, noise and duration open.

[Calculation and replay](r398/REPLAY.md) · [Plan](r398/PLAN.md) · [Checks](r398/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
