# One velocity map measured the slowing to within 1% at half circulation

**Scientific R353 · Request R384 · 23 December 2026**

Imagine freezing the two rings at release. In a single plane we know how fast the water is moving and the outlines that enclose half the original circulation on opposite sides of one ring. **Can we tell how much the other ring slows spreading without waiting for a second frame?**

In this ideal constant-density model, yes. Across eight changes to the release, the largest error was **0.938% of the slowing**, below 0.940% including numerical uncertainty. The outline matters. At a 7 mm gap, extending the measurement to three quarters of the circulation raised the error to **1.356%**, beyond our 1% target.

![Signed percentage error in eight releases at 25%, 50% and 75% circulation. Only the 7 mm gap at 75% lies outside the target.](r353/map.png)

## What to measure in the picture

Trace each outline in the plane. Add up the water flowing out through its perimeter and subtract the water flowing in. The result is an area per second. Subtract the far side’s net flow from the facing side’s and multiply by **1.069494664**, rounded here from the [earlier calibration](RING_CALIBRATION.md). The same factor applies to every row. It accounts for the fact that the [far side feels the partner too](RING_SIDES.md).

For the nominal release, both rings have a radius of 15 mm, a 2 mm core scale, circulation of 3,600 mm²/s each and a tilt of 30° each. The closest gap is 8 mm. The difference between the two water fluxes is −9.5001 mm²/s. After the correction we estimate that the partner reduces the facing area rate by **10.1603 mm²/s**. Comparing the full facing rate with a matched isolated ring gives **10.1599 mm²/s**.

| Release | Facing water flux | Far water flux | Map estimate | Effect against isolation | Error bound |
|---|---:|---:|---:|---:|---:|
| Nominal | −10.1603 | −0.6602 | −10.1603 | −10.1599 | 0.006% |
| Circulation −10% | −9.1443 | −0.5942 | −9.1443 | −9.1439 | 0.007% |
| Circulation +10% | −11.1763 | −0.7262 | −11.1764 | −11.1759 | 0.006% |
| Core 1.8 mm | −8.2107 | −0.5338 | −8.2104 | −8.2107 | 0.006% |
| Core 2.2 mm | −12.3206 | −0.8004 | −12.3208 | −12.3172 | 0.032% |
| Gap 7 mm | −12.6809 | −0.7198 | −12.7923 | −12.6734 | 0.940% |
| Gap 9 mm | −8.2813 | −0.6065 | −8.2081 | −8.2813 | 0.885% |
| Tilt 25° | −8.4145 | −0.5143 | −8.4493 | −8.4141 | 0.420% |
| Tilt 35° | −11.9392 | −0.8355 | −11.8753 | −11.9388 | 0.534% |

*Half circulation, mm²/s, rounded independently. Negative flux means net inward motion. A negative effect means less spreading than in isolation. The last column rounds the largest absolute percentage error including numerical sensitivity upward.* [All signed comparisons](r353/comparison.csv)

The nominal release supplied the calibration using full area rates. We count the other eight separately. Each changed one property of the pair. The three contours share a velocity field within a release.

| Circulation enclosed | Within 1% | Outside 1% | Unresolved margin | Largest absolute error | Worst gap |
|---|---:|---:|---:|---:|---:|
| 25% | 8 | 0 | 0 | 0.932% | 9 mm |
| 50% | 8 | 0 | 0 | 0.938% | 7 mm |
| 75% | 7 | 1 | 0 | 1.356% | 7 mm |

All three nominal comparisons also passed. The direction of the small half-circulation error remains unresolved for the nominal release, both strength changes and the 1.8 mm core. In each case the distance to the 1% limit is clear. [Decision rules](r353/PLAN.md)

## Why the widest outline missed at 7 mm

The water inside an outline can move inward while viscosity carries rotation outward. To keep enclosing the same circulation, the outline must [move relative to the water](RING_EXCHANGE.md). Taking the difference between sides removes most of that extra motion. The remainder matters most at the smallest gap on the outer contour.

At 75% circulation the actual reduction in spreading was 25.5785 mm²/s. Using full area rates with the original calibration already overstated that reduction by 0.2345 mm²/s. Viscosity added 0.1051 mm²/s more spreading on the facing side than on the far side. Leaving that difference out increased the estimated slowing by another 0.1124 mm²/s after calibration. The map therefore gave **25.9254 mm²/s**, too much by **0.3469 mm²/s**. Even the lower error bound exceeds 1.355%.

At half circulation the same 7 mm gap left a much smaller viscous difference of 0.00745 mm²/s. The error rose from 0.875% to 0.938%, leaving just over 0.060 percentage points of margin after numerical uncertainty.

## Why actual measurements could be harder

At half circulation in the nominal release, 213.850 mm²/s flowed out through the stationary far outline and 214.511 mm²/s flowed in. Their sum was about **649 times** the magnitude of the net inward flow. On the facing side the ratio was about **23**. A uniform drift cancels in the net flow around a closed curve. Errors that vary around the curve need separate tests. [Inward and outward rates for all 54 outlines](r353/rims.csv)

This calculation assumes exact velocities on known rims. It leaves open how well a sampled or noisy velocity map would work and how to find the outlines from observations. It measures the partner’s effect at release. At 9 mm the [facing area still grows](RING_SENSITIVITY.md) despite the slowing. Duration, whole-ring contraction, joint preparation errors and experimental feasibility remain open.

[Derivation and replay](r353/REPLAY.md) · [All settings](r353/budgets.csv) · [Uncertainty](r353/uncertainty.csv) · [Controls](r353/controls.json) · [Resources](r353/resources.txt) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
