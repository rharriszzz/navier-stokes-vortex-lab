# Can the grid start anywhere?

**Scientific R358 · Request R392 · 23 December 2026**

**Yes, for the three modeled gaps.** Even at the tightest gap, 7 mm, the error stays below 0.97941% of the partner’s initial effect on spreading. This includes grid positions between all the [earlier samples](RING_PHASE.md). There is very little room left for any other error at that gap.

We assumed accurate point readings of the two in-plane velocity components on a square grid every 0.5 mm. The grid may slide in any direction while staying parallel to the laboratory axes. Use the same grid on both sides, the [sixteen-point cubic rule](RING_CUBIC.md) and the known outlines enclosing half the circulation.

![The horizontal sampling change is negative and the vertical one positive. Combined error stays within one percent at the three gaps.](r358/offsets.png)

## What a shift could change

| Gap | Lower error limit | Upper error limit | Room inside 1% (points) |
|---|---:|---:|---:|
| 7 mm | +0.89627% | +0.97941% | 0.02059 |
| 8 mm | −0.04606% | +0.05594% | 0.94406 |
| 9 mm | −0.94304% | −0.81922% | 0.05696 |

*Positive means overestimating the slowing caused by the other ring. Negative means underestimating it. Limits include numerical sensitivity and round outward. Remaining room rounds down.* [Full intervals](r358/comparison.csv)

The main error at 7 and 9 mm was already present with a [perfect velocity map](RING_MAP.md). The correction for converting a difference between the two sides into the partner’s effect was fixed at the 8 mm gap. We kept it fixed throughout. Sliding the grid cannot remove that bias. At 8 mm either sign remains possible.

## Why the two directions matter

At 7 mm, sampling along the horizontal axis alone changes the signed error by roughly −0.069 to −0.038 percentage points. Sampling along the vertical axis alone changes it by about +0.037 to +0.068 points. Taking absolute values too early would throw away the cancellation that lets us answer the question.

We started from the perfect map, kept the sign of each change and used the most unfavorable combination. We allowed extra error for every untested position, for integrating along the two outlines and for the [part involving both directions together](RING_MIXED.md). Reconstructing all 192 previous measurements by adding the separate parts agreed with the original readings to within 1.60 × 10⁻⁸ mm²/s.

The bounds apply mathematically to the represented outlines and velocity field. We checked the numerical sensitivity of the connection to the modeled release separately. The result concerns the instant of release. It leaves out grid rotation, averaging over a finite area, noise and finding the outlines from the data. The [bilinear misses](RING_GRID.md) and [75% circulation miss](RING_MAP.md) still stand. The other six archived variations in strength, core size and tilt remain to be checked on the translated grid.

[Method and reproduction](r358/REPLAY.md) · [Preset rules](r358/PLAN.md) · [Changes along each axis](r358/ranges.csv) · [Error allowances](r358/charges.csv) · [Reconstruction](r358/checks.csv) · [Sensitivity](r358/uncertainty.csv) · [Controls](r358/controls.json) · [Resources](r358/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
