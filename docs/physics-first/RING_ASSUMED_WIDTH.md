# How much does it matter if we underestimate the square width?

**Scientific R367 · Request R393 · 24 December 2026**

At the 7 mm gap, **using 0.380 mm for a true width of 0.500 mm is enough** to measure the partner’s slowing within 1% at the [grid position that missed](RING_WINDOWS.md). The estimate then overstates the effect by 0.99390%. Using 0.375 mm leaves the result undecided. At 0.250 mm the estimate misses.

We kept the same 220 velocity readings across the two sides of the ring. Each reading averages the velocity over a square 0.5 mm wide. The grid spacing is also 0.5 mm, with a half-cell vertical shift and no horizontal shift. The only change was how much of the averaging we allowed for when reconstructing velocity on the two known outlines.

![The overestimate falls from 1.02176% to 0.97353% as the assumed width increases. The central estimate reaches 1% inside the undecided region.](r367/assumed_width.png)

## Where the answer changes

The error decreases throughout the range. The two dividing widths below are rounded. **Equality at either exact boundary is undecided.** The [crossing brackets](r367/crossings.csv) locate the numerical decisions more precisely.

| Assumed full width | Decision at this placement |
|---|---|
| From zero up to the first boundary, about 0.28569845 mm | Misses the 1% target |
| Between the boundaries, including both | Undecided |
| Above the second boundary, about 0.37941750 mm, through 0.500 mm | Passes the 1% target |

For assumed widths in exact steps of 0.001 mm, the model gives a simple rule. **0.285 mm or less misses, 0.286–0.379 mm is undecided, and 0.380–0.500 mm passes.** This applies to the values used in the calculation. It says nothing about an instrument’s precision.

## Why 0.375 mm is still undecided

The central estimate reaches 1% at about **0.33585 mm**. We also require the distance from 1% to exceed four times the numerical uncertainty. At 0.375 mm the error is 0.99463%, leaving 0.00537 percentage points. We need just over 0.00601 points. At 0.380 mm we have 0.00610 points.

| Assumed width | Overestimate of the partner’s effect | Decision |
|---:|---:|---|
| 0 mm, readings treated as points | 1.02176% | Miss |
| 0.250 mm | 1.00970% | Miss |
| 0.3125 mm | 1.00292% | Undecided |
| 0.375 mm | 0.99463% | Undecided |
| 0.380 mm | 0.99390% | Pass |
| 0.500 mm, correct width | 0.97353% | Pass |

The table uses the [continuous calculation](r367/bernstein.csv). Full reconstructions at [eight preset widths](r367/comparison.csv) check the curve, including both endpoints. The 0.380 mm entry comes from evaluating the curve between checks.

## Why the error falls

Even with a [perfect velocity map](RING_MAP.md) this calibration overstates slowing by 0.93819%. At this placement, treating the averages as point values adds another 0.08356 percentage points. Allowing for the full width cuts that extra error to 0.03533 points. The correction changes the measured flow across the facing outline more than across the far outline. That narrows the difference between the two sides and reduces the overestimate.

The [reconstruction](RING_RECONSTRUCT.md) corrects for the curvature of velocity in each direction. Each correction scales with the square of the assumed width. Using both directions introduces a smaller term proportional to the fourth power of width. Its sign is unresolved. The decrease in total error holds even with that uncertainty.

This comparison uses a constant-density model at release. It assumes exact outlines enclosing half the release circulation, one common width and aligned squares. The [all-position result](RING_MEAN_TRANSFER.md) requires the correct width. Other placements with an incorrect width remain open. The [bilinear misses](RING_GRID.md), [outer-contour miss](RING_MAP.md) and original square-mean miss stand. The comparison gives no noise allowance, instrument specification or evidence of sustained contraction.

[Derivation and replay](r367/REPLAY.md) · [Preset plan](r367/PLAN.md) · [Data identity](r367/identity.csv) · [Independent averages](r367/direct_nodes.csv) · [Signed coefficients](r367/powers.csv) · [Probe comparisons](r367/probes.csv) · [Resources](r367/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
