# Can the grid heat one cell while cooling its neighbor?

**Scientific R318 · Request R338 · 18 December 2026**

**Yes.** In a translating shear with no compression, viscosity or conduction, the [original energy flux](../../physics_first/liquid_imex_2d.py) removes internal energy from one side of a moving column and adds it on the other. The total error over the grid is zero. A check of the total alone would miss every affected cell.

**Decision.** Change the kinetic part of the energy flux before a compressible trial. Use the transfer that matches the chosen momentum equation. With the [R301 momentum rule](FLUX_WORK.md) or that rule plus the [fixed correction Q](GRADIENT_MOMENTUM.md), this substitution cancels the error exactly for arbitrary velocities at uniform initial density, pressure and specific internal energy. The substitution was confined to the diagnostic. The production solver is unchanged.

![A column moving upward in a rightward flow causes false cooling to its left and heating to its right. Signed maps of two smooth waves show both errors throughout the domain.](r318/heating.png)

[Plan](r318/PLAN.md) · [Exact checks and wave measurements](r318/controls.json) · [Signed fields](r318/sources.npz) · [Replay](r318/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## A shear you can check by hand

Let every cell move right at speed U. Let its upward speed vᵢ depend only on column i. No cell expands or contracts. On the cut between columns i and i+1, compare the contributions from upward motion to the rightward kinetic energy flux.

| Rule | Contribution |
|:---|:---|
| R294 averages the two specific energies | ρ U (vᵢ² + vᵢ₊₁²) / 4 |
| R301 momentum work uses the product of the speeds | ρ U vᵢ vᵢ₊₁ / 2 |
| Excess crossing to the right | ρ U (vᵢ₊₁ − vᵢ)² / 4 |

The horizontal contribution is the same in both. The vertical flux has zero difference between the top and bottom of a cell. Thus, with spacing h, the excess internal power per volume is

```text
Sᵢ = ρ U [(vᵢ − vᵢ₋₁)² − (vᵢ₊₁ − vᵢ)²] / (4h).
```

Set ρ = h = U = 1. Only the center column moves upward, at unit speed. Each of its two sides passes an extra 1/4 to the right. The center breaks even. Its left neighbor loses 1/4 and its right neighbor gains 1/4. With Q added to momentum but the same old energy flux, the rates from left to right are **−1/48, −1/3, 0, +1/3, +1/48**. We obtained this second row by substituting the column velocities into all the cubic coefficients and separately differentiating the face energies.

This example also explains why the [R294 shear test](VISCOUS_WATER_2D.md#the-translated-shear-experiment) could pass. Its initial velocity along x was zero. Its two release phases shifted the wave's position. Here it is the velocity carrying the wave across the grid that exposes the discrepancy.

## Removing advection and physical compression

Use the [stored energy convention](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations). Write s = e − e₀ for the specific internal energy relative to the reference state, H = ρs + K for stored total energy density, and θ for the signed outward velocity divergence. Each face has momentum density m, density r equal to the mean of the two cell densities and velocity w = m/r. Split its kinetic energy equally between the two cells. **Differentiate before imposing uniform density.**

```text
ρ̇ = −div m                          ṙ = mean of the adjacent ρ̇ values
K̇ = ½ Σ over four faces [w ṁ − ½ w² ṙ]
internal power density = Ḣ − K̇
S = Ḣ − K̇ − s ρ̇ + p θ = ρ ṡ + p θ.
```

At the initial instant, s and pressure p are spatially uniform. In the inviscid energy equation, advecting the internal energy contributes s ρ̇ and compression contributes −p θ. Both can be nonzero on the divergent examples. Use **absolute pressure p = p₀ + π**. The ambient pressure cancels in the momentum differences, yet still does work when a cell changes volume. Positive S means excess internal energy gain after those terms. These are instantaneous energy rates. No temperature change over a finite time was computed.

Let A be the R294 kinetic flux, face momentum times the arithmetic mean of K/ρ. Let C give the actual kinetic rate K̇ = −div C. Use the same shifted enthalpy flux m(s + p/ρ) in each case. Its negative divergence is s ρ̇ − p θ. Therefore

```text
Ḣ = s ρ̇ − p θ − div A
S = −div (A − C).
```

For R301, a mass flux F between two momentum volumes with velocities l and r carries kinetic flux F l r / 2. Average the two bracketing transfers onto each cell cut for each velocity component and sum both. With Q, add the [R317 cubic flux](LOCAL_TRANSFER.md#how-to-build-the-kinetic-flux) on the same cut. The matched diagnostic sets A = C. Any other flux with the same divergence also works under these assumptions.

## Which differences matter?

We expanded each signed rate at one cell in the independent velocity samples. The table counts nonzero cubic products after collecting identical terms and removing ρ/h. The mass and pressure terms cancel separately. Translation covers every cell, including periodic identifications of input faces.

| Momentum | −div A | K̇ | S with R294 | S with matched flux |
|:---|---:|---:|---:|---:|
| R301 | 28 | 24 | 44 | 0 |
| R301 + Q | 28 | 284 | 300 | 0 |

One coefficient already proves the discrepancy. If only the right face moves, both adjacent cells own ρu²/4. The R294 kinetic flux out of the left cell is ρu³/4. Its differentiated kinetic rate is zero for either rule. This leaves **−ρu³/(4h)** after advection and compression. Omitting face mass work would spoil the calculation.

A difference in flux alone need not heat anything. Sending a unit around four edges of a square changes four fluxes and leaves every cell unchanged. The [two compact loops](ISOLATED_TORQUE.md#a-counterexample-by-hand) give a second example. With R301 the flux difference brings 3/4 through the west sides of the [three-cell patch](LOCAL_TRANSFER.md#signed-balance-on-three-volumes) and sends 3/4 out through the north. Every cell has zero residual. With Q the same patch gains 1/8 of kinetic power at zero total power, so its internal power is **−1/8**. Six cells have errors across the whole grid.

The following checks use R317's ρ = 3 and h = 1/2 with s = 5/7, p₀ = 101325 and π = 7 in algebraic units. Each entry includes the area h². The shifted advection and compression columns apply to both rules.

| Patch | s ρ̇ | −p θ | Excess with R301 | Excess with R301 + Q |
|:---|---:|---:|---:|---:|
| Two loops | 0 | 0 | 0 | −1/8 |
| Divergent compact field | −15/14 | −50666 | −9/16 | −13/16 |
| Adjacent face pair | −15/7 | −101332 | −27/8 | −105/32 |
| Periodic 3 × 2 seam | 8/7 | 810656/15 | 2156/1125 | 8417/4500 |

For both momentum rules we checked 1,239 cells of the R317 inputs and 20 constant-state cells exactly. Direct face differentiation, the expanded residual and the boundary transfers agreed. All global sums and matched residuals vanished. The reflected scalar fields agreed cell for cell. We also called the unchanged R294 inviscid flux routines with uniform thermodynamic data. The largest scaled discrepancy across the exact and smooth fixtures was below 3.6 × 10⁻¹⁶.

## Smooth waves under refinement

Use the [two R312 stream waves](../../physics_first/transport_moments.py) on the dimensionless periodic square of side 2π. Set ρ = 1, s = 0, pressure increment π = 0 and p₀ = 101325. Report the excess power **per volume** over all cells. A half-period shift in y reverses both velocity modes, so the cubic residual changes sign too.

| Momentum | Cells per side | Minimum | Maximum | RMS | Peak with matched flux |
|:---|---:|---:|---:|---:|---:|
| R301 | 64 | −0.194390 | +0.194390 | 0.0753704 | 3.42 × 10⁻¹⁴ |
| R301 | 128 | −0.049964 | +0.049964 | 0.0193291 | 8.79 × 10⁻¹⁴ |
| R301 | 256 | −0.012575 | +0.012575 | 0.0048632 | 2.00 × 10⁻¹³ |
| R301 + Q | 64 | −0.283826 | +0.283826 | 0.113048 | 4.35 × 10⁻¹⁴ |
| R301 + Q | 128 | −0.073592 | +0.073592 | 0.0293171 | 9.64 × 10⁻¹⁴ |
| R301 + Q | 256 | −0.018570 | +0.018570 | 0.0073971 | 2.17 × 10⁻¹³ |

Halving h reduced the RMS error about fourfold. At 256², adding Q while keeping the original energy flux raised RMS by **52%**. The mean residual stayed below 1.27 × 10⁻¹⁷ in magnitude. Computing the input means independently from corner stream differences in extended precision and applying the cell coefficients reproduced every original residual to within 4.55 × 10⁻¹³.

The convergence follows from the coefficients. Expand each of the three velocities in a product about the cell center. Inversion pairs opposite samples with opposite weights, so even degrees cancel. The first-degree sum vanishes for arbitrary smooth component fields. This also removes contributions from the order-h² transverse averaging correction to that first-degree sum. The terms of degree three, divided by h, predict the leading h² residual. The [saved derivative products](r318/controls.json) contain 18 terms for R301 and 36 with Q. Subtracting the signed predictions before taking the RMS left final orders **3.995** and **3.992**, respectively.

This comparison stops at uniform initial thermodynamics. It leaves the handling of pressure work at varying density, how to extend Q to different face masses, viscous conversion, stability and finite-time accuracy open. The [R319 comparison](PRESSURE_WORK.md) isolates pressure work with unequal face masses.
