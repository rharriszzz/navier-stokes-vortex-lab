# When does a shared error help?

**Scientific R437 · Request R452 · 31 December 2026 UTC**

**In modeled Narrow B, one reference count can suffice where
four would otherwise be needed.** The difference is whether
the same correction applies to five readings of the physical
zero. We also need an independent way of locating that zero
at one of the checks.

All five readings indicate 0, each with an individual
allowance of 0.010 µm. Allow an additional correction of up
to 0.015 µm either way. The raw endpoints of the first and
last checks already fix the zero at 0. Either check therefore
limits a *common* correction to ±0.010 µm. The middle zero
can reach +0.020 µm. It cannot go any farther.

A misleading match needs that middle zero **strictly above
+0.020 µm**. A separate correction at each reading would
allow it to reach +0.025 µm.

![The extra match places the middle zero at +0.02375 µm. Its allowed corrections miss those of the other four checks by 0.00375 µm. With one common correction and fixed end checks, one count suffices. With separate corrections or less precise end checks, the requirement rises to four above a correction bound of 0.010 µm.](r437/lag_bias.png)

## What are we trying to distinguish?

A pair of tracings on the same velocity map can give two
accurate estimates of how much a partner ring slows the
initial spreading of a vortex core. Another pair can give
estimates that no one value fits to 1%, even allowing for
numerical uncertainty. Could they leave the same record?

Keep both starting heights and four signed movements on
a 0.8 µm grid. In the examples above also keep both signed
changes in circulation. Each extra count gives the number
of grid steps between two reference marks. We compare
saving none, the lower facing count, that count and upper
far, or all four. The least sufficient choice rules out
a match at **every** setting consistent with the observations.
Only the fields actually saved can distinguish an existing
record.

Here are the [two Narrow records](r437/REPLAY.md#two-narrow-records)
with exact end checks, the five readings above and both
signed changes in circulation. The correction bound β can
range from 0 through 0.060 µm. Both horizontal alignments
give these answers.

| Record | One common correction, any β | Separate corrections, β ≤ 0.010 µm | Separate corrections, β > 0.010 µm |
|---|---|---|---|
| A | Two counts | Two counts | Even four can match |
| B | One count | One count | Four counts |

## Which readings matter?

In [the earlier comparison](RING_LAG_READINGS.md), an
individual reading at check 3 could suffice on its own.
Now a common offset can move that reading relative to the
raw endpoints. At β = 0.015 µm, **check 3 and either
check 1 or check 5** suffice in both records. Keeping every
reading except the middle one loses the guarantee. So does
keeping the middle reading without either end reading.
These statements cover [all 32 subsets](r437/REPLAY.md#which-readings-to-keep)
of the same five readings.

How much can the zero move? A stationary zero fits both
records. A change of 0.020 µm between consecutive checks
also fits when all five readings share the correction.
That is the largest possible change. With separate
corrections the sharp bound rises to 0.050 µm.

There is a limit to what this comparison of motion can tell
us. Allow the raw end checks to locate the zero only to
±0.010 µm. With one common correction the motion bound
**stays at 0.020 µm**, but the cheaper choice is lost.
Both zeros in a difference can move together.

Run these [reader examples](r437/REPLAY.md#reader) from the
repository root in the [replay environment](r437/REPLAY.md#clean-replay).
Read the **least** column and the lines headed **Possible u**.

    python -BS -m physics_first.ring_lag_bias_query --scenario B-middle --epsilon .01 --beta .015 --measurement combined --counts lower --ids --limit 0
    python -BS -m physics_first.ring_lag_bias_query --scenario B-interval-ends --epsilon .01 --beta .015 --measurement combined --counts lower --ids --limit 0

## What can an absolute change hide?

In [a two-check record](r437/REPLAY.md#the-same-absolute-changes),
the two interpretations allow the same individual zero
positions and **every absolute change from 0 to 0.035 µm**.
A common correction permits only a level or downward move.
Separate corrections allow an upward move. That direction
alone decides whether one count suffices or four are needed.

In [another example](r437/REPLAY.md#sixteen-twenty-or-twenty-six),
use positions alone, hidden horizontal alignment and all
four counts. With two exact indications of 0, a small
shared correction leaves 16 disjoint matches. Above
0.010 µm the union has 26, with at most 20 together.
Separate corrections let all 26 occur at once. A different
correction for each map would overstate what a single
calibration can explain.

Across the [267 fixed comparisons](r437/REPLAY.md#what-changed-across-the-examples),
switching to separate corrections changes the least
sufficient choice somewhere in 63 cases where both targets
are feasible. In another 32 comparisons it can admit a
target that the common correction excludes. These are
counts of constructed examples.

## What is hardest to do in water?

**Producing the flow.** Can launches repeat the gap, tilt,
circulation and core profiles together at a common age?
At a 9 mm gap the [model](OVERVIEW.md#how-far-are-we-from-doing-this-in-water)
gives about 8.28 mm²/s less spreading while the enclosed
area still grows by about 0.50 mm²/s. This calculation
adds no launch evidence.

**Measuring it.** Can a reference seen through the filled
tank locate the zero independently of the scale used to
read it? The benefit here depends on that independence.
Save the raw endpoint positions and intervals, each zero
reading and the sources of its uncertainty, times, order,
directions and circular readings. Check approach, drift,
horizontal alignment and independent redrawing separately.
A reference that moves with the scale needs its own test.

These are conditional results. They give no measured
accuracy, probability, equipment tolerance or bound on
motion between recorded instants.

[Rules, proofs and examples](r437/REPLAY.md) ·
[Tables](r437/REPLAY.md#reading-the-tables) ·
[Verification](r437/resources.txt) ·
[Next task](../../SESSION_HANDOFF.md#next-task)
