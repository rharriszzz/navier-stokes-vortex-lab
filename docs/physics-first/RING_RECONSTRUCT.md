# Recover the missed estimate from the same sixteen readings

**Scientific R362 · Request R392 · 23 December 2026**

**All 36 tested combinations passed when we used the known size of each velocity reading.** At the [placement that missed](RING_WINDOWS.md) the 1% target, the error dropped from 1.02176% to 0.97353% of the partner’s slowing. Even the upper limit with numerical sensitivity was below 0.97503%.

We used the same data, the same sixteen nearby squares and the same calibration throughout. Only the calculation that converts the readings into a velocity on the outline changed.

![For squares as wide as the grid spacing, matching their averages reduces the error for all four placements at 7 mm and increases it for all four at 9 mm.](r362/reconstruct.png)

## How to use the area of the reading

A square can report a different velocity from the one at its center when the velocity bends across it. We fit a local cubic polynomial in each coordinate. We require its average over each of the sixteen squares to equal the corresponding reading. Then we evaluate the polynomial at the point on the outline.

There is a simple way to do this along a row. Interpolate the four averages as usual. Subtract the curvature of that cubic multiplied by the squared width of a reading divided by 24. Use the same operation along the columns. The two steps give the same answer as solving directly for the polynomial that matches all sixteen averages. [Derivation and checks](r362/REPLAY.md)

## How close the estimates came

| Square width | 7 mm gap | 8 mm gap | 9 mm gap | Within 1% |
|---|---:|---:|---:|---:|
| Point | 0.96998% | 0.04434% | 0.92890% | 12/12 |
| 0.5 mm | 0.97503% | 0.05110% | 0.93609% | 12/12 |
| 0.25 mm | 0.97128% | 0.04607% | 0.93076% | 12/12 |
| 0.125 mm | 0.97031% | 0.04478% | 0.92937% | 12/12 |

*Largest absolute percentage error over four positions, including numerical sensitivity and rounded up. Spacing is 0.5 mm throughout. Point measurements are controls. Both outlines enclose half the release circulation.* [All estimates](r362/comparison.csv)

At 7 mm, averaging pushed the original estimate in the wrong direction. Accounting for the area of a reading helped. At 9 mm the perfect map already underestimated slowing. Averaging had partially hidden that bias. Removing the averaging effect made the final error larger at all four positions with the largest squares.

| Quantity compared before and after | Smaller error | Larger error | Unresolved change |
|---|---:|---:|---:|
| Difference from the perfect map | 9 | 2 | 25 |
| Difference from the partner effect against isolation | 10 | 6 | 20 |
| Circulation along each outline | 72 | 0 | 0 |

These counts use the three positive widths. In three cases the estimate got closer to the perfect map and further from the partner effect. The [two errors](r362/gains.csv) answer different questions. The [circulation check](r362/side_gains.csv) also improved, but it still came out low. The central errors on the individual outlines ranged from about 0.061% to 0.100% below 1,800 mm²/s.

The four placements test zero or half-cell shifts in both coordinates. Other shifts remain open for square readings. The earlier [all-position point result](RING_TRANSFER.md), [bilinear misses](RING_GRID.md), [uncorrected square miss](RING_WINDOWS.md) and [outer-contour miss](RING_MAP.md) stand. The calculation assumes precise averages on known squares and known outlines in the ideal release model. It does not establish accuracy in an experiment.

[Method and replay](r362/REPLAY.md) · [Plan](r362/PLAN.md) · [Input identity](r362/identity.csv) · [Rim results](r362/charged.csv) · [Uncertainty](r362/uncertainty.csv) · [Controls](r362/controls.json) · [Resources](r362/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
