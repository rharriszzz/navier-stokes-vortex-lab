# How much can two grid shifts reinforce each other?

**Scientific R357 · Request R392 · 23 December 2026**

Move a grid of velocity readings a little to the right. Measure the resulting change in the estimate of the partner’s slowing. Now move the grid vertically and try the same rightward shift again. **How much could the second change differ from the first?**

At the 7 mm gap the difference can account for **at most 0.00968 percentage points** in our calculation, including numerical sensitivity. That would use about a third of the room left inside the 1% target in the [previous 64 placements](RING_PHASE.md). At the other two gaps the share is smaller.

![Allowance for interaction as a share of the observed margin. It uses about 32% at 7 mm, 1% at 8 mm and 21% at 9 mm.](r357/mixed.png)

## What the limits cover

Keep the 0.5 mm grid parallel to the laboratory axes. Use the same sixteen nearby velocity readings and the [cubic rule](RING_CUBIC.md). Both sides of the ring share a grid. The water and the outlines enclosing half the release circulation stay fixed. The new bound on the **interaction** covers arbitrary translations of this grid on the represented rims. The starting margins still come from the 64 tested positions per gap.

| Gap | Smallest observed margin | Mixed sampling allowance | Interaction allowance | Margin after interaction |
|---|---:|---:|---:|---:|
| 7 mm | 0.03002 | 0.00713 | 0.00968 | 0.02035 |
| 8 mm | 0.95566 | 0.00882 | 0.01198 | 0.94368 |
| 9 mm | 0.07110 | 0.01078 | 0.01466 | 0.05645 |

*Percentage points of the partner’s initial effect on spreading. Margins use lower endpoints rounded down. Allowances use upper endpoints rounded up. The last column subtracts the interaction allowance alone before rounding.* [Values and numerical intervals](r357/comparison.csv)

The two allowances answer related questions. Use **one at a time**.

- Start from the ideal velocity map. Interpolate along x alone, then separately along z alone. The *mixed sampling allowance* covers what remains when we add those two changes to the ideal reading.
- Start from a map already sampled in both directions. Translate the grid along x alone, then separately along z alone. The *interaction allowance* covers what remains when we add those two changes to the starting reading.

Both allowances fit within the observed margin at each gap. To establish the full 1% result between placements, we still need to limit the changes along each individual axis.

## Why we can bound the interaction

A cubic interpolation reproduces a straight line, a quadratic or a cubic exactly. A term in the velocity field can affect the interaction only when **both** coordinates enter at higher orders. We separated the velocity into polynomial terms near each point on a rim. We bounded how much the cubic reading of each term can change anywhere in a cell. Around the rim we allowed all the contributions to reinforce one another, including the errors of the facing and far sides. This makes the allowance conservative.

The [earlier sampled interactions](r356/comparison.csv) remain much smaller. The largest central value in magnitude was 0.000081 points after rounding up, with no resolved direction. Rebuilding all 192 values from the higher-order terms gave agreement within 1.3 × 10⁻¹² mm²/s in the corrected estimate. [Reconstruction by side](r357/checks.csv) · [Corrected interactions](r357/interactions.csv)

The mathematical bound uses a finite representation of each known rim and the Gaussian release velocity. We included the velocity approximation error and checked source count, both origins, the contour and angular resolution separately. Floating-point calculations and the link to the physical model carry numerical sensitivity. This is not a formal interval proof for every possible release. It leaves grid rotation, imperfect velocity readings, finding the outlines, later evolution and experimental feasibility open. The earlier [bilinear errors](RING_GRID.md) and the [7 mm miss at 75% circulation](RING_MAP.md) stand.

[Derivation and replay](r357/REPLAY.md) · [Preset rules](r357/PLAN.md) · [Mode bounds](r357/modes.csv) · [Terms](r357/terms.csv) · [Numerical sensitivity](r357/uncertainty.csv) · [Controls](r357/controls.json) · [Resources](r357/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
