# How close do direct measurements come to the predicted limits?

**Scientific R365 · Request R392 · 23 December 2026**

**The closest direct check to the 1% limit gave +0.97381% at 7 mm.** It rose to at most +0.97532% including numerical sensitivity. All twelve intervals fit inside the [bounds for every position and width](RING_MEAN_RANGE.md).

We integrated the underlying Gaussian velocity over each square at 2,706 grid nodes. We then used the [same sixteen-reading reconstruction](RING_RECONSTRUCT.md) to measure how much the other ring slows the initial spreading. This checks the full measurement without using the polynomial approximations that produced the bounds.

![Three panels compare direct readings with the full range at each gap. The two placements chosen from the predictions are close to opposite ends of each green band.](r365/mean_direct.png)

## Four new measurements at each gap

For each gap the [previous calculation](r364/sectors.csv) identified horizontal and vertical shifts that together predict a large increase or decrease in signed error. We used both pairs of shifts with full 0.5 mm squares. We also used two intermediate widths at placements between the earlier grid samples. We fixed all twelve cases [in advance](r365/PLAN.md).

| Gap | Lower prediction site | Upper prediction site | 0.1875 mm square | 0.46875 mm square | Largest magnitude with sensitivity |
|---|---:|---:|---:|---:|---:|
| 7 mm | +0.90132% | +0.97381% | +0.92508% | +0.97228% | 0.97532% |
| 8 mm | −0.03939% | +0.04968% | −0.01033% | +0.04794% | 0.05134% |
| 9 mm | −0.93448% | −0.82628% | −0.89930% | −0.82826% | 0.93632% |

*The first four results are central values. Positive means overestimating the slowing. The final column rounds up.* [Signed measurements and sensitivities](r365/comparison.csv)

At 7 mm, a shift of 0.0145874 mm horizontally and 0.2381592 mm vertically gave the largest measured error. The measured interval ended 0.00683 percentage points inside the upper bound. At 8 mm the two predicted extremes gave opposite signs. At 9 mm both understated the slowing. The interaction between directions was too small to resolve its sign in any of these twelve cases.

## What this checks

The calculation used the original known half-circulation outlines, a common 0.5 mm grid aligned with the laboratory axes and the calibration fixed at 8 mm. Rebuilding the same estimates independently from the four parts of the polynomial calculation gave agreement within 1.28 × 10⁻¹³ mm²/s.

These are direct numerical tests of the represented release. The exact locations of the largest and smallest errors remain unknown. This leaves the earlier [miss when the reading width is ignored](RING_WINDOWS.md) and the [75% outline miss](RING_MAP.md) intact. The tests assume accurate square readings, known widths and known outlines. They do not assess noise or experimental performance.

[Method and reproduction](r365/REPLAY.md) · [Node checks](r365/nodes.csv) · [Rim integrals](r365/charged.csv) · [Predictions](r365/predicted.csv) · [Comparison with bounds](r365/checks.csv) · [Controls](r365/controls.json) · [Resources](r365/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
