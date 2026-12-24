# How much circulation stayed with the same water?

**Scientific R342 · Request R370 · 23 December 2026**

After 20 milliseconds, the water that started with half the isolated ring's circulation held **98.621% of its own starting value**. Viscosity carried the rest across the moving boundary. The water's cross section grew **0.515%**. Enclosing the original circulation required **1.300%** more area than at release.

![The dashed loop follows the original water. At 20 ms it extends farther to the left than the solid curve of fixed circulation, which extends farther to the right. The area of the original water rises 0.515% while its circulation falls 1.379%.](r342/material.png)

*The left panel shows the same scale in both directions. Darker blue indicates stronger rotation. The right panel compares each quantity with its own starting value. The circles use the integrated rates of area change and viscous transport.*

The [two principal widths](RING_SHAPE.md) show how the marked water changed shape. By 20 ms its short axis had shrunk 3.70% and its long axis had grown 4.37%.

## Two ways to follow a core

Imagine marking the water inside a loop at release. The dashed line moves with that water. No water crosses it, but viscosity can transfer rotation through it. The teal line follows the strongest rotation and adjusts to enclose exactly 0.0018 m²/s of circulation at every instant. It can pass through the marked water.

Both loops began at **8.730 mm²**. At 20 ms the marked water occupied 8.775 mm² and held 0.00177518 m²/s of circulation. Its mean vorticity, circulation divided by area, fell from 206.18 to 202.30 s⁻¹. The teal loop enclosed 8.844 mm². The small difference in area alone cannot tell us how much water the two loops still have in common.

| Time | Area of marked water | Area at fixed circulation | First minus second | Circulation in marked water |
|---|---:|---:|---:|---:|
| 19 ms | +0.49981 ± 0.00246 | +1.26008 ± 0.00154 | −0.76027 ± 0.00400 | −1.31067 ± 0.00359 |
| 19.5 ms | +0.50814 ± 0.00248 | +1.28025 ± 0.00160 | −0.77211 ± 0.00408 | −1.34486 ± 0.00363 |
| 20 ms | +0.51511 ± 0.00252 | +1.30005 ± 0.00165 | −0.78494 ± 0.00418 | −1.37905 ± 0.00367 |

*Changes since release in percent. Differences and measurement uncertainties in percentage points. Each comparison includes both uncertainties.*

## Why the earlier inward flow did not shrink the marked water

The [earlier flow calculation](RING_BALANCE.md) measured water motion at the **teal** boundary. Its contribution to the area change was −0.741 percentage points. The water along the **dashed** boundary followed a different path. Integrating the outward component of its velocity gave +0.51511% for its area change. The two boundaries sample different parts of the same flow, where some stretches of the ring lengthen and others shorten.

The marked water conserved volume within measurement uncertainty. Its mean distance from the ring axis went from 14.933 to 14.857 mm. A smaller mean circumference leaves more cross-sectional area for the same volume. Meanwhile viscosity transferred rotation outward. At 20 ms the vorticity along the marked rim ranged from 118 to 171 s⁻¹. Using one value all the way around would miss that variation.

## Does the answer depend on the starting loop?

| Initial share | Material area | Area at fixed circulation | Material minus fixed | Material circulation | Mean vorticity |
|---|---:|---:|---:|---:|---:|
| 25% | +0.149% | +0.659% | −0.511 | −1.690% | −1.836% |
| 50% | +0.515% | +1.300% | −0.785 | −1.379% | −1.884% |
| 75% | +0.795% | +1.999% | −1.204 | −0.934% | −1.716% |

*After 20 ms. Differences in percentage points, rounded independently.* All five columns passed the [quarter-signal test](r291/PROTOCOL.md) for each starting loop at the final three times. The two areas grew, and the original water carried less circulation with lower mean vorticity. This gives no evidence for sustained contraction in the isolated ring.

## Cross-checks and limits

At half circulation the integrated viscous transport predicted a change of −1.37917%. Measured minus predicted was **+0.00013 ± 0.00377 percentage points**. The area residual was −0.00000011 ± 0.00309 points. Neither residual has a resolved sign. Every volume and transport residual stayed inside its uncertainty across all 123 measurements.

We used 41 saved sections of a [constant-density, axisymmetric simulation](RING_EVOLUTION.md). Six reference markers agreed within 0.011 µm. The uncertainties measure sensitivity to tracking, interpolation and integration on those samples. Solver error for the material loops remains unknown. The loss applies to the selected water inside each loop. It does not measure a loss from the whole ring or show how long the [two-ring effect](RING_CONTOUR.md) lasts.

[Paths](r342/paths.npz) · [Integrals](r342/integrals.csv) · [Changes and residuals](r342/series.csv) · [Sensitivities](r342/uncertainty.csv) · [Controls](r342/controls.json) · [Derivation and replay](r342/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

The [overlap measurement](RING_OVERLAP.md) found that 92.50% of the marked water lay inside the half-circulation contour after 20 ms. Of the water then inside, 9.30% had started outside.
