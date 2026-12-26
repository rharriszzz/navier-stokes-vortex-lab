# Can the response bend enough to change the predicted sign?

**Scientific R393 · Request R411, step 8 · 26 December 2026**

**No, on the recorded moves.** The local slope gave the right sign
in all 3,000 comparisons of two tracings. That includes the 40 cases
where [comparing the endpoints](RING_TANGENT.md#predicting-the-sign-of-a-finite-change)
left the sign unclear. We now have a separate calculation of the full
change. It includes how much the response bends between the original
outline and each displaced outline.

The result matters most when both outlines move in the same way and
the horizontal and vertical effects nearly cancel. The remaining
change in flow is small. Even then the largest plausible departure
from the local slope under our numerical checks is too small to
reverse the sign.

![Curvature inside the cells contributes more than crossing a grid line on every single move. One example shows the new interval entirely below zero.](r393/remainder.png)

## Follow a pair of outlines

On the Narrow map with point readings, put both traces 1 µm to the
left of their original positions. Now put both 1 µm below the originals.
The difference goes one micrometre right and one down. The spacing
between the two outlines stays fixed. This is [pair 6 to 18](r393/comparisons.csv).

Use the far outward flow minus the facing outward flow. That difference
times the same positive factor gives our estimate of how much the
partner slows spreading. Here we show the flow before applying the
factor. A square micrometre per second is one millionth of a square
millimetre per second.

| Contribution to the change | Flow in µm²/s |
|---|---:|
| Prediction from the local slopes | −207.652 |
| Curvature inside grid cells | +6.783 |
| Change of slope at grid lines | +0.385 |
| Full change | −200.484 |

The remainder, about +7.168 µm²/s, makes the decrease a little
smaller. The individual grid-line term is too small to resolve here.
We keep it in the sum.

- **Earlier comparison.** Subtract the two measured flows, retaining
  the costs of evaluating both ends. The resulting interval runs
  from −826.2 to +425.2 µm²/s, rounded outward.
- **Slope plus remainder.** Calculate the change from the original
  tracing to each of the two positions. Include the full remainder
  and check the sum against the endpoint calculation. The interval
  runs from −359.3 to −41.6 µm²/s, rounded outward.

Both intervals have the same center. The new method integrates the
small change directly. It charges the numerical uncertainty of the
derivative over the distance moved, and that of curvature over the
square of that distance. It also charges the discrepancy with the
original integrations. The earlier endpoint test still leaves this
sign open. Results for all three earlier sets of allowances are
[preserved alongside the new calculation](r393/summary.csv).

## Where the remainder comes from

Imagine reading velocity along a short straight segment on the
reconstructed image. Within a grid cell a cubic polynomial describes
how the velocity changes. When the segment crosses a grid line,
the neighboring polynomial has the same velocity there. Its slope
can be different. To reproduce the full change, we need both the
smooth bending within the cells and this change of slope.

For each of [80 individual moves](r393/moves.csv) the magnitude of
the first contribution exceeded that of the second, even after
charging the uncertainty in each term. Their central magnitudes
ranged from 1.516 to 1.781 µm²/s inside cells and from 0.034 to
0.252 µm²/s at crossings, rounded to three decimals. The crossing
contribution was clear in 20 moves. These changes of slope come
from how we reconstruct velocity between readings. A grid line has
no special role in water.

A further check compares the **sum** with the original endpoint
integrations. The check includes the discrepancy at the coarsest
quadrature. With this extra cost, 74 of the 80 remainders have clear
signs. The six open remainders are all vertical moves on the facing
section at Narrow. The linear term still dominates in all six. When
we average opposite moves to cancel their linear terms, 37 of the
[40 unchanged parts](r393/even.csv) have clear signs with the new
calculation. Three remain open.

## How close was a reversal?

In every [pair comparison](r393/comparisons.csv), the magnitude of
the slope prediction exceeded the magnitude of the remainder by
more than 41.37 µm²/s after including four times both numerical costs.
The largest upper bound on the magnitude of the remainder was below
14.02 µm²/s. Among the 40 formerly open changes, the sign of the
remainder itself is clear in 20. Bounding its size is enough for the
other 20.

This is a test of changes in the measured flow. Whether two estimates
can both meet a 1% goal also depends on how far apart they are, their
absolute values and the uncertainty of the relevant comparison.
No earlier accuracy verdict changes here.

## What is hardest to do in water?

**Producing the flow.** Check whether both rings reach the intended
gap, tilt, circulation and core size at the same age on repeated
launches. We held the release fixed. Resolving a small difference
between tracings says nothing about variability between launches.

**Measuring the flow.** Use a common position reference and check
relative placement along flight. At a fixed midpoint a change in
relative position has [about 25 times the local effect](r392/vectors.csv)
of a common shift of the same length along flight. The small changes
left when the two axes nearly cancel were numerically accessible
because we could reuse the same velocity samples. Independent camera
frames may also differ in velocity, timing, distortion and tracer
locations.

These are numerical allowances for the saved reconstructions. The
calculation cannot tell us the likely error of a real tracing, whether
the sampling represents water faithfully, or how long the modeled
effect lasts. Calibration, noise, wall optics, tracer slip, timing,
launch repeatability and shape changes remain open.

[Method and replay](r393/REPLAY.md) · [Plan](r393/PLAN.md) · [Checks](r393/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
