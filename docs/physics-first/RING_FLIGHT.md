# Why does a vertical tracing error matter more?

**Scientific R390 · Request R411, step 5 · 26 December 2026**

**A vertical shift lies closer to the ring's direction of flight.** Project each tracing error onto that direction and compare the two projections. This simple calculation predicts the sign of the change in estimated slowing in **all 2,820 comparisons where it predicts a change**. It misses a smaller effect when it predicts cancellation.

![The two cores swirl in opposite directions in the image and share a flight direction 30 degrees from vertical. Changes are larger than predicted on the facing side and smaller on the far side.](r390/flight.png)

## Why a curved tube matters

Imagine following the water as it swirls around a cross section of the ring. The part moving away from the ring axis enters a larger circumference. Water can spread in that third direction while drawing together in the image. The reverse happens where water moves back toward the axis. A shifted tracing can include more of one part and less of the other. That changes the net flow across the outline even though the velocity map stays fixed.

For a circular core with uniform swirl speed on its boundary, this gives a simple estimate. Divide the enclosed circulation of **1,800 mm²/s** by twice the ring radius of **15 mm**. The result, **60 mm/s**, tells us how strongly outward flow responds to a small shift along flight. This sensitivity has units of speed. The calculation leaves the actual flight speed undetermined. Moving the outline forward by 1 µm would reduce outward flow by about 0.060 mm²/s. [Derivation and assumptions](r390/REPLAY.md#where-the-factor-of-two-comes-from)

The left ring points 30° to the right of vertical. Moving a trace 1 µm to the right advances it 0.500 µm along flight. Moving it 1 µm up advances it 0.866 µm. The prediction for a vertical error is therefore about **1.73 times** the prediction for a horizontal one. No coefficient was fitted to the maps.

## What the two sides actually do

Here are the magnitudes of the changes in net outward flow from moving one outline by 1 µm on the ten modeled maps. Positive x points right and positive z points up. Moving right or up reduced outward flow on either section. Moving left or down increased it.

| Shift | Circular prediction (mm²/s) | Facing, observed (mm²/s) | Far, observed (mm²/s) |
|---|---:|---:|---:|
| Horizontal | 0.03000 | 0.03105–0.03133 | 0.02947–0.02973 |
| Vertical | 0.05196 | 0.05277–0.05322 | 0.05096–0.05141 |

All 40 facing responses are stronger than predicted and all 40 far responses weaker, even allowing for four times the numerical uncertainty. The largest central difference from the prediction on these 80 moves is 0.00133 mm²/s when rounded. [All single-section changes](r390/sections.csv)

This explains why equal shifts can still change the estimate. At **Narrow** with point readings, moving both outlines up by 1 µm reduces the facing flow by 0.053187 mm²/s and the far flow by 0.051338 mm²/s. Subtracting the facing flow from the far flow leaves an **increase of 0.001850 mm²/s** before calibration. Values are rounded separately. The circular prediction gives zero.

## Why the signs matter

We use the far flow minus the facing flow, X, to estimate slowing. The [calibration](RING_CALIBRATION.md) multiplies X by a positive number. Measure the **relative position** of the tracings as facing minus far. If that relative position changes by x µm horizontally and z µm vertically, the prediction is

    change in X ≈ 0.030 x + 0.05196 z     (mm²/s).

To compare two tracings, subtract their relative positions first. Each outline in one tracing is at one of the [five saved positions](RING_PAIRS.md). The relative change between two tracings can be larger than 1 µm.

| Magnitudes of the two components | Pairs | Predicted magnitude (mm²/s) | Observed central range (mm²/s) | Could both meet a common 1% goal? |
|---|---:|---:|---:|---|
| 2 µm each, matching signs | 60 | 0.16392 | 0.16411–0.16582 | No, all 60 |
| 2 µm each, opposite signs | 60 | 0.04392 | 0.03972–0.04705 | Possible, all 60 |
| Vertical only, 4 µm | 10 | 0.20785 | 0.20746–0.20925 | No, all 10 |

The last column uses the [measured readings and their costs](RING_AGREEMENT.md), independently of the circular prediction. The two contributions add when the signs match and partly cancel when they differ. The last row reverses both vertical offsets, as in [the direct tracing check](RING_SECANT.md).

## Where the approximation falls short

- Of the 2,820 nonzero predictions, **2,339** have a magnitude error larger than the direct numerical allowance under the strict tests. Getting the direction right is easier than predicting the size accurately.
- In **180** comparisons the relative position stayed fixed. The prediction gives zero, but 140 changes cleared the strict tests and 40 remain unresolved. All 180 permit a common 1% band. Agreement can still hide a shared bias.
- The largest central discrepancy across all 3,000 comparisons is about **0.00421 mm²/s**. The difference can be a large fraction of a nearly canceled response.

[All comparisons](r390/comparisons.csv) · [Changes from the original tracing](r390/assignments.csv) · [Three sets of numerical costs](r390/summary.csv)

## What is hardest to do in water?

**Producing the flow.** Check the release tilt and ring radius along with the gap, core size, circulation and common age. These affect the geometry behind the prediction. The analysis holds the release fixed. At 9 mm the second ring slows spreading and the area [still grows](RING_SENSITIVITY.md).

**Measuring the slowing.** Compare where the two tracings fall along the direction of flight. Keep their average position too. Equal shifts can leave a smaller difference because the sides respond unequally. A useful next test is to separate the part that reverses when a shift reverses from the part that does not.

The approximation omits the partner's direct influence, variation in cylindrical radius across the core, departure from circular uniform swirl, finite shifts and sampling effects. Their individual contributions remain unassigned. This is a model check at release. Actual tracing and shape errors, optics, timing, calibration, noise, tracer slip, wall effects, launch variation and duration remain open.

[Calculation and replay](r390/REPLAY.md) · [Plan](r390/PLAN.md) · [Checks and timings](r390/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
