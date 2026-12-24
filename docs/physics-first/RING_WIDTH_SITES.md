# Does a 0.380 mm width correction work at the next grid position?

**Scientific R368 · Request R394 · 24 December 2026**

**Two positions pass and one remains undecided.** In this model we want to recover how much a second vortex ring slows the first ring’s spreading at release. We know the outlines and the velocity averaged over each 0.500 mm square. What happens if we use a width of only 0.380 mm to reconstruct the velocity between the readings?

At the [original position](RING_ASSUMED_WIDTH.md) we get **0.99390%** too much slowing. At the [upper prediction position](RING_MEAN_DIRECT.md) we get **0.99417%** too much. Both central estimates are below 1%. The second leaves only 0.00583 percentage points to the limit. We require more than four times the numerical sensitivity, about 0.00601 points.

![Three horizontal bars show when the error passes, misses or remains undecided. A magnified plot shows the original position just passing at 0.380 mm and the upper prediction passing by 0.382 mm.](r368/width_sites.png)

## Which widths work at all three positions?

For the 7 mm gap, all three pass when the assumed width is **strictly above about 0.38122254 mm** through 0.500 mm. The exact dividing value is inside a [short bracket](r368/common.csv). At equality the limiting position remains undecided. In exact steps of 0.001 mm, **0.382 mm** is the first shared pass.

| Grid position | Zero correction | Assume 0.380 mm | Assume 0.400 mm | Use the full 0.500 mm |
|---|---:|---:|---:|---:|
| Lower prediction | 0.96220% | 0.92705% | 0.92325% | 0.90132% |
| Original | 1.02176% | 0.99390% | 0.99089% | 0.97353% |
| Upper prediction | 1.02199% | 0.99417% | 0.99116% | 0.97381% |

These are central overestimates of the partner’s effect, as a percentage of that effect. Zero correction treats all square averages as point values. We kept the half-circulation outlines, 0.500 mm grid spacing and calibration fixed. The positions called lower and upper were chosen in advance for the fully corrected case. The two new positions have 440 velocity readings between them.

| Grid position | Resolved miss in 0.001 mm steps | Undecided | Resolved pass |
|---|---|---|---|
| Lower prediction | None | None | 0.000–0.500 mm |
| Original | 0.000–0.285 mm | 0.286–0.379 mm | 0.380–0.500 mm |
| Upper prediction | 0.000–0.287 mm | 0.288–0.381 mm | 0.382–0.500 mm |

## Why another position matters

Moving the grid changes the sixteen squares contributing to each point of the outline. Even with the correct width, the interpolation adds to the ideal map’s bias at the upper position and partly cancels it at the lower position. Treating the means as points gives a resolved miss at the upper position. At the lower position every width in the comparison passes.

The original and upper positions are close enough that a tiny change in the remaining margin changes the answer. Three positions cannot settle every possible translation. These widths describe a numerical reconstruction of accurate, aligned square means on known outlines. An experiment would also have to measure the velocity and locate the outlines. This calculation gives no instrument tolerance or duration of the effect.

[Predeclared checks](r368/PLAN.md) · [Full measurements](r368/comparison.csv) · [Three-position decisions](r368/decisions.csv) · [Continuous boundaries](r368/crossings.csv) · [Method and replay](r368/REPLAY.md) · [Resources and hashes](r368/resources.txt) · [Current task](../../SESSION_HANDOFF.md#next-task)
