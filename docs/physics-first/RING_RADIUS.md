# The second ring reverses spreading at an 8 mm gap

**Scientific R338 · Request R363 · 19 December 2026**

At the closest part of the ring, a circle enclosing half the original circulation **starts shrinking at 0.123 mm/s**. Move the other ring just one millimetre farther away and the circle **starts growing at 0.055 mm/s**. Remove the other ring and it grows at **0.840 mm/s**.

This is the initial response of a viscous, constant-density model. It gives us a sharper prediction than [the local spin measurements](RING_SECTIONS.md). Less space is needed to enclose a fixed amount of swirl at the 8 mm gap, at least initially. How long that lasts and how the cross section changes shape remain open.

![The flow overcomes viscous spreading at 8 mm. At 9 mm it falls short. The radii containing a quarter, half and three quarters of the original circulation agree on the sign at both gaps.](r338/rates.png)

[Fixed plan](r338/PLAN.md) · [Signed comparisons](r338/comparison.csv) · [Disk and loop calculations](r338/budgets.csv) · [Checks](r338/controls.json) · [Derivation and replay](r338/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Why a millimetre matters

Consider two 15 mm rings approaching at 60° after the pistons stop. Each has a 2 mm Gaussian core scale and circulation of 0.0036 m²/s. The gap is the shortest distance between the core centerlines. These are [idealized release conditions](RING_PREPARATION.md). The only change between the pairs is the spacing.

Start a circle on the facing centerline and carry its center with the water. Viscosity spreads rotation across the edge. The flow induced by the partner draws rotation inward. The circle has to grow or shrink to keep enclosing 0.0018 m²/s of circulation. Its initial radius is about 1.668 mm in all three cases.

| Facing section | Flow relative to the translating circle | Viscous contribution | Net radius rate | Change from isolation |
|---|---:|---:|---:|---:|
| Isolated | 0.00000 | +0.83964 | **+0.83964** | — |
| 8 mm gap | −0.96238 | +0.83969 | **−0.12270** | −0.96234 |
| 9 mm gap | −0.78500 | +0.83964 | **+0.05464** | −0.78500 |

*All rates in mm/s. Columns are rounded independently. A negative net rate means the circle narrows. A negative change from isolation means the partner opposes spreading.*

The viscous contribution barely changes. At 9 mm the flow cancels about 93.5% of it. At 8 mm the inward effect is stronger than the outward effect. Both comparisons show why measuring the interaction is easier than deciding whether the core tightens.

## How much depends on our choice of circle?

The [isolated ring](CONCENTRATION_AND_WATER_STEP.md) taught us that an arbitrary measuring edge can make a spreading vortex look narrower. Here each circle encloses a fixed fraction of the original circulation of **one** ring. All crossings are unique and lie on the near side of the midpoint between the rings.

| Original circulation enclosed | Isolated | 8 mm gap | 9 mm gap |
|---|---:|---:|---:|
| 25% | +0.541 / +0.503 | −0.078 / −0.073 | +0.036 / +0.033 |
| 50% | +0.840 / +0.503 | −0.123 / −0.074 | +0.055 / +0.033 |
| 75% | +1.187 / +0.503 | −0.174 / −0.074 | +0.076 / +0.032 |

*Each entry gives mm/s followed by the fractional rate in s⁻¹, using the marker on the geometric line.*

Starting the marker at peak rotation instead gives half-circulation rates of **+0.838, −0.125 and +0.053 mm/s**, respectively. The uncertainty estimates including that choice are 0.00139, 0.00236 and 0.00199 mm/s. Every absolute rate and every pair-minus-isolated difference passed the quarter-signal test for both centers. These estimates cover the numerical checks and center choice. They exclude variation in the actual nozzle release.

An independent calculation around the rim agreed with the disk calculation within 3 × 10⁻⁹ mm/s. For the isolated ring, slopes inferred from the first four [saved samples](r291/sections/n16_L80_s4.csv) agreed within 0.011% at all three fractions after accounting for the small difference in viscosity. The paired fields were evaluated only at release.

## What would be measurable over time?

If the initial rates held for 20 ms, the half-circulation radius would change by **−2.45 µm at 8 mm** and **+1.09 µm at 9 mm**. The corresponding differences from the isolated ring would be much larger, −19.25 and −15.70 µm. These are sensitivity estimates. We have no paired time history.

The [quarter-signal criterion](RING_EVOLUTION_DESIGN.md#measurements-and-prospective-decision-limits) would require uncertainty below about **0.61 and 0.27 µm** on the two absolute changes at that scale. The requirement applies to the measured change, including uncertainty in the center, sampling and numerical solution. Use the actual changes at each output in any future test.

A circular radius can change when a core deforms. The [contour comparison](RING_CONTOUR.md) found that the area enclosing the same circulation also starts shrinking at 8 mm and growing at 9 mm when the boundary follows the shape of the core. Sustained contraction would also require an identifiable core, retained circulation, elongation and intensification together over at least three outputs. The compressible rotating-water tests remain unqualified.
