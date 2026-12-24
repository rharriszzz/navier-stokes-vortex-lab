# What width works wherever the grid starts?

**Scientific R370 · Request R394 · 24 December 2026**

At the 7 mm gap, using **0.443 to 0.500 mm** for a true 0.500 mm square is sufficient at **every position** of the aligned grid. The estimate of how much the partner slows spreading then stays within 1%. The calculation keeps the pitch at 0.500 mm and uses both known half-circulation outlines at release.

[Three fixed positions](RING_WIDTH_SITES.md) passed with a smaller correction, 0.382 mm. The calculation that covers every position has to allow for changes between samples as well as the numerical uncertainty of several separate contributions. It leaves a gap between what works at the three positions and what it can establish everywhere.

![The limit on the error decreases with increasing assumed width. The stricter curve falls below 1% just before 0.443 mm. Three fixed positions had passed by 0.382 mm.](r370/width_range.png)

## Why 0.400 mm is still open here

The central upper bound at 0.400 mm is 0.99527%, leaving 0.00473 percentage points. Its numerical sensitivity is about 0.00287 points. The [strict quarter rule](r370/REPLAY.md#which-widths-suffice) requires a margin **greater than four times that sensitivity**, about 0.01147 points. Adding one sensitivity gives a number below 1%, but the result still falls short of the required margin.

| Assumed width | Upper bound including sensitivity | Test covering every position |
|---:|---:|---|
| 0.382 mm | 1.00078% | Inconclusive |
| 0.400 mm | 0.99814% | Inconclusive |
| 0.425 mm | 0.99427% | Inconclusive |
| 0.442 mm | 0.99151% | Inconclusive |
| 0.443 mm | 0.99134% | Sufficient |
| 0.450 mm | 0.99017% | Sufficient |
| 0.500 mm | 0.98126% | Sufficient |

The sufficient interval extends strictly above the [dividing value near 0.44265251 mm](r370/crossings.csv) through 0.500 mm, including widths between the rows. The dividing value belongs to this bound. A tighter calculation might establish more. In contrast, at zero correction a direct measurement at the upper prediction position gave a resolved miss of 1.02199%.

## What the calculation covers

We took the difference between the facing and far sides **at the same grid position**. We bounded changes in each direction separately, then included the [interaction](RING_WIDTH_BOUND.md). We also allowed for the fact that the two directions can have their largest effects at different assumed widths. The calculation reproduced all three previous positions and enclosed the earlier measurements at both endpoints.

This treats an ideal velocity map in a constant-density release model. It assumes exact, aligned uniform square averages and known outlines. It establishes neither the minimum possible correction nor a permitted instrument error. How long the partner slows spreading remains open.

[Plan](r370/PLAN.md) · [All 501 decisions](r370/decisions.csv) · [Signed bounds](r370/bounds.csv) · [Earlier measurements](r370/endpoints.csv) · [Method and replay](r370/REPLAY.md) · [Resources](r370/resources.txt) · [Current task](../../SESSION_HANDOFF.md#next-task)
