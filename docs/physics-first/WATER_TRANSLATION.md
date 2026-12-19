# Does a moving temperature wave keep water at uniform pressure?

**Scientific R320 · Request R340 · 18 December 2026**

**All three energy fluxes give a false pressure signal.** In a 10 cm periodic square, water from 18 to 22 °C moves at uniform velocity. No fluid element compresses or exchanges heat. Its pressure should remain at 101325 Pa. On the finest grid the original enthalpy flux gives an initial pressure rate from **−279.65 to +279.65 Pa/s**. The grid average is zero. Reversing the velocity reverses every rate.

**Decision.** Keep [mean pressure times face speed](PRESSURE_WORK.md) for the pressure work check. Leave the internal energy flux undecided. Both choices tested with mean pressure move the local density and energy away from the combination required for constant pressure. The [R321 follow-up](ISOBAR_BUDGET.md) tests whether any conservative energy flux can meet that requirement with the fixed mass flux.

![The temperature falls from 22 to 18 degrees Celsius and rises again. The pressure rate should be zero but alternates between positive and negative. Curvature contributes 195.9 Pa/s RMS, far more than the other effects.](r320/drift.png)

[Fixed plan](r320/PLAN.md) · [Water states and derivatives](r320/isobar.csv) · [Signed fields](r320/rates.npz) · [Measurements](r320/controls.json) · [Replay](r320/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What the three fluxes predict

At centers (ih,jh), use T = 293.15 + 2 cos(2π(i+2j)/n) K, h = 0.10 m/n and velocity (0.0625, 0.03125) m/s. Use point samples so every cell starts on the same constant-pressure curve, or isobar. The comparison covers a single instant of inviscid transport. Viscosity and thermal conduction are zero. These rates cannot predict a pressure excursion over a finite time.

Write B for the arithmetic mean at a face, w for normal speed and m = w Bρ for mass flux. Let s = e − e₀ be shifted specific internal energy and I = ρs its density. The datum e₀ is the specific internal energy at 293.15 K and 101325 Pa. Every rule uses [R294 mass and momentum](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) and the [matched R301 kinetic flux](PRESSURE_WORK.md#kinetic-transport-with-unequal-masses). The table names only the remaining part of the total energy flux. The original entry retains the production enthalpy formula with this same matched kinetic flux.

| Cells per side | Energy flux after kinetic transport | Minimum (Pa/s) | Maximum (Pa/s) | RMS (Pa/s) |
|---:|:---|---:|---:|---:|
| 64 | Original, m B(s + p/ρ) | −4438.99129 | +4438.99129 | 3097.94302 |
| 64 | Specific, m Bs + w Bp | −4438.99137 | +4438.99137 | 3097.94308 |
| 64 | Volume, w BI + w Bp | −4454.62870 | +4454.62870 | 3110.37985 |
| 128 | Original | −1116.72405 | +1116.72405 | 779.26425 |
| 128 | Specific | −1116.72407 | +1116.72407 | 779.26426 |
| 128 | Volume | −1120.65573 | +1120.65573 | 782.39262 |
| 256 | Original | −279.65218 | +279.65218 | 195.11575 |
| 256 | Specific | −279.65219 | +279.65219 | 195.11576 |
| 256 | Volume | −280.62874 | +280.62874 | 195.89905 |

Halving the spacing cut the RMS error about fourfold. The final RMS order was 1.998 for all three rules. Each gave **32,512 rises and 32,512 falls** on 256². At the 512 cells on temperature extrema the rates were zero at working precision. Give no sign to rates at or below 10⁻⁶ Pa/s. The 64² and 128² grids had 128 and 256 such cells respectively. The symmetric wave pairs positive and negative rates. Conservation alone places no such requirement on pressure.

## Why exact pressure work leaves an error

On the warm side of the wave, water is less dense and carries more energy per kilogram. At constant pressure the required change in internal energy per change in density varies with temperature. For these states the slope of I against ρ changes from −22.61 MJ/kg at 18 °C to −18.37 MJ/kg at 22 °C. A centered difference across the neighbors takes a secant of this curve. To stay at constant pressure, the cell needs its **own tangent**.

Let G(ρ) = I on the isobar. Write pᵣ for the derivative of pressure with respect to density at fixed e, and pₑ for its derivative with respect to e at fixed density. With total shifted energy density H and kinetic energy density K, the [diagnostic](../../physics_first/water_translation.py) uses

```text
İ = Ḣ − K̇
ṗ = pᵣ ρ̇ + pₑ (İ − s ρ̇)/ρ
  = (pₑ/ρ) [İ − G′(ρ) ρ̇]                 G′ = s − ρ pᵣ/pₑ.
```

The kinetic rate includes face mass changes even though velocity stays constant. Each bordering face gives the cell half of w ṁ − w² Bρ̇/2. The matched flux accounts for that rate. Mean pressure work and physical compression vanish locally in this translation. Adding a constant to s adds the same constant times ρ̇ to İ and to the tangent term.

For a neighbor on either side of the cell in direction j define R± = I± − I − G′(ρ)(ρ± − ρ). The volume rule transports density and internal energy density with identical centered differences. Its pressure rate depends solely on the departures R± from the tangent. For the other rules use Δ for the jump across a face, and Dⱼ for the outgoing minus incoming face value divided by h.

```text
curvature      = −(pₑ/ρ) Σⱼ wⱼ (R+ − R−)/(2h)
interpolation  = +(pₑ/ρ) Σⱼ Dⱼ [wⱼ Δρ Δs / 4]
pressure term  = −(pₑ/ρ) Σⱼ Dⱼ [wⱼ p (Δρ)² / (4ρLρR)]

ṗvolume   = curvature
ṗspecific = curvature + interpolation
ṗoriginal = curvature + interpolation + pressure term
```

These differences follow from Bρ Bs − B(ρs) = −Δρ Δs/4 and the [R319 excess pressure flux](PRESSURE_WORK.md#what-the-original-flux-adds). R± vanishes for an affine isobar. For G = 3ρ + 5 + cρ² it equals c(ρ± − ρ)² exactly. Both controls passed on asymmetric rational grids. The isobar curvature describes a numerical error caused by transporting the two quantities separately. It produces no physical pressure source in the continuum solution.

## Where the error comes from

| Cells per side | Curvature RMS (Pa/s) | Interpolation RMS (Pa/s) | Pressure term RMS (µPa/s) |
|---:|---:|---:|---:|
| 64 | 3110.380 | 12.5882 | 64.1048 |
| 128 | 782.393 | 3.16683 | 16.1302 |
| 256 | 195.899 | 0.792949 | 4.03909 |

Add the **signed fields** before taking RMS. For example, at x = 1.25 cm and y = 0 on 256², the three contributions are +273.329537, −1.238337 and −0.00000643 Pa/s. The original rate is +272.091193 Pa/s. At the reflected location x = 8.75 cm the signs reverse. The specific rule cancels about 0.4% of the volume rule's RMS error on this wave. The pressure term is smaller still because the density varies by less than 0.1% here, far less than the [twofold manufactured jump](PRESSURE_WORK.md#a-column-crossing-the-periodic-seam).

## Separating pressure recovery from transport

The [water reference](../../physics_first/water_isobar.py) independently solved the isobar at all 129 distinct temperatures with the [48-digit R293 Helmholtz evaluator](LIQUID_IMEX.md#recovering-a-small-pressure-change). The decimal pressure residual stayed below 4.14 × 10⁻²³ Pa before rounding the states for transport. The physical calculation imposes the same pressure on every cell. An independent CoolProp reading confirmed single-phase liquid water throughout. The two implementations share the equation of state and coefficients.

- The direct pressure differential and a separate tangent from neighboring constant-pressure solves agreed within 2.89 × 10⁻⁸ Pa/s. Replacing the water inputs and derivatives with binary64 CoolProp values changed rates by up to 0.0170 Pa/s. The tiny pressure contribution is resolved by differencing the jump products directly. The two sets of states agree there within 1.87 × 10⁻¹² Pa/s, below the separate 10⁻⁹ Pa/s floor.
- The independent absolute density-energy inversion missed the initial pressure by at most 0.000139 Pa. The production midpoint approximation evaluated on the same physical perturbations gave errors from **−54.56 to +53.12 Pa**. That approximation was tested previously for much smaller [acoustic excursions](LIQUID_IMEX.md). Using it here would introduce an initial pressure gradient. Neither recovered pressure entered the fluxes.
- Dual mass, velocity, local kinetic and pressure work, periodic inventories and both seams passed the [fixed checks](r320/PLAN.md). The largest absolute mean shifted total energy rate was below 5.25 × 10⁻¹³ W/m³. The [replay notes](r320/REPLAY.md) record two arithmetic issues corrected in the rational test before measuring water.

The solver remains unchanged. Pressure recovery over a two-degree excursion, stability and finite-time conservation need separate qualification. The [three-column check](ISOBAR_BUDGET.md) found a global incompatibility for asymmetric data. [Next task](../../SESSION_HANDOFF.md#next-task)
