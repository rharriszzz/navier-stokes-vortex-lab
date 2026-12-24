# Moving the sampling grid can change a pass to a miss

**Scientific R354 · Request R392 · 23 December 2026**

With the rings 7 mm apart, take a velocity reading every quarter millimetre. If the grid starts at the laboratory origin, our estimate of how much the second ring slows spreading is **1.008% too large**. Move that same grid an eighth of a millimetre along both axes and the error drops to **0.930%**. The water and the outlines are identical in the two calculations.

Of the three spacings tested, **only 0.125 mm met the 1% target at all four placements and all three gaps**. The result applies to exact velocity readings on a square grid and known outlines at release. Four placements cannot tell us how every possible placement would perform.

![Signed errors for all 36 measurements. The three misses are at the 7 mm gap. One coarse case at 9 mm is unresolved.](r354/grid.png)

## A single view of both sides

The two rings have radius 15 mm, core scale 2 mm, circulation 3,600 mm²/s each and tilt 30° each. In the symmetry plane, draw the two outlines enclosing half the original circulation on opposite sides of the left ring. At each point on a rim, estimate the velocity from the four corners of the surrounding grid cell. This is bilinear interpolation. Both sides share the grid.

Add up the outward flow around each rim, counting inward motion as negative. Subtract the far side’s net from the facing side’s net and multiply by the [same factor of about 1.06949](RING_CALIBRATION.md). Compare this with the difference between the full facing area rate and the corresponding rate [in isolation](RING_SENSITIVITY.md). The percentage refers to **the partner’s effect on that rate**. A positive percentage error means the map overstates the slowing.

| Spacing (mm) | Passed at 7 mm | At 8 mm | At 9 mm | Misses | Unresolved | Largest error including sensitivity |
|---|---:|---:|---:|---:|---:|---:|
| 0.5 | 2/4 | 4/4 | 3/4 | 2 | 1 | 1.2778% |
| 0.25 | 3/4 | 4/4 | 4/4 | 1 | 0 | 1.0100% |
| 0.125 | 4/4 | 4/4 | 4/4 | 0 | 0 | 0.9503% |

*The last column rounds the largest absolute endpoint upward. The four offsets are zero or half a cell in x and in z, measured from the lab origin. The 8 mm release supplied the earlier calibration using full rates.* [All signed errors](r354/comparison.csv)

## Where the error comes from

At 7 mm the [ideal map](RING_MAP.md) already overshoots by **0.93819%**. With the unshifted 0.25 mm grid, the facing flux becomes 0.005169 mm²/s more negative and the far flux becomes 0.003156 mm²/s less negative. Since we subtract the far side, the two changes reinforce one another. After calibration they add **0.04362** and **0.02663** percentage points. We estimate a reduction of 12.80123 mm²/s against 12.67343 in the comparison with isolation. The excess clears the decision threshold even after the numerical checks.

At 9 mm one coarse result looks especially good for a different reason. Shift the 0.5 mm grid half a cell in x only. The ideal error is −0.88289%. Interpolation adds +0.40260 percentage points, leaving −0.48029%. The two errors partly cancel. A finer grid can then move the answer *away* from the reference while improving the measurement of the velocity itself.

For the 0.5 mm grid shifted in z only at 9 mm the error is −0.99362%. Its margin of 0.00638 percentage points has numerical sensitivity of 0.00184 points. That exceeds our limit of a quarter of the margin. **This placement remains unresolved.** The two near-zero errors at 8 mm on the finest grid have uncertain directions and clear passing margins.

## A separate check on the same velocities

Integrating velocity **along** the outline should give 1,800 mm²/s of circulation. All 72 grid measurements gave less. The shortfall ranged from 1.389% to 1.489% on the coarse grid, 0.339% to 0.379% on the middle grid and 0.089% to 0.091% on the fine grid. This check tests a different component of the velocity from the flow **across** the outline. We kept the outlines fixed throughout. [Flux and circulation by side](r354/rims.csv)

These are initial rates in a constant-density model. Even with exact velocities the earlier 7 mm test at **three quarters** of the circulation missed by 1.356%. Sampling, recovering outlines from measurements, measurement errors and changes over time are distinct problems. This study addresses sampling alone. It cannot establish whole-ring contraction or experimental accuracy.

[Calculation and replay](r354/REPLAY.md) · [Preset rules](r354/PLAN.md) · [All settings](r354/budgets.csv) · [Controls](r354/controls.json) · [Numerical sensitivity](r354/uncertainty.csv) · [Resources](r354/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
