# One correction covers every square width up to a grid cell

**Scientific R374 · Requests R394 and R395 · 24 December 2026**

At the 7 mm gap, **use 0.500 mm as the width in the reconstruction**. In this model that one choice keeps the error below **0.97674%** for any actual width from a point sample to a 0.500 mm square, at every placement of the grid. It works even if the actual width is unknown.

The quantity being estimated is how much a second vortex ring slows the initial spreading of the first. We measure spreading by the growth of the area inside an outline enclosing half the circulation. We know the outlines in advance and take one velocity reading every 0.500 mm. A reading is the exact average over a square centered on its grid point.

![The error bound rises with the actual square width. The interval of correction widths from 0.418 to 0.500 mm passes the strict margin test. The interval starting at 0.417 mm is inconclusive.](r374/slope_axes.png)

## How much freedom is there?

The width used to correct the readings can vary too. Each row covers **every combination** of a correction in the stated interval, an actual width from zero to 0.500 mm and a grid position. The upper bounds include numerical sensitivity and are rounded up.

| Width used for correction | Upper bound on absolute error | Strict 1% test |
|---:|---:|---|
| 0.500 mm | 0.97674% | Sufficient |
| 0.475–0.500 mm | 0.98144% | Sufficient |
| 0.450–0.500 mm | 0.98590% | Sufficient |
| 0.425–0.500 mm | 0.99011% | Sufficient |
| **0.418–0.500 mm** | **0.99125%** | **Sufficient** |
| 0.417–0.500 mm | 0.99141% | Inconclusive |
| 0.400–0.500 mm | 0.99409% | Inconclusive |
| 0.382–0.500 mm | 0.99680% | Inconclusive |

The strict test requires the central estimate to stay more than four times its numerical sensitivity from either 1% limit. At 0.418 mm the remaining margin is about +0.000124 percentage points. At 0.417 mm it is about −0.000037. This explains why a number below 1% can still be inconclusive. The comparison gives a sufficient interval. It leaves the smallest usable correction open.

## Why the full square is the demanding case

[Previously](RING_TRUE_WIDTH.md), a 0.500 mm correction covered actual widths down to 0.490 mm. To reach point samples, we needed to know which way the error moves as the square grows. Different parts of an outline contribute in opposite directions. We added those contributions with their signs for each of the two grid shifts separately. We then bounded how far those sums can move as the square grows and allowed for the interaction between the two shifts.

For the polynomial used to represent the flow, the overestimate increases by **0.04270 to 0.06579 percentage points** from a point sample to a full square, with the correction and position held fixed. The derivative stays positive throughout in the squared width ratio. The full square sets the largest upper bound. We also checked the opposite error limit at point width and throughout the interval. The spatial approximation allowance enters once on the value. The sign applies to the calculated polynomial.

## What happened to the failed check?

A [test on a deliberately chosen field](r374/INTERRUPTED.md) compared a tiny interaction with the difference of several much larger integrals. At the first failing point the computed center alone was off by about 9.06 × 10⁻¹⁵, larger than the allowed variation of 7.98 × 10⁻¹⁵. Integrating the center independently and evaluating the other terms with 60 digits gave an interaction of 2.60 × 10⁻¹⁸. [Directly integrating the small products](r374/integration.csv) also passed at both test positions. The original radius, the ring measurements and the 1% test stayed fixed. [Details and error accounting](r374/REPLAY.md#resolving-the-zero-width-test)

This is a calculation at release with known signed outlines, aligned uniform square averages and one grid shared by both sections. Real instruments may have noise, unequal or rotated windows and uncertain outlines. Those effects, later motion and other releases need separate checks. Treating a full square as a point can still [miss at a measured position](RING_ASSUMED_WIDTH.md).

[Original plan](r374/PLAN.md) · [Verification plan](r374/RECOVERY.md) · [Widths](r374/summary.csv) · [Derivative bounds](r374/slopes.csv) · [Direct checks](r374/checks.csv) · [Method and replay](r374/REPLAY.md) · [Resources](r374/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
