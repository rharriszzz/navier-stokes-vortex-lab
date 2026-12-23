# The ring's own motion slowed its spreading

**Scientific R341 · Request R369 · 23 December 2026**

The area enclosing half the original circulation grew **1.300% in 20 milliseconds**. Its initial rate predicted 2.011%. The difference came from water moving inward across the perimeter of the section. That flow took **0.741 percentage points** off the growth. Viscous spreading increased slightly, adding back **0.030 points**.

![The inward flow contribution reaches −5.71 mm²/s at 20 ms. Viscosity contributes +9.14 mm²/s. Their sum stays positive. The measured half-circulation area grows 1.300% against 2.011% at a constant rate.](r341/balance.png)

*Open circles show every fifth saved measurement or its slope. The solid dark curves come from integrating the flow and viscous terms over the section. The shaded gap shows how far the constant-rate prediction misses the measured growth.*

## How stretching can slow spreading

Imagine cutting through a short length of the vortex ring. When that length stretches, the same volume of water occupies a smaller cross section. Some parts stretch and others shorten. At release the two effects balance across the isolated core. As the ring moves, the stretching side gains the upper hand inside the half-circulation boundary. The net flow there acts to reduce the area.

Viscosity carries rotation outward. To enclose the original 0.0018 m²/s of circulation, the boundary must move outward relative to the water. The two effects compete, and viscosity still wins at half circulation. The viscosity of the model stayed constant. The distribution of rotation and the shape of the boundary changed.

| Time | Flow | Viscosity | Net rate | Slope from saved areas |
|---|---:|---:|---:|---:|
| Release | 0.000 | +8.780 | +8.780 | +8.780 |
| 5 ms | −1.799 | +8.807 | +7.008 | +7.008 |
| 10 ms | −3.430 | +8.885 | +5.455 | +5.455 |
| 15 ms | −4.766 | +9.002 | +4.236 | +4.236 |
| 20 ms | −5.715 | +9.143 | **+3.429** | +3.428 |

*Area rates in mm²/s, rounded independently.* At 20 ms the net rate has a measurement uncertainty of 0.0028 mm²/s. Differencing the areas at the end of the record amplifies their uncertainty to 2.93 mm²/s. That last slope agrees with the balance but cannot independently establish its sign under the quarter-signal rule.

## Where the difference came from

Each row tracks a boundary around the same peak. We adjust the boundary to enclose a fixed fraction of the ring's original circulation. Each percentage uses that boundary's own release area.

| Share | Constant initial rate | Flow contribution | Viscous contribution | Sum | Measured | Measured minus prediction |
|---|---:|---:|---:|---:|---:|---:|
| 25% | +2.01137% | −1.38894 | +2.04878 | +0.65983% | +0.65949% | −1.35188 |
| **50%** | **+2.01139%** | **−0.74135** | **+2.04140** | **+1.30005%** | **+1.30005%** | **−0.71134** |
| 75% | +2.01144% | −0.03342 | +2.03224 | +1.99882% | +1.99909% | −0.01235 |

*20 ms. Contributions and differences are in percentage points.* Flow and viscosity act together on the observed ring. Removing viscosity from a simulation would also alter the flow. The [separate inviscid calculation](CONCENTRATION_AND_WATER_STEP.md) answers a different question.

The effect is strongest near the center. For the inner 25% the inferred net rates at 19, 19.5 and 20 ms are −0.00544, +0.00092 and +0.01272 mm²/s. The middle result fails the uncertainty test, and the signs differ. **The late direction of change remains unresolved** even though the area is clearly larger than at release. At 75% the two changes from the initial prediction nearly cancel.

## How closely does the balance agree?

| Time | Flow | Extra viscous spreading above prediction | Measured minus prediction | Measured minus sum |
|---|---:|---:|---:|---:|
| 19 ms | −0.67676 ± 0.00014 | +0.02601 ± 0.00011 | −0.65075 ± 0.00155 | +0.000003 ± 0.00178 |
| 19.5 ms | −0.70883 ± 0.00015 | +0.02797 ± 0.00012 | −0.68086 ± 0.00160 | +0.0000004 ± 0.00186 |
| 20 ms | −0.74135 ± 0.00015 | +0.03001 ± 0.00013 | −0.71134 ± 0.00166 | −0.000002 ± 0.00193 |

*Half circulation, percentage points. The uncertainties describe sensitivity to measuring and integrating the archived fields.* At all three times, for all three fractions, the inward contribution, extra viscous spreading and measured shortfall each exceed four times their respective uncertainties. All differences between the measured change and the integrated sum lie within the combined uncertainties. The small residuals cannot be assigned to a separate physical effect.

These [41 saved sections](RING_SNAPSHOTS.md) come from a constant-density, axisymmetric simulation. The calculation used no new flow evolution. Solver error for this area remains unknown. A contour enclosing fixed circulation can cross the water. [Following the water itself](RING_MATERIAL.md) showed that the original half-circulation region retained 98.621% of its starting circulation as its area grew 0.515%. The [two-ring rates](RING_CONTOUR.md) describe only release. Compare each pair with a single ring of the same age before attributing any later slowdown to the partner.

[Signed rates and checks](r341/rates.csv) · [Accumulated changes, slopes and uncertainties](r341/balance.csv) · [Controls and decisions](r341/controls.json) · [Plan](r341/PLAN.md) · [Derivation and replay](r341/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
