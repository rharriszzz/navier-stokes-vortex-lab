# How accurate do the velocity readings need to be?

**Scientific R379 · Request R404 · 24 December 2026**

At a **9 mm gap**, all ten modeled estimates stay within 1% of the partner ring’s initial slowing if the error in each measured velocity component is at most **0.00003560 mm/s (35.60 nm/s)**. This is a sufficient bound even when the errors at different grid points all push the estimate the same way. A constant velocity offset across the map cancels exactly.

The difference matters for an experiment. An overall shift of the velocity zero can be harmless, while a much smaller error that varies around the core can change the result. We have no measurements of the error pattern in a tank.

![The facing and far sections have oppositely directed weights. The ten bounds range from 35.60 to 380.24 nm/s per component, with the smallest at the lower placement using point readings.](r379/velocity.png)

## What are we measuring?

At release, the area enclosing half the original circulation grows at [8.780 mm²/s in isolation and 0.499 mm²/s with the partner](RING_SENSITIVITY.md). The partner slows that growth by **8.281 mm²/s**. The area still grows. The 1% target applies to the slowing.

We use the velocity across two known outlines on the left ring. We subtract the outward flow on the far side from that on the side facing the partner and apply the [original calibration](RING_CALIBRATION.md). For a constant offset, the extra flow into each closed outline equals the extra flow out. If the readings err outward on the facing side and inward on the far side, both errors make the inferred slowing smaller.

Each reading contributes at many places along an outline. We added its signed contributions first. The [arrows](r379/weights.csv) show how each velocity enters that difference. The strongest weights sit close to the outlines. To check the largest response, we gave every horizontal and vertical component the sign of its own weight, then [reversed every sign](r379/extrema.csv).

## Which reading leaves the least room?

The four placement names come from the [earlier comparison](RING_GAP_WIDTH.md). Each uses the same aligned 0.500 mm grid and the same correction for full squares. The actual width is the side length of the square over which each velocity is averaged. A point has zero width.

| Placement | Actual width (mm) | Initial error in slowing | Sufficient error per component (mm/s) |
|---|---:|---:|---:|
| Lower | Point | −0.977185% | **0.00003560** |
| Lower | 0.500 | −0.934478% | 0.00013392 |
| Upper | Point | −0.865396% | 0.00029084 |
| Upper | 0.500 | −0.826278% | 0.00038024 |
| Narrow | Point | −0.942966% | 0.00011285 |
| Narrow | 0.1875 | −0.937133% | 0.00012610 |
| Narrow | 0.500 | −0.901452% | 0.00020715 |
| Wide | Point | −0.866379% | 0.00028878 |
| Wide | 0.46875 | −0.831987% | 0.00036744 |
| Wide | 0.500 | −0.827240% | 0.00037830 |

The [initial errors](r379/summary.csv) are central estimates with exact readings. Negative means too little slowing. Each allowance includes the original numerical costs and the uncertainty of the new weights and scale. We rounded down to a value that passes both strict tests. All ten limits resolved.

The [response per unit error](r379/gains.csv) varies by less than 1.36% across placements. The allowances vary more than tenfold because some readings already use nearly all of the 1% margin. The lower point reading leaves **0.022815 percentage points** before numerical sensitivity. Reserving four times that sensitivity leaves **0.015466 points**. A component error of 35.60 nm/s can use about 0.015463 points, with a separate small cost for uncertainty in that response. [Strict tests and rounding](r379/REPLAY.md#why-the-cutoff-is-open)

## What is hardest to do in water?

**Producing the flow.** I would still check whether launches repeat at the same age. A [1 mm change in gap](RING_CONTOUR.md) switches initial shrinkage to growth. This calculation kept the release fixed and says nothing new about how closely we can reproduce it.

**Measuring the slowing.** I would check how velocity errors vary across the two outlines before assigning a tolerance to every reading. The constant part cancels. The worst pattern allowed here gives a demanding bound. Larger errors can also cancel, so this calculation establishes neither a camera specification nor a measured failure. Outline location, actual noise, timing, tracer slip, walls and variability between launches remain open. So does the duration of any contraction.

These bounds cover **ten readings at four placements**. The [all-position result](RING_GAP_POINT.md) still assumes exact velocities. No noise distribution or time history enters this comparison.

[Calculation, checks and replay](r379/REPLAY.md) · [Frozen plan](r379/PLAN.md) · [Resource record](r379/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
