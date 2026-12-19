# How much acceleration does midpoint pressure recovery add?

**Scientific R329 · Request R352 · 18 December 2026 · Stopped at a failed precision check**

**On 64² cells the midpoint formula added a false acceleration of 5.61 m/s² RMS.** That is the size of the difference between two acceleration fields. The RMS acceleration itself rose from 18.55 to 19.26 m/s². The physical acceleration is zero.

**The comparison stopped on 128² cells.** Two ways of supplying the same water states to the solver changed a pressure reading by **12.39 µPa**. The [fixed limit](r329/PLAN.md) was **10 µPa**. The discrepancy is small in absolute terms. It still matters for this check because the force depends on differences between adjacent readings, and the small turning signal depends on cancellation between four edges.

[Recorded output and failure](r329/failure.txt) · [Controls and reproduction](r329/REPLAY.md) · [Timings](r329/resources.txt) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What failed

The solver wants the changes in density and specific internal energy from ambient water. Both routes start from the same cell averages and the same decimal reference. Both call the unchanged [R293 pressure routine](../../physics_first/liquid_imex.py).

| Route | How the two inputs are obtained |
|:---|:---|
| Direct | Calculate the small differences at high precision, then round them to the solver’s 64-bit format. |
| Repacked | First round the absolute values and their reference values to that format, then subtract. |

The [check](../../physics_first/water_midpoint_check.py) takes the largest absolute difference between the two resulting pressures over the grid. The 128² value was 1.2390082702040672 × 10⁻⁵ Pa. The direct solver reading had already passed its separate comparison with the decimal formula. The failure concerns sensitivity to the second input route. The recorded maximum alone cannot separate input rounding from the response of the numerical derivative calculation to the changed inputs. The failing phase, sign and individual intermediate values were not recorded.

The driver stopped before calculating forces on 128² cells. It never started the 256² cell-average comparison. It writes the combined phase table and controls only after all grids finish, so the [console record](r329/failure.txt) is the sole new wave result. There is no three-grid figure or measured refinement order. The [R328 full inversion reference](WATER_FORCE.md) remains available on all three grids.

## What the coarse grid showed

| Acceleration on 64² cells | RMS (m/s²) |
|:---|---:|
| Full liquid inversion of cell means | 18.553790 |
| Midpoint approximation on the same means | 19.259293 |
| Midpoint minus full, differenced at each face | 5.611847 |
| Leading prediction for the difference from the separate point states | 5.684335 |
| Difference field minus prediction, face by face | 0.080718 |

The full and added fields need not point in the same direction. They can reinforce on some faces and cancel on others. Subtracting the full RMS from the midpoint RMS would miss this. The leading prediction is a separate calculation based on point values. The fine-grid test of that prediction remains open.

## Which pressure is being compared?

Water moves at 62.5 mm/s to the right and 31.25 mm/s upward through a periodic 10 cm square. At this instant the temperature in kelvin is 293.15 + 2 cos θ, where θ = κ(x + 2y) and κ = 2π/(0.10 m). Physical pressure stays at 101325 Pa. With viscosity and conduction omitted, uniform translation gives zero acceleration and zero circulation rate.

Every calculation starts from the same [exact cell averages](WATER_AVERAGES.md). Write R for mean density and J for mean internal energy per volume relative to the ambient specific energy e₀. Remove the exact mean kinetic energy R|**w**|²/2 from total energy, where **w** is the uniform velocity. This holds kinetic storage fixed. No pressure rate, transport flux or time step enters.

