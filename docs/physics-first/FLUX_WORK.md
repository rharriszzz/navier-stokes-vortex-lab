# Staggered momentum transport on tilted layers

**Scientific R301 · Request R313 · 17 December 2026.** Static test of the [R294 flux](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) against the [R300 comparison](SPLIT_WORK.md). Use the same periodic unit square, face means, pressure and perturbations. No time integration or pressure projection.

**The R294 momentum flux balances kinetic energy and reproduces the R297 acceleration.** Different formulas give exactly the same motion at uniform density on identical interior samples. The mass change at each velocity face is the key to both results. Switching between the two formulas alone cannot cure the [476 wrong signs in the earlier circular vortex](DISK_CIRCULATION.md). We did not rerun that vortex.

![The R294 energy error stays at zero under opposite disturbances even though its vorticity error is much larger than the R300 split error on the undisturbed layers.](r301/flux.png)

[Measurements](r301/controls.json) · [Tests and replay](r301/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

On the left, ideal inviscid parallel layers at uniform pressure should keep their local rotation. The grid can speed up one layer relative to the next. On the right, the same small disturbances used in R300 let mass collect in some cells and leave others. The water should gain no net kinetic energy at this instant. R294 balances the transfers but has **104 times** the false rotation rate of the R300 split on the 512² mixed profile. R300's split improves the field but introduces an energy source or sink. These tests measure different errors.

## Predictions before measurement

Place each R294 cell center on an R300 vertex. Write Bᵢ for the forward average in direction i and Dⱼ for the backward flux difference divided by h. The face with velocity eᵢ has density rᵢ = Bᵢ r and momentum mᵢ = rᵢ eᵢ. On the positive j side of that momentum volume, use Fᵢⱼ = Bᵢ mⱼ and the momentum flux Fᵢⱼ Bⱼ eᵢ. With viscosity and pressure gradients switched off, the [R294 code](../../physics_first/liquid_imex_2d.py) implies

```text
ṙ     = −Σⱼ Dⱼ mⱼ
ṙᵢ    = Bᵢ ṙ = −Σⱼ Dⱼ Fᵢⱼ
ṁᵢ    = −Σⱼ Dⱼ (Fᵢⱼ Bⱼ eᵢ)
aᵢ    = (ṁᵢ − eᵢ ṙᵢ) / rᵢ
T     = h² Σfaces mᵢ²/(2 rᵢ)
Ṫ     = h² Σfaces [eᵢ ṁᵢ − (eᵢ²/2) ṙᵢ].
```

The second equality for ṙᵢ follows by commuting the average with the differences. Each shared flux cancels from the global mass and component momentum sums. Across one dual interface from velocity l to velocity u, the kinetic power leaving the left volume is F [l(l+u)/2 − l²/2] = F l u/2. The right volume receives exactly this amount. This gives a local kinetic flux and zero net kinetic work. Pressure adds −Gᵢ p to ṁᵢ, giving integrated work h² Σ p D e. Uniform pressure contributes zero. This kinetic sum uses R294's face masses. R300's curl-dependent mass matrix does not enter.

## An unexpected identity with R297

At uniform density, expand the x acceleration about a horizontal velocity u with neighbors E, W, N, S on the same edge lattice. Denote the two y velocities at the north interface by v_NE and v_NW, with mean V_N, and similarly at the south interface. Subtracting the face mass tendency gives

```text
h aₓ = −(E²−W²)/4 − [V_N (N−u) + V_S (u−S)]/2.
```

In [R297](DISK_CIRCULATION.md), the north contribution from the rotation is [(v_NE−v_NW) − (N−u)] V_N/2. Its first term is (v_NE²−v_NW²)/4 and cancels the north y contribution from the original kinetic gradient. The same holds at the south interface. What remains is exactly the expression above. Exchange axes for the other component. **This predicts identical acceleration for arbitrary inputs at uniform density**, including the divergent disturbances. The identity concerns the common interior stencil on the same arrays. It does not equate the two energy definitions away from uniform density, boundary treatments or integrators.

## Direction of the leading error

Write c = (a,b), t = (−b,a), ξ = κ(ax+by), z = κh and eᵢ the exact transverse face mean of tᵢ f(ξ). On a smooth parallel shear D e vanishes. At the center of an i,j flux, face integration and the two averages give

```text
(Bᵢ eⱼ)(Bⱼ eᵢ) = tᵢ tⱼ [ f² + z² (1+cᵢ²+cⱼ²) f f″/12 ] + O(z⁴).
```

The centered flux difference contributes cⱼ² z² (f²)‴/24 inside the differentiated expression. Terms common to both directions vanish by c·t = 0. Put A = Σ cⱼ³ tⱼ = ab(b²−a²) and Q = (2f′f″ + f f‴)/6. The leading errors at the native velocity and curl locations are

```text
acceleration = −κ z² A t Q + O(κ z⁴)
curl         = −κ² z² A Q′ + O(κ² z⁴).
```

The spurious acceleration acts **along** the layers to leading order. A pressure gradient cannot remove that curl. A single sine gives Q = −sin(2ξ)/4. The two-sine profile tests the cross terms too.

## Controls set before the comparison

- Retain the R297 prerequisites and R298 limits. Require exact rational axial cancellation on both axes and scaled floating residual below 10⁻¹³. Test affine fields and dimensionless pressure circulation below 10⁻⁹, signed pressure acceleration, work and mass identities below 10⁻¹³ relative, and rigid acceleration below 10⁻¹⁰ m/s². Use the original finite core inside analytic data for the nonperiodic controls.
- Require agreement with the R294 inviscid flux on nonsymmetric inputs, primal and dual continuity, component sums, the local kinetic flux and the R297 vector identity to 10⁻¹³. Normalize sums by the sum of absolute contributions and field errors by peak magnitudes, with a floor of one for vanishing scales. Use peak face flux divided by spacing for derivative cancellation. Check total pressure work separately.
- For the dimensionless disturbance test use the same absolute work bound 10⁻¹³ and independent scalar derivative agreement 10⁻¹² as R300. Keep positive densities and the R300 divergence bound 64 N times machine epsilon for base shear. Hold each R300 probe fixed. Differentiate in density and momentum, so the centered scalar differences now contain higher odd powers. Use five halvings from 1/128 through 1/4096 and extrapolate the last three slopes through fourth order. Report signed errors without fitting or setting a tilted accuracy target. Stop on a failed prerequisite or after the static comparison.

## Control results

All prerequisites passed. The original R297 checks ran on the same 28,968 core cells. All ten R298 axial profiles canceled exactly and produced zero measured acceleration in floating point. Pressure accelerated the fluid down the gradient. Rigid rotation produced the expected outward advective rate, canceled by the pressure gradient at both signs of Ω = 10 s⁻¹.

| Check | Largest measured defect | Limit |
|---|---:|---:|
| R294 inviscid mass and momentum fluxes on a 5 × 7 state | 5.95 × 10⁻¹⁷ | 10⁻¹³ |
| Primal mass and component momentum sums | 1.73 × 10⁻¹⁸ | 10⁻¹³ |
| Dual mass consistency | 3.33 × 10⁻¹⁶ | 10⁻¹³ |
| Local kinetic flux balance | 6.39 × 10⁻¹⁶ | 10⁻¹³ |
| Integrated kinetic power with pressure | 1.84 × 10⁻¹⁹ | 10⁻¹³ |
| R297 acceleration on the random field | 5.43 × 10⁻¹⁶ | 10⁻¹³ |
| Affine acceleration and density rates | 3.05 × 10⁻¹³ | 10⁻⁹ |
| Dimensionless pressure loop | 5.69 × 10⁻¹⁶ | 10⁻⁹ |
| Signed pressure acceleration | 1.66 × 10⁻¹⁶ | 10⁻¹³ |
| Rigid residual, m/s² | 6.67 × 10⁻¹⁴ | 10⁻¹⁰ |

The table rounds the bounds up. On the random 225² field the momentum and density contributions were +101.75025727 and −101.75025727. Including pressure gave +0.265938698531571 against +0.265938698531578 predicted. An independent rational check on a 5 × 7 field compared both components on every edge, including the periodic seams, with the original finite R297 implementation. It gave exact equality.

## Tilted shear on identical input data

Use R300's mode (3,4) and f = sin ξ or sin ξ + ⅓ sin 2ξ. Each table entry is a dimensionless RMS, with exact zero expected for both acceleration and its curl. The final two columns subtract the signed leading prediction at each face or corner before taking the norm.

| Profile | Cells per side | R294 acceleration | R300 split acceleration | R294 curl | R300 split curl | Vector residual | Curl residual |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sine | 64 | 0.171154 | 0.0474627 | 10.5224 | 2.20581 | 0.00871115 | 0.777967 |
| Sine | 128 | 0.0444104 | 0.00330097 | 2.77531 | 0.162533 | 0.000553277 | 0.0497943 |
| Sine | 256 | 0.0112060 | 0.000211235 | 0.703144 | 0.0105201 | 0.0000347194 | 0.00313078 |
| Sine | 512 | 0.00280801 | 0.0000132766 | 0.176373 | 0.000662971 | 0.00000217215 | 0.000195966 |
| Mixture | 64 | 0.434682 | 0.229528 | 38.2419 | 14.1106 | 0.0555139 | 7.91460 |
| Mixture | 128 | 0.118414 | 0.0193504 | 10.9459 | 1.51490 | 0.00362514 | 0.530860 |
| Mixture | 256 | 0.0302476 | 0.00129969 | 2.83119 | 0.106691 | 0.000229094 | 0.0337801 |
| Mixture | 512 | 0.00760274 | 0.0000825707 | 0.713852 | 0.00684604 | 0.0000143582 | 0.00212080 |

On the finest mixture grid, R294 gave **92 times** the split acceleration. The R300 matched control had still larger acceleration (0.0569011) but the same small curl as the split. The third sine coefficients of R294 acceleration were (−0.00740535, +0.00555342), nearly parallel to the direction (−0.8, +0.6) of the layers. The third cosine coefficient of curl was +0.871725, compared with +0.00700788 for the split.

The final doubling reduced the mixed acceleration and curl by factors of 3.98 and 3.97. Subtracting the prediction reduced the remaining errors by factors of 15.96 and 15.93 on the same doubling. The finest residuals were **0.189% of acceleration and 0.297% of curl**. The strong directional error is explained by the stencil. The energy identity leaves it intact.

## Power under the R300 disturbance

Use the same unit-density mixed velocities in both directions and the same w at each resolution. For ε = 1/512 on 512², in the original direction, the following quantities are integrated dimensionless rates. R294 differentiates with respect to density and momentum. R300 uses density and velocity. Compare the net powers across formulations.

| Disturbance | R294 momentum term | R294 density term | R294 net | R300 split net |
|---|---:|---:|---:|---:|
| +ε | −0.02860197905 | +0.02860197905 | −2.43 × 10⁻¹⁷ | +0.000111148 |
| −ε | +0.02860185026 | −0.02860185026 | +4.86 × 10⁻¹⁷ | −0.000111308 |

Over all 72 inputs the absolute R294 power stayed below **1.28 × 10⁻¹⁶**. The largest absolute centered slope was 2.85 × 10⁻¹⁴ or less. Independently differencing R294's scalar energy gave agreement within 1.64 × 10⁻¹⁶ after extrapolation. The minimum density bound was 0.97456. The maximum component difference from R297 on these inputs was 2.53 × 10⁻¹³, or less than 5.75 × 10⁻¹⁶ on the flux difference scale.

## Decision and next test

Stop at the static comparison. This verifies an instantaneous momentum and kinetic balance for the tested inviscid transport. The dual kinetic flux need not be identical to R294's separately reconstructed cell total-energy flux. Local thermal evolution, finite time steps, variable-density accelerations and the curved wall remain unqualified here. The 476 sign errors came from the original vortex samples and viscous reference. The identity predicts the same advective contribution on those same arrays. Changing the data convention or other forces would require a fresh comparison.

**Next, test whether transporting a share of the momentum over two grid intervals can cancel the leading error while keeping the same mass balance.** Across each original dual interface, count every longer transfer crossing it and subtract those transfers from the nearest-neighbor mass flux. Use the arithmetic mean of the endpoint velocities on every transfer. Derive which coefficients the signed shear errors require before trying numbers. If the requirements disagree, stop with a counterexample. This is a proposed static check. No wider stencil has been tested. [Bounded handoff](../../SESSION_HANDOFF.md#next-task)
