# What part of the error depends on both grid shifts?

**Scientific R369 · Request R394 · 24 December 2026**

At a 7 mm ring gap, the part that depends jointly on the horizontal and vertical shifts can cost at most **0.00326 percentage points** of the partner’s effect with the separation used here. This covers every position of the aligned 0.500 mm grid and every assumed square width from a point through 0.500 mm. The actual square width stays at 0.500 mm.

The distinction matters because [three grid positions gave different answers](RING_WIDTH_SITES.md) when the assumed width was 0.380 mm. To tell whether a correction works everywhere, we need to account for both directions moving at once.

![Separating the constant part cuts the upper allowance for the interaction. It stays below 0.00326 percentage points at every assumed width.](r369/width_bound.png)

## Where the larger numbers went

A velocity that curves across a square can have a different average from its value at the center. For a quadratic, using the wrong width leaves the **same extra term wherever the grid starts**. Assigning this term to the interaction between directions would exaggerate how much that interaction can vary.

We kept the part independent of position, the part that varies with horizontal shift alone, the part that varies with vertical shift alone, and the remainder. The better separation gives a smaller allowance for the remainder. The full measurement stays the same. With no correction, for instance, the part independent of position adds about **0.05376 percentage points** to the ideal map’s error.

| Assumed width | Upper allowance for the interaction | Margin to 1% at the upper prediction position, before sensitivity |
|---:|---:|---:|
| 0.380 mm | 0.00285 points | 0.00583 points |
| 0.400 mm | 0.00291 points | 0.00884 points |
| 0.500 mm | 0.00326 points | 0.02619 points |

The margin in the last column already includes the interaction at that position. Subtracting a uniform allowance is a comparison of scales only. At 0.380 and 0.400 mm the difference between the two columns remains unresolved by the strict quarter rule. At 0.500 mm the difference is positive even under that rule. The [earlier decisions](RING_WIDTH_SITES.md) at those positions stand.

## What this leaves open

The two individual shifts can still move the estimate. We need both signed ranges before we can say which assumptions work for every position. The smaller bound includes numerical sensitivity and a bound on the polynomial approximation. It assumes exact uniform square averages and known half-circulation outlines at release. It gives no experimental tolerance.

[Preset plan](r369/PLAN.md) · [Three controls](r369/comparison.csv) · [Allowances and margins](r369/room.csv) · [Reconstruction checks](r369/checks.csv) · [Method and replay](r369/REPLAY.md) · [Resources](r369/resources.txt) · [Current task](../../SESSION_HANDOFF.md#next-task)