* **Full** is the pressure of one uniform liquid state at density R and specific energy e₀ + J/R, minus 101325 Pa. [R325](WATER_AVERAGES.md#why-the-bias-follows-the-temperature-gradient) explains why this reading is low even with an accurate inversion. Different parts of a cell have different densities and internal energies. The constant-pressure relation between those quantities is curved.
* **Midpoint** is the [R293 estimate](LIQUID_IMEX.md#recovering-a-small-pressure-change) of the same pressure increment. Here “midpoint” means halfway along the path from the ambient state to the cell state in density and energy. Both readings describe the same physical cell.
* **Added** is midpoint minus full at each cell. It isolates the approximation error at fixed input.

### Two sources of error in the midpoint formula

Let dr = R − ρ₀ in kg/m³ and de = J/R in J/kg. In the next equations a subscript ρ on p or e holds temperature fixed. A subscript T holds density fixed. The heat capacity cᵥ is e_T. First use the tangent at ambient to estimate the temperature halfway along the straight path in density and specific energy.

```text
ρₘ = ρ₀ + dr/2
Tₘ = T₀ + (de − e_ρ,₀ dr)/(2 cᵥ,₀)
```

At this estimated halfway state compute

```text
ΔT = (de − e_ρ dr)/cᵥ
P_midpoint = p_ρ dr + p_T ΔT
           = (p_ρ − p_T e_ρ/cᵥ) dr + (p_T/cᵥ) de.
```

The coefficient of dr in the final line holds **specific energy** fixed. Omitting the change of temperature with density would spoil the cancellation between the two terms. Both terms are pressures.

Full recovery integrates the pressure differential along the path exactly in the limit of accurate arithmetic. The midpoint formula samples the differential once and approximates the temperature at that sample. Both effects can be cubic in the excursion from ambient. In detail, scale the two increments together by ε. The one-point rule integrates constant and linear variation along the path exactly. The first omitted curvature term scales as ε² times the ε in the increments. The tangent temperature error also scales as ε² and affects coefficients multiplying those same increments. Refining the spatial grid does not shrink the two-degree temperature excursion.

## What the smooth expansion predicts

Both pressure readings use the [R294 face rule](WATER_FORCE.md#why-there-is-a-force-before-any-transport-error). Across adjacent cells L and R, force per volume is (P_L − P_R)/h and acceleration is that force divided by the arithmetic mean of the two densities. Since density is identical across the three calculations, pressure, force, acceleration and circulation all add point by point. For any one signed field the midpoint mean square equals the two individual mean squares **plus twice the mean of their product**. Add the horizontal and vertical mean squares on their respective face grids for the overall acceleration.

Write t = κh. Let r(θ) be point density and q(θ) the midpoint pressure error on the [R320 point states](WATER_TRANSLATION.md#separating-pressure-recovery-from-transport). Those states enter a separate prediction only. Smooth square averages differ from point states by O(t²). The full pressure bias is O(t²), while both the midpoint and added biases are q + O(t²). Centering the pressure difference about its face gives the leading terms

```text
F = −m κ q′ + O(t²)        a = −m κ q′/r + O(t²),
```

where m is 1 for x and 2 for y, and primes denote phase derivatives. A pressure error constant in space would disappear from this calculation. Here q varies with phase, so its derivative survives.

The pressure differences around a square sum to zero. For acceleration, each difference has its own density divisor. The continuous curl still vanishes because both pressure and density vary in one common phase. The grid's two directions approximate the integral of −dP/R with different phase increments. The [R328 edge expansion](WATER_FORCE.md#predicting-both-rates-of-convergence) applies with q replacing t² b. At the loop center it gives

```text
C = (q′ r″ − q″ r′)/r² + q′ (r′)²/r³
circulation rate = t⁴ C′/2 + O(t⁶)
curl             = κ² t² C′/2 + O(κ² t⁴).
```

The circulation rate is the counterclockwise line integral of acceleration. Dividing by h² gives curl. Thus the turning error can fall toward zero while the acceleration error remains finite.

For another check, write Δq for the magnitude of the difference between the hot and cold point readings. Over one wavelength the pressure has to cover at least 2Δq going out and back. The RMS slope is at least the mean absolute slope. Dividing by the [density ceiling](r322/REPLAY.md#checking-the-continuous-isobar) and including both directions gives a lower bound 2√5 Δq/(998.7 L) on the limiting acceleration RMS in SI units. The [R320 readings](WATER_TRANSLATION.md#separating-pressure-recovery-from-transport) already indicate why spatial refinement alone cannot eliminate this error at fixed amplitude. The R329 driver did not save a numerical bound or a resolved convergence study.

## Decision

Keep the [volume baseline](WATER_ENERGY.md) and the [R323 rejection](ISOBAR_MOMENTS.md). Leave the 10 µPa failure in force. The [R330 diagnosis](WATER_REPACKING.md) found the two affected phases and isolated the change in the returned pressure derivatives. The [next task](../../SESSION_HANDOFF.md#next-task) checks whether those derivatives can be evaluated reliably on the same inputs. The production solver is unchanged. No time step ran.
