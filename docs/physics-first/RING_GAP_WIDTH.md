# Does one square correction still work at a 9 mm gap?

**Scientific R375 · Request R398 · 24 December 2026**

**All ten direct checks passed. The 1% guarantee for every grid position remains open.** At a 9 mm gap, the largest underestimate of the partner ring’s effect on spreading was 0.97719%, or at most 0.97903% including numerical sensitivity. The bound covering every position and reading width reaches **1.00533%**. We found no measurement outside the target.

![At a 9 mm gap the largest direct underestimate including sensitivity is 0.97903%. The upper bound for every grid position reaches 1.00533% at point width. It falls as the reading width increases.](r375/gap_width.png)

## What the map measures

The second ring slows the growth of the area enclosing half the first ring’s circulation. In this release model the partner reduces the initial growth rate on the facing side by **8.28126 mm²/s** compared with an isolated ring. The area still [starts growing](RING_SENSITIVITY.md).

To estimate that reduction from one velocity map, measure the outward flow through the known facing and far outlines. Subtract the far flow and multiply by the [calibration from the 8 mm gap](RING_CALIBRATION.md), about 1.069495. Keep the grid spacing at 0.500 mm. At each outline point use sixteen nearby readings to fit a cubic in each direction, treating every reading as an average over a **0.500 mm square**. The actual reading can cover a smaller square or just a point.

At [7 mm](RING_SLOPE_AXES.md) this correction overestimates the slowing. The largest bound occurs when the readings fill their squares. At **9 mm** it underestimates the slowing. The calculation puts the largest possible underestimate at point width.

## Where the evidence runs out

The table gives signed errors as a percentage of the slowing. Negative means too little slowing. Limits include numerical sensitivity and round outward.

| Actual width | Lower error limit | Upper error limit | Strict 1% test |
|---|---:|---:|---|
| Point readings | −1.00533% | −0.83734% | Inconclusive |
| 0.500 mm | −0.94670% | −0.81404% | Pass |
| Every width from zero through 0.500 mm | −1.00533% | −0.81404% | Inconclusive |

We started with the [full-square bound](r375/endpoint.csv). At a fixed grid position the represented signed error increases by **0.02329 to 0.05863 percentage points** from point readings to full squares. To cover every position we allowed the most negative full-square error and the largest increase to occur together. They may occur at different positions. This leaves room for a tighter calculation at point width.

At point width, the central lower bound of −0.99956% has only **0.00044 percentage points** of room. The numerical sensitivity is about 0.00576 points. The [strict test](r375/conditions.csv) requires more than four times that sensitivity, about 0.02305 points. The lower side falls short by 0.02261 points. The upper side clears the test throughout.

## What happened at the four earlier positions?

We kept the [four positions chosen previously](RING_MEAN_DIRECT.md) and directly evaluated the model velocities on both outlines’ grids. Each row uses the same correction at all widths. Values are central signed errors, rounded to the nearest 0.00001%.

| Position selected for | Point readings | Intermediate reading | 0.500 mm squares |
|---|---:|---:|---:|
| Lower full-square estimate | −0.97719% | — | −0.93448% |
| Upper full-square estimate | −0.86540% | — | −0.82628% |
| 0.18750 mm check | −0.94297% | −0.93713% | −0.90145% |
| 0.46875 mm check | −0.86638% | −0.83199% | −0.82724% |

The [earlier intermediate checks](r375/direct_matched.csv) used the actual widths in reconstruction. We reproduced them first. For the 0.18750 mm reading, using the fixed correction on the same data moved the error from −0.89930% to −0.93713%. All [ten intervals](r375/comparison.csv) fit inside their respective bounds.

These are calculations at release with known signed outlines, exact uniform readings and a single aligned grid. Noise, uncertain outlines, unequal or rotated windows and subsequent motion remain open. The calculation does not set an instrument tolerance. The [earlier measured miss at 7 mm](RING_WINDOWS.md) with a different correction still stands.

[Method and replay](r375/REPLAY.md) · [Plan](r375/PLAN.md) · [Rounding check](r375/ROUNDING.md) · [Full results](r375/summary.csv) · [Resources and hashes](r375/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
