# Can energy transport alone keep moving water at constant pressure?

**Scientific R321 · Request R341 · 18 December 2026**

**No.** In the three-column example below, the two outer columns need a combined **53.121 kW per metre of depth** to keep pressure fixed. The middle one gives up only **52.169 kW/m**. The domain is periodic and the total kinetic energy stays constant. There is nowhere to get the missing **952.15 W/m**. Even a rule that could redistribute energy across the entire grid must let pressure fall somewhere at an initial rate of at least **10.245 kPa/s**.

**Decision.** Keep the centered mass flux as a baseline only. Exact preservation of pressure for arbitrary translating water states requires reconsidering mass transport along with energy. Further changes to the energy flux alone cannot meet this requirement. The production solver is unchanged.

![Three columns of water at 18, 20 and 22 degrees Celsius. The required internal powers are +30.647, −52.169 and +22.474 kilowatts per metre. The required gains exceed the available power.](r321/budget.png)

[Fixed plan](r321/PLAN.md) · [Data and exact controls](r321/controls.json) · [Checks and replay](r321/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## A closed square with three temperatures

Use the [R320 water states](r320/isobar.csv) at 101325 Pa in a 10 cm periodic square. Each of three identical rows runs from 18 through 20 to 22 °C. The next column after 22 °C is the 18 °C column. Velocity is (1/16, 1/32) m/s everywhere. There is no compression, viscosity or heat conduction. With inviscid translation the temperature pattern simply moves and the physical pressure stays fixed.

Treat each cell as a single thermodynamic state on the constant-pressure curve, as in [R320](WATER_TRANSLATION.md). This is a deliberately coarse test of a discrete identity. It neither models unresolved mixtures within cells nor estimates the error on the smooth 256² wave. All rates are instantaneous.

| Temperature | Density (kg/m³) | Density rate (kg/m³/s) | Energy slope (MJ/kg) | Required internal power (MW/m³) | Whole column (kW/m) |
|---:|---:|---:|---:|---:|---:|
| 18 °C | 998.598633 | −0.406557 | −22.614652 | +9.194150 | +30.647 |
| 20 °C | 998.207150 | +0.773572 | −20.231646 | −15.650639 | −52.169 |
| 22 °C | 997.773489 | −0.367015 | −18.370190 | +6.742136 | +22.474 |

Multiply the density rate by the slope of internal energy density along the isobar to obtain the required internal power per volume. Each column occupies 1/300 m² per unit depth. The density rates cancel exactly. The power densities sum to **+285646.184 W/m³** over one row, giving a mean of **+95215.395 W/m³** over the square. The individual powers use the R320 energy datum. The shortfall is independent of it.

## What conservation requires

Write ρ for density, s = e − e₀ for shifted specific internal energy and I = ρs. The shifted total energy density is H = I + K. The [staggered momentum balance](PRESSURE_WORK.md#kinetic-transport-with-unequal-masses) preserves every face velocity under this uniform translation. Each face of fixed speed w contributes a kinetic rate w² Bρ̇/2, shared equally between adjacent cells. Here B averages the two bordering cells. Summing the shares gives

```text
Σ K̇ = (u² + v²) Σ ρ̇ / 2 = 0.
```

The local kinetic rates can be nonzero. With no boundary flux, conservation requires Σ Ḣ = 0 and hence Σ İ = 0. These are sums over equal volumes. On the isobar I = G(ρ), the [pressure differential](WATER_TRANSLATION.md#why-exact-pressure-work-leaves-an-error) gives

```text
q = G′(ρ) = s − ρ pᵣ / pₑ          b = ρ / pₑ > 0
İ = q ρ̇ + b ṗ
D = Σ qᵢ ρ̇ᵢ                       Σ bᵢ ṗᵢ = −D.
```

Here pᵣ holds e fixed and pₑ holds ρ fixed. Every pressure rate can vanish only if **D = 0**. Adding a constant to s adds the same constant to q, leaving D unchanged by mass conservation. This condition applies to any conservative energy transfer, regardless of its range or dependence on other cells.

### Why orientation matters

For one repeated row at horizontal speed u and spacing h, [centered mass flux](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) gives mᵢ₊½ = u(ρᵢ + ρᵢ₊₁)/2. The vertical transfers cancel. Regrouping the periodic sum by faces yields

```text
ρ̇ᵢ = u (ρᵢ₋₁ − ρᵢ₊₁) / (2h)
D  = −(u/h) Σ [(qᵢ + qᵢ₊₁)/2] (ρᵢ₊₁ − ρᵢ).
```

The bracketed mean times the density jump is a trapezoidal approximation to the change in G. Exact changes would sum to zero around the row. For any three distinct densities, the signed trapezoid sum vanishes precisely when the three points (ρ,q) lie on one straight line. This follows by expanding twice the sum into the three terms q₁(ρ₂−ρ₃) + q₂(ρ₃−ρ₁) + q₃(ρ₁−ρ₂). Thus cancellation on **every** triple requires an affine slope q, or at most a quadratic G on the density interval. The three water slopes violate this condition.

- Reversing the column order or reversing the velocity changes the required net power from +952.15 to **−952.15 W/m**. Moving the periodic seam changes neither the sum nor the pressure bounds.
- For 18, 20, 22, 20 °C each jump is retraced. The two middle-temperature cells need opposite powers, and the sum vanishes exactly. Uniform 20 °C also gives zero. Reflection pairs the jumps on the earlier cosine wave in each direction, so that wave alone could miss this obstruction.

### Exact polynomial check

Set u = h = 1 with densities (1, 2, 4) in algebraic units. The centered mass rates are (1, −3/2, 1/2). For G = 5 + 3ρ and for G = 5 + 3ρ + ρ², the trapezoid integrates G′ exactly. Both sums vanish. For G = 5 + 3ρ + ρ³, the slopes are (6, 15, 51). The required rates are (6, −45/2, 51/2), summing to **9**. Independently, each trapezoid exceeds the signed change of G by half the cubed jump. The jumps (1, 2, −3) give −(1 + 8 − 27)/2 = 9 for D.

A zero sum is a necessary global check. It does not make a specified face rule preserve pressure locally. For the quadratic example the R320 volume rule has nonzero local pressure rates despite zero sum. The water counterexample already rules out every energy-only solution for arbitrary data, so a search for a symmetric two-state energy flux was unnecessary.

## How much pressure error is unavoidable?

By the triangle and Cauchy–Schwarz inequalities applied to the weighted sum, with N equal cells,

```text
max |ṗᵢ|  ≥  |D| / Σ bᵢ
RMS(ṗ)    ≥  |D| / √(N Σ bᵢ²).
```

Repeating a row multiplies D, N and both weight sums by the same factor, leaving the bounds unchanged even if the energy rule varies between rows. The first bound is the magnitude of the required weighted mean. With positive D at least one cell must have ṗ ≤ −10245.398 Pa/s.

| Objective on the three water columns | Minimum (Pa/s) | Pressure rates attaining it with only the global constraint (Pa/s) |
|:---|---:|:---|
| Smallest absolute peak | 10245.398 | −10245.398, −10245.398, −10245.398 |
| Smallest RMS | 10202.710 | −11343.861, −10066.026, −9070.712 |

The first minimizer is uniform. The second is proportional to b, with ṗᵢ = −D bᵢ / Σ bⱼ². Substitution in the pressure differential gives conservative internal and total energy rates in both cases. These minima allow unrestricted cell rates. A particular local rule may do worse. Uniform drift could leave pressure spatially uniform while changing its value. The requirement here is **zero pressure rate**, so uniform drift also fails. This calculation gives no finite-time pressure prediction.

## Precision and controls

The [checker](../../physics_first/isobar_budget_check.py) used exact fractions for the printed decimal water states and polynomial controls. A separate [60-digit audit](../../tests/test_isobar_budget.py) starts from mass fluxes and the tabulated isobaric slope. Matching the [three existing energy rules](WATER_TRANSLATION.md#what-the-three-fluxes-predict) to the weighted sum tested signs, storage and units independently of the proof.

- All 24 cases passed exact mass, velocity, kinetic work, total energy, seam, pressure and datum checks. Binary64 R294 rates on water agreed within 2.33 × 10⁻¹⁶ on the R320 scales.
- Fresh liquid HEOS states and analytic isobar slopes changed the bounds by less than 0.000002 Pa/s. The independent decimal tangent changed them by less than 4 × 10⁻¹² Pa/s. Both implementations use the same water equation of state. Varying each density by up to 10⁻⁸ kg/m³ and each slope and pₑ by up to 10⁻⁸ relative still leaves peak and RMS lower bounds above **10245.34** and **10202.65 Pa/s** respectively. This tests numerical sensitivity, without assigning experimental uncertainty to the water model.
- The independent density-energy inversion missed imposed pressure by at most 0.000035 Pa. The [R293 midpoint approximation](LIQUID_IMEX.md#recovering-a-small-pressure-change) differed by −54.56 to +53.12 Pa. Only the imposed pressure entered transport. Neither recovery error explains the incompatibility.

Stopped at the feasibility decision. The [coupled transfer study](ISOBAR_PAIR.md) removes the shortfall by changing mass and energy together. [Next task](../../SESSION_HANDOFF.md#next-task). Pressure recovery, stability and time accuracy remain open.
