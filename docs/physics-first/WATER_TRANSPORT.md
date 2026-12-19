# How much of the pressure change comes from transport?

**Scientific R326 · Request R348 · 18 December 2026**

**About three quarters of the apparent pressure change came from centered transport.** The water stayed at 101325 Pa. On 256² cells, exact motion of the cell averages gave an inferred pressure rate of **65.31 Pa/s RMS**. Moving the same averages with a centered flux added **195.78 Pa/s RMS**. The two effects reinforced each other at every resolved location. The total was **261.10 Pa/s RMS**.

At the largest rise, exact motion accounted for +93.41 Pa/s and transport error added +280.46 Pa/s. At the largest fall both contributions reversed. The physical rate was zero in both places. These are rates at one instant. They do not tell us how high pressure would rise over a second.

![Along a horizontal section, the rate added by centered transport and the rate due to exact averaging rise and fall together. Vertical transport adds about four times the error of horizontal transport.](r326/pressure.png)

[Fixed plan](r326/PLAN.md) · [Signed profiles](r326/phases.csv) · [Measurements](r326/controls.json) · [Checks and replay](r326/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What the cell can measure

The temperature ranges from 18 to 22 °C in a square 10 cm across. The water moves at 62.5 mm/s to the right and 31.25 mm/s upward. With no compression, viscosity or heat conduction the pressure remains 101325 Pa. A fixed cell contains a changing mixture of temperatures. Treat its contents as a single uniform state and the inferred pressure changes, even with perfect transport. [R325](WATER_AVERAGES.md) measured that effect alone.

Write R for mean density and J for mean internal energy per volume relative to water at 20 °C on this isobar. Take pressure from the liquid equation of state at density R and specific internal energy e₀ + J/R. For either transport rule, remove the same kinetic energy |**w**|²R/2 from total energy and its matching rate from total power. Work by the **physical** pressure cancels on opposite faces. The inferred pressure never enters a force or a flux.

Use the same pressure derivatives at that mean state in all three calculations. Let pᵣ be the derivative at fixed specific energy, and pₑ the derivative at fixed density.

```text
A = pᵣ − pₑ J/R²                    B = pₑ/R
rate from exact motion   E = A Ṙexact + B J̇exact
rate from centered flux  C = A Ṙcentered + B J̇centered
added by transport       D = A (Ṙcentered − Ṙexact) + B (J̇centered − J̇exact)
                           = C − E.
```

The exact rates use integrals on the cell boundaries. The centered rule gives a face the arithmetic mean of the two neighboring cell averages and multiplies by the speed normal to the face. Apply the difference to each **signed** rate before taking the root mean square (RMS). Subtracting two RMS values would lose information about their relative signs.

## Where the effects reinforce and cancel

Each row below uses the same mean states for the two rates. The initial temperature is 293.15 + 2 cos θ K with θ = 2π(i+2j)/n at cell (i,j). Each of the n distinct phases occurs n times in the square. Orders use successive RMS ratios when the spacing halves.

| Cells per side | Inferred pressure rate | Minimum (Pa/s) | Maximum (Pa/s) | RMS (Pa/s) | Order |
|---:|:---|---:|---:|---:|---:|
| 64 | Exact motion | −1488.44396 | +1488.44396 | 1041.00161 | — |
| 64 | Added by transport | −4412.20267 | +4412.20267 | 3081.28212 | — |
| 64 | Centered total | −5900.64663 | +5900.64663 | 4122.27774 | — |
| 128 | Exact motion | −373.28404 | +373.28404 | 261.05501 | 1.996 |
| 128 | Added by transport | −1117.98255 | +1117.98255 | 780.55981 | 1.981 |
| 128 | Centered total | −1491.26659 | +1491.26659 | 1041.61339 | 1.985 |
| 256 | Exact motion | −93.41483 | +93.41483 | 65.31412 | 1.999 |
| 256 | Added by transport | −280.46104 | +280.46104 | 195.78428 | 1.995 |
| 256 | Centered total | −373.87588 | +373.87588 | 261.09805 | 1.996 |

The reference and the added rate agreed in sign at all 62, 126 and 254 resolved phases respectively. At the warmest and coolest centers both were within 10⁻⁵ Pa/s of zero. On the finest grid that leaves 127 rises and 127 falls, with the fastest rise at phase 159 and the fastest fall at 97.

The shares account for the overlap between the two patterns. Multiply C = E + D by C and average over the square. The reference share is ⟨EC⟩/⟨C²⟩ and the transport share is ⟨DC⟩/⟨C²⟩. On 256² they were **25.02% and 74.98%**. The cross term 2⟨ED⟩ contributed +25,574.77 (Pa/s)² to a total mean square of 68,172.19 (Pa/s)². This explains why the two RMS numbers nearly add here. The shares depend on this particular wave and direction of travel.

**Inside the transport error the two scalar contributions nearly canceled.** At x = 2.5 cm, y = 0 on 256², the density term contributed +1795.76333 Pa/s and the energy term −1788.12542 Pa/s, leaving +7.63791 Pa/s. Exact motion added +2.99 Pa/s for a centered reading of +10.63 Pa/s. The scalar contributions depend on the energy datum. Their sum was unchanged when we shifted it by 65536 J/kg.

## Why the vertical contribution is larger

For spacing h, the centered rate of a scalar mean F in direction j with speed w is

```text
w [F(x−h) − F(x+h)] / (2h) = −w ∂ⱼF − (w h²/6) ∂ⱼ³F + O(h⁴).
```

The first term is exact translation of the mean. The next term is already multiplied by h², so replacing the mean and its pressure derivative there by center values costs only O(h⁴) for this smooth wave. Put θ = κ(x+2y), κ = 2π/(0.10 m). Each spatial derivative gives a factor mκ with m = 1 horizontally and m = 2 vertically.

At a point on the isobar, write r for density and G(r) for shifted internal energy per volume. Differentiating constant pressure along that curve gives A + B G′ = 0. In the third derivative of G with respect to phase, the term G′ r_θθθ therefore cancels the density contribution. The pressure error due to transport in this direction is

```text
Dⱼ = −h² w (mκ)³ B [3 G″ r_θ r_θθ + G‴ r_θ³] / 6 + O(h⁴).
```

The vertical speed is half the horizontal speed but the wave changes twice as fast per metre vertically. The cubic factor gives **four times** the leading error. In contrast, the exact translation rates in the two directions are equal because each contains only one spatial derivative. The leading centered rate is the sum of the [averaging prediction](WATER_AVERAGES.md#why-the-bias-follows-the-temperature-gradient) and both transport terms.

| Cells per side | Horizontal RMS (Pa/s) | Vertical RMS (Pa/s) | Transport gap RMS (Pa/s) | Gap order | Total gap RMS (Pa/s) | Gap order |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 619.83806 | 2461.44408 | 54.73047 | — | 59.02548 | — |
| 128 | 156.33803 | 624.22177 | 3.43932 | 3.992 | 3.70812 | 3.993 |
| 256 | 39.17102 | 156.61326 | 0.21525 | 3.998 | 0.23206 | 3.998 |

The gaps are measured minus predicted at each phase. On 256² the transport gap ranged from −0.31440 to +0.31440 Pa/s. Its RMS was 0.110% of the measured transport error. The corresponding discrepancies were 0.074% horizontally, 0.119% vertically and 0.089% for the centered total. All four met the 1% criterion. The leading transport sign agreed everywhere resolved. The [independent pressure inversions](r326/REPLAY.md) reproduced the centered rates within 1.09 × 10⁻¹⁵ Pa/s.

## How to judge the next energy flux

The earlier [point-state calculation](WATER_TRANSLATION.md) gave 195.90 Pa/s RMS on 256². Its leading error has the same expression as D because using center values in the leading transport term changes only higher orders. Its resemblance to 195.78 Pa/s does not justify subtracting the averaging signal from it. On the actual cell averages we measured the **additional** error directly.

Compare the existing specific-energy and volume-energy rules with the same centered mass flux, physical pressure work and kinetic split. Measure the error in internal energy transport as well as the pressure rate **relative to exact motion of the means**. A smaller pressure signal could otherwise reward a flux for canceling the averaging effect.

Stopped at one inviscid instant. Keep the [R323 rejection](ISOBAR_MOMENTS.md) for general transport. The production solver is unchanged. Pressure feedback, mechanical balance and stability during evolution remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
