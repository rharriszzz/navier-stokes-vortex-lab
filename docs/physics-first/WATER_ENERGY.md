# Does carrying energy with mass improve the pressure reading?

**Scientific R327 · Request R349 · 18 December 2026**

**Slightly, mostly because two errors cancel.** On 256² cells, carrying energy per kilogram with the mass flux reduced the pressure rate error added by transport from **195.78 to 195.00 Pa/s RMS**, a 0.400% improvement. The error in transporting internal energy per volume fell only **0.0017%**. At 122 of 256 positions along the wave the pressure reading improved while the energy error grew.

Consider one cell 1.25 cm along the bottom row. Both rules underestimated the rate of energy gain. The shortfall grew from 11,601.87 to 11,612.44 W/m³ with the specific rule. The density error contributed +1631.37 Pa/s to the pressure reading. The energy contribution changed from −1358.19 to −1359.43 Pa/s, canceling more of that density error. The net error fell from +273.17 to +271.93 Pa/s.

![The specific rule reduces the energy error mainly in the cooler half of the wave. It reduces the pressure error almost everywhere, including where energy transport is less accurate.](r327/pressure.png)

[Fixed plan](r327/PLAN.md) · [Signed profiles](r327/phases.csv) · [Measurements](r327/controls.json) · [Checks and replay](r327/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What changed at a face

A square 10 cm across contains water at 101325 Pa. Its temperature varies from 18 to 22 °C in a smooth wave moving right at 62.5 mm/s and up at 31.25 mm/s. Ignore viscosity and heat conduction. Nothing compresses. Physical pressure stays fixed.

A cell stores mean density R and mean shifted internal energy per volume J. The shift subtracts the energy per kilogram of water at 20 °C and 101325 Pa. Write S = J/R for the cell's shifted internal energy per kilogram. The [reference](WATER_AVERAGES.md) integrates the mass and energy crossing each cell boundary as the wave translates. It also measures how the pressure inferred from those two means changes, even with exact transport.

Across a face with normal speed w, use an overbar for the arithmetic mean of adjacent cell values and Δ for the right minus left jump. Both rules move mass at rate w R̄. Both use the same constant physical pressure work and transport kinetic energy in exact proportion to mass. Only the internal energy flux differs.

```text
Volume rule     Fᵥ = w J̄
Specific rule   Fₛ = w R̄ S̄
Difference      Fₛ − Fᵥ = −w ΔR ΔS / 4.
```

The identity follows by expanding the two products and using J = RS. Here the warmer neighbor is less dense and has more energy per kilogram. The jumps have opposite signs. For positive w the specific rule moves more energy across such a face. A cell can still gain or lose energy relative to the volume rule, depending on which face has the larger increase.

## How the pressure comparison works

Write δ for numerical rate minus exact rate at the same means. Use [R326's pressure derivatives](WATER_TRANSPORT.md#what-the-cell-can-measure) A and B with respect to R and J. The added pressure rate is the difference from what exact motion of the means would indicate. The inferred pressure never drives a force or flux in this test.

```text
Density contribution     M = A δṘ
Energy contribution      E = B δJ̇
Added pressure rate      D = M + E
Specific energy error    δṠ = (δJ̇ − S δṘ)/R.
```

The last line checks the conclusion independently of where we set zero energy. Adding a constant c to S adds c δṘ to the power error and subtracts cB from A. Both δṠ and D are unchanged. The separate M and E terms use the stated 20 °C datum.

For the two rules M is identical. Angle brackets denote a mean over cells. Compare the squared errors before taking square roots, keeping the local signs.

```text
⟨Dₛ²⟩ − ⟨Dᵥ²⟩ = ⟨Eₛ² − Eᵥ²⟩ + 2⟨M (Eₛ − Eᵥ)⟩.
```

On 256², the mean square contribution from energy **increased by 165.95 (Pa/s)²**. Pressure sensitivity B varies across the wave, so this weighted error can grow even as the unweighted energy error shrinks. The cross term **fell by 471.97 (Pa/s)²**. The net reduction of 306.02 (Pa/s)² came entirely from stronger cancellation in this datum. On both coarser grids the same two terms also had opposite signs, with the cross term dominant.

## How much accuracy changed

The root mean square (RMS) values cover the whole periodic square. Each of the n phases occurs in n cells. Every minimum is the negative of its corresponding maximum, so the extrema column gives both. The change rows use the signed difference, specific minus volume, at each phase. Orders use successive RMS ratios as the spacing halves.

| Cells per side | Rule | Power extrema (W/m³) | Power RMS (W/m³) | Order | Pressure rate extrema (Pa/s) | Pressure rate RMS (Pa/s) | Order |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 64 | Volume | ±262522.449 | 185619.149 | — | ±4412.20267 | 3081.28212 | — |
| 64 | Specific | ±262506.243 | 185616.032 | — | ±4396.62206 | 3068.89490 | — |
| 64 | Change | ±167.153 | 114.536 | — | ±19.60735 | 12.53650 | — |
| 128 | Volume | ±65810.477 | 46531.893 | 1.996 | ±1117.98255 | 780.55981 | 1.981 |
| 128 | Specific | ±65806.344 | 46531.103 | 1.996 | ±1114.05446 | 777.43457 | 1.981 |
| 128 | Change | ±42.328 | 28.900 | 1.987 | ±4.97198 | 3.16358 | 1.987 |
| 256 | Volume | ±16463.879 | 11640.930 | 1.999 | ±280.46104 | 195.78428 | 1.995 |
| 256 | Specific | ±16462.841 | 11640.732 | 1.999 | ±279.48471 | 195.00118 | 1.995 |
| 256 | Change | ±10.608 | 7.242 | 1.997 | ±1.24609 | 0.79274 | 1.997 |

Both rules captured the exact energy rate of 46.38 MW/m³ RMS on 256² with about 0.0251% relative RMS error. Changing the rule reduced this error by 0.198 W/m³. The check per kilogram gave **11.66238 versus 11.66218 W/kg**. The specific rule had the smaller RMS in both energy measures and pressure on all three grids.

The signs of the two rules' errors agreed everywhere resolved. For each quantity the 64², 128² and 256² grids had 31, 63 and 127 positive phases and equally many negative phases. Two phases at the temperature extrema were unresolved on every grid. The [plan](r327/PLAN.md) fixes the sign and improvement floors.

| Cells per side | Smaller energy error with specific | Smaller pressure error with specific | Pressure improved while energy worsened |
|---:|---:|---:|---:|
| 64 | 32 | 60 | 30 |
| 128 | 66 | 122 | 60 |
| 256 | 132 | 248 | 122 |

At the six finest-grid phases where the pressure error increased, the energy error fell. For example, at x = 2.5 cm, y = 0 the added pressure rate rose from +7.64 to +7.75 Pa/s. These rates exclude the [65.31 Pa/s RMS reference](WATER_AVERAGES.md) from exact motion of the means. The physical pressure rate is zero. The earlier [R320 comparison](WATER_TRANSLATION.md) used point samples and has a separate error budget.

## Why the errors shrink fourfold

At the cell centers let θ = κ(x+2y), κ = 2π/(0.10 m) and T = 293.15 + 2 cos θ K. Lowercase r and s are point values of density and shifted energy per kilogram. Set I = rs. Primes below are phase derivatives. In each direction put H = h² w (mκ)³ with m = 1 horizontally and 2 vertically.

The volume rule gives a centered difference of cell means. Subtracting the exact derivative leaves −H times the third phase derivative divided by six. At a face the two jumps have leading terms h mκ r′ and h mκ s′. Taking incoming minus outgoing flux and dividing by h differentiates their product with a minus sign. The square averages and the ratio J/R differ from their point counterparts by order h², so replacing them in these leading terms affects only order h⁴. With A and B now evaluated at the center, each expression below omits order h⁴.

```text
Volume power error           δJ̇ᵥ = −H I‴/6
Change in power error          C =  H (r″ s′ + r′ s″)/4
Volume added pressure rate   Dᵥ = −H (A r‴ + B I‴)/6
Specific added pressure rate Dₛ = Dᵥ + B C.
```

The vertical derivative contributes a factor of eight and the vertical speed a factor of one half. This predicts four times the horizontal error for each leading term. The calculation sums the signed directions before taking RMS.

| Finest grid | Horizontal RMS | Vertical RMS | RMS gap from prediction | Gap as % of measured RMS | Last gap order |
|:---|---:|---:|---:|---:|---:|
| Volume power (W/m³) | 2328.35434 | 9312.57582 | 2.653460 | 0.0228 | 4.000 |
| Specific power (W/m³) | 2328.31468 | 9312.41726 | 2.653205 | 0.0228 | 4.000 |
| Power change (W/m³) | 1.44887 | 5.79285 | 0.005611 | 0.0775 | 3.998 |
| Volume pressure rate (Pa/s) | 39.17102 | 156.61326 | 0.215250 | 0.1099 | 3.998 |
| Specific pressure rate (Pa/s) | 39.01434 | 155.98683 | 0.214655 | 0.1101 | 3.998 |
| Pressure rate change (Pa/s) | 0.15861 | 0.63414 | 0.000622 | 0.0784 | 3.998 |

The gap is the signed sum of the two measured directions minus the corresponding prediction, before taking RMS. Across the two directions separately and their sum, all 18 finest-grid discrepancies were below 0.120%, meeting the 1% criterion. The six summed predictions got the signs right at all 254 resolved phases.

## Decision

**Keep the volume rule as the comparison baseline.** The tiny RMS energy gain and the dependence of the pressure gain on cancellation give little reason to prefer the specific rule. It also introduces a pressure error on the [affine control with a nonzero intercept](r327/REPLAY.md#independent-checks), where the volume rule preserves pressure. Neither addresses the [conservation obstruction with centered mass transport](ISOBAR_BUDGET.md). The [R323 rejection](ISOBAR_MOMENTS.md) still holds.

The next useful question is mechanical. If the calculation used the pressure inferred from the exact cell averages to push the water, how large a false acceleration would it generate? This comparison stopped at one inviscid instant, before pressure feedback. The production solver is unchanged. Pressure recovery and stability during evolution remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
