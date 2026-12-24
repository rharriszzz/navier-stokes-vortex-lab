# Moving the half-millimetre grid in smaller steps

**Scientific R356 · Request R392 · 23 December 2026**

The four original placements could have missed a bad position between them. We moved the 0.5 mm grid in steps of **0.0625 mm** along each axis, giving 64 different positions relative to the water. All 180 new comparisons passed the 1% test. The 12 repeated comparisons gave exactly the [earlier results](RING_CUBIC.md).

The smallest margin is still at the **7 mm gap**. The largest error there reached 0.9685% of the partner’s effect, or at most 0.9700% including numerical sensitivity. A gap of 9 mm was more sensitive to a shift of the grid, yet left more room inside the target.

![Three maps of the change in estimated slowing when a common square grid is shifted across the two known outlines. A half-cell shift in x decreases the estimate and a half-cell shift in z increases it.](r356/phase.png)

## Reading the maps

The water is fixed. Both sides of the left vortex ring share a square grid of exact velocity readings. Move the grid across the two outlines that enclose half the original circulation. At each position use [sixteen nearby readings](RING_CUBIC.md) to estimate the velocity between samples. Compare the outward flow across the two outlines, and use the [same correction](RING_CALIBRATION.md) throughout.

The colors show how much the grid changes the estimate relative to the [ideal map](RING_MAP.md). The table includes the error that the ideal measurement already had. Both use the same reference, the partner’s effect on the initial rate of spreading relative to isolation. Positive errors mean too much slowing.

| Gap | Lowest signed error | Highest signed error | Largest absolute error including sensitivity | Repeats passed | New positions passed |
|---|---:|---:|---:|---:|---:|
| 7 mm | +0.9072% | +0.9685% | 0.9700% | 4/4 | 60/60 |
| 8 mm | −0.0328% | +0.0427% | 0.0444% | 4/4 | 60/60 |
| 9 mm | −0.9271% | −0.8352% | 0.9289% | 4/4 | 60/60 |

*Extremes of central values over 64 positions per gap. Absolute endpoints round upward. All margins are resolved. The direction of the small error remains uncertain at 18 of the 64 positions at 8 mm.* [All 192 signed comparisons](r356/comparison.csv)

At each gap the smallest central estimate of the slowing occurred with a half-cell shift along x alone and the largest with a half-cell shift along z alone. Both belonged to the original set. The new placements come close. At 7 mm the largest new central error is **0.9670%**, just 0.0015 percentage points from the earlier maximum. That difference is too small to establish which placement is worse after allowing for both numerical uncertainties.

## What happens when both axes move?

Take a shift along x. Measure how much it changes the estimate. Now move the grid along z and repeat the same shift along x. If the two shifts act independently, the x shift should produce the same change both times.

The largest difference between these two changes was **0.000081 percentage points or less** in the central calculations. With numerical sensitivity from all four estimates included, the largest magnitude was below **0.00545 points**. No interaction had a resolved sign. The individual shifts produce much larger changes. At 9 mm the full range across grid positions spans about 0.092 points.

This suggests a way to study the gaps between positions. If we can bound the interaction for all positions, we can investigate one axis at a time and add a separate allowance for moving both. The current result covers 192 points. A smooth-looking map alone cannot establish a bound between them.

The calculation retains the [earlier bilinear misses](RING_GRID.md), the unresolved bilinear margin and the [miss at 75% circulation](RING_MAP.md). It assumes known outlines and exact samples at release in a constant-density model. It leaves measurement errors, grid rotation, changes over time, whole-ring contraction and experimental accuracy open.

[Method and replay](r356/REPLAY.md) · [Preset rules](r356/PLAN.md) · [Rim measurements](r356/rims.csv) · [All settings](r356/budgets.csv) · [Sensitivity](r356/uncertainty.csv) · [Controls](r356/controls.json) · [Resources](r356/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
