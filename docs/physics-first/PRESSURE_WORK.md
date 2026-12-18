# Does uniform pressure guarantee the right energy transfer?

**Scientific R319 · Request R339 · 18 December 2026**

**No.** Move a dense column to the right without changing the pressure or velocity anywhere. The original enthalpy flux sends **12.5% too much pressure energy** across both sides of the column when the density doubles. The column breaks even. Its left neighbor loses internal energy and its right neighbor gains the same amount. The total over the grid looks correct.

**Decision.** With the existing mass flux and centered transport of specific internal energy, carry pressure by **face speed times mean absolute pressure** before a compressible trial. Keep the [kinetic transfer matched to momentum](CELL_ENERGY.md). This combination gives exactly the local compression work for any positive densities at one inviscid instant. Both changes are confined to the diagnostic. The production solver is unchanged.

![Three cells at equal pressure. The original flux is 9/8 at a twofold density jump and 1 elsewhere. A smooth density variation also produces gains and losses, which disappear with mean pressure.](r319/pressure.png)

[Plan](r319/PLAN.md) · [Exact balances and measurements](r319/controls.json) · [Signed fields](r319/sources.npz) · [Checks and replay](r319/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## A column crossing the periodic seam

Set the grid spacing and rightward speed to one. Use density 2 in column zero and 1 in every other column. Use constant absolute pressure p₀ and zero shifted specific internal energy. There is no compression. On either side of the dense column, mean density is 3/2 and the mean of the two p/ρ values is 3p₀/4. Multiplying gives 9p₀/8. Away from the jump the same calculation gives p₀.

The last column of the periodic row is just left of column zero. It receives p₀ and sends 9p₀/8, leaving **−p₀/8**. Column one gains **+p₀/8**. Summing the two rows and two columns straddling both seams gives −p₀/4, exactly the extra flux leaving the east side of that patch. Carrying p₀ at the face speed gives zero excess everywhere.

The jump alone does not determine the local error. Alternate densities 1 and 2 at every column. Every cut now sends the same extra p₀/8. Incoming and outgoing transfers match at each cell. A test of that pattern alone would miss the problem.

## Work on the two sides of a face

Use the [R294 storage convention](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations). B is the arithmetic mean of the two adjacent cells and Δ is right minus left along the positive normal. Write ρ for density, s = e−e₀ for shifted specific internal energy, p = p₀ + π for absolute pressure, w for signed face speed and m = (Bρ)w for mass flux. Stored total energy per volume is H = ρs + K.

### Kinetic transport with unequal masses

Each velocity face owns kinetic energy density m²/(2Bρ). Each adjoining cell receives half. Differentiating a face gives w ṁ − w² Bρ̇/2. The [R301 dual mass flux](FLUX_WORK.md#predictions-before-measurement) interpolates the primal mass fluxes in the direction of the velocity component. The same interpolation commutes with flux differences, so its incoming mass rate is exactly Bρ̇ for variable ρ too.

Across a dual cut with mass flux F, velocity l on the low side and r on the high side, the momentum flux is F(l+r)/2. The low side loses F[l(l+r)/2 − l²/2] = Flr/2 in kinetic energy. The high side gains F[r(l+r)/2 − r²/2] = Flr/2. Neither equality requires equal masses. [Share these transfers between cells](LOCAL_TRANSFER.md#how-to-build-the-kinetic-flux) and sum the two components to obtain the cell kinetic flux C. This accounts for advection. Pressure still does work on momentum.

### Why mean pressure works

The [solver](../../physics_first/liquid_imex_2d.py) adds −Δπ/h = −Δp/h to the momentum rate. Each adjacent cell receives the **same** kinetic power density −w Δp/(2h) from that face. Subtracting it from the total pressure energy received leaves the required internal power on each side.

| Cell | Total pressure power from w Bp | Subtract the kinetic rate | Internal power |
|:---|---:|---:|---:|
| Left | −w Bp/h | +w Δp/(2h) | −w pL/h |
| Right | +w Bp/h | +w Δp/(2h) | +w pR/h |

Summing all four sides gives −p div w in every cell. The constant p₀ drops out of the momentum gradient and remains in compression. On a periodic grid, the sum of kinetic pressure work equals the sum of p div w. The internal energy changes by the opposite amount.

### What the original flux adds

Use identical internal energy transport A = m Bs and kinetic flux C. For total energy flux J, measure excess internal power per volume S. Positive means an extra gain.

```text
S = −div J − K̇ + div A + p div w
Jmean = C + A + w Bp                          Smean = 0
Jold  = C + m B(s+p/ρ)                       Sold  = −div D
D     = Jold − Jmean = −w Δρ Δ(p/ρ) / 4.
```

The last line follows from Bρ Bq − B(ρq) = −Δρ Δq/4 with q = p/ρ. The [exact coefficient check](r319/controls.json) uses the four independent products of left and right ρ and q. At constant pressure the extra flux is **w p (Δρ)²/(4ρLρR)**. It follows the flow for positive p. At uniform density or constant p/ρ the extra flux vanishes even with a pressure gradient.

## What depends on the advection choice?

A constant change of energy datum shifts Ḣ and the incoming transport of A by the same multiple of ρ̇. S is unchanged. Choosing a different face interpolation has a separate effect. Suppose we instead subtract the incoming transport of A′ = w B(ρs).

```text
A′ − A = w Δρ Δs / 4
S′ = S + div(A′ − A).
```

For instance, if s+p/ρ is constant, A′−A equals D. The original flux then has zero excess relative to A′ even when it has a nonzero excess relative to A. The column in the figure has s = 0, so both references give the same error there. The signed difference between the two total rates is independent of the reference. The attribution to pressure work uses the stated choice of advection.

## Smooth fields and checks

The [two manufactured fields](r319/PLAN.md#smooth-refinement) occupy the periodic square of side 2π. One translates a density wave at constant pressure. The other includes velocity divergence and spatially varying pressure. Both tests use dimensionless variables. Divide all reported power densities by p₀ = 101325. Each row includes every cell. The first three statistics use the original enthalpy flux.

| Field | Cells per side | Minimum | Maximum | RMS | Peak magnitude with mean pressure |
|:---|---:|---:|---:|---:|---:|
| Translation | 64 | −1.90857e−4 | +1.90857e−4 | 1.13246e−4 | 1.19e−15 |
| Translation | 128 | −4.86315e−5 | +4.86315e−5 | 2.87213e−5 | 2.65e−15 |
| Translation | 256 | −1.22157e−5 | +1.22157e−5 | 7.20613e−6 | 6.02e−15 |
| Compression | 64 | −5.32641e−3 | +3.88286e−3 | 1.22850e−3 | 9.48e−15 |
| Compression | 128 | −1.35459e−3 | +9.82855e−4 | 3.09500e−4 | 1.90e−14 |
| Compression | 256 | −3.40350e−4 | +2.46831e−4 | 7.75244e−5 | 4.52e−14 |

The original error falls about fourfold each time h halves. At a face, Δρ and Δq equal h times their normal derivatives up to order h³. Differencing D on opposite faces gives

```text
Sold = (h²/4) Σⱼ ∂ⱼ [wⱼ (∂ⱼρ) ∂ⱼ(p/ρ)] + O(h⁴).
```

The final RMS orders were **1.995** and **1.997**. Subtracting this prediction cell by cell gave **3.998** in both cases. A separate extended-precision evaluation of the jumps agreed with the direct total energy residual to within 8.23 × 10⁻¹⁴ in the table's units.

In the compression case at 256², the mean kinetic power was **+0.0624984** and mean compression power **−0.0624984**. The absolute value of the mean original residual stayed below 10⁻¹⁸ on every smooth grid. The small signed mean hides large local errors. All 266 rational test cells gave zero excess with mean pressure, including cells across periodic seams. The [replay notes](r319/REPLAY.md) explain a corrected test assumption about stored kinetic energy.

The pressure inputs are manufactured. A translating temperature variation in real water links density and internal energy through the equation of state. Whether these discrete transports keep its pressure uniform is the [next question](../../SESSION_HANDOFF.md#next-task). No time step, variable-density Q, stress, wall or stability test was part of this comparison.
