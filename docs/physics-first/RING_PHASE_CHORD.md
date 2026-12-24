# How much of an outline can change cells?

**Scientific R371 · Request R394 · 24 December 2026**

At the 7 mm gap, an assumed square width from **0.433 through 0.500 mm** suffices at every position of the aligned grid. The true square and grid spacing are both 0.500 mm. Within the release model and with both outlines known, the estimate of how much the partner slows spreading then stays within 1%.

The [previous result](RING_WIDTH_RANGE.md) began at 0.443 mm in the same 0.001 mm steps. We obtained the extra ten steps from the same sampled values. We kept the uncertainty rule and every earlier numerical allowance.

![Only a small arc of the outline can cross a moving grid line. Using both ends of an interval brings the first sufficient step down to 0.433 mm from 0.443 mm.](r371/phase_chord.png)

## Why this helps

Think of sliding a grid line across the outline of the part of the ring that contains half its circulation. Most of the outline stays in the same cells. There the reconstruction changes smoothly, and the straight line joining two nearby estimates gives a good approximation in between.

Where the outline crosses a grid line, the slope can change abruptly. This calls for a larger allowance, especially when the line just touches the outline. Even there, we can bound the length of outline affected. Counting only those arcs reduces the largest allowance for one grid direction on one rim by a factor of more than 50.

| Assumed width | Upper bound with sensitivity | Test covering every position |
|---:|---:|---|
| 0.382 mm | 0.99925% | Inconclusive |
| 0.400 mm | 0.99659% | Inconclusive |
| 0.425 mm | 0.99269% | Inconclusive |
| 0.432 mm | 0.99156% | Inconclusive |
| 0.433 mm | 0.99139% | Sufficient |
| 0.500 mm | 0.97960% | Sufficient |

The percentages are rounded up. The [strict test](r371/REPLAY.md#what-the-boundary-means) needs the margin below 1% to exceed **four times** the sensitivity. The width where this test changes sign lies near 0.43297526 mm. This is a sufficient condition for the calculation. A direct miss at zero correction and the [three selected positions that pass at 0.382 mm](RING_WIDTH_SITES.md) still stand.

The largest remaining allowance for grid placement comes from the interaction of the two directions. It could be conservative because it allows all its contributions to have the same sign at once. This study concerns the initial effect in the constant-density ring model. It does not establish an instrument tolerance or how long the effect lasts.

[Plan](r371/PLAN.md) · [All widths](r371/decisions.csv) · [Changes](r371/comparison.csv) · [Control limits](r371/bounds.csv) · [Method and replay](r371/REPLAY.md) · [Resources](r371/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
