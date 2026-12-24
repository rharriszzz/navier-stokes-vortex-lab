# The isolated ring spreads more slowly than its first instant suggests

**Scientific R340 · Request R368 · 23 December 2026**

Over 20 milliseconds, the area enclosing half the original circulation of one ring grew **1.300%**, from 8.730 to 8.844 mm². Holding its initial rate constant would have predicted **2.011%** growth. The difference matters when interpreting [the two-ring prediction](RING_CONTOUR.md). Even the isolated ring changes its rate substantially over this short interval.

![Peak-aligned half-circulation boundaries at release and 20 ms. The boundary deforms. The areas enclosing a quarter, half and three quarters of the original circulation grew about 0.66%, 1.30% and 2.00%.](r340/area.png)

The [41 saved snapshots](RING_EVOLUTION.md) come from a constant-density, axisymmetric calculation. In each cross section we follow a closed line of equal vorticity, the local rotation through that plane. We adjust the level so the boundary always encloses the same circulation. For half the ring's original circulation that is 0.0018 m²/s. The line can change shape and move relative to the water.

[Signed time series](r340/series.csv) · [Uncertainty by source](r340/uncertainty.csv) · [Independent checks](r340/checks.csv) · [Controls and slopes](r340/controls.json) · [Plan](r340/PLAN.md) · [Method and replay](r340/REPLAY.md)

The [two widths](RING_SHAPE.md) changed in opposite directions by the first saved time after release. At 20 ms the short axis had shrunk 4.16% while the long one had grown 5.70%.

## What the shape changes

| Original circulation | Area change at 20 ms | Equal-area radius change | Circle about peak | Circle about carried marker |
|---|---:|---:|---:|---:|
| 25% | +0.659% | +0.329% | +0.483% | +0.947% |
| **50%** | **+1.300%** | **+0.648%** | +1.317% | +0.860% |
| 75% | +1.999% | +0.995% | +2.849% | +1.386% |

The equal-area radius tells us how large a circle would have the same area as the contour. For half the original circulation it rose from 1.6670 to 1.6778 mm, a gain of **10.8 µm**. A circle forced to stay centered on the peak also has to accommodate the changing shape. The carried marker started on the geometric centerline. Each column uses its own release baseline.

The [earlier analysis](CONCENTRATION_AND_WATER_STEP.md) measured **+1.463%** in effective area, which weights the rotation throughout the section. Its uncertainty at 20 ms was 0.00030 percentage points. The earlier circles missed the quarter-signal test when center choice was included. That limitation remains. The contour needs an identifiable peak but no imposed center for its shape. Moving the integration origin by 0.1 mm changed the half-area result at 20 ms by less than 0.000000002 percentage points.

## What the snapshots can distinguish

| Time | Half-area change | Measurement uncertainty, percentage points | Equal-area radius change | Measurement uncertainty, percentage points |
|---|---:|---:|---:|---:|
| 19 ms | +1.2601% | 0.00154 | +0.6281% | 0.00077 |
| 19.5 ms | +1.2802% | 0.00160 | +0.6381% | 0.00079 |
| 20 ms | +1.3001% | 0.00165 | +0.6479% | 0.00082 |

For all three circulation fractions, the area and equal-area radius increases since release exceed four times their measurement uncertainties at all three outputs. The small up and down changes of the inner 25% area **between** these outputs are unresolved. Its area remains above release.

If the two initial rates held for 20 ms, the changes at 8 and 9 mm would be about −0.316% and +0.114%. The corresponding quarter-signal limits are **0.079 and 0.0285 percentage points**. The largest half-area measurement uncertainty here was **0.00166 points or less**, small enough for either scale on these single-ring fields. The largest contributions were disagreement with circulation measured from the velocity and sensitivity to doubling the sample spacing.

These are measurement checks on a smooth single ring sampled every 0.25 mm. They exclude the underlying flow solver's error, errors from locating an oblique section, overlap with a partner and experimental noise. A future paired test needs its own uncertainty estimate and the actual change at each output. Holding the enclosed circulation fixed cannot show how much circulation still belongs to either ring. We still have no paired time history or evidence of sustained contraction in water.

The [balance of flow and viscosity](RING_BALANCE.md) explains the slower spreading. Inward flow removed 0.741 percentage points of growth and the increase in viscous spreading added back 0.030 points. The [material loop comparison](RING_MATERIAL.md) follows the same water from release and measures the circulation that remained inside it.

The [overlap measurement](RING_OVERLAP.md) compares the water inside each contour with the water it enclosed at release.
