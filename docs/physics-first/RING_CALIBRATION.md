# One correction brought the error below 1% in eight other releases

**Scientific R352 · Request R383 · 23 December 2026**

To estimate how much a second ring slows spreading, measure the initial area growth on the facing side of the first ring. Subtract the growth on its far side and multiply the difference by **1.06949**. We obtained that factor from one release. It reduced the error in **all eight other releases** when we checked against a matching ring alone.

For the section enclosing half the original circulation, the largest absolute error fell from **7.32% to 0.88%** of the partner’s effect. Changing the gap made the biggest difference. The correction gave too much slowing at 7 mm and too little at 9 mm.

![Eight changes to circulation, core size, gap or tilt. The uncorrected estimate misses roughly 6 to 7 percent of the slowing. After correction every estimate lies within one percent.](r352/calibration.png)

## Where the factor comes from

The [far side also feels the partner](RING_SIDES.md). In the nominal release the facing area starts shrinking at 1.380 mm²/s. The far area grows at 8.120 mm²/s. The difference is −9.500 mm²/s. Remove the second ring and the same section grows at 8.780 mm²/s, making the effect of the partner **−10.160 mm²/s**. The far side misses 6.50% of that effect because it too spreads more slowly than a ring alone.

Dividing the effect by the difference between sides gives **1.069494664** using the unrounded rates. We kept that factor fixed. The nominal release had a 2 mm core scale, an 8 mm gap, a 30° tilt per ring and 3,600 mm²/s of circulation per ring. Each test changed one property of both rings. The radius stayed at 15 mm.

| Change from nominal | Facing − isolated | Facing − far | Corrected | Raw error | Corrected error | Drop in absolute error |
|---|---:|---:|---:|---:|---:|---:|
| Circulation −10% | −9.144 | −8.550 | −9.144 | +0.594 | unresolved | 0.594 |
| Circulation +10% | −11.176 | −10.450 | −11.176 | +0.726 | unresolved | 0.726 |
| Core 1.8 mm | −8.211 | −7.677 | −8.210 | +0.534 | unresolved | 0.534 |
| Core 2.2 mm | −12.317 | −11.517 | −12.317 | +0.800 | unresolved | 0.800 |
| Gap 7 mm | −12.673 | −11.954 | −12.784 | +0.720 | −0.111 | 0.609 |
| Gap 9 mm | −8.281 | −7.675 | −8.208 | +0.606 | +0.073 | 0.533 |
| Tilt 25° | −8.414 | −7.900 | −8.449 | +0.514 | −0.035 | 0.480 |
| Tilt 35° | −11.939 | −11.103 | −11.875 | +0.836 | +0.064 | 0.772 |

*Half circulation, mm²/s, rounded independently.* Error is estimate minus the negative effect. A positive error in the table means too little slowing. The figure divides by the signed effect, so too little slowing appears to the left of zero. [Signed values and bounds](r352/comparison.csv) · [Rates on both sides](r352/sides.csv)

For example, changing the gap from 7 to 9 mm reduced the actual slowing from 12.673 to 8.281 mm²/s. The part missed on the far side fell only from 0.720 to 0.606 mm²/s. It became a larger share of the effect. That is why one correction can overshoot at one gap and fall short at the other.

The first four rows all improved. Their remaining errors were too small to assign a direction under the [quarter-signal rule](r352/PLAN.md). For instance, the 1.8 mm core gave a residual of +0.000301 mm²/s with sensitivity 0.000153 mm²/s. The uncertainty exceeds a quarter of the residual. We can still resolve the 0.534 mm²/s improvement.

## Does the choice of contour matter?

We repeated the comparison for the inner quarter and for three quarters of each ring’s original circulation. The table keeps the eight test releases separate from the one used to set the factor.

| Circulation enclosed | Improved | Worse | Unresolved change | Largest raw error | Largest corrected error | Upper limit including numerical sensitivity |
|---|---:|---:|---:|---:|---:|---:|
| 25% | 8 | 0 | 0 | 7.369% | 0.932% | 0.936% |
| **50%** | **8** | **0** | **0** | **7.324%** | **0.883%** | **0.885%** |
| 75% | 8 | 0 | 0 | 7.246% | 0.917% | 0.918% |

*Absolute errors relative to the effect measured against isolation. The last column rounds the largest corrected error bound upward.* The two additional contours in the nominal release improved too. At half circulation the nominal result agrees by construction.

The [numerical checks](r352/REPLAY.md) put the factor between 1.0694857 and 1.0695036. We carried both ends through each corrected estimate. The smallest reduction in absolute error across the 24 tests was greater than 0.2003 mm²/s even after including sensitivity. These are numerical comparisons within one model. The three contours of one release share the same field.

## What the correction tells us

It estimates how strongly the partner changes spreading. Read the facing rate itself to decide whether the area shrinks. At 9 mm that area **grows** at 0.499 mm²/s while the partner slows its growth by 8.281 mm²/s. The [nine facing rates](RING_SENSITIVITY.md) separate these questions.

The factor uses the initial instant in an idealized, constant-density model. It requires an isolated reference for calibration. The [single ring changes its own rate](RING_BALANCE.md) as it moves. Keep a same-age isolated control for later comparisons. These tests leave joint preparation errors, measurement noise, duration, whole-ring contraction and feasibility in water open.

[Method and replay](r352/REPLAY.md) · [Far-side measurements](r352/far.csv) · [Budgets](r352/budgets.csv) · [Uncertainty](r352/uncertainty.csv) · [Controls](r352/controls.json) · [Resources](r352/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
