# What if the two outlines move in opposite directions?

**Scientific R384 · Request R409 · 26 December 2026**

At a 9 mm gap, moving the two traced outlines **1 µm each in opposite directions** pushed **20 of 40 estimates** outside 1% of the partner ring’s initial slowing of spreading. Every leftward or downward shift of the facing outline missed when the far outline moved the other way. Reversing both arrows put all 20 estimates inside the limit. All ten unshifted controls passed.

The water and the measured velocities stayed the same. We changed where we drew the two outlines on each velocity map. In this model the **relative positions of the tracings** matter much more than a shift they share.

![For a downward shift of the facing outline, moving the far outline up instead of down increases the change in the difference of the flows from 0.00180 to 0.10447 square millimetres per second. Down and left miss on all ten readings. Up and right pass on all ten.](r384/opposite.png)

## Why two small changes add

Look at two cross sections of the **same ring**. One faces the partner ring. The other lies on the far side. On each section we take the net outward flow across an outline enclosing half the original circulation at release. We subtract the far flow from the facing flow and apply the [fixed calibration](RING_CALIBRATION.md). Moving an outline changes which velocities enter this sum.

Here is the point reading at the grid position called **Lower**. Keep the facing shift down and reverse only the far shift.

| Quantity | Both down | Facing down, far up |
|---|---:|---:|
| Change in facing flow (mm²/s) | +0.053138 | +0.053138 |
| Change in far flow (mm²/s) | +0.051337 | −0.051333 |
| Change in facing minus far (mm²/s) | +0.001801 | +0.104471 |
| Estimated slowing (mm²/s) | 8.198410 | 8.088605 |
| Change in percentage error (points) | −0.023261 | −1.349206 |
| Error in the slowing | −1.000446% | −2.326392% |
| Numerical interval | −1.00383% to −0.99706% | −2.32978% to −2.32301% |
| Decision at 1% | Unresolved | Miss |

The original estimate was 8.200337 mm²/s, already **0.977185% too low**. When both outlines move down, the two flow changes mostly cancel. When the far outline moves up, subtracting its negative change adds to the positive facing change. The estimate moves **58 times as far**. The table rounds each value separately and the interval endpoints outward. [Equal shifts](r383/summary.csv) · [Opposite shifts](r384/summary.csv) · [Comparison](r384/comparison.csv)

## Why reversing the arrows can bring the answer closer

All ten original estimates were low by about 0.83% to 0.98%. The left and down assignments increase that underestimate. The right assignment removes most of it. The up assignment goes past the reference and ends up 0.37% to 0.52% high. **A good estimate can come from two errors partly canceling.** It does not prove the outlines were placed correctly.

The table gives central percentage errors in the initial slowing. Each direction names the shift of the **facing** outline. The far outline shifts 1 µm the other way. Width is the actual side of the sampling square. We used the same 0.500 mm correction even for point readings.

| Placement | Width (mm) | Original | Left · miss | Right · pass | Down · miss | Up · pass |
|---|---:|---:|---:|---:|---:|---:|
| Lower | Point | −0.977185 | −1.765430 | −0.189029 | −2.326392 | +0.372117 |
| Lower | 0.500 | −0.934478 | −1.717141 | −0.151903 | −2.274076 | +0.405214 |
| Upper | Point | −0.865396 | −1.652724 | −0.078159 | −2.216559 | +0.485860 |
| Upper | 0.500 | −0.826278 | −1.608064 | −0.044583 | −2.167757 | +0.515291 |
| Narrow | Point | −0.942966 | −1.730974 | −0.155045 | −2.292823 | +0.406988 |
| Narrow | 0.1875 | −0.937133 | −1.724355 | −0.149999 | −2.285630 | +0.411461 |
| Narrow | 0.500 | −0.901452 | −1.683892 | −0.119099 | −2.241675 | +0.438868 |
| Wide | Point | −0.866379 | −1.653717 | −0.079134 | −2.217533 | +0.484866 |
| Wide | 0.46875 | −0.831987 | −1.614449 | −0.049615 | −2.174623 | +0.510741 |
| Wide | 0.500 | −0.827240 | −1.609034 | −0.045537 | −2.168709 | +0.514320 |

The [previous comparison](RING_OUTLINE.md) moved the outlines in the same direction. It gave 38 passes and two unresolved shifts. Keeping the facing displacement and reversing the far one turns 18 passes and both unresolved cases into misses. The two original close calls **remain unresolved for equal shifts**.

## How much depends on the calculation?

Compare how far the estimate moves from its unshifted value. Opposite shifts move it about **37 to 39 times as far horizontally** and **56 to 58 times as far vertically** as equal shifts. Even allowing four times the numerical uncertainty in both changes, every ratio exceeds **28** under the [shared-data calculation](r384/REPLAY.md#how-the-limits-travel-with-each-section). The ratios compare changes in the estimate. They do not measure the frequency of tracing mistakes.

The main calculation uses the same velocity samples and translates copies of the same two curves. We checked the subtraction by integrating the velocities directly and by combining the signed weights of each grid point first. We also compared the two far outlines directly with the facing contribution removed. The smallest clearance after the [strict numerical tests](r384/conditions.csv) is over 0.47 percentage points for a pass and over 0.59 for a miss.

If we instead allow unrelated numerical errors in the weights before and after each move, the central results stay the same but the uncertainty grows. **All ten facing-down misses still stand.** The other 30 opposite shifts are unresolved under that more conservative accounting. Neither calculation includes uncertainty from actually finding the outlines in a photograph.

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt, circulation and core size repeat at the same age. At the [9 mm release](RING_SENSITIVITY.md), the area grows at 0.499 mm²/s with the partner and 8.780 mm²/s in isolation. The partner slows spreading by 8.281 mm²/s. The core still grows. Moving the tracings leaves the release and these physical reference rates unchanged.

**Measuring the slowing.** Have two people or two methods trace both sections independently on the same images, against the same velocity map. Record how much each trace moves horizontally and vertically. Compare the average shift with the difference between shifts. Even if the average is zero, the facing trace can be 1 µm down and the far trace 1 µm up. That changes their relative vertical position by 2 µm. A check of the average alone would miss it. Translating the whole measurement together preserves the result.

One micrometre is a probe, 1/500 of the grid pitch. These results cover four fixed placements, ten combinations of placement and width, and four nonzero assignments at release. They give no continuous tolerance, camera specification or probability of failure in water. Actual tracing errors, shape changes, calibration, noise, timing, tracer slip, wall optics, launch variability and duration remain open.

[Calculation and replay](r384/REPLAY.md) · [Frozen plan](r384/PLAN.md) · [Checks and timings](r384/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
