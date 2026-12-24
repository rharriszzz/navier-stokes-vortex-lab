# Can one grid measure the slowing across all nine releases?

**Scientific R366 · Request R392 · 23 December 2026**

**Yes, under the modeled conditions.** The estimate stays within 1% for the nominal calibration case and all eight changes tested one at a time. This covers every position of the 0.5 mm grid and every common square reading width from a point through 0.5 mm. The closest approach is at the 7 mm gap. The bound there leaves just **0.01785 percentage points** of room.

![Signed error ranges on nine releases. The gap changes bring the estimates closest to the two limits. The calibration case is shown separately.](r366/mean_transfer.png)

## What to measure

Take one velocity map at release, with both in-plane components on a grid parallel to the laboratory axes. Use the known outlines enclosing half the circulation on the facing and far sides of the left ring. Estimate the outward flow through each outline. Subtract the far result from the facing result and multiply by the [original calibration factor](RING_CALIBRATION.md), about 1.069495.

**Use the width of the reading.** At each outline point fit a cubic in each coordinate whose square averages match the sixteen neighboring readings. Treating those same squares as points [missed the target](RING_WINDOWS.md) at 7 mm. Using their actual width [changed +1.02176% to +0.97353%](RING_RECONSTRUCT.md) without any new readings or calibration.

## What can change

The nominal case has circulation 3,600 mm²/s, core size 2 mm, gap 8 mm and tilt 30°. The other rows change only the named quantity.

| Release | Lower error limit | Upper error limit | Room inside 1% (points) |
|---|---:|---:|---:|
| Nominal | −0.04952% | +0.05982% | 0.94018 |
| Circulation −10% | −0.04936% | +0.06055% | 0.93945 |
| Circulation +10% | −0.04966% | +0.05923% | 0.94077 |
| Core 1.8 mm | −0.03667% | +0.03278% | 0.96333 |
| Core 2.2 mm | −0.00331% | +0.06081% | 0.93919 |
| Gap 7 mm | +0.89298% | +0.98215% | 0.01785 |
| Gap 9 mm | −0.94670% | −0.81404% | 0.05330 |
| Tilt 25° | +0.35907% | +0.47447% | 0.52553 |
| Tilt 35° | −0.57965% | −0.49302% | 0.42035 |

*The reference is the change in initial spreading caused by adding the partner to an isolated ring. Positive errors overestimate the slowing. Limits include numerical sensitivity and round outward. The margin rounds down.* [Underlying intervals](r366/comparison.csv)

The gap changes mattered most. Even the [ideal velocity map](RING_MAP.md) overestimates the slowing at 7 mm and underestimates it at 9 mm with this calibration. Tilt comes next. For the two strength and two core changes the absolute errors stay below 0.06081%.

## How much of this was checked directly?

For the first three releases we [bounded all positions and widths](RING_MEAN_RANGE.md) and [checked twelve new placements](RING_MEAN_DIRECT.md) by averaging the underlying velocity. At the most demanding position tested at 7 mm the measured error was +0.97381%, within the +0.98215% bound.

For the other six releases we repeated the full calculation, rechecked all 24 previous point measurements and directly integrated 1,408 square readings. We used the position that had exposed the earlier miss. All 30 measurement intervals fit inside the predicted limits. The two changes in circulation also passed 156 checks against the scaled nominal measurements and the separate viscous contribution.

These are calculations at the instant of release. The analytic bounds apply to the represented outlines and field. The connection to the modeled releases has separate numerical checks. The result assumes known outlines and exact, uniform, aligned square readings of known width. It leaves out measurement noise, errors in locating the outlines, rotation and later motion. The calculations cover the nine named releases. Combined changes and intermediate release parameters remain open. The [75% outline miss](RING_MAP.md) and [bilinear misses](RING_GRID.md) still stand.

[Thirteen studies and local timings](r366/RUN.md) · [Method and reproduction](r366/REPLAY.md) · [Plan](r366/PLAN.md) · [Measurements](r366/samples.csv) · [Checks by side](r366/checks.csv) · [Width controls](r366/axis_widths.csv) · [Scaling](r366/scaling.csv) · [Resources](r366/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
