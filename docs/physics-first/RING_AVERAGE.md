# How much does the area of a velocity reading matter?

**Scientific R360 · Request R392 · 23 December 2026**

**A square half a millimetre wide nearly exhausts the 1% target at the 7 mm gap.** With the center of every reading exactly on the known outline, the estimated slowing was 0.99243% too large. Including numerical sensitivity puts the upper limit at 0.99394%. This leaves only 0.00606 percentage points for other errors.

Here a reading is the average of the water velocities inside a square in the symmetry plane. We can put its center anywhere on the outline, so this calculation isolates the effect of averaging. The [previous grid calculation](RING_TRANSFER.md) used exact point readings at regularly spaced locations. Using both a grid and finite squares is a separate question.

![The change in error is nearly proportional to square area. The 7 mm gap has the largest change and reaches 0.99243% error for a 0.5 mm square.](r360/average.png)

## The three gaps

Keep both half-circulation outlines fixed at their original locations. Use the same laboratory axes and the same [calibration](RING_CALIBRATION.md) for the difference in water flow between the two sides of the ring. Compare with the partner’s effect on spreading at release.

| Full width | 7 mm gap | 8 mm gap | 9 mm gap |
|---|---:|---:|---:|
| Point | 0.93970% | 0.00594% | 0.88473% |
| 0.5 mm | 0.99394% | 0.05269% | 0.84376% |
| 0.25 mm | 0.95326% | 0.01762% | 0.87450% |
| 0.125 mm | 0.94309% | 0.00886% | 0.88217% |

*Largest absolute errors including numerical sensitivity, rounded up. All nine finite widths and gaps passed. The point row checks the [original estimate](RING_MAP.md).* [Signed results](r360/comparison.csv)

Averaging over a 0.5 mm square shifts the estimate toward more slowing at each gap. At 7 mm the inward flow on the facing side rises by 0.00647 mm²/s. The central estimate of the far-side change is about 0.000046 mm²/s inward, too small to resolve its direction. Their corrected difference adds 0.05424 percentage points to the error. At 9 mm the original estimate was low, so the extra slowing brings it closer to the reference.

## Why halving the width helps

In a centered square, the contributions of a uniform velocity slope cancel between opposite points. The first change comes from curvature of the velocity across the square. It scales with the square of the width. At 7 mm the central change dropped from 0.05424 to 0.01356 percentage points when the width halved. The difference between the full calculation and the leading prediction was too small to resolve for any of the nine estimates. Several of the smaller changes themselves have unresolved signs.

A second measurement reveals how much smoothing occurred. Integrating velocity **along** each outline should give 1,800 mm²/s of circulation with exact point readings. With 0.5 mm averaging it gave about 1,787.1 mm²/s on both sides for all three gaps. The outlines were never moved to undo that loss. [Changes in flow and circulation](r360/changes.csv)

A uniform square is a model for a reading. It does not describe a particular instrument. These results concern the initial velocities in the specified releases. They leave grid positioning in combination with averaging, noise, finding the outlines and evolution over time open. The [bilinear misses](RING_GRID.md) and the [outer-contour miss](RING_MAP.md) stand.

[Derivation and replay](r360/REPLAY.md) · [Plan](r360/PLAN.md) · [Rim results](r360/rims.csv) · [Controls](r360/controls.json) · [Independent velocities](r360/probes.csv) · [Sensitivity](r360/uncertainty.csv) · [Resources](r360/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
