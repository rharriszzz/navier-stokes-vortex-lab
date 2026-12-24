# Sixteen nearby readings cleared the 1% target on all three grids

**Scientific R355 · Request R392 · 23 December 2026**

The same grid of velocities can give us a better reading of the water crossing each outline. At each point on a rim we used a **four-by-four square of velocity samples** to estimate how the velocity curves between grid points. With the grid spacing, water and outlines unchanged, the largest error on the 0.5 mm grid fell from **1.276% to 0.968%** of the partner’s slowing.

The cubic rule passed all 36 comparisons. This includes the three misses and one unresolved placement with the [four-corner rule](RING_GRID.md). It also made the circulation reading more accurate on all 72 outlines. The four grid placements are a limited test. We cannot yet choose a spacing that works for every placement.

![Largest errors from bilinear and cubic sampling, with an example of a smaller sampling error removing cancellation at 9 mm.](r355/cubic.png)

## How to read a single picture

At release use the two known outlines on opposite sides of the left vortex ring. Each encloses half the release circulation. For each velocity component, use a cubic through four consecutive samples along one grid axis. Repeat along the other axis on the four intermediate values. The 16 samples include the original cell and one more row or column on each side. This needs a wider view of the water. It uses the same spacing between samples.

Integrate the outward flow around each outline. Apply the [same correction](RING_CALIBRATION.md) to the facing minus far difference. Compare with the partner’s effect on the [total rate of area change](RING_SENSITIVITY.md) relative to isolation. The release gaps are 7, 8 and 9 mm. Both outlines share a grid with zero or half a cell of offset in each direction.

| Spacing (mm) | Passed at 7 mm | At 8 mm | At 9 mm | Misses | Unresolved | Largest error including sensitivity |
|---|---:|---:|---:|---:|---:|---:|
| 0.5 | 4/4 | 4/4 | 4/4 | 0 | 0 | 0.9700% |
| 0.25 | 4/4 | 4/4 | 4/4 | 0 | 0 | 0.9404% |
| 0.125 | 4/4 | 4/4 | 4/4 | 0 | 0 | 0.9398% |

*The last column rounds the largest absolute endpoint upward. The figure shows central values. Ten small residuals at 8 mm have unresolved signs. Their distance from the 1% threshold is clear.* [Signed comparisons](r355/comparison.csv)

The largest shortfall in circulation on the coarsest grid fell from 1.489% to 0.067%. On the finest grid it fell from 0.091% to 0.00025% to the precision shown. For flow across an individual outline, 58 absolute errors fell and 14 changes were too small to resolve. [All side comparisons](r355/side_gains.csv)

## Why a better reading can make the estimate worse

There are two comparisons. How close is the measurement to the [ideal velocity map](RING_MAP.md)? And how close is the final estimate to the effect of the partner? The ideal map itself has a small bias, so those questions can have different answers.

| Spacing (mm) | Sampling better | Worse | Unclear | Final better | Worse | Unclear |
|---|---:|---:|---:|---:|---:|---:|
| 0.5 | 9 | 1 | 2 | 7 | 4 | 1 |
| 0.25 | 6 | 0 | 6 | 5 | 2 | 5 |
| 0.125 | 0 | 0 | 12 | 2 | 2 | 8 |

*Each comparison uses the absolute percentage error with the partner’s effect as denominator. A change is unclear if the numerical sensitivity reaches a quarter of its magnitude. At 0.125 mm the sampling changes are small compared with the combined sensitivities of the two differences.* [Gains and bounds](r355/gains.csv)

In **five** cases the sampling error fell while the final error grew. Take a 9 mm gap, 0.5 mm spacing and a shift of half a cell in x. The ideal map underestimates the slowing by 0.883%. Bilinear sampling adds +0.403 percentage points, partly cancelling that bias. Cubic sampling adds −0.044 points. The final error grows from 0.480% to 0.927% in magnitude. Both estimates pass.

Cancellation can also occur **between the two sides**. At 7 mm on the coarsest grid shifted in z only, the four-corner errors contribute +0.10166 and −0.09045 points to the corrected estimate. They nearly cancel. The cubic contributions are smaller individually, +0.01383 and +0.01645 points, yet they add. This is the one resolved increase in sampling error. The result is still within 1%.

All these measurements assume exact nodal velocities, known half-circulation outlines, constant density and the instant of release. The earlier 7 mm failure at 75% circulation stands. Other placements, measurement errors, recovering outlines, duration and whole-ring behavior remain open.

[Preset rules](r355/PLAN.md) · [Method and replay](r355/REPLAY.md) · [Rims](r355/rims.csv) · [Settings](r355/budgets.csv) · [Sensitivity](r355/uncertainty.csv) · [Controls](r355/controls.json) · [Resources](r355/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
