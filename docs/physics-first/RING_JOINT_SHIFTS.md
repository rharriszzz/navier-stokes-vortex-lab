# When the two grid shifts act together

**Scientific R372 · Request R394 · 24 December 2026**

At a 7 mm gap the two grid shifts have a surprisingly small interaction. Allowing for that interaction and every other contribution, **0.418 to 0.500 mm** is sufficient for the assumed averaging width. This result covers every placement of an aligned grid with a 0.500 mm spacing and true 0.500 mm squares. The resulting estimate of how much the partner slows spreading stays within 1%.

![Summing the contributions with their signs brings the interaction allowance below 0.000407 percentage points. The first sufficient width at 0.001 mm steps moves from 0.433 to 0.418 mm.](r372/joint_shifts.png)

## Why the result changed

A shift to the right changes the flow we estimate across an outline. A shift upward also changes it. The **interaction** is the part left after allowing for the constant and the two separate directions in the [same decomposition](RING_WIDTH_BOUND.md).

The earlier bound let every small contribution to the interaction add in the same direction. Here we added the main contributions with their actual signs at each grid position, taking the difference of the two ring sections at the same position. We bounded the rest, including what happens between samples.

For all assumed widths up to 0.500 mm this brings the upper allowance for the interaction, including its numerical sensitivity, to **0.000407 percentage points**. The sensitivity exceeds the size of the calculated interaction. We can bound how much it costs without deciding which way it acts.

| Assumed width | Upper bound on overestimate, including sensitivity | All positions |
|---:|---:|---|
| 0.382 mm | 0.99680% | Inconclusive |
| 0.400 mm | 0.99409% | Inconclusive |
| 0.417 mm | 0.99141% | Inconclusive |
| 0.418 mm | 0.99125% | Sufficient |
| 0.425 mm | 0.99011% | Sufficient |
| 0.500 mm | 0.97674% | Sufficient |

Percentages are rounded upward. The [strict rule](r372/REPLAY.md#all-position-test) requires the central margin below 1% to exceed four times the sensitivity. At 0.400 mm the margin is 0.00880 points and the required margin is about 0.01151 points. This explains why the result there is still open. At the three [previously measured sites](RING_WIDTH_SITES.md), even 0.382 mm passed.

These statements concern a model of the instant of release with known signed outlines. They do not establish the smallest usable width, the accuracy of an instrument or a sustained effect. The true square has been fixed here. A practical question is whether one correction would work even if its true width were unknown.

[Plan](r372/PLAN.md) · [Limits](r372/bounds.csv) · [Widths](r372/decisions.csv) · [Interaction](r372/interaction.csv) · [Method and replay](r372/REPLAY.md) · [Resources](r372/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)
