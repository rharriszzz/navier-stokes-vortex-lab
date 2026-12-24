# When two passing measurements combine to miss

**Scientific R361 · Request R392 · 23 December 2026**

At a **7 mm gap**, a velocity grid that worked with point readings missed the 1% target with **0.5 mm square averages**. The spacing was also 0.5 mm. Start the horizontal grid lines a quarter of a millimetre above their original positions and keep the vertical lines fixed. The estimate of the partner’s slowing becomes **1.02176% too large**. Even the lower limit with numerical sensitivity exceeds 1.02025%.

![Only the vertical half-cell shift with full-width square readings crosses 1% at 7 mm. The error already present with perfect velocities accounts for most of the overestimate.](r361/windows.png)

## What went wrong

With the [perfect map](RING_MAP.md), the estimate already overshot the effect by 0.93819%. The [grid alone](RING_OFFSETS.md) added 0.03028 percentage points in this position. [Averaging alone](RING_AVERAGE.md), centered exactly on the known outlines, added 0.05424 points. Each change on its own still left the estimate within 1%.

Adding the two changes to the original bias predicts 1.02271% error. The actual measurement puts the averaging squares at the grid nodes, then interpolates those readings to the outlines. That gives 1.02176%. The small remaining difference has unresolved sign. **The two shifts in the same direction suffice to explain the miss.** [Signed contributions](r361/effects.csv)

At the same gap and width, moving the grid half a cell horizontally instead gave 0.96244% error. Moving it half a cell both ways gave 0.99223%. All cases used the same correction, the same two known half-circulation outlines and the same sixteen-node interpolation.

## What a narrower square changed

| Full width | 7 mm gap | 8 mm gap | 9 mm gap | Within 1% |
|---|---:|---:|---:|---:|
| Point | 0.96998% | 0.04434% | 0.92890% | 12/12 |
| 0.5 mm | 1.02326% | 0.08988% | 0.88646% | 11/12 |
| 0.25 mm | 0.98330% | 0.05572% | 0.91829% | 12/12 |
| 0.125 mm | 0.97331% | 0.04719% | 0.92625% | 12/12 |

*Largest absolute error over four placements at each gap, including numerical sensitivity and rounded up. Grid spacing stays at 0.5 mm in every row. Point readings repeat earlier controls.* [All 48 estimates](r361/comparison.csv)

The miss rules out a guarantee for all translations with full-width square averages treated as point values. Both narrower choices passed the four tested placements per gap. The positions between samples at those widths are still open.

The circulation measured along each fixed outline was also low. For the largest squares, the central readings fell about 0.775% to 0.783% below the target of 1,800 mm²/s. This quantity checks the smoothed velocity field. The estimate of slowing uses the water flux **across** the outline. [Both quantities by side](r361/charged.csv)

We assumed ideal square means, known positions and constant-density water at the instant of release. Real instrument response, noise, recovering outlines and later behavior remain open. The [earlier bilinear misses](RING_GRID.md) and [outer-contour miss](RING_MAP.md) stand. A natural next test is to use the known size of the square when reconstructing velocity from the same sixteen readings.

[Derivation and replay](r361/REPLAY.md) · [Plan](r361/PLAN.md) · [Node checks](r361/nodes.csv) · [Point controls](r361/repeats.csv) · [Signed changes](r361/changes.csv) · [Sensitivity](r361/uncertainty.csv) · [Resources](r361/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
