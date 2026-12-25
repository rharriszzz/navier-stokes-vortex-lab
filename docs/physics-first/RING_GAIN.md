# How closely must the two velocity scales agree?

**Scientific R380 · Request R405 · 24 December 2026**

At a **9 mm gap**, a small mismatch between the horizontal and vertical velocity scales matters about **11.5 times as much** as a shared error of the same size on each axis. This holds for the worst choice of signs in each of the ten modeled readings.

Two alternative bounds keep all ten estimates within **1% of the partner ring’s initial slowing**.

| How the velocity scale can be wrong | Sufficient error in either direction |
|---|---:|
| Both axes share one scale error | **155.32 parts per million** (0.015532%) |
| Each axis can have its own scale error | **13.52 parts per million per axis** (0.001352%) |

Each scale applies everywhere on both measured sections. The second number bounds each axis relative to its correct value. Two errors at opposite limits would differ by 27.04 ppm. That difference alone cannot describe the shared error. Use one row at a time.

![At the lower point reading, a 10 ppm underestimate of both scales adds 0.00099 percentage points of error. Opposite errors add 0.01143 points. The ten pairs of sufficient bounds appear alongside.](r380/gain.png)

## Why a mismatch matters

At release the area inside the half-circulation outline [grows at 8.780 mm²/s in isolation and 0.499 mm²/s in the pair](RING_SENSITIVITY.md). The partner slows spreading by **8.281 mm²/s**. The area still grows.

We estimate that slowing from the difference in outward flow between the facing and far sections of the left ring. With point readings at the lower grid placement, the [horizontal contribution](r380/components.csv) is **−48.0725 mm²/s**. The vertical contribution is **+40.4050 mm²/s**. Only **−7.6675 mm²/s** remains. Applying the [fixed calibration](RING_CALIBRATION.md) gives a slowing of 8.2003 mm²/s, already 0.977185% below the reference.

Suppose the horizontal velocity scale is 10 ppm low. It reduces the estimated slowing. What the vertical scale does next makes a large difference.

- If the vertical scale is also 10 ppm low, its contribution offsets most of that change. The underestimate grows by **0.00099 percentage points**.
- If the vertical scale is 10 ppm high, both changes reduce the estimate. The underestimate grows by **0.01143 points**.

Reversing both errors reverses the change. A [uniform additive offset](RING_VELOCITY.md) cancels around each closed outline. A common multiplier scales the whole estimated slowing.

## Which reading sets the limit?

The same aligned 0.500 mm grid and full-square correction apply throughout. Width is the side length of the actual averaging square. The [four grid placements](r379/REPLAY.md#recover-the-measurement-first) come from the earlier study. A negative initial error means too little slowing.

| Placement | Width (mm) | Initial error | Shared scale (ppm) | Separate scales (ppm per axis) |
|---|---:|---:|---:|---:|
| Lower | Point | −0.977185% | **155.32** | **13.52** |
| Lower | 0.500 | −0.934478% | 583.99 | 50.94 |
| Upper | Point | −0.865396% | 1,276.61 | 111.31 |
| Upper | 0.500 | −0.826278% | 1,668.41 | 145.69 |
| Narrow | Point | −0.942966% | 498.82 | 43.46 |
| Narrow | 0.1875 | −0.937133% | 557.35 | 48.57 |
| Narrow | 0.500 | −0.901452% | 915.24 | 79.86 |
| Wide | Point | −0.866379% | 1,266.75 | 110.45 |
| Wide | 0.46875 | −0.831987% | 1,611.25 | 140.67 |
| Wide | 0.500 | −0.827240% | 1,658.78 | 144.84 |

The [response to a given scale error](r380/components.csv) changes by less than 0.16% across readings in either model. The initial bias explains most of the tenfold variation in allowances. The lower point reading has just **0.015466 percentage points** left after reserving four times its original numerical sensitivity.

All [20 bounds](r380/summary.csv) include uncertainty in the gain response. Each passes both strict tests on both sides of the 1% target. The [open cutoffs](r380/REPLAY.md#how-the-open-cutoffs-work) exclude equality. Crossing a cutoff means this test no longer gives assurance. It does not establish a measured failure.

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, core size, tilt and circulation repeat at the same age. The [opposite signs at 8 and 9 mm](RING_CONTOUR.md) make that important even with perfect measurements. We held the release fixed here.

**Measuring the slowing.** I would check horizontal and vertical calibration separately. A useful control would compare known motions in both directions through the filled tank. A single average calibration error could hide the mismatch that matters most here. Whether it actually dominates depends on the measured error pattern.

These are sufficient bounds for **ten readings at release on known outlines**. Only the reported velocities change. A distorted image might also move the grid or the outlines. Actual calibration, outline location, noise, timing, tracer slip, wall optics, launch variability and duration remain open. These numbers cannot set a camera requirement. The [result for every grid shift](RING_GAP_POINT.md) still assumes exact velocities.

[Calculation and replay](r380/REPLAY.md) · [Frozen plan](r380/PLAN.md) · [Checks and resources](r380/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
