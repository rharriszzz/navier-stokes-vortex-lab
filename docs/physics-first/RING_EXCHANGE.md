# A shrinking contour can still take in water

**Scientific R344 · Request R372 · 23 December 2026**

At an **8 mm gap**, the area enclosing half the original circulation starts shrinking by **1.380 mm²/s**. Yet the contour sweeps over water from outside at **52.069 mm²/s**. It leaves some of the original water behind at **43.288 mm²/s**. Both motions occur around the same rim at the same instant.

![At 8 mm the contour overtakes the water on the upper right arc and falls behind it on the lower left. Entry exceeds exit by about 8.78 square millimetres per second in all three cases.](r344/exchange.png)

## How can more water enter than leave as the area shrinks?

Imagine marking the water inside the left ring’s [half-circulation contour](RING_CONTOUR.md) at release. At that instant the two outlines coincide. Then one outline follows the marked water. The other adjusts to keep enclosing the same circulation, 0.0018 m²/s.

The **marked water itself** starts occupying less area in this slice. Water can stretch along the ring and occupy a smaller cross section at constant density. At 8 mm that decrease is **10.160 mm²/s**. The contour gains **8.780 mm²/s** relative to the marked water after accounting for both directions. The decrease wins by **1.380 mm²/s**.

At **9 mm** the marked section shrinks more slowly. The net gain relative to the water is again about 8.780 mm²/s, enough to leave the contour **growing by 0.499 mm²/s**. The change in direction comes from the strength of the squeeze on the marked water.

| Facing section | Entry | Exit | Entry − exit | Marked area rate | Contour area rate |
|---|---:|---:|---:|---:|---:|
| Isolated | 49.6130 | 40.8332 | +8.7798 | ≈ 0 | +8.7798 |
| 8 mm gap | 52.0685 | 43.2883 | +8.7802 | −10.1603 | **−1.3801** |
| 9 mm gap | 51.4287 | 42.6489 | +8.7798 | −8.2813 | **+0.4986** |

*Initial rates in mm²/s, rounded independently.* Entry counts area newly inside the contour that the marked water does not cover. Exit counts area of marked water left outside. Both start at zero area. Add entry and subtract exit from the rate for the marked section to get the rate for the contour. At half circulation the estimated numerical uncertainties are below 0.00020 for each direction, 0.00011 for the marked area rate and 0.00049 for the reconstructed contour rate. The isolated marked area rate is indistinguishable from zero.

## Where do the two motions meet?

The dots in the figure separate two arcs. On the teal arc the contour moves outward relative to the water. On the orange arc it moves inward. Near the front of the left ring, in its direction of travel, outside water comes inside the contour. Near the back some marked water falls outside. The arrows show only the relative motion perpendicular to the contour.

Measure angle about the peak, starting radially away from the left ring’s axis and turning toward the back of that ring. In isolation the arc where marked water leaves runs from **3.75° to 176.68°**. It runs from **3.50° to 177.53°** at 8 mm and **3.66° to 177.33°** at 9 mm. The rest of each rim takes in water. [Rim measurements](r344/profiles.csv) · [Locations of the sign changes](r344/crossings.csv)

## What does the second ring change?

Both directions get faster at both gaps. The increases almost cancel. For example, at 8 mm the half-circulation rates rise by **2.45550** and **2.45509 mm²/s** compared with isolation. Subtracting those increases gives **+0.00041 ± 0.00077 mm²/s**. That difference has no resolved sign.

| Circulation enclosed | Gap | Extra entry | Extra exit | Change in entry − exit | Contour area rate with partner |
|---|---:|---:|---:|---:|---:|
| 25% | 8 mm | +1.57130 | +1.57127 | +0.00003 ± 0.00066 | −0.53773 |
| **50%** | **8 mm** | **+2.45550** | **+2.45509** | +0.00041 ± 0.00077 | **−1.38010** |
| 75% | 8 mm | +3.46908 | +3.46096 | **+0.00812 ± 0.00112** | −3.04188 |
| 25% | 9 mm | +1.16261 | +1.16261 | +0.00000 ± 0.00066 | +0.23229 |
| **50%** | **9 mm** | **+1.81569** | **+1.81568** | +0.00001 ± 0.00077 | **+0.49855** |
| 75% | 9 mm | +2.57357 | +2.57319 | +0.00038 ± 0.00112 | +0.78554 |

*Rates in mm²/s. Extra entry, extra exit and the change in their difference all subtract the corresponding isolated result. Uncertainties are rounded up.* Each directional increase has uncertainty below 0.00056 mm²/s. Only the 75% contour at 8 mm resolves the small change in the difference under the [quarter-signal rule](r291/PROTOCOL.md). All six contour rates agree in sign with the [earlier direct measurement](RING_CONTOUR.md).

## Limits of the result

This is one instant in the symmetry plane of a free-space, constant-density calculation. A rate of area change in this slice cannot tell us how much **volume** has crossed around the two tilted rings. The [single-ring volume calculation](RING_OVERLAP.md) relies on axial symmetry. We have no paired time history here. Neither mixing, retention over time, sustained contraction nor physical preparation has been established. The [circulation and area budgets for the marked water](RING_SPIN.md) show that its mean rotation starts increasing at both gaps.

[Rates and decisions](r344/rates.csv) · [Independent checks](r344/checks.csv) · [Refinements](r344/changes.csv) · [Zero resolution](r344/zeros.csv) · [Uncertainty](r344/uncertainty.csv) · [Controls](r344/controls.json) · [Derivation and replay](r344/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
