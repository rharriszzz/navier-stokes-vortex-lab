# The same circulation starts occupying less area at an 8 mm gap

**Scientific R339 · Requests R364 and R367 · 23 December 2026**

At the facing part of one ring, the area enclosing half its original circulation starts **shrinking at 1.380 mm²/s** with the second ring 8 mm away. At 9 mm the area **grows at 0.499 mm²/s**. Alone it grows at **8.780 mm²/s**. Both gaps slow spreading. Only the closer pair reverses it at release.

![Signed rotation in the facing plane of the 8 mm pair. A white contour encloses half the release circulation on the left. The initial area rate is negative only at 8 mm.](r339/area.png)

The [earlier circles](RING_RADIUS.md) had to stay circular even if the core flattened. Here we draw a boundary through points with the same rotation through the plane, measured by signed normal vorticity. We adjust that value so the region around the left peak always encloses 0.0018 m²/s of circulation. Its initial area is about 8.730 mm² in all three cases. The boundary can deform and move relative to the water.

[Signed comparisons](r339/comparison.csv) · [Integral and loop budgets](r339/budgets.csv) · [Controls](r339/controls.json) · [Fixed checks](r339/PLAN.md) · [Derivation and replay](r339/REPLAY.md)

## What changes the sign?

| Facing section | Flow | Viscosity | Net area rate | Change in rate from isolation |
|---|---:|---:|---:|---:|
| Isolated | 0.000 | +8.780 | +8.780 | — |
| 8 mm gap | −10.160 | +8.780 | **−1.380** | −10.160 |
| 9 mm gap | −8.281 | +8.780 | **+0.499** | −8.281 |

*All entries in mm²/s, rounded independently.* Viscosity spreads rotation across the boundary. The partner induces a flow that draws water inward through the section's perimeter. At 9 mm the inward contribution offsets about 94% of viscous spreading. At 8 mm it more than offsets it. The edge vorticity starts near 142.91 s⁻¹. To keep the circulation fixed, the edge value rises at 24.95 s⁻² at 8 mm and falls at 6.44 s⁻² at 9 mm.

| Original circulation | Initial area, mm² | Isolated | 8 mm gap | 9 mm gap |
|---|---:|---:|---:|---:|
| 25% | 3.62 | +3.644 | −0.538 | +0.232 |
| **50%** | **8.73** | **+8.780** | **−1.380** | **+0.499** |
| 75% | 17.46 | +17.560 | −3.042 | +0.786 |

*Last three columns give area rate in mm²/s.* Each contour closed around the left peak before reaching the midplane. Differentiating circulation along the boundary independently reproduced the area rates within 2.52 × 10⁻⁸ mm²/s. The estimated numerical uncertainty is below 0.000021 mm²/s per rate and 0.000041 mm²/s per paired difference. All signs clear the quarter-signal test. These checks cover the calculation at fixed inputs. They exclude uncertainty in the [physical release](RING_PREPARATION.md).

The [nine preparation checks](RING_SENSITIVITY.md) show how much this conclusion depends on the starting core. At the same 8 mm gap a thinner 1.8 mm core spreads at 0.561 mm²/s. Its isolated control spreads at 8.772 mm²/s.

The [far side of the same ring](RING_SIDES.md) gives a useful approximate baseline. Using it in place of an isolated ring understates the slowing of the half-circulation section by 6.50% at 8 mm and 7.32% at 9 mm.

## What the circle got right

The equal-area radius is the radius a circle would need to cover the measured area. It lets us compare three definitions in the same units.

| Half-circulation radius rate, mm/s | Circle carried from centerline | Circle carried from peak | Equal-area radius |
|---|---:|---:|---:|
| Isolated | +0.83964 | +0.83826 | +0.83825 |
| 8 mm gap | −0.12270 | −0.12506 | −0.13176 |
| 9 mm gap | +0.05464 | +0.05265 | +0.04760 |

All three definitions agree on direction for all three fractions. The precise speed depends on the measurement. For example, at 9 mm the outer 75% gives +0.07608, +0.06738 and +0.05303 mm/s respectively. The small differences between the isolated contour and peak-centered circle at 25% and 50% are unresolved. In a future time series, follow the contour and the carried circles separately, each relative to its own release value.

## How small is the signal?

If the initial rates held for 20 ms, the half-circulation area changes would be about **−0.316%** and **+0.114%** at 8 and 9 mm. At those scales the quarter-signal rule would require uncertainty below **0.079 and 0.029 percentage points**, respectively. Comparing each pair with the isolated control of the same age gives a larger signal. We have no paired time history.

These are constant-density, viscous release calculations. Holding circulation fixed by construction does not demonstrate that the ring retains it. The selected area also differs from the [effective area of the whole section](CONCENTRATION_AND_WATER_STEP.md). Before claiming sustained contraction, require independent evidence of retained circulation, area and radius decreases, material stretching and stronger rotation together over at least three consecutive outputs. End parent attribution if the cores cease to separate. The compressible rotating-water tests remain unqualified.

[Measuring entry and exit separately](RING_EXCHANGE.md) shows that outside water enters even as the contour shrinks at 8 mm. The marked section itself starts shrinking by 10.16 mm²/s.

At 9 mm, the [mean rotation of the marked water](RING_SPIN.md) rises even as the mean within the expanding contour falls. The marked section shrinks faster in proportion than it loses circulation.

The [41 isolated-ring snapshots](RING_SNAPSHOTS.md) resolve 1.300% growth of the half-circulation area over 20 ms. The sampling uncertainty was small enough for both conditional scales in this single-ring test. The [balance of flow and viscosity](RING_BALANCE.md) explains the slowdown in isolation.

The [two widths of the contour](RING_WIDTH.md) start changing in opposite directions at both gaps. At 8 mm the shorter semiaxis shrinks by 8.96 mm/s while the longer one grows by 8.72 mm/s. [Next calculation](../../SESSION_HANDOFF.md#next-task)
