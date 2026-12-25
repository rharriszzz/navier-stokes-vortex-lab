# Can we measure the slowing without knowing how wide each reading is?

**Scientific R377 · Request R402 · 24 December 2026**

**For six of the nine modeled releases, yes.** One correction for 0.500 mm squares keeps the error below 1% at every position of the grid, even if a reading could be anything from a point to a full square. **All 47 direct checks passed.** The calculations leave three releases open at untested positions and widths. These have a 1.8 mm core or a tilt of 25° or 35° per ring.

If the actual common width is known, [using that width in the correction](RING_MEAN_TRANSFER.md) already meets the target for all nine releases.

![Ranges of signed error. All 47 direct checks fall between −1% and +1%. The bounds extend beyond both limits for the 1.8 mm core, beyond +1% at 25° and beyond −1% at 35°.](r377/fixed_transfer.png)

## What the 1% measures

At release, the area enclosing half the starting circulation on the facing side of the nominal ring [grows at 8.780 mm²/s in isolation and shrinks at 1.380 mm²/s with its partner](RING_SENSITIVITY.md). The partner slows the spreading by **10.160 mm²/s**. One percent of that difference is about 0.102 mm²/s.

We estimate the difference from one velocity map, using the known outlines on the facing and far sides of the left ring. At each outline point we fit a cubic in each direction to sixteen neighboring readings on an aligned 0.500 mm grid. We always treat them as averages over full squares. We subtract the far side’s outward flow from the facing side’s and multiply by the same [nominal calibration factor](RING_CALIBRATION.md), about 1.069495.

Both velocity components and both outlines share one grid position and one actual reading width. Each reading is an exact point velocity or a uniform average over a centered square. The grid can shift freely in both directions.

## How the nine releases compare

The nominal pair has an 8 mm gap, 2 mm core scale, circulation of 3,600 mm²/s per ring and 30° tilt per ring. Each other release changes one property. Negative errors underestimate the slowing. Positive errors overestimate it.

| Release | Bounds for all shifts and widths | Strict 1% test | Range in direct checks | Checks passed |
|---|---:|:---:|---:|---:|
| Nominal | −0.59203% to +0.50903% | Pass | −0.05472% to +0.05134% | 4/4 |
| Circulation −10% | −0.59191% to +0.50980% | Pass | −0.08859% to +0.05164% | 5/5 |
| Circulation +10% | −0.59212% to +0.50839% | Pass | −0.08923% to +0.05066% | 5/5 |
| Core 1.8 mm | −1.25098% to +1.15402% | Open | −0.06104% to −0.00909% | 5/5 |
| Core 2.2 mm | −0.27868% to +0.24254% | Pass | −0.04620% to +0.00956% | 5/5 |
| Gap 7 mm | +0.83261% to +0.97674% | Pass | +0.89981% to +0.97532% | 3/3 |
| Gap 9 mm | −0.98574% to −0.81404% | Pass | −0.97903% to −0.82444% | 10/10 |
| Tilt 25° | −0.28724% to +1.02563% | Open | +0.32367% to +0.45289% | 5/5 |
| Tilt 35° | −1.04716% to −0.11658% | Open | −0.61808% to −0.54494% | 5/5 |

Both ranges include numerical sensitivity and round outward. A pass also requires the central margin to exceed four times its numerical sensitivity. The [7 mm](RING_SLOPE_AXES.md) and [9 mm](RING_GAP_POINT.md) rows retain the tighter bounds obtained for those gaps. The 9 mm case has the least room, just over **0.00246 percentage points** beyond the strict requirement. [Unrounded results](r377/summary.csv)

## Why three cases remain open

At 8 mm we started with the error for a full square and bounded how much it could change as the reading shrank toward a point. We allowed the largest change to occur wherever the original error was worst. Those positions can differ. The bound also adds the magnitudes of some terms that could cancel.

All seven releases at 8 mm pass at full width. At the point end, [four margins](r377/conditions.csv) fall short. For the 1.8 mm core the bound extends past both limits, even though the five direct checks stay within 0.06104%. At 25° the upper limit remains open. At 35° the lower limit remains open. **None of these bounds identifies a position where the measurement misses.**

We recovered [34 earlier estimates](r377/matched.csv) using the actual widths, then applied the full-square rule to the same velocity readings. All [34 new intervals](r377/comparison.csv) fall within their own predicted limits. At 7 mm we retained the [original placement](RING_ASSUMED_WIDTH.md) and [two other positions](RING_WIDTH_SITES.md). At 9 mm we retained [ten measurements](RING_GAP_WIDTH.md). The earlier [1.02176% miss](RING_WINDOWS.md) at 7 mm used the reverse assumption, treating full squares as points.

## What is hardest to do in water?

**Producing the flow.** I would check whether repeated launches produce the same core size, gap, circulation and tilt at the same age. Reducing the modeled core from 2.0 to 1.8 mm changes initial shrinkage into growth of 0.561 mm²/s. The partner still slows spreading by 8.211 mm²/s. A good measurement of slowing can therefore coexist with a growing core. The calculation supplies no estimate of launch variability.

**Measuring the flow.** If the launch repeats, measuring the effective averaging width could remove this particular uncertainty for all nine ideal cases. The next question in water would be whether the cameras and tracers resolve the small area change. Noise, timing error, tracer slip, reflections, wall distortion and errors in finding the outlines remain unmeasured. These bounds concern the instant of release. They give no duration of shrinkage and cover neither combined parameter changes nor intermediate releases.

[Method and replay](r377/REPLAY.md) · [Plan](r377/PLAN.md) · [Signed limits](r377/transfer.csv) · [Direct readings](r377/observations.csv) · [Checks and resources](r377/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
