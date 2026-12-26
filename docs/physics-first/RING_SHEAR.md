# What if the grid tilts with the velocity arrows?

**Scientific R382 · Request R407 · 25 December 2026**

A common horizontal shear of the **whole measurement** leaves the net outward flow unchanged on each outline. The grid, the averaging windows, the outlines and the velocities all have to move together.

If **only the velocities** shear, a coefficient between **−0.6378 and +0.6378 parts per million (ppm)** keeps all ten modeled estimates at the 9 mm gap within **1% of the partner ring’s initial slowing of spreading**. This is a sufficient bound for one specific mismatch. It would be misleading to use it as a limit on how skewed a camera image can look.

![A downward arrow on the right edge of the facing section picks up an outward component on a fixed grid. It stays tangent if the whole view shears. With only velocity shear the lower point reading ranges from −0.99265% to −0.96172% error. The shared shear leaves the error at −0.97719%.](r382/shear.png)

## Why the distinction matters

Imagine tracking a bead going straight down. A shear adds a little of its vertical speed to the reported horizontal speed. Write that fraction as *k*, so the new horizontal component is *uₓ + k u_z*. One ppm means one millionth. At 100 mm/s vertically, a shear of 0.6378 ppm would add just **63.78 nm/s** horizontally.

In the sketch, the negative shear sends the downward arrow to the right. That looks like extra flow out of the facing section. At the same edge of the far section the swirl runs the other way, so it looks like extra flow in. Subtracting the two outward flows makes the errors add.

Now shear the grid and outline with the motion. The tangent tilts with the arrow. More generally, each little piece of the outline still sweeps out the same area per second with its local velocity. That is what the outward-flow integral measures. The [calculation](r382/REPLAY.md#what-the-shear-preserves) shows that this holds for any velocity, including one that already crosses the outline.

## The reading with the least room

At the 9 mm gap, the area enclosing half the original circulation [grows at 8.780 mm²/s in isolation and 0.499 mm²/s with the partner](RING_SENSITIVITY.md). The partner slows spreading by **8.281 mm²/s**. The paired area still grows.

We estimate that slowing from the difference in net outward flows on the facing and far sides of the same ring, using the [fixed calibration](RING_CALIBRATION.md). For point readings at the lower grid placement, the [signed changes](r382/shifts.csv) give these central values. Negative error means the estimate understates the slowing.

| Horizontal shear | Facing minus far with velocities sheared alone (mm²/s) | Error with velocities sheared alone | Error with everything sheared |
|---|---:|---:|---:|
| −0.6378 ppm | −7.666290 | −0.992650% | −0.977185% |
| None | −7.667487 | −0.977185% | −0.977185% |
| +0.6378 ppm | −7.668685 | −0.961721% | −0.977185% |

For the negative shear, the facing net rises by **0.000613 mm²/s** and the far net falls by **0.000585 mm²/s**. The estimate loses **0.015464 percentage points** of accuracy. After reserving four times the original numerical uncertainty, only **0.015466 points** were available. The [strict calculation](r382/REPLAY.md#which-shears-pass) also reserves room for uncertainty in the response to shear.

## All ten readings

Each row gives an inclusive bound in either direction for shear of the velocities alone. Width is the actual side of the sampling square. We always use the 0.500 mm square correction in the original grid coordinates. The positions are the [four saved placements](r379/REPLAY.md#recover-the-measurement-first) of the 0.500 mm grid. The half-circulation outlines are known at release.

| Placement | Width (mm) | Initial error | Sufficient magnitude of k | In ppm |
|---|---:|---:|---:|---:|
| Lower | Point | −0.977185% | **0.0000006378** | **0.6378** |
| Lower | 0.500 | −0.934478% | 0.0000024158 | 2.4158 |
| Upper | Point | −0.865396% | 0.0000052476 | 5.2476 |
| Upper | 0.500 | −0.826278% | 0.0000069088 | 6.9088 |
| Narrow | Point | −0.942966% | 0.0000020489 | 2.0489 |
| Narrow | 0.1875 | −0.937133% | 0.0000022917 | 2.2917 |
| Narrow | 0.500 | −0.901452% | 0.0000037873 | 3.7873 |
| Wide | Point | −0.866379% | 0.0000052071 | 5.2071 |
| Wide | 0.46875 | −0.831987% | 0.0000066661 | 6.6661 |
| Wide | 0.500 | −0.827240% | 0.0000068689 | 6.8689 |

Across the ten readings, the [response per ppm](r382/summary.csv) varies by less than 0.71%. Most of the tenfold variation in the allowances comes from how close each estimate starts to the 1% limit.

The first [open cutoff](r382/conditions.csv) is approximately 0.6378302 ppm. Equality is excluded. At 0.6379 ppm the strict test no longer guarantees 1% for the lower point reading. A larger shear could still work. The [result for every grid placement](RING_GAP_POINT.md) still assumes exact readings.

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt, circulation and core size repeat at the same age after launch. The [area starts shrinking at 8 mm and growing at 9 mm](RING_CONTOUR.md). This comparison held the release fixed.

**Measuring the slowing.** I would check whether the image analysis maps displacements and positions consistently. Through the filled tank, compare the apparent slant of a vertical reference line with the slant recovered from a known motion along it. A shared slant can be harmless for this measurement. A difference between the two can turn swirl into apparent flow across the outline.

The result assumes a single area-preserving shear, the same data on the transformed grid and no additional [scale](RING_GAIN.md) or [direction](RING_DIRECTION.md) error. A distortion that changes areas, varies across the view, alters the sampling windows or changes how we find the outlines needs a separate check. We have no measurement of those errors or their importance relative to noise, timing, tracer slip, wall optics, variation between launches or the duration of the effect.

[Calculation and replay](r382/REPLAY.md) · [Frozen plan](r382/PLAN.md) · [Checks and resources](r382/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
