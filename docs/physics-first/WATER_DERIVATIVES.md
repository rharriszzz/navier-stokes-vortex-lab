# Can the midpoint pressure pass with independent derivatives?

**Scientific R331 · Request R354 · 19 December 2026**

**Yes, in the offline calculation on this 128 × 128 grid.** The largest change from rounding before subtraction fell from **12.390 µPa to 0.241 µPa**. Every phase met the original 10 µPa limit. The two positions that failed in [R329](WATER_MIDPOINT.md) now differ by just **−0.015 µPa** between input routes. The solver itself is unchanged. We reproduced its two failures before making this comparison.

![Signed pressure changes across 128 phases. Production crosses the lower limit twice. On a greatly expanded vertical scale, independent derivatives give changes between −0.241 and +0.008 µPa.](r331/pressure.png)

[Fixed plan](r331/PLAN.md) · [Signed readings and derivative errors](r331/phases.csv) · [Controls](r331/controls.json) · [Reproduction and checker correction](r331/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## One change to the calculation

In the [translating water wave](WATER_AVERAGES.md), physical pressure stays at 101325 Pa. Each phase k = (i + 2j) mod 128 represents 128 cells with the same mean density and energy. The solver estimates the pressure increment in each cell using the pressure and energy slopes near the midpoint between the ambient and cell states.

The direct route subtracts the ambient values in decimal arithmetic and rounds the increments to binary64. The repacked route rounds the absolute values and their matching references before subtraction. We kept both sets of increments, the solver's ambient values, the two resulting midpoint locations and the order of every final multiplication, subtraction, division and addition. We first recovered all the original temperatures and pressures bit for bit from the [R330 traces](r330/phases.csv).

We changed how four slopes were obtained. For specific Helmholtz energy f(ρ,T) in J/kg, pressure is ρ² f_ρ and specific internal energy is f − T f_T. Differentiating gives the following expressions. Each subscript holds the other independent variable fixed.

| Slope | From f | SI unit |
|:---|:---|:---|
| Pressure with density, p_ρ | 2ρ f_ρ + ρ² f_ρρ | Pa per kg/m³ |
| Pressure with temperature, p_T | ρ² f_ρT | Pa/K |
| Energy with density, e_ρ | f_ρ − T f_ρT | J/kg per kg/m³ |
| Energy with temperature, cᵥ | −T f_TT | J/(kg K) |

The [Taylor series calculation](../../physics_first/isobar_curvature.py) used each exact binary64 location as a decimal input. At 56 and 72 digits both ends of every derivative interval rounded to the same binary64 number. We used those four rounded numbers in the [original order](../../physics_first/liquid_imex.py).

    ΔT = (Δe − e_ρ Δρ) / cᵥ
    Δp = p_ρ Δρ + p_T ΔT

Both implementations use the same water model and coefficients. This checks numerical evaluation. It gives no experimental uncertainty for water properties.

## What happened at the rounding tie

At phases 62 and 66, the repacked midpoint density still rounded down one binary64 step at the [exact tie](WATER_REPACKING.md#why-density-selected-the-other-number). The midpoint temperature stayed fixed. In production the returned p_T increased by 6.1544 × 10⁻⁶ Pa/K across those two densities. With independently evaluated derivatives it decreased by 1.1059 × 10⁻⁹ Pa/K. The pressure change almost disappeared even though the inputs still select neighboring densities.

| Repacked minus direct at either phase | Change (µPa) |
|:---|---:|
| Production | −12.390083 |
| Decimal formula on the two exact binary inputs | −0.017012 |
| Additional effect of the solver's midpoint locations and reference | +0.001897 |
| Analytic series versus centered differences at those locations | less than 10⁻¹⁵ in magnitude |
| Rounding the four coefficients | +0.000082 |
| Final binary64 arithmetic | +0.000016 |
| **Offline result from the five preceding contributions** | **−0.015018** |

Changing only the density increment contributed −0.015600 µPa. Changing only the energy increment contributed +0.000582 µPa. Changing the inputs in reverse order gave the same contributions. This second check uses the two intermediate states in [controls.json](r331/controls.json).

## The largest remaining change occurs elsewhere

At phase 0, both routes give exactly the same midpoint coordinates and four slopes. The decimal formula predicts a change of −0.241703 µPa from the inputs alone. Using the solver's location and reference adds +0.000934 µPa, and final arithmetic adds +0.000139 µPa. The measured difference is −0.240630 µPa. At this phase production gives the same difference.

| Independent calculation, signed value at the largest magnitude | Phase | µPa |
|:---|---:|---:|
| Repacked minus direct | 0 | −0.240630 |
| Direct minus decimal on direct inputs | 64 | +0.227732 |
| Repacked minus decimal on repacked inputs | 64 | +0.227295 |
| Direct minus decimal on unrounded inputs | 64 | +0.227738 |
| Repacked minus decimal on unrounded inputs | 0 | −0.461867 |

The precision of the midpoint formula is now sufficient for a [separate static comparison](WATER_MIDPOINT_FORCE.md) against [full liquid inversion](WATER_FORCE.md). The formula can still give the wrong pressure even when evaluated precisely. At phase 62 the direct offline reading is **−54.173735787 Pa** relative to ambient. The later [R332 force comparison](WATER_MIDPOINT_FORCE.md) measured the contribution on three grids.

The production routine still fails the repacking check. The exact internal cause in the library remains unknown. Keep the R328 full reference, [volume baseline](WATER_ENERGY.md) and [R323 rejection](ISOBAR_MOMENTS.md). This pressure test covers one grid and one instant. No new force, circulation, finer-grid or evolution calculation was made. [Next task](../../SESSION_HANDOFF.md#next-task)
