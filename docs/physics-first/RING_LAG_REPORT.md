# What can one calibration report tell us?

**Scientific R430 · Request R442 · 29 December 2026 UTC**

**An unresolved direction can still come with a decisive reading.**
In example B below, suppose we kept the lower facing count. At
+0.025 µm an accurate drawing pair and an incompatible pair can
leave the same record. At +0.026 µm the saved count rules out
every such match. At zero even all four counts can agree.

The [earlier guarantee](RING_LAG_BAND.md) had to cover every
report. Here we know both answers from the same calibration.
We can audit what the saved fields establish. If the audit calls
for a count we discarded, we cannot use it to settle the tracing.

![Least counts for an unresolved report. Between −0.025 and +0.025 µm both examples still admit a match with four counts. At the negative boundary A needs four and B needs none. At the positive boundary A needs none and B needs two. The detail shows B dropping to one at +0.026.](r430/lag_report.png)

## Which records can agree?

On each of ten modeled 9 mm maps, two drawings of the outlines
give two estimates of how much a partner slows a vortex ring’s
initial spreading. An accurate pair puts both estimates within
1% of the modeled slowing. For an incompatible pair no single
slowing fits both estimates to 1%, even with the numerical
allowances. A **match** means the two kinds of pair could leave
identical saved fields on the same map. Separation rules out
that particular ambiguity. It does not prove an estimate accurate.

Keep two starting heights and four signed movements on a fixed
0.8 µm grid. Each reference center is at −s from its local
zero. Each explanation uses one s for both sides and all its
drawings, within the same stated interval. We can also count
the grid steps in the 1 µm gaps below and above each center.

| Least sufficient | Counts needed in addition to the starts and movements |
|---|---|
| 0 | None |
| 1 | Lower facing |
| 2 | Lower facing and upper far |
| 4 | Both gaps on both sides |
| Match | All four can still agree |

With **both signed changes in circulation**, just three comparisons
survive the movements, one on each Narrow map at averaging
widths 0, 0.1875 and 0.5 mm. All compare 15 → 23 with 0 → 23.
They give the same answer with known or hidden horizontal alignment.
When a match is possible here, all three are possible and use
distinct drawing pairs.

## How to use the reading

The true offset λ is the far vertical grid phase minus the facing
phase, wrapped into [−0.4, 0.4) µm. Both raw half steps give −0.4.
Its magnitude cannot exceed ν. The direction is negative below −τ,
positive above +τ and unresolved **including** both edges. The
numerical reading ℓ can be within η of λ in either direction
around the circle.

| Example | Allowed s in µm | ν in µm |
|---|---|---:|
| A | [−0.35, −0.25] | 0.25 |
| B | [−0.001, 0.001] | 0.20 |

For the figure and table I used **τ = 0.05 and η = 0.025 µm**
to show the boundary cases. These are illustrative model inputs.
Each entry gives the least sufficient saved counts for the combined
measurement. Brackets include an endpoint, parentheses exclude it
and braces indicate a single reading. Outside the listed ranges
the direction and reading are **impossible under this calibration**.

| Example | Direction | Reading ranges in µm and least counts |
|---|---|---|
| A | Negative | [−0.275, −0.175) → 2 · {−0.175} → 1 · (−0.175, −0.025) → 4 |
| A | Unresolved | [−0.075, −0.025] → 4 · (−0.025, 0.025) → Match · [0.025, 0.075] → 0 |
| A | Positive | (0.025, 0.175] → 1 · (0.175, 0.275] → 4 |
| B | Negative | [−0.225, −0.025) → 0 |
| B | Unresolved | [−0.075, −0.025] → 0 · (−0.025, 0.025) → Match · [0.025, 0.026) → 2 · [0.026, 0.075] → 1 |
| B | Positive | (0.025, 0.225] → 1 |

