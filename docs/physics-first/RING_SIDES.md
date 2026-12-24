# The far side catches most of the partner’s effect

**Scientific R351 · Requests R379–R382 · 23 December 2026**

Comparing opposite sides of one ring captures **93.50%** of the slowing caused by a second ring at an 8 mm gap and **92.68%** at 9 mm. The far side gives a useful estimate at release. For an accurate baseline, keep the isolated ring. The second ring slows spreading even on the far side, so subtracting the far-side rate removes part of the effect we want to measure.

![Two points on the left ring mark the far and facing sections. The comparison misses 6.50% of the slowing at 8 mm and 7.32% at 9 mm.](r351/sides.png)

## How to read the comparison

Cut across the left ring twice, once where it comes closest to its partner and once on the opposite side. At each cut trace a boundary of equal rotation through the plane. Adjust the boundary to enclose **half the original circulation of one ring**, or 1,800 mm²/s. Measure how quickly that area starts changing. Repeat with the second ring removed and the left ring in the same position.

At 8 mm, the isolated section grows at 8.780 mm²/s. The facing section shrinks at 1.380 mm²/s, a reduction of **10.160 mm²/s**. The far side grows at 8.120 mm²/s. Comparing the two sides yields a reduction of **9.500 mm²/s**. The missing 0.660 mm²/s is the partner’s effect on the far side.

At 9 mm, the facing section **still grows** at 0.499 mm²/s even though it spreads much more slowly than the far side. The difference between the two sides alone cannot tell us whether the facing section shrinks. For that, read the facing rate itself.

| Gap | Fraction | Isolated | Facing | Far | Facing − isolated | Facing − far | Bias | Missed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 mm | 25% | +3.644 | −0.538 | +3.370 | −4.182 | −3.908 | +0.274 | 6.54% |
| 8 mm | 50% | +8.780 | −1.380 | +8.120 | −10.160 | −9.500 | +0.660 | 6.50% |
| 8 mm | 75% | +17.560 | −3.042 | +16.237 | −20.602 | −19.279 | +1.323 | 6.42% |
| 9 mm | 25% | +3.644 | +0.232 | +3.392 | −3.412 | −3.160 | +0.251 | 7.37% |
| 9 mm | 50% | +8.780 | +0.499 | +8.173 | −8.281 | −7.675 | +0.606 | 7.32% |
| 9 mm | 75% | +17.560 | +0.786 | +16.345 | −16.775 | −15.559 | +1.216 | 7.25% |

*Rates, differences and bias in mm²/s, rounded independently. A positive bias makes a negative effect look smaller. The last column divides the bias by the magnitude of the effect relative to isolation.* [Signed values and errors](r351/comparison.csv)

## Why even the far side changes

The nearest part of the partner is over 37 mm from the far point on the centerline. The partner contributes almost no local vorticity there. Its induced velocity still varies across that part of the ring. The flow stretches the ring along its length, drawing the section inward.

For the half-circulation contour the flow contributes **−0.660** and **−0.606 mm²/s** on the far side at 8 and 9 mm. Viscosity contributes about **+8.780 mm²/s** at both gaps. We could resolve no change in that far-side viscous contribution relative to isolation. Integrating the stretching rate independently over the section confirmed the flow contribution. The [two widths](RING_WIDTH.md) can still change in opposite directions.

## What passed

We set a [working tolerance](r351/PLAN.md) before comparing results. A useful approximate control had to preserve the direction of the partner’s effect and miss less than 25% of its magnitude, including numerical uncertainty. All six comparisons passed. The largest missed share including uncertainty was below **7.38%**. The bias itself was detectable in all six. Numerical sensitivity was below 0.000082 mm²/s for the bias and 0.0025 percentage points for the missed share.

These are initial rates for two constant-density releases in free space. They tell us about the two marked cuts. They leave intermediate angles, persistence, whole-ring contraction, circulation retention and preparation in a tank open. The [rotating-water tests](ROTATING_DECISION.md) remain unqualified. The same numerical checks would have to be repeated for other [preparations](RING_SENSITIVITY.md).

[Derivation and replay](r351/REPLAY.md) · [All budgets](r351/budgets.csv) · [Uncertainty](r351/uncertainty.csv) · [Checks](r351/controls.json) · [Resources and hashes](r351/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
