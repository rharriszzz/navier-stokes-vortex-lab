# Does reusing a saved outline change which tracings match first?

**Scientific R402 · Request R415 · 26 December 2026**

**Yes. The first match moves from 0.2165 to 0.3333 µm of allowed
error in the spacing.** A different set of four tracings now matches
first. Both results require the changes in circulation around the two
outlines to agree as well. The new bound corresponds to **1/6 µm per
saved coordinate** along the direction of flight.

We want to measure how much a second vortex ring slows the spreading
of the first. We estimate this from flow across two outlines, one
facing the other ring and one on the far side. Two people tracing the
same image can disagree. Can their readings reveal when the disagreement
is too large for both estimates to be within 1% of any common slowing?
We compare these **incompatible pairs** with pairs where both estimates
are within 1% of the modeled slowing.

Each tracing combines two outlines. [Previously](RING_CONTACT.md) we
allowed an error up to h in the spacing saved for each tracing. Now
save each outline coordinate once, with error up to h/2 in either
direction. Subtract the far coordinate from the facing coordinate.
The spacing can still be off by h, but every reuse of an outline carries
the **same** error. Only the stored numbers change. The physical outlines,
velocities and estimates of slowing stay fixed.

![The earlier example shares the whole far movement. It now needs 0.866 µm of spacing error. The new first match shares one facing endpoint and needs 0.333 µm.](r402/reuse.png)

## Why a larger gap closes first

On the Narrow grid with point readings, the [earlier example](RING_CONTACT.md#how-four-errors-close-one-gap)
compares tracings 3 → 19 with 23 → 24. Both far outlines go from down
to up. Subtract the two changes and the far contribution cancels,
including its error. Only two facing coordinates can close the
0.866 µm gap. Each can contribute h/2. That particular match now
needs **h = √3/2 µm**, four times its earlier bound.

The **new first match** starts with a larger gap of 1 µm. The two
facing movements end at the same upper position. Its error cancels.
That leaves two facing starts and four far positions, each able to
close up to h/2 of the gap. Together they can close 3h.

| Tracings | Estimates of slowing in mm²/s | Actual spacing change | Recording contribution | Reported change |
|---|---:|---:|---:|---:|
| 17 → 21, incompatible | 8.115 → 8.292 | +2.732 µm | −0.500 µm | +2.232 µm |
| 0 → 23, both accurate | 8.203 → 8.315 | +1.732 µm | +0.500 µm | +2.232 µm |

At **h = 1/3 µm**, the reported changes can both be √3 + 1/2 µm.
The two circulation changes can also agree, at about −636.770 µm²/s
on the facing side and −210.223 µm²/s on the far side under the
[shared numerical allowance](RING_ALLOWANCE.md). The table rounds the
[unchanged slowing estimates](r387/assignments.csv) and the lengths.
Tracing 0 gets the same allowance as any other tracing in this problem.

[Exact construction](r402/REPLAY.md#the-new-match-on-narrow) · [Every first contact](r402/contacts.csv) · [What happened to the earlier matches](r402/prior.csv)

## How do we know nothing matched sooner?

Across the ten maps, [377 comparisons](r402/thresholds.csv) can match
both signed circulation changes. The required order of the tracings
fixes the starting gap in spacing. Group the comparisons by how much
of that gap the recording errors can close.

| Most the errors can close | Comparisons | Smallest gap in µm | First h in µm |
|---|---:|---:|---:|
| h | 66 | √3/2 | √3/2 ≈ 0.8660 |
| 2h | 177 | 1 | 1/2 = 0.5000 |
| 3h | 119 | 1 | **1/3 ≈ 0.3333** |
| 4h | 15 | 2√3 | √3/2 ≈ 0.8660 |

Divide each smallest gap by the multiplier in the first column.
The third row wins. The same four tracings reach it on each of the
three Narrow maps. The eight comparisons with the very smallest
gap all fall in the first row. Reuse raises the required h for
**335 of 377** comparisons and leaves the other 42 unchanged.
[Bounds by group](r402/support.csv) · [Why a bound cannot decrease](r402/REPLAY.md#inclusion-in-the-earlier-model)

## What if the original is known?

Now subtract the known original first and give its spacing zero
error. Compare a missed estimate with an accurate one. These groups
differ from the incompatible and accurate pairs above. The original's
two coordinates can still share an offset. On Narrow, that freedom
lets 0 → 2 and 0 → 18 both report −0.250 µm while their circulation
changes agree. The first bounds for this problem stay the same.

At the earliest h for each row, count every match that can occur
individually. Then require **one assignment per map** for all the
matches counted together. Disjoint matches also cannot reuse a
record, meaning one comparison of two tracings.

| Reference | Required changes | Earlier h in µm | New h in µm | Individual | Together | Disjoint together |
|---|---|---:|---:|---:|---:|---:|
| Two tracings | Spacing | 0.2165 | 0.2500 | 29 | 29 | 10 |
| Two tracings | Spacing and circulation | 0.2165 | 0.3333 | 3 | 3 | 3 |
| Known original | Spacing | 0.1830 | 0.1830 | 38 | 20 | 10 |
| Known original | Spacing and circulation | 0.2500 | 0.2500 | 3 | 3 | 3 |

Why do 38 matches become 20? On nine maps the miss at tracing 14
can match two passes. The miss at 16 can also match two passes.
Each choice for 14 requires opposite recording errors to each choice
for 16 on two saved coordinates. Only one of the two groups can hold
at once. On the remaining map only the group for 16 occurs. This
gives two matches per map, both using the same miss.
[Example and exclusions](r402/REPLAY.md#why-38-becomes-20)

If each map gets **its own first bound** with circulation required,
all 10 first matches between pairs and all 16 with a known original
can hold without record reuse. Neither Upper map admits a circulation
match at any spacing bound. These totals combine different bounds.
[Map results](r402/summary.csv) · [Totals](r402/totals.csv) · [Assignments and covers](r402/bounds.csv)

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt,
circulation and core profiles repeat at a common age across launches.
All ten maps represent a single modeled 9 mm release. The area
[still grows](RING_SENSITIVITY.md) even though the partner slows its
growth. Recording the same outlines differently gives no new evidence
about launch repeatability.

**Measuring the slowing.** Keep each outline's coordinates, identity
and common reference alongside the velocity map. Check how much the
stored numbers change when recording the same fixed outlines again.
Then compare independent redrawings of the same image. A redraw can
change the flow sampled across an outline as well as its position.
In the new first match, the facing and far outlines moved differently
even though the reported spacing changes agree. Keeping both
movements separately would let us test whether that difference helps.

These finite cases use five positions per outline. They leave 1,831
other pairs and two unresolved known-original readings outside the test
groups. Actual errors in recording, tracing and shape, calibration,
sampling, timing, wall optics, noise, tracer slip, launch variation and
duration remain open. The bounds give no camera tolerance or
experimental failure rate.

[Plan](r402/PLAN.md) · [Proof and replay](r402/REPLAY.md) · [Checks](r402/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
