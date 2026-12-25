# One correction covers all nine modeled releases

**Scientific R378 · Request R403 · 24 December 2026**

**We can estimate how much a partner ring slows spreading to within 1% in all nine cases**, even when we don’t know the width over which each velocity reading was averaged. The result holds at release for every shift of an aligned 0.500 mm grid. It assumes exact readings, known outlines and the same averaging width everywhere, from a point to a 0.500 mm square.

The [previous calculation](RING_FIXED_TRANSFER.md) settled six cases. Its bounds for the other three extended past 1% even though every direct check passed. We kept the same readings, calibration and correction. Adding the contributions around the outlines with their signs intact settled all four open limits.

![Earlier bounds cross the 1% lines for three releases. The new bounds lie inside both lines and surround the five direct checks in each case. Area grows with the smaller core and the smaller tilt and shrinks with the larger tilt.](r378/signed_transfer.png)

## How much did the bounds change?

Each row changes just one property of the nominal pair, which has an 8 mm gap, 2 mm core scale, 30° tilt and 3,600 mm²/s circulation per ring. A negative error underestimates the slowing. A positive error overestimates it.

| Change | Earlier bound | New bound | Five direct checks |
|---|---:|---:|---:|
| 1.8 mm core | −1.25098% to +1.15402% | **−0.12027% to +0.03278%** | −0.06104% to −0.00909% |
| 25° tilt | −0.28724% to +1.02563% | **+0.29398% to +0.47447%** | +0.32367% to +0.45289% |
| 35° tilt | −1.04716% to −0.11658% | **−0.63748% to −0.49302%** | −0.61808% to −0.54494% |

[Intervals](r378/changes.csv) include numerical sensitivity and round outward. For each release we repeated four point readings at different grid positions and one full-square measurement. All [15 direct intervals](r378/comparison.csv) fit the limits for their own widths. The six earlier decisions stand, with **47 of 47 direct checks** passing across [all nine releases](r378/summary.csv).

The closest case is still the [9 mm gap](RING_GAP_POINT.md). The estimate understates the initial slowing by at most **0.98574%**. The margin clears four times its numerical sensitivity by just over **0.00246 percentage points**. That narrow clearance matters when we ask what else could affect a real measurement.

## Why the same readings give tighter bounds

Imagine sliding the grid a little to the right. A reading near one part of an outline can make the estimated outward flow larger, while another part can make it smaller. Counting the size of each change separately loses that cancellation. The same grid also moves across both sides of the ring. We cannot place it independently to give the worst possible result on each side.

We estimate the partner’s effect on the area enclosing half the original circulation. We fit a cubic in each direction to sixteen nearby velocity readings, treating them as averages over full squares. We subtract the far side’s outward flow from the facing side’s and apply the [same calibration](RING_CALIBRATION.md) in every case.

To cover all possible reading widths, we start from full squares and bound how fast this estimate changes as the squares shrink. We now add the signed changes around each outline and **subtract the two sides at the same grid position** before looking for extremes. We do this separately for horizontal and vertical shifts. We still allow for their interaction, every width between the endpoints and positions between grid samples. At the smaller core the resulting error interval is about **16 times narrower**. [Calculation and checks](r378/REPLAY.md)

## What is hardest to do in water?

**Producing the flow.** I would still check whether repeated launches reach the same core size, gap, tilt and circulation at the same age. At 25° the partner slows spreading by 8.414 mm²/s and the area still grows at 0.366 mm²/s. At 35° it slows spreading by 11.939 mm²/s and the area shrinks at 3.159 mm²/s. The [initial rates](RING_SENSITIVITY.md) show why launch differences could reverse what we see. They tell us nothing about how much a real launch varies.

**Measuring the flow.** I would give less priority to measuring the exact averaging width if the readings behave like these uniform squares. I would check sensitivity to errors in the velocities and in locating the outlines. Camera noise, timing, tracer slip, wall distortion and the actual shape of the averaging region remain open. These calculations cannot yet rank the hardest obstacle in a tank.

The nine releases are individual cases. Combined changes, intermediate releases and the duration of any contraction remain open. The [earlier miss when full squares were treated as points](RING_WINDOWS.md) and the [requirements for sustained contraction](r291/PROTOCOL.md) still stand.

[Plan](r378/PLAN.md) · [Strict margins](r378/conditions.csv) · [Replay and method](r378/REPLAY.md) · [Checks and timings](r378/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
