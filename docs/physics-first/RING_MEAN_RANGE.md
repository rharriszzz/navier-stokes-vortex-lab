# How much does grid position matter when a reading covers a square?

**Scientific R364 · Request R392 · 23 December 2026**

**At all three modeled gaps we can keep the error below 1% wherever the grid starts.** This holds for any common reading width from a point to a 0.5 mm square on the same 0.5 mm grid. We must know the width and use it when [fitting the cubic](RING_RECONSTRUCT.md) to the sixteen neighboring readings. The known outlines enclose half the circulation.

![Error ranges for the three modeled gaps and a closer view of the 7 mm range with the 16 earlier placements and widths.](r364/mean_range.png)

## How close to the limit?

| Gap | Lower error limit | Upper error limit | Room inside 1% (points) |
|---|---:|---:|---:|
| 7 mm | +0.89298% | +0.98215% | 0.01785 |
| 8 mm | −0.04952% | +0.05982% | 0.94018 |
| 9 mm | −0.94670% | −0.81404% | 0.05330 |

*Positive means overestimating how much the other ring slows the initial spreading. Negative means underestimating it. Limits include numerical sensitivity and round outward. The room left rounds down. These are bounds, so the actual error may cover a smaller range.* [Full comparison](r364/comparison.csv)

At 7 mm the error of the [ideal velocity map](RING_MAP.md) already reaches about +0.93819%. The correction factor was calibrated at 8 mm and stayed fixed. Even a perfect choice of grid position cannot eliminate the bias at either 7 or 9 mm within this model.

The difference between using and ignoring the width matters. At 7 mm, treating full squares as point readings gave a [measured miss of +1.02176%](RING_WINDOWS.md) at one position. Using the width on those same readings gave +0.97353%. The new result covers all the intermediate positions and widths as well. It leaves very little room for additional error at that gap.

## How can we check every position?

We separated the horizontal and vertical effects, keeping the signs of the changes on the two sides of the ring. Each direction needed 32,768 grid positions and an allowance for the gaps between them. We also allowed for the [interaction between directions](RING_MEAN_BOUND.md). The two directions must have the same square width. Writing the changes as polynomials in the squared width let us enclose all widths together.

The extreme limits in the calculation come from the full square width at every gap. For example, the two individual directions predict the greatest overestimate at 7 mm near shifts of 0.0146 mm horizontally and 0.2382 mm vertically. The interaction could move the actual maximum. A direct calculation of the full measurement there would test this prediction.

The analytical part applies to the represented outlines and velocity field. The separate checks on numerical sensitivity include two ways of computing the outlines, changing spatial and angular resolution and rebuilding all 48 earlier measurements. The largest discrepancy in the rebuilt estimate was below 1.73 × 10⁻⁸ mm²/s.

This concerns initial velocities on a grid aligned with the laboratory axes. It assumes exact square averages and known outlines. Rotation, nonuniform weighting, uncertainty in width, measurement noise and finding the outlines from data remain open. The six other [point-grid releases](RING_TRANSFER.md) still need checks for finite squares. The [bilinear results](RING_GRID.md), 75% outline miss and earlier unresolved signs stand.

[Method and reproduction](r364/REPLAY.md) · [Plan](r364/PLAN.md) · [Axis ranges](r364/ranges.csv) · [Width controls](r364/widths.csv) · [Independent comparisons](r364/probes.csv) · [Earlier measurements](r364/checks.csv) · [Controls](r364/controls.json) · [Resources](r364/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
