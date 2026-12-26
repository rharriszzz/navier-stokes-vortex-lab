# How closely must the velocity arrows line up with the grid?

**Scientific R381 · Request R406 · 25 December 2026**

A common direction error of **at most 0.3305 microradians in either direction** keeps all ten modeled estimates at the 9 mm gap within **1% of the partner ring’s initial slowing of spreading**. That is 0.0000003305 rad, or 0.000018936° rounded down.

This small allowance applies when the **velocity arrows alone turn** on a fixed grid with known outlines. Rotating the entire measurement together leaves the result unchanged. The distinction matters before interpreting the number as a practical problem for a camera.

![For an exaggerated positive angle, tangential motion appears partly inward on the far side and outward on the facing side. Sufficient angles for ten readings range from 0.3305 to 3.5816 microradians.](r381/direction.png)

## Why such a small angle?

At release, the area enclosing half the ring’s original circulation grows at [8.780 mm²/s in isolation and 0.499 mm²/s with the partner](RING_SENSITIVITY.md). The partner slows spreading by **8.281 mm²/s**. The area still grows.

To estimate that slowing from one velocity map, we measure net outward flow on the side facing the partner and subtract the flow on the far side of the same ring. Most of the motion goes **around** the core. A small error in direction makes some of that motion look like flow **across** the outline.

Look at the top of each circle in the sketch. The water there swirls rightward on the facing side and leftward on the far side. Turn both arrows counterclockwise. The rightward arrow picks up an outward component and the leftward arrow picks up an inward component. Subtracting the far side makes the two changes add.

For [point readings at the lower grid placement](r381/response.csv), the outward flows differ by **−7.6675 mm²/s**. The two measured circulations add to **3,622.715 mm²/s**, about **472 times** the magnitude of that difference. Even a tiny fraction of the circulation matters.

| Common turn of the reported velocities | Facing minus far (mm²/s) | Error in the estimated slowing |
|---|---:|---:|
| −0.3305 µrad | −7.668684 | −0.961722% |
| None | −7.667487 | −0.977185% |
| +0.3305 µrad | −7.666290 | −0.992648% |

The [positive turn](r381/shifts.csv) makes the underestimate worse by **0.015463 percentage points**. This reading had only 0.015466 points to spare after reserving four times the original numerical uncertainty. The allowance also covers uncertainty in the effect of turning the arrows.

## Which readings have more room?

We kept the [four recorded placements](r379/REPLAY.md#recover-the-measurement-first), the 0.500 mm grid spacing and the correction for a full square. Width is the side of the actual averaging square. The [calibration](RING_CALIBRATION.md) stays fixed. There is no velocity scale error in this comparison.

| Placement | Width (mm) | Initial error | Sufficient angle (rad) | Sufficient angle (degrees) |
|---|---:|---:|---:|---:|
| Lower | Point | −0.977185% | **0.0000003305** | **0.000018936** |
| Lower | 0.500 | −0.934478% | 0.0000012523 | 0.000071751 |
| Upper | Point | −0.865396% | 0.0000027197 | 0.000155827 |
| Upper | 0.500 | −0.826278% | 0.0000035816 | 0.000205210 |
| Narrow | Point | −0.942966% | 0.0000010618 | 0.000060836 |
| Narrow | 0.1875 | −0.937133% | 0.0000011877 | 0.000068050 |
| Narrow | 0.500 | −0.901452% | 0.0000019632 | 0.000112483 |
| Wide | Point | −0.866379% | 0.0000026987 | 0.000154624 |
| Wide | 0.46875 | −0.831987% | 0.0000034557 | 0.000197997 |
| Wide | 0.500 | −0.827240% | 0.0000035609 | 0.000204024 |

All [ten bounds](r381/summary.csv) include both endpoints and every smaller angle of either sign. We rounded each degree value down from the reported radian bound. The initial sensitivity to turning changes by less than 0.73% across the ten readings. Their different starting errors explain most of the more than tenfold spread in allowances.

For the lower point reading, the [open cutoff](r381/REPLAY.md#an-independent-check-of-the-open-cutoffs) is about 0.3305508 µrad. The strict test excludes equality. At the next 0.0001 µrad step for each row, [the test no longer guarantees the target](r381/REPLAY.md#which-angles-pass). That leaves the accuracy at larger angles open. The [result for all grid shifts](RING_GAP_POINT.md) still assumes exact velocities.

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt, circulation and core size repeat at the same age after launch. The [opposite signs of the area change at 8 and 9 mm](RING_CONTOUR.md) make this important. We held the release fixed here.

**Measuring the slowing.** I would check how the image analysis assigns directions to displacements and positions. A useful control would track a known translation past a fixed pattern through the filled tank, first horizontally and then vertically. Compare the reported motion with the pattern in the same coordinates. The [two velocity scales](RING_GAIN.md) matter too. A common in-plane rotation of the whole view preserves the result.

We have no measured direction error or camera requirement. A distortion could also move the grid and outlines. Actual calibration, noise, timing, outline location, tracer slip, wall optics, launch variability and duration remain open.

[Calculation and replay](r381/REPLAY.md) · [Frozen plan](r381/PLAN.md) · [Checks and resources](r381/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
