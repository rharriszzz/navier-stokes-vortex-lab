# How much does a misplaced outline matter?

**Scientific R383 · Request R408 · 25 December 2026**

Move both outlines by **1 µm** on a fixed velocity map. In nine of the ten readings at the 9 mm gap, the estimated slowing of spreading stays within **1%** of the model reference in all four directions tested. In the remaining reading, moving left or down puts the answer too close to the limit to decide. **38 of 40 shifts pass, two are unresolved and none establishes a miss.**

Move the grid, sampling windows and outlines by the same amount, keeping the same velocity readings, and the estimate stays exactly the same. What matters here is where we put the outlines **relative to the measured velocities**.

![The two outlines move over a fixed grid or move with it. At the lower point reading, shifting the outlines alone down or left makes the fourfold numerical ranges cross the negative 1% limit. Zero, right and up pass.](r383/outline.png)

## Why most of the change cancels

The [area enclosing half the original circulation](RING_SENSITIVITY.md) starts growing at **8.780 mm²/s** for an isolated ring and **0.499 mm²/s** for the ring with a partner 9 mm away. The partner slows the spreading by **8.281 mm²/s**. The area still grows.

To estimate that slowing we measure the net flow across two outlines on the same ring. One faces the partner. The other is on the far side. We subtract the far reading from the facing one and apply the [same calibration](RING_CALIBRATION.md) as before. A negative percentage error means we underestimate the slowing.

Consider the point readings at the grid placement called **Lower**. Moving both outlines down by 1 µm makes each net flow less inward.

| Quantity | Original (mm²/s) | Down 1 µm (mm²/s) | Change (mm²/s) |
|---|---:|---:|---:|
| Facing outward flow | −8.275708 | −8.222570 | +0.053138 |
| Far outward flow | −0.608221 | −0.556884 | +0.051337 |
| Facing minus far | −7.667487 | −7.665686 | +0.001801 |
| Estimated slowing | 8.200337 | 8.198410 | −0.001926 |

The change left after subtraction is only **3.4% of the facing change**. Even that is enough to move the central error from **−0.977185% to −1.000446%**. It started very close to the limit. The values above are rounded separately. [Signed changes](r383/summary.csv) · [Individual integrals](r383/integrals.csv)

## Why the two close calls remain open

For this same point reading, these are the [numerical limits](r383/REPLAY.md#the-two-strict-tests) before the extra factor of four used for a decision. Each interval rounds outward. The figure shows the stricter fourfold bars.

| Shift of both outlines | Change in error (percentage points) | Central error | Numerical interval | Strict test |
|---|---:|---:|---:|---|
| None | 0 | −0.977185% | −0.97903% to −0.97534% | Pass |
| Left 1 µm | −0.020459 | −0.997644% | −1.00102% to −0.99427% | Unresolved |
| Right 1 µm | +0.020371 | −0.956815% | −0.96019% to −0.95344% | Pass |
| Down 1 µm | −0.023261 | −1.000446% | −1.00383% to −0.99706% | Unresolved |
| Up 1 µm | +0.023356 | −0.953829% | −0.95722% to −0.95044% | Pass |

The left shift has a central value inside the target and the downward shift has one outside. **Both intervals cross −1%** even before the fourfold test. With the same placement but 0.500 mm square readings, the downward shift gives −0.957747% and passes.

Would a more precise calculation of the shift alone settle these cases? Even with zero uncertainty in the change, the [original point reading](r375/direct_observations.csv) requires **0.00735 percentage points** of clearance under the fourfold test. The two centers are only 0.00236 and 0.00045 points from the limit. Resolving them would also require a more precise starting measurement or reference.

## All ten readings

Each row uses one of the [four saved positions](r379/REPLAY.md#recover-the-measurement-first) of the 0.500 mm grid. Width is the actual side of a sampling square. We always apply the 0.500 mm square correction. The entries are central percentage errors in the initial slowing. The two bold entries are unresolved. All other entries pass.

| Placement | Width (mm) | No shift | Left 1 µm | Right 1 µm | Down 1 µm | Up 1 µm |
|---|---:|---:|---:|---:|---:|---:|
| Lower | Point | −0.977185 | **−0.997644** | −0.956815 | **−1.000446** | −0.953829 |
| Lower | 0.500 | −0.934478 | −0.954948 | −0.914096 | −0.957747 | −0.911115 |
| Upper | Point | −0.865396 | −0.885780 | −0.845103 | −0.888682 | −0.842017 |
| Upper | 0.500 | −0.826278 | −0.846676 | −0.805971 | −0.849573 | −0.802892 |
| Narrow | Point | −0.942966 | −0.964166 | −0.921854 | −0.966755 | −0.919080 |
| Narrow | 0.1875 | −0.937133 | −0.958330 | −0.916024 | −0.960920 | −0.913249 |
| Narrow | 0.500 | −0.901452 | −0.922634 | −0.880357 | −0.925228 | −0.877579 |
| Wide | Point | −0.866379 | −0.886802 | −0.846048 | −0.889591 | −0.843075 |
| Wide | 0.46875 | −0.831987 | −0.852420 | −0.811644 | −0.855209 | −0.808672 |
| Wide | 0.500 | −0.827240 | −0.847675 | −0.806895 | −0.850464 | −0.803924 |

All 40 changes have a resolved direction. Left and down increase the underestimate. Right and up decrease it. In every case the change on the far side has the same sign as the change on the facing side and is about **95% to 97% as large** in the central calculation. The resulting errors move by about **0.0203 to 0.0239 percentage points** in magnitude. The smallest remaining strict margin among the 38 passes is over 0.01969 points.

We used the same velocity samples before and after shifting each curve. Computing the change directly on those common inputs lets us resolve much smaller differences. [Charging the original and displaced weight errors separately](r383/REPLAY.md#two-ways-to-charge-the-change) leaves all 40 shifts inconclusive. We kept both calculations and checked the cancellation independently.

## What is hardest to do in water?

**Producing the flow.** I would still check whether the gap, tilt, core size and circulation repeat at the same age after launch. [Changing the gap from 8 to 9 mm](RING_CONTOUR.md) reverses the sign of the initial area change. The physical release stayed fixed throughout this test.

**Measuring the slowing.** I would compare two independent ways of tracing both outlines on the same images. Do the traces move together, or does the separation between them change? The common shift here largely cancels when we subtract the two flows. That protection could disappear if the two outlines move in different directions.

One micrometre is 1/500 of the grid pitch. We chose it as a probe. The comparison sets no camera tolerance and measures no error in water. We kept exact velocity readings on four placements and copied the known outlines at release. We did not locate them from the images, [resample the water on a shifted grid](RING_PHASE.md) or test every smaller shift. The [all-position result](RING_GAP_POINT.md) still assumes correctly located outlines. We lack measurements to rank tracing, calibration, timing, noise, tracer slip, wall optics, launch variability and the duration of the effect.

[Calculation and replay](r383/REPLAY.md) · [Frozen plan](r383/PLAN.md) · [Checks and resources](r383/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
