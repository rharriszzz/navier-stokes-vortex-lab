# Can unequal edges change which saved counts suffice?

**Scientific R431 · Request R443 · 29 December 2026 UTC**

**Yes. In one modeled example, moving only the negative edge
changes the answer from one count to four.** Keep the same
unresolved direction, reading of +0.35 µm and positive edge at
+0.10 µm. With the negative edge at −0.199 µm the lower facing
count rules out a match. At −0.200 µm even the two selected
counts can agree. The difference comes from a single point.

This comparison keeps the zero fixed and uses two known distances
to the edges of the band called *unresolved*. The [previous
comparison](RING_LAG_REPORT.md) used the same distance on both
sides. The limits below concern the ten modeled maps. We have
no measured edge locations in water.

![The unresolved report in B is impossible below both thresholds. Reaching the positive threshold alone requires one count, the negative alone requires none, and reaching both requires four. In A the positive edge has no effect.](r431/lag_edges.png)

## What counts as a match?

At a gap of 9 mm, two tracings of the outlines on one velocity
map give two estimates of how much the partner slows a vortex
ring's initial spreading. In an **accurate pair** both estimates
come within 1% of that modeled slowing. In an **incompatible
pair** no single slowing fits both estimates to 1%, even allowing
for numerical error. Can those two kinds of pair leave exactly
the same saved record on the same map?

Keep the starting heights and four signed movements on one
stationary grid with 0.8 µm between marks. Also consider saving
the numbers of steps across the 1 µm reference gaps below or
above a center on each side. The four choices are nested.

| Fewest counts | What needs to have been saved |
|---|---|
| 0 | Starts and movements suffice |
| 1 | Add the lower facing count |
| 2 | Also add the upper far count |
| 4 | Keep both gaps on both sides |
| Even 4 can match | All four counts can agree |

Separation rules out this ambiguity. It cannot establish accuracy.
If we saved two counts and the audit calls for four, the other
two are unavailable.

The figure requires agreement on both signed changes in
circulation as well. After checking the movements this leaves
three possible matches, all on Narrow, one at each averaging
width of 0, 0.1875 and 0.5 mm. The [reader](r431/REPLAY.md#reader)
also checks positions alone, known or hidden horizontal alignment
and the separate comparison with an identified original.
It distinguishes an impossible report from a missing signed
link, separation and a match.

## How a negative point can appear at a positive reading

The true offset is the far vertical grid phase minus the facing
one. Offsets a whole step apart give the same alignment. Use
values from −0.4 up to but excluding +0.4 µm. An unresolved
direction includes both edges. A negative or positive direction
must go strictly beyond its edge. The direction describes the
**true offset**, which can differ from the reading.

In **example B**, the true offset has magnitude at most 0.20 µm.
Both reference centers are at −s, with s between −0.001 and
+0.001 µm. Each explanation can have its own s in that interval.
A reading of +0.35 µm with error at most 0.25 µm reaches from
+0.10 through +0.60 µm. Subtract one grid step from the part
past the wrap. The upper end becomes **−0.20 µm**, exactly
at the true bound. Before using the direction, the only possible
offsets are that one negative point and [+0.10, +0.20] µm.

| Negative edge distance | Positive edge distance | What the unresolved answer retains | Fewest counts |
|---|---|---|---|
| Below 0.20 | Below 0.10 | Nothing | Impossible report |
| Below 0.20 | At least 0.10 | Only positive offsets | 1 |
| At least 0.20 | Below 0.10 | Only −0.20 | 0 |
| At least 0.20 | At least 0.10 | Both signs | 4 |

At the crossing of the two thresholds, only +0.10 and −0.20 µm
remain. A [constructed match](r431/REPLAY.md#the-two-offsets-in-example-b)
uses one for each explanation. Both give starts (−1, 0), movements
(0, 2, 0, −2) and saved counts (2, 1). The lower far count is
2 in one explanation and 1 in the other. The full record
separates the pairs. If the allowed error increases to 0.251 µm,
nearby offsets enter and all four counts can agree.

The [full reading ranges](r431/REPLAY.md#all-readings-in-two-examples)
show how unusual this point is. With the error allowance back
at 0.25 µm, the two selected counts suffice immediately below
and above +0.35 µm. At exactly +0.35 µm they leave three matches.

Horizontal alignment matters too. At the crossing, with positions
alone and hidden alignment, **20 matches** remain with all four
counts. With known alignment there are none. The three signed
comparisons in the figure give the same verdict with either
horizontal assumption.

## When only one edge matters

In **example A**, take s from −0.35 to −0.25 µm and bound the
true offset by 0.25 µm in magnitude. The negative report
−0.175 µm with error at most 0.0255 µm permits offsets from
−0.2005 to −0.1495 µm before the direction test.

* With the negative edge less than 0.15 µm from zero, all four
  counts can match.
* At 0.15 µm and up to but excluding 0.2005 µm, two counts suffice.
* At 0.2005 µm or beyond, the report is impossible.

Moving the positive edge never affects a negative report. The
same independence holds with the signs exchanged. For an unresolved
report either edge can matter. At zero in both examples, even
arbitrarily small **positive** distances on both sides and a
positive error allowance can leave all four counts ambiguous.
Making one distance exactly zero can change the answer.

## How many distinct pairs can match?

Across all reports, some comparisons reuse the same accurate pair.
A disjoint family uses each incompatible pair and each accurate
pair at most once. **For any one saved choice, a single report
can still attain the largest disjoint family** on every map and
overall. We proved this for all allowed settings on these maps.
It does not mean every report reaches that size.

In [one example](r431/REPLAY.md#one-report-and-the-disjoint-maximum)
with positions alone and no extra counts, 66 comparisons can
match across reports. The busiest single report gives 50
matches, only 20 disjoint. Another gives 46 matches with
30 disjoint, the maximum. The report reaching the maximum
with four counts has to be different.

## What is hardest to do in water?

**Producing the flow.** I would first compare launches at the
same age. Do gap, tilt, circulation and the core profiles repeat
together? In the [9 mm model](OVERVIEW.md) the partner reduces
initial spreading by 8.28 mm²/s while the enclosed area still
grows at 0.50 mm²/s. Even a precise estimate of slowing cannot
by itself show shrinkage. This study uses the same releases
and adds no evidence about launch repeatability.

**Measuring it.** Through the filled tank, pair known opposite
displacements about an independently checked zero. Save the raw
positions, direction, reading and both calibration endpoints.
For instance, if +x is positive and −x is unresolved, with
0 < x < 0.4 µm, the positive edge lies closer than x and the
negative one is at least x away. The known positions themselves
must also agree with the readings within the error allowance.

Repeat in both directions through zero, both edges and the wrap.
Check for a common signed reading error, a change on reversing
the approach or a change over time. Those observations can help
distinguish a shifted zero, approach dependence and drift from
unequal edges. The two edge locations alone cannot do so. Check
horizontal alignment and independent redrawing separately.
None of the model boundaries establishes equipment tolerance,
measured precision or a probability of error.

[Edge conditions and reading ranges](r431/REPLAY.md#exact-conditions) · [Independent proof](r431/REPLAY.md#independent-proof-over-the-continuum) · [Tables](r431/REPLAY.md#reading-the-tables) · [Clean replay](r431/REPLAY.md#clean-replay) · [Next task](../../SESSION_HANDOFF.md#next-task)