**Why a change of 0.001 matters in B.** At +0.025, an unresolved
report allows every true offset from 0 to +0.05. Both explanations
can use +0.0005, start at (−1, 0), move (0, 2, 0, −1) grid steps
and save a lower facing count of 2. Matching the upper far count
as well would require a negative offset in one explanation. At
+0.026 the allowed offsets start at +0.001. The lower facing
match needs an offset **strictly below** that endpoint. One count
now suffices. At exactly +0.025 a positive direction would itself
be impossible because +0.05 still belongs to the unresolved band.

**Why the category still matters.** In A the same reading of
+0.05 requires no counts if unresolved and one if positive.
For a negative direction, −0.175 is an isolated reading where
one count suffices. Even that exception disappears if η rises
to 0.0255. At a different setting a [single reading at the wrap](r430/REPLAY.md#two-pieces-at-the-wrap)
allows a four-count match when its neighbors do not.

**When the middle interval persists.** In either example let
m be the smaller of ν and τ. Whenever 0 < m ≤ 0.20 and
m + η < 0.40, an unresolved report is possible for |ℓ| ≤ m + η.
All four counts can match **exactly when |ℓ| < η**. This includes
arbitrarily small positive bands and errors. At zero error the
open interval vanishes. The [general rules](r430/REPLAY.md#short-tests-for-the-two-narrow-examples)
also cover larger bands, the wrap and the resolved directions.

## Positions alone and missing links

At −0.025 in B with an unresolved direction, positions alone
can still match with all four counts if horizontal alignment is
hidden. With known alignment no counts are needed. The Upper
maps have no eligible combined pair comparisons. Report the
missing signed link there. Calling those records separated
would overstate the evidence. In the separate comparison with
the original drawing identified, the movements already separate
every eligible miss from every eligible moved pass.

There is also a difference between counting all the ways an
ambiguity could occur and counting those consistent with one
reading. In a [fixed-shift example](r430/REPLAY.md#why-the-order-ids-matter)
66 comparisons can match somewhere. At most 46 can match for
any one report. At an exact reading of zero none can match.

How many can match without reusing a drawing pair? In that
example the maximum is 30, and a single report can reach it.
[This holds more generally](r430/REPLAY.md#can-one-report-retain-a-maximum-disjoint-family).
For each saved choice, a single direction and reading can retain
the largest disjoint family on each map and overall. The
particular report we receive can rule out many of those matches.

The [reader](r430/REPLAY.md#reader) accepts a single report or
lists every reading interval with the same surviving orders.
It shows totals, maximum disjoint matches, the least count choice,
and the outcome for the fields actually saved. Use the
[map results](r430/by_map.csv) and [certificates](r430/groups.csv)
to check the individual comparisons.

## What is hardest to do in water?

**Producing the flow.** The modeled ring keeps growing while its
partner slows the initial spreading. Can repeated launches match
the gap, tilt, circulation and core profiles at a common age?
The same maps underlie every row above. They add no evidence
about repeatability in water.

**Measuring it.** Pair each known displacement through the filled
tank with its raw positions, both calibration endpoints, direction
and reading. Repeat the same steps on both approaches through
zero, both band edges and the half-step wrap. At opposite known
offsets compare the wrapped reading errors. A common signed error
would flag a possible zero bias. Compare the two observed category
edges against a separately checked zero. Unequal distances suggest
an asymmetric band. Revisit the same steps over time to check drift.
The two edges alone cannot distinguish a shifted zero from unequal
thresholds.

A known offset must itself satisfy both tests. Finding some other
offset that fits the report cannot validate a calibration step.
Check horizontal alignment and independent redrawing separately.
The example boundaries establish no measured accuracy, error
probability or equipment tolerance.

[Exact conditions](r430/REPLAY.md#exact-conditions) · [Independent proof](r430/REPLAY.md#independent-proof-over-the-continuum) · [Clean replay](r430/REPLAY.md#clean-replay) · [Next task](../../SESSION_HANDOFF.md#next-task)
