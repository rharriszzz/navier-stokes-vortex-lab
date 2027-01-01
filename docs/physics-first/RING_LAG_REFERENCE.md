# Which scale located the endpoints?

**Scientific R438 · Request R454 · 1 January 2027 UTC**

**Two calibrations can agree on every possible position of
the physical zero, even in order, and disagree about whether
one saved count suffices or four are needed.** The difference
is which instrument located the ends of each step.

Suppose a scale is displaced by an unknown amount u throughout
a series of checks. It supplies the zero readings. Did an
independent reference locate the endpoints, or did the same
scale supply those positions too? In the second case u cancels
when subtracting readings. The physical zero still has to fit
inside an interval located independently of that scale.

## Two readings of zero

Take two checks in [modeled Narrow B](r438/REPLAY.md#the-strict-corner).
Each indicates 0. Write z for the actual position of the zero
at a check. In these examples a misleading match that survives
two reference counts needs a strict upward crossing. At the
same u, the first position must be below a threshold and the
second above it.

* With **fixed endpoints**, the threshold is +0.010 µm.
* With **endpoints on the same scale**, the threshold in
  physical coordinates is +0.010 µm **plus u**.

![Two panels show the allowed physical positions at each common correction. On the left the readings allow an upward crossing only of the fixed threshold. On the right the physical radius allows a crossing only of the threshold that moves with the scale.](r438/lag_reference.png)

On the left, use u = +0.010 µm. The physical zero can rise
from +0.005 to +0.015 µm. That crosses +0.010 µm. Subtract u
from both positions and the indicated values are −0.005 and
+0.005 µm. The readings confine them to that small interval
for **every** u.

On the right, the physical radius is only 0.010 µm. No position
can exceed +0.010 µm. With u = −0.005 µm a rise from 0 to
+0.010 µm gives indicated values of +0.005 and +0.015 µm.
This time **the indicated values cross**.

Within each example the two interpretations allow exactly
the same combinations of u and physical positions before
applying the target record. This holds for the entire sweep
of the bound on u. A zero that never moves fits both examples.
The sharp limits on a rise are 0.010 and 0.020 µm respectively.
Even knowing all the possible signed changes leaves the
reference question open.

## What does a count buy us?

Can two accurate estimates of how much a partner ring slows
initial spreading leave the same record as two incompatible
estimates on that map? An incompatible pair admits no single
value within the 1% criterion, allowing for numerical uncertainty.

Keep both starting heights and four signed movements on a
0.8 µm grid. In the figure also keep both signed changes in
circulation. A count measures the number of grid steps between
two reference marks. Compare saving none, the lower facing
count, that count and upper far, or all four. A choice suffices
when it rules out a match at **every** allowed setting. Only
the fields actually saved can distinguish an existing record.

| Two-check example in the figure | Fixed endpoints | Same scale |
|---|---:|---:|
| Readings limit the zero | 4 counts | 1 count |
| Physical radius limits the zero | 1 count | 4 counts |

Both horizontal alignments give these results. With positions
alone and hidden alignment the corresponding choices are
two counts on the easier side and a possible match even with
four on the harder side.

Run these examples from the repository root in the
[replay environment](r438/REPLAY.md#clean-replay). Look for
the **least** column and the corrections allowed in tile 4.

    python -BS -m physics_first.ring_lag_reference_query --scenario B-shared@1/200 --beta .01 --measurement combined --counts lower --paths --ids --limit 0
    python -BS -m physics_first.ring_lag_reference_query --scenario B-radius --beta .005 --measurement combined --counts lower --paths --ids --limit 0

## Which checks matter?

In the [five-check records](r438/REPLAY.md#two-narrow-records)
keep an individual allowance of 0.010 µm and a shared correction
of at most 0.015 µm. With fixed endpoints we need the zero
reading at check 3 and at least one of the two exact end
checks to retain the cheaper choice. With one scale the middle
reading alone suffices. It directly limits where the zero
lies relative to the indicated endpoints. The result covers
all 32 subsets in each record.

With a [missing middle reading](r438/REPLAY.md#an-unread-middle)
and an independent radius of 0.020 µm, the result can reverse.
The fixed endpoints keep the cheaper choice. With one scale,
**any positive correction bound** suffices to lose it. The
endpoints at the unread check still move with the scale.

The comparison also distinguishes [how many matches can occur
together](r438/REPLAY.md#sixteen-twenty-or-twenty-six). With
positions alone, hidden alignment, all four counts and two
exact zero indications, the fixed interpretation can give
26 disjoint matches across settings and at most 20 at one.
The same scale permits only 16 in that example. All maps in
a simultaneous claim use one calibration.

In [60 of the 267 earlier cases](r438/REPLAY.md#what-changed-across-the-examples)
the least sufficient choice changes somewhere both targets
are feasible. In 28 it changes even where the complete sets
of physical positions and corrections agree. All 60 changes
favor using the same scale. The four planned radius controls
give extra settings in the opposite direction and three
change a minimum. These are constructed comparisons. Their
frequencies give no experimental probabilities.

## What is hardest to do in water?

**Producing the flow.** Can we reproduce the gap, tilt,
circulation and core profiles together across launches at a
common age? At 9 mm the [model](OVERVIEW.md#how-far-are-we-from-doing-this-in-water)
gives about 8.28 mm²/s less spreading while enclosed area still
grows by about 0.50 mm²/s. The calibration comparison adds no
evidence about repeatability or later motion.

**Measuring it.** Can a reference visible through the filled
tank distinguish displacement of the scale from movement of
the zero? Keep the source of **each endpoint, each zero
indication and the allowed physical interval**. Retain raw
positions, intervals, uncertainties, times, order, missing
readings, directions and circular readings. Preserve the
sign of each change. Check approach effects, drift, horizontal
alignment and independent redrawing separately. A quiet fit
cannot establish stability between checks. No accuracy, drift
rate or equipment tolerance was measured here.

[Record and proof](r438/REPLAY.md) · [Reader](r438/REPLAY.md#reader) · [Tables](r438/REPLAY.md#reading-the-tables) · [Checks](r438/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
