# A second ring slows spreading in nine releases and reverses it in six

**Scientific R349 · Request R377 · 23 December 2026**

At the nominal 8 mm gap and 2 mm core scale, the area enclosing half a ring’s original circulation starts shrinking at **1.380 mm²/s**. Reduce only the core scale to 1.8 mm and the area starts **growing at 0.561 mm²/s**. The partner still has a large effect. The thinner ring on its own would start spreading at **8.772 mm²/s**.

Across all nine [preparation cases](RING_PREPARATION.md#which-signs-survive-preparation-errors), the partner reduced the initial area rate by **8.21 to 12.67 mm²/s**. In three cases viscous spreading still exceeded the inward flow. A thinner core, a 9 mm gap or a smaller tilt each sufficed to reverse the nominal prediction.

![An arrow from each single-ring rate to its paired rate points left. Six end below zero. At a 1.8 mm core scale, a 9 mm gap and 25 degrees of tilt, the paired area still grows. The peak weakens in those same three cases.](r349/preparation.png)

## What the arrows measure

Slice across the left ring where it faces the other ring. Draw a boundary through points with equal rotation through that slice. Choose the value so that the region surrounding the peak encloses half the starting circulation of **one ring in that release**. The boundary can move relative to the [water inside](RING_EXCHANGE.md). For each arrow we remove the other ring to find the single-ring reference while keeping the left ring in the same position and orientation.

Both rings have radius 15 mm. The nominal core scale is 2 mm, circulation is 3,600 mm²/s per ring, the centerlines approach within 8 mm and each ring tilts 30° from vertical. The included angle is 60°. Each variation changes one property of both rings. The two circulation variations use half-circulation targets of 1,620 and 1,980 mm²/s. All other rows use 1,800 mm²/s. Changing tilt preserves the facing gap.

| Change from nominal | Single | Paired flow | Paired viscosity | Paired total | Pair minus single |
|---|---:|---:|---:|---:|---:|
| Nominal | +8.780 | −10.160 | +8.780 | −1.380 | −10.160 |
| Circulation −10% | +8.780 | −9.144 | +8.780 | −0.364 | −9.144 |
| Circulation +10% | +8.780 | −11.176 | +8.780 | −2.396 | −11.176 |
| Core 1.8 mm | +8.772 | −8.211 | +8.772 | +0.561 | −8.211 |
| Core 2.2 mm | +8.788 | −12.321 | +8.792 | −3.529 | −12.317 |
| Gap 7 mm | +8.780 | −12.681 | +8.787 | −3.894 | −12.673 |
| Gap 9 mm | +8.780 | −8.281 | +8.780 | +0.499 | −8.281 |
| Tilt 25° | +8.780 | −8.415 | +8.780 | +0.366 | −8.414 |
| Tilt 35° | +8.780 | −11.939 | +8.780 | −3.159 | −11.939 |

*Initial area rates in mm²/s. Negative means shrinking in the paired total column and a lower rate than in isolation in the last column. Entries are rounded separately.* [Signed rates and decisions](r349/rates.csv) · [Integrated and boundary measurements](r349/budgets.csv)

## Why does the thinner core spread?

Flow into the section balances the stretching of water along the ring. The [flow contribution](r339/REPLAY.md#moving-the-boundary) is the negative of the local stretching rate integrated over the section. The mean stretch is similar at all three widths. Its integral is smaller for the thinner core. At a core scale of 1.8 mm the half-circulation section starts at 7.07 mm², compared with 8.73 mm² for the nominal ring and 10.57 mm² at 2.2 mm. The flow removes area at 8.21, 10.16 and 12.32 mm²/s respectively, or about 1.16 to 1.17 times the starting area per second. Viscosity adds about 8.78 mm²/s in all three. Only the smallest of the three sections gains area overall.

A straight Gaussian vortex helps explain this. The squared core scale grows by 4ν per second under pure diffusion. The area holding half its circulation is π times that squared scale times log 2. Its rate of spreading is therefore **4πν log 2**, about **8.74 mm²/s**, independent of initial width. The curved ring gives slightly different rates.

Changing circulation at fixed geometry works differently. Increasing the strength of both rings by 10% increases their velocities by 10%. The target circulation increases in the same proportion so the initial contour stays put. The inward flow contribution grows by 10% in magnitude while the viscous area contribution stays fixed. This [scaling check](r349/REPLAY.md#scaling-and-numerical-sensitivity) also holds for the two other contours.

## Does the answer depend on how much circulation we enclose?

| Change from nominal | Inner 25% | Half | Inner 75% | Peak rate, s⁻¹ |
|---|---:|---:|---:|---:|
| Nominal | −0.538 | −1.380 | −3.042 | +0.142 |
| Circulation −10% | −0.120 | −0.364 | −0.981 | +0.027 |
| Circulation +10% | −0.956 | −2.396 | −5.103 | +0.256 |
| Core 1.8 mm | +0.256 | +0.561 | +0.930 | −0.093 |
| Core 2.2 mm | −1.416 | −3.529 | −7.388 | +0.315 |
| Gap 7 mm | −1.571 | −3.894 | −8.018 | +0.424 |
| Gap 9 mm | +0.232 | +0.499 | +0.786 | −0.069 |
| Tilt 25° | +0.181 | +0.366 | +0.495 | −0.056 |
| Tilt 35° | −1.271 | −3.159 | −6.642 | +0.343 |

*The first three numerical columns give paired area rates in mm²/s. The last gives the [archived fractional rate of local vorticity](ring-experiment/sensitivity.csv) following water at the facing peak.*

All three contours agree on the direction in each release. All 27 paired rates are lower than their single-ring controls. In these nine cases the peak strengthens exactly where the area shrinks. The peak measures one point while the contour measures an entire section. Agreement at the tested settings leaves open whether both change sign at the same circulation.

## What the checks establish

Every contour stayed on the left side of the midpoint. An independent calculation along the moving boundary reproduced each fine area rate within 0.000000026 mm²/s. Numerical sensitivity was below 0.000021 mm²/s per area rate and 0.000041 mm²/s per matched difference. Each reported direction cleared the strict quarter-signal test, including both errors on differences. The isolated flow contribution and nine of the 27 small differences in viscous contribution have unresolved signs. At half circulation those differences are unresolved for the 1.8 mm core and the 9 mm gap.

The best-supported experimental target here is **how much the partner reduces spreading**. A release can miss absolute shrinkage and still show a large reduction. These constant-density calculations cover one instant. The nine cases give no bound on simultaneous errors in width, tilt, gap or strength. They give no duration or guarantee of preparation in a tank. A [single ring flattens](RING_SHAPE.md) and even the [shrinking contour can widen in one direction](RING_WIDTH.md). Keep the [requirements for sustained contraction](r291/PROTOCOL.md), including retained circulation, material elongation, intensification and consistent narrowing over three consecutive outputs. Compressible evolution of rotating water remains unqualified.

[Preset checks](r349/PLAN.md) · [Uncertainty terms](r349/uncertainty.csv) · [Geometry, peaks and controls](r349/controls.json) · [Derivation and replay](r349/REPLAY.md) · [Next calculation](../../SESSION_HANDOFF.md#next-task)
