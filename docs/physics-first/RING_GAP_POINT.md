# Does one correction work at every grid position at a 9 mm gap?

**Scientific R376 · Request R399 · 24 December 2026**

**Yes, for the modeled release.** A velocity map on a 0.500 mm grid underestimates how much the partner ring slows spreading by **at most 0.98574%**. This covers every translation of the grid and every common reading width from a point to a 0.500 mm square. We kept the same correction for a full square throughout.

![At a 9 mm gap the earlier point bound reached 1.00533%. Bounding point readings directly brings it to 0.98574%, below the 1% limit. The four point checks fall inside the new range. The central margin now exceeds four times the numerical sensitivity.](r376/gap_point.png)

## What is the percentage relative to?

On the facing side of the left ring, the area enclosing half the starting circulation [grows at 8.780 mm²/s in isolation and 0.499 mm²/s with the partner](RING_SENSITIVITY.md). The difference, **8.281 mm²/s**, is the slowing we want to measure. The area still grows.

We estimate the slowing from the outward flow through two known outlines, one facing the partner and one on the far side. We subtract the far result from the facing result and apply the [calibration from the 8 mm gap](RING_CALIBRATION.md). At each outline point, we fit a cubic in each direction whose averages over sixteen adjacent full squares match the readings. We use that same rule even when the velocities are sampled at points.

## Why the answer changed

The [earlier calculation](RING_GAP_WIDTH.md) bounded the error for full squares, then allowed for the largest possible change on the way to point readings. The worst full-square error and the largest change could occur at different grid positions. Combining them left room for a **1.00533%** underestimate.

This time we calculated the point error directly. As we moved the grid in each direction, we kept the facing and far measurements at the **same shift** before finding the largest difference. We also bounded the effect of moving in both directions together and of placing the grid between sampled shifts.

At any fixed position the [represented signed error increases with squared reading width](r376/REPLAY.md#why-the-two-endpoints-suffice). The point calculation supplies the lower limit. The earlier full-square calculation supplies the upper limit. Both include an allowance for the spatial approximation at the requested width.

| Actual reading | Lower signed error | Upper signed error | Strict 1% test |
|---|---:|---:|---|
| Point | −0.98574% | −0.85682% | Pass |
| 0.500 mm square | −0.94670% | −0.81404% | Pass |
| Every width from zero through 0.500 mm | **−0.98574%** | **−0.81404%** | **Pass** |

Negative means too little slowing. Limits include numerical sensitivity and round outward. The [strict test](r376/conditions.csv) also requires the central margin to exceed four times its sensitivity. At the tightest limit we have 0.01819 percentage points of room and need 0.01573. That leaves just over **0.00246 percentage points** beyond this requirement.

## Did the measurements change?

The [four earlier point checks](r376/comparison.csv) reproduce exactly. At the most demanding of those positions the estimate was 8.20034 mm²/s, an underestimate of 0.97719%, or at most **0.97903%** including sensitivity. All [ten earlier intervals](r375/comparison.csv) fit inside the new overall limits. The four positions check the calculation. They do not locate a worst position.

At [7 mm](RING_SLOPE_AXES.md) the same correction gives the opposite bias, with at most 0.97674% too much slowing. The [1.02176% miss](RING_WINDOWS.md) when treating full squares as points still stands.

These results assume exact point velocities or uniform averages on an aligned grid, known signed half-circulation outlines and the instant of release. They provide no error budget for noise, uncertain outlines, unequal or rotated windows, or later motion. Each gap is a separate release. The bounds do not interpolate between gaps.

[Method and replay](r376/REPLAY.md) · [Plan](r376/PLAN.md) · [Both limits](r376/summary.csv) · [Point calculation](r376/bounds.csv) · [Checks and resources](r376/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
