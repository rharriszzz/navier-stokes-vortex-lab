# How much of the original water is still inside?

**Scientific R343 · Request R371 · 23 December 2026**

After 20 milliseconds, **92.50% of the marked water** was inside the contour enclosing half the isolated ring’s starting circulation. Looking at the water inside that contour at 20 ms, **9.30% had started outside**. The two percentages use different volumes because the contour now encloses more water.

![At 20 ms, marked water outside the contour forms an orange crescent on the side nearer the ring axis. Water that started outside forms a teal crescent on the far side. The two shares reach 7.50% and 9.30% respectively.](r343/overlap.png)

*The left panel uses the same scale on both axes. The pale blue region belongs to both groups. The bands on the right show measurement uncertainty on the saved fields.*

## Start with a drop of water

Imagine adding dye at release to the water carrying half the ring’s circulation, then following that water perfectly. The marked volume was **0.8191 mL**. The solid outline follows the strongest rotation and adjusts to keep enclosing 0.0018 m²/s of circulation. It can cut through the marked water.

| Where the water was at 20 ms | Volume around the ring | Section area | Circulation |
|---|---:|---:|---:|
| Marked and still inside | 0.7577 mL | 8.0690 mm² | 1,682.76 mm²/s |
| Marked and outside | 0.0614 mL | 0.7060 mm² | 92.42 mm²/s |
| Started outside and now inside | 0.0776 mL | 0.7745 mm² | 117.24 mm²/s |

Divide 0.7577 mL by the **initial marked volume** to get the 92.50% still inside. Divide the 0.0776 mL from outside by the **current enclosed volume** of 0.8353 mL to get 9.30%. Values are rounded independently. These are snapshots. A water parcel could leave and return between observations. The measurement cannot count all crossings or measure mixing.

The [earlier 98.621% result](RING_MATERIAL.md) concerned the **circulation carried by all the marked water**, including the orange crescent. Viscosity transfers rotation across a moving water boundary. Following rotation and following water answer different questions.

## Why the small area difference hides a larger change

The orange and teal crescents occupied 8.087% and 8.872% of the original cross-sectional area. Subtract them and only **0.785%** remains. For volume the difference was **1.980%** of the original marked volume. The teal crescent lies farther from the ring axis on average. A square millimetre farther out sweeps a longer path around the ring and accounts for more water. The [calculation](r343/REPLAY.md) weights each piece of area by its distance from the axis.

| Time | Original water still inside | Original water outside | Current water that started outside |
|---|---:|---:|---:|
| 19 ms | 92.720 ± 0.098 | 7.280 ± 0.098 | 8.991 ± 0.114 |
| 19.5 ms | 92.608 ± 0.101 | 7.392 ± 0.101 | 9.146 ± 0.117 |
| 20 ms | 92.501 ± 0.103 | 7.499 ± 0.103 | 9.295 ± 0.120 |

*Percent by volume, with uncertainties in percentage points.* The first two columns of measurements use the marked volume at release. The third uses the volume inside the contour at each time. Each departure from its release value cleared the [quarter-signal rule](r291/PROTOCOL.md) at all three times. The small differences between adjacent times have no such claim.

## Does the starting contour matter?

| Initial share of circulation | Original water still inside at 20 ms | Current water that started outside | Enclosed minus marked volume, % of original |
|---|---:|---:|---:|
| 25% | 86.607 ± 0.131 | 15.059 ± 0.167 | +1.962 ± 0.261 |
| 50% | 92.501 ± 0.103 | 9.295 ± 0.120 | +1.980 ± 0.206 |
| 75% | 96.042 ± 0.069 | 5.839 ± 0.075 | +1.998 ± 0.137 |

All three contours enclosed some water that started outside. At 25%, subtracting the two outside areas gives **+0.511 ± 0.187** percentage points of the original area. Its sign is unresolved by this subtraction. The [earlier direct comparison of total areas](RING_MATERIAL.md) resolved that difference. Measuring the two narrow regions separately includes uncertainty in where their boundaries lie, even when the shifts cancel in the totals.

## What the checks establish

Two methods found the same two crossings at all 40 times after release for each contour. They agreed on the position of each crossing within 0.001 µm. For every part, their area, volume and circulation differed by less than 0.000002% of the corresponding release total. Both methods use the same saved fields. The larger uncertainties above include sensitivity to the paths and the sampled fields.

This analysis uses a [constant-density, axisymmetric simulation of one ring](RING_EVOLUTION.md). It does not establish solver accuracy, the fate of the entire ring or the duration of [narrowing with a partner](RING_CONTOUR.md). The [paired release calculation](RING_EXCHANGE.md) measures how fast the contour passes through the water in both directions at the facing section.

[Parts in SI units](r343/parts.csv) · [Water shares and differences](r343/series.csv) · [Crossings](r343/crossings.csv) · [Checks](r343/checks.csv) · [Uncertainty](r343/uncertainty.csv) · [Decisions](r343/controls.json) · [Method and replay](r343/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
