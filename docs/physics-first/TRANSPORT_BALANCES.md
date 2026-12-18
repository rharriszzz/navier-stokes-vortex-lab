# Which momentum errors can we remove without turning the water?

**Scientific R313 · Request R333 · 18 December 2026.**

**Target both leading errors together.** Removing curvature alone would reverse the leading false torque on the water vortex and leave its magnitude unchanged. Removing curvature and covariance together is compatible with linear momentum, kinetic work and zero torque through order h². Whether a local momentum transfer can realize that target while preserving the exact grid balances remains open.

The [earlier patch comparison](ELLIPTIC_TRANSPORT.md#which-term-merits-attention) found curvature larger on 14 of 20 wrong signs. Looking at the whole vortex changes the decision. At +22.5° the curvature error removes angular momentum while covariance puts half of it back. Neither does integrated work to this order. Equal and opposite forces can turn the water even while the total kinetic energy stays fixed.

![At +22.5 degrees curvature supplies −48.16 nN and covariance +24.08 nN per depth. In the wave comparison the power from exact face rates is canceled by the force error, including after reversal.](r313/balances.png)

[Signed budgets](r313/controls.json) · [Reproduction and checks](r313/REPLAY.md) · [Derivation](#predictions-before-measurement) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Where the false torque comes from

Use the complete 24 × 16 mm semiaxis vortex centered on the 70 mm square. There is no applied torque. Positive values add counterclockwise angular momentum. All entries before the order columns are **torque per depth in nN** (10⁻⁹ N m/m), for +22.5°. C and B include the h² factor. The remainder is the two-interval acceleration error minus their sum, contracted with the original lever arms.

| h (mm) | Curvature C | Covariance B | C + B | Remainder | Grid | Grid order | Remainder order |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | −192.655246 | +96.327623 | −96.327623 | +2.147691 | −94.179933 | — | — |
| 0.3125 | −48.163812 | +24.081906 | −24.081906 | +0.135338 | −23.946568 | 1.976 | 3.988 |
| 0.15625 | −12.040953 | +6.020476 | −6.020476 | +0.008476 | −6.012000 | 1.994 | 3.997 |

At −22.5° the signs reverse. At 0° and 45° the grid torque vanishes within roundoff. With one interval this holds at **all** tilts. Across all 24 grid measurements, the largest absolute component force was below 6.94 × 10⁻¹⁸ N/m and the largest absolute power below 6.93 × 10⁻²⁰ W/m. Sampling the exact acceleration contributed at most 2.72 × 10⁻²⁰ N to the torque. The density term stayed below 3 × 10⁻²¹ N.

Dividing the two-interval torque at +22.5° by h² gives −0.241101, −0.245213 and −0.246252 N/m². Integrating the two terms independently gives −0.49319743 + 0.24659872 = **−0.24659872 N/m²** before rounding, the [R305 prediction from crossed interfaces](ELLIPTIC_TORQUE.md#signed-prediction-before-measurement). The actual fractional angular momentum rate at 0.3125 mm is −0.000229971 s⁻¹. No time evolution was measured.

## Why exact acceleration can change the stored energy

In the continuum, transport on the periodic square does zero net work. The stored velocity and its exact acceleration are each averaged across a face. Their product differs from the average of their product. On three interacting waves, the first nonzero change in the stored kinetic sum from this sampling is **fourth order**. Halving the spacing makes it about sixteen times smaller. Each unchanged numerical rule supplies the opposite work through its acceleration error.

The table reports dimensionless mean powers in **millionths** for the forward waves. The C and B columns use the pointwise h² errors contracted with the **stored** velocities. The remainder is the part of the two-interval force error left after subtracting both. All powers reverse sign when velocity reverses. Orders use the exact sampled power.

| Grid | Exact sampled | Force error, either rule | C | B | Two-interval remainder | Order |
|---:|---:|---:|---:|---:|---:|---:|
| 64² | −28.890574 | +28.890574 | +9.101373 | +36.226555 | −16.437355 | — |
| 128² | −1.812201 | +1.812201 | +0.567456 | +2.267026 | −1.022281 | 3.995 |
| 256² | −0.113365 | +0.113365 | +0.035444 | +0.141734 | −0.063813 | 3.999 |

The sampled power divided by h⁴ reached −0.312406 against −0.3125 predicted. The direct calculation and independent Fourier sum agreed within 4.32 × 10⁻¹⁶ in unscaled mean power. The net numerical power stayed below 4.43 × 10⁻¹⁷ in magnitude. Parallel shear gave zero sampling work. The wave test exposes an effect that the isolated ellipse alone would miss.

With **point** velocities, the h² work coefficients of C and B vanish separately. At finite spacing, contracting the same h² fields against face means adds order-four terms. At 64² their sum is +45.327928 millionths. The actual force error supplies +28.890574 millionths. Simply subtracting the leading fields from the measured accelerations would disturb the exact work balance. This is why passing a leading-order compatibility check cannot certify a discrete rule.

## Predictions before measurement

Keep the [R312 acceleration errors](ELLIPTIC_TRANSPORT.md#which-errors-survive-the-longer-transfer), the [mass and kinetic equations](TWO_INTERVAL.md#what-crosses-each-interface) and the [R305 isolated vortex](ELLIPTIC_TORQUE.md#the-physical-reference). Take one instant of smooth two-dimensional divergence-free motion at constant density and pressure. Consider transport alone. Use periodic boundaries for work or compact support for all three balances. Torque always uses a finite isolated domain. All physical integrals are per unit depth.

Write U = (u,v), A = −(U · ∇)U, i for the transported component and t for the perpendicular direction. Mₜ denotes the transverse segment mean of length h. The grid stores Wᵢ = MₜUᵢ. The grid acceleration minus MₜAᵢ is h²Eᵢ + O(h⁴). In this section divide each integral by the constant density ρ.

### What sampling does to the balances

The true ∫ A and ∫ U · A vanish by integration by parts. The integrated turning effect ∫ (x Aᵧ − y Aₓ) is ∫ (uv − vu) = 0. Applying Mₜ to Aᵢ adds h² ∂ₜₜAᵢ/24 through second order. This integrates to zero against both a constant and a linear lever arm. Equivalently, a centered segment preserves the zeroth and first moments. Smooth grid quadrature has no order-two boundary term under the stated conditions.

Work on the stored means samples **both** factors. For each i,

```text
∫ Wᵢ MₜAᵢ − ∫ Uᵢ Aᵢ = −(h²/12) ∫ (∂ₜUᵢ)(∂ₜAᵢ) + O(h⁴).
```

In two dimensions (∂ₜU · ∇)Uᵢ = (∂ₜUᵢ) div U = 0 because t differs from i. Thus ∂ₜAᵢ = −U · ∇(∂ₜUᵢ), and the integral on the right vanishes as the transport of a square. This cancellation uses the geometry and the instantaneous divergence constraint. It does not make exact transverse rates conserve the stored kinetic energy at finite h.

On the grid, retain the [density derivative](FLUX_WORK.md). Momentum, power and torque use ṁᵢ, Wᵢṁᵢ − Wᵢ²ṙᵢ/2 and xṁᵧ − yṁₓ respectively. Exact segment means of a solenoidal velocity give zero ṙᵢ by the divergence theorem. For the floating-point budgets use ṁᵢ = ρ aᵢ + Wᵢṙᵢ with the computed acceleration aᵢ. Separate the remaining density terms, including **+**Wᵢ²ṙᵢ/2 in power in acceleration coordinates.

### Integrated errors of the force

Use the following coefficients, with no sum on i. C denotes curvature, B covariance, and L the change from one interval to two. Define Q to expose the cancellation in the unreduced R312 terms.

```text
Cᵢ = −(∂ᵢᵢU · ∇)Uᵢ / 6
Bᵢ =  (∂ₜU · ∇)∂ₜUᵢ / 12
Lᵢ = Σⱼ ∂ⱼ [Uⱼ ∂ⱼⱼUᵢ + (∂ⱼUⱼ)(∂ⱼUᵢ)/2] / 6
Qᵢ = Σⱼ (∂ⱼⱼUⱼ)(∂ⱼUᵢ) = ∂ᵢ [(∂ᵢUᵢ)² − (∂ₜUᵢ)²] / 2
```

The last identity uses ∂ₜUₜ = −∂ᵢUᵢ. All four fields have zero integrated linear force. C and B are divergences because their transporting vectors are derivatives of a solenoidal field. C does zero work by transport of Uᵢ²/2. For B, integration by parts gives −∫ (∂ₜUᵢ)(∂ₜU · ∇)Uᵢ/12 = 0. For L the work integrand after integration by parts is −Σⱼ ∂ⱼ[Uⱼ(∂ⱼUᵢ)²]/12. Q alone can do work. In its integrated work the two diagonal cubes cancel.

For positive counterclockwise torque put

```text
J = ∫ (u vₓₓ − v uᵧᵧ) = ∫ (uᵧ vᵧ − uₓ vₓ)
D = ∫ U · Q = ½ ∫ uₓ (uᵧ² − vₓ²).
```

Moving the derivative onto the lever arm gives (∫ v uᵧᵧ − u vₓₓ)/6 for C and (∫ vᵧ uᵧ − uₓ vₓ)/12 for B. L gives −[J + ∫ (uₓ vₓ − vᵧ uᵧ)/2]/6. Q has zero torque because ∂ᵢ acts along the momentum direction. The resulting signed coefficients multiply ρh².

| Source | Expression | Force | Work | Torque |
|:---|:---|---:|---:|---:|
| Exact sampling through order two | Both means in work | 0 | 0 | 0 |
| Face averaging | C/4 + B + Q/24 | 0 | D/24 | J/24 |
| Interpolation | 3C/4 | 0 | 0 | −J/8 |
| Short links | −Q/24 − L | 0 | −D/24 | J/12 |
| R301 | First three force terms | 0 | 0 | 0 |
| Long correction | L | 0 | 0 | −J/12 |
| Curvature | C | 0 | 0 | −J/6 |
| Covariance | B | 0 | 0 | J/12 |
| R302 | C + B | 0 | 0 | −J/12 |

This agrees with [R305's independent limit](ELLIPTIC_TORQUE.md#signed-prediction-before-measurement) ρλJ/2 for λ = −1/6. Retaining αC + βB requires β = 2α for zero leading torque on every such field. Removing curvature alone leaves **+J/12**. Removing both meets these necessary integral conditions. Adding an admissible gradient cannot change the verdict. Its integral is a boundary term, its work is zero by incompressibility and its torque is zero by integration against the divergence-free rigid rotation (−y,x) with vanishing boundary terms. A periodic pressure has no globally periodic lever arm. This argument does not authorize changing the pressure gradient.

### A signed work prediction independent of momentum transfers

On a dimensionless 2π square take unit density and ψ = Σ aₖ cos(k · x), U = (−ψᵧ, ψₓ). Use k = (1,2), (3,1), (4,3) with amplitudes 1, 1/2, 1/4. The third vector is the sum of the first two, the determinant is −5 and squared lengths are 5, 10, 25. Reverse all velocities for the second case and use the first mode alone for parallel shear. Report work per unit area. The mean D on the triad is −135/16 by multiplying three cosines, whose resonant mean is 1/4. Thus the averaging and short-link work coefficients should be −45/128 and +45/128.

For dₖ = (kᵧ,−kₓ), the acceleration from ordered pair p,q is −aₚa_q (dₚ · q) d_q sin(p · x) cos(q · x). Project onto the three velocity sines. The continuum mean work contributions per mode are

```text
             (1,2)    (3,1)   (4,3)
x component   −40       25      15       all divided by 32
y component   −35       75     −40       all divided by 32.
```

Each row sums to zero. For the work of exact sampled rates multiply each entry by sinc²(kₜh/2), where sinc z = sin(z)/z. Each row still sums to zero through h². The h⁴ coefficient is the sum weighted by kₜ⁴/360, or **−5/16** overall. Reversal changes the sign. Single-mode shear gives zero. Both numerical methods should balance the sampling work with the opposite force error, up to the explicitly retained density contribution.

## Checks fixed before comparison

- Replay [R312 and its prerequisites](r312/REPLAY.md) with unchanged gates. Bind the R305 measurements and R312 signed archive and controls by SHA-256. Use binary64 and repeat with at least 64 significand bits. Stop on a failed check, unresolved discrepancy or resource limit.
- Use 64², 128² and 256² periodic grids. Evaluate continuum derivatives at each face phase and integrate the velocity and acceleration analytically by sums and differences of frequencies. Require the largest cubic frequency below N, divergence below 64 N machine epsilons and mean force, signed work, spectral projection, reversal, precision and budget residuals below 10⁻¹³ in absolute dimensionless units. Require both signs of nonzero sampling work as predicted, orders above 3.7 and final work/h⁴ within 7% of its limit. Check zero shear work and vanishing reduced coefficients. Use no moments on the torus.
- Integrate the R312 coefficients over the entire compact R305 ellipse in scaled polar coordinates. Use 24 radial Gauss points and 64 uniform angles, then 32 and 96 in wider arithmetic. Velocity has degree 15, the coefficients at most 27, and the radial Jacobian adds one. These rules integrate through degree 43. Compare all eight force, work and torque integrals to the table. The initial implementation set D to zero here by an incorrect parity argument. See the [reference correction](#why-two-intermediate-work-terms-survive) below.
- Repeat the four tilts, three spacings and both weights on the full finite R305 grid. Require at least five empty input layers and one on the rates. Retain the R305 cut checks by replay. Clip each transverse segment to q < 1 and integrate over that part with 16 Gauss points, then 20 in wider arithmetic, dividing by the **full** length. The interior acceleration has degree 29 or less. Compare the initial means to endpoint differences. Evaluate the leading errors at the actual momentum locations. Check direct torque, opposite tilts, symmetry zeros and the signed sums, including exact sampling, force error, density and the remainder after the leading term.
- Keep the [R305 physical scales](ELLIPTIC_TORQUE.md#comparison-fixed-before-measurement) for force, power, torque and velocity. For h² coefficients divide scales by the major semiaxis squared. Require quadrature errors below 10⁻¹⁰ on these scales and roundoff, precision, reflection and signed closure errors below 10⁻¹³. Compare the isolated torques to R305 and the integrated coefficients to its analytic limit. Refinement orders on the ellipse are outcomes.

## Why two intermediate work terms survive

The [initial check](r313/initial-check.json) stopped before the grid comparison. Its reference set **every** ellipse work entry to zero, contradicting the D terms in the table. Both velocity and acceleration errors are odd under the half-turn. Their product is even. At +22.5° the averaging work coefficient was +0.74088656 W/m³, a scaled discrepancy of 0.07479 against the mistaken zero. The short-link contribution had the opposite sign. The periodic checks, the reduced work identities and the signed torque predictions showed no such discrepancy.

To check the reference independently, use U = (−ψᵧ, ψₓ). Then D = ½ ∫ ψₓᵧ (ψₓₓ − ψᵧᵧ) Δψ. Put α = a⁻², β = b⁻² for the R305 semiaxes and f(q) = −C₀(1−q)⁸ with C₀ the stream amplitude. In principal coordinates with X/a = √q cos φ, Y/b = √q sin φ, write g = 2(f′+q f″) and l = 2q f″. The principal Hessian entries are α(g + l cos 2φ), β(g − l cos 2φ) and √(αβ) l sin 2φ. Rotate as in [R305](ELLIPTIC_TORQUE.md#signed-prediction-before-measurement). Averaging the product over φ gives

```text
D = πab sin(4θ) (α−β)² (α+β) / 8 × ∫₀¹ g (g² + 3l²/2) dq
  = πab sin(4θ) (α−β)² (α+β) / 8 × (16 C₀)³ × 7/380.
```

The last fraction integrates (1−q)¹⁸ (1−24q+531q²/2−1100q³). The prediction ρD/24 = +0.7408865568745675 W/m³ at +22.5° agrees with direct quadrature to within 3 × 10⁻¹⁶ W/m³. Using this signed reference for averaging and its negative for short links restores the original table. All four continuum checks passed with the original tolerances before the finite grid comparison. No force, quadrature rule or limit changed.

## Decision

**Seek a local rule that removes both order-two terms while retaining the exact discrete kinetic balance and zero torque.** For this planar incompressible instant there is no integrated order-two obstruction. The signed torque test rules out removing curvature alone as a general remedy. The fourth-order work test also rules out exact agreement with all transverse acceleration means at every spacing under the present kinetic identity.

Stop at this compatibility decision. The [next task](../../SESSION_HANDOFF.md#next-task) is to test discrete feasibility under explicit locality and symmetry conditions. Neither the [exact two-loop counterexample](ISOLATED_TORQUE.md) nor the [remaining local sign reversals](ELLIPTIC_TRANSPORT.md) have been repaired. Divergent flow, variable-density pressure, stability, walls and compressible energy transport need separate checks. No new transfer was used and no water was advanced.
