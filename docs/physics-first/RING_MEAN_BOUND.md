# How much could the two directions contribute together?

**Scientific R363 · Request R392 · 23 December 2026**

With [a cubic that matches the square averages](RING_RECONSTRUCT.md), all 36 tested measurements passed. Now allow **any grid position and any square width from zero to 0.5 mm**, holding the grid spacing at 0.5 mm. At the 7 mm gap we can limit the remaining interaction between the two directions to **0.00414 percentage points**. The two individual directions still need a check between samples.

![The first affected polynomial gives an error ranging from zero to about −0.164. Taking its midpoint helps reduce the allowance for the remaining interaction at every gap.](r363/mean_bound.png)

## What the calculation saves

| Gap | Observed margin | Original allowance | Centered allowance | Room after centered allowance |
|---|---:|---:|---:|---:|
| 7 mm | 0.02497 | 0.01308 | 0.00414 | 0.02083 |
| 8 mm | 0.94890 | 0.01617 | 0.00512 | 0.94378 |
| 9 mm | 0.06391 | 0.01977 | 0.00627 | 0.05765 |

*Percentage points of the partner’s initial effect on spreading. Observed margins include the four placements and four widths including point controls. The allowances apply at all translations and widths in this calculation. Use one allowance at a time. Margins round down and allowances up after numerical sensitivity.* [Full intervals](r363/comparison.csv)

The two columns of allowances use the same velocities and the same measurement. What changes is how much of the calculated error we can keep with a sign. The grid can bias the reading horizontally and vertically. Some of these changes multiply. For a product, subtract a fixed central value from each factor. Keep the constant and the terms involving one direction in the signed calculation. Only the product of the two remaining deviations needs a worst-case allowance.

For the first affected polynomial in the figure, the largest deviation from the midpoint is half the original maximum magnitude. For two such factors, the allowance for their product falls by a factor of four. Other terms change by different amounts. We kept every term and checked all the new sums against the earlier results.

## What the check establishes

The reconstruction agrees with all 48 earlier estimates, including the point controls, within 1.28 × 10⁻¹³ mm²/s. The [signed terms by side](r363/observations.csv) add up to each original reading. Centering changes the bound while preserving the estimate. The [miss with uncorrected averages](RING_WINDOWS.md) still stands.

This part of the calculation covers the full range of positions and widths on the represented outlines, with separate checks of numerical sensitivity. The last column compares its cost to the previously observed margin. The error at untested positions can also change along each individual axis. To decide the 1% question across the whole range we need those two changes, the signed constant and the centered allowance together.

[Derivation and replay](r363/REPLAY.md) · [Plan](r363/PLAN.md) · [Mode ranges](r363/modes.csv) · [Exact coefficients](r363/coefficients.csv) · [Contributions](r363/terms.csv) · [Checks](r363/checks.csv) · [Sensitivity](r363/uncertainty.csv) · [Resources](r363/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
