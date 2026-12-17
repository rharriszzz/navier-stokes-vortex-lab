# Does the grid make the tilted vortex look stronger?

**Scientific R306 · Request R323 · 17 December 2026.** The grid can add or remove enstrophy, a measure of how much strong rotation the water contains. **Viscosity still wins in every one of the 24 cases.** At the original 0.3125 mm spacing the false contribution from transport reached **0.753%** of the true viscous loss with one interval and **0.194%** with two. Tilting the ellipse the other way reversed each contribution. The measured viscous loss was also too small by **0.381%** at both tilts.

![Transport and combined errors at 0.3125 mm. One interval gives combined errors of −0.372% and +1.134% at opposite tilts. Two intervals give +0.575% and +0.187%.](r306/enstrophy.png)

At +22.5° the one-interval rule loses too much through transport. This partly offsets the weak viscous loss. At −22.5° both errors slow the loss. The two-interval rule reduces the **worst** combined error over the pair from 1.134% to 0.575%, but at +22.5° alone the one-interval result happens to be closer. Both vortices turn counterclockwise.

[Signed measurements](r306/controls.json) · [Tests and replay](r306/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What is the physical signal?

At this instant the [R305 ellipse](ELLIPTIC_TORQUE.md#the-physical-reference) has uniform density, constant pressure and zero divergence. It is isolated inside the square. Its signed vorticity integrates to zero because its outer band rotates locally in the opposite sense to its center. Squaring the vorticity counts both regions. In two dimensions the equations at this instant give

```text
Z = ½ ∫ ω² dA                                  [m²/s²]
∂t ω = −u · ∇ω + ν Δω
A = −∫ u · ∇(ω²/2) dA = 0                     [m²/s³]
D = ν ∫ ω Δω dA = −ν ∫ |∇ω|² dA < 0           [m²/s³].
```

The transport term A vanishes by the divergence theorem and zero boundary flux. Vorticity can still change at a fixed location as water passes through. Integration by parts gives D, with zero boundary term. Uniform pressure gives no acceleration. The divergence term in the viscous force is a gradient, so its curl vanishes. This is an instantaneous balance for the prescribed field. No assumption of steady elliptical motion is needed.

| Reference for the ellipse | Value |
|---|---:|
| Density ρ | 998.2071505 kg/m³ |
| Kinematic viscosity ν = μ/ρ | 1.00339508 × 10⁻⁶ m²/s |
| Enstrophy Z | 0.0286963550 m²/s² |
| Viscous change D | −0.00907411089 m²/s³ |
| D/Z | −0.316211271 s⁻¹ |

The magnitude of D/Z is 25.08 times the **Gaussian** scale 0.01260697 s⁻¹ used to put the [R305 torque](ELLIPTIC_TORQUE.md) in perspective. The percentages here use the actual dissipation of this ellipse. They describe rates at one instant. No elapsed time or accumulated change is implied.

## Signed errors at three spacings

Let Aₕ and Dₕ be the integrated advective and viscous changes of the sampled enstrophy Zₕ. The following entries are **percentages of |D|**. The transport column gives Aₕ, the viscous column gives Dₕ − D, and the combined column gives Aₕ + Dₕ − D, all divided by |D| and multiplied by 100. Positive errors indicate slower loss. The two rules share Zₕ and Dₕ. One interval uses [R301](FLUX_WORK.md), two use [R302](TWO_INTERVAL.md) with λ = −1/6.

| h (mm) | Tilt | Viscous error | Transport, one | Transport, two | Combined, one | Combined, two |
|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 0° | +1.70870 | 0 | 0 | +1.70870 | +1.70870 |
| 0.625 | +22.5° | +1.51358 | −2.95022 | +0.70932 | −1.43664 | +2.22290 |
| 0.625 | −22.5° | +1.51358 | +2.95022 | −0.70932 | +4.46381 | +0.80426 |
| 0.625 | 45° | +1.31826 | 0 | 0 | +1.31826 | +1.31826 |
| 0.3125 | 0° | +0.43063 | 0 | 0 | +0.43063 | +0.43063 |
| 0.3125 | +22.5° | +0.38106 | −0.75259 | +0.19399 | −0.37153 | +0.57504 |
| 0.3125 | −22.5° | +0.38106 | +0.75259 | −0.19399 | +1.13365 | +0.18707 |
| 0.3125 | 45° | +0.33147 | 0 | 0 | +0.33147 | +0.33147 |
| 0.15625 | 0° | +0.10788 | 0 | 0 | +0.10788 | +0.10788 |
| 0.15625 | +22.5° | +0.09543 | −0.18910 | +0.04957 | −0.09367 | +0.14500 |
| 0.15625 | −22.5° | +0.09543 | +0.18910 | −0.04957 | +0.28453 | +0.04587 |
| 0.15625 | 45° | +0.08299 | 0 | 0 | +0.08299 | +0.08299 |

For either tilt of 22.5°, halving h gives observed orders of 1.971 then 1.993 for the one-interval transport error and 1.870 then 1.969 for two intervals. The viscous error gives 1.990 then 1.997. Across all angles and both methods the combined error gives orders from 1.95 to 2.11 on the first halving and 1.98 to 2.03 on the second. The results are consistent with second-order convergence. Order here is log₂ of the ratio of consecutive absolute errors. The transport zeros at 0° and 45° follow from symmetry.

## How fast does the measured enstrophy change?

The initial bias is 100 (Zₕ/Z − 1). Every other column is a signed rate in s⁻¹ with **Zₕ in the denominator**. A zero denotes roundoff. The exact total is −0.3162113 s⁻¹.

| h (mm) | Tilt | Z bias (%) | Dₕ/Zₕ | Aₕ/Zₕ, one | Aₕ/Zₕ, two | Total/Zₕ, one | Total/Zₕ, two |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 0° | −0.84229 | −0.3134483 | 0 | 0 | −0.3134483 | −0.3134483 |
| 0.625 | +22.5° | −0.76560 | −0.3138278 | −0.0094009 | +0.0022603 | −0.3232287 | −0.3115676 |
| 0.625 | −22.5° | −0.76560 | −0.3138278 | +0.0094009 | −0.0022603 | −0.3044269 | −0.3160881 |
| 0.625 | 45° | −0.68888 | −0.3142073 | 0 | 0 | −0.3142073 | −0.3142073 |
| 0.3125 | 0° | −0.21146 | −0.3155167 | 0 | 0 | −0.3155167 | −0.3155167 |
| 0.3125 | +22.5° | −0.19211 | −0.3156126 | −0.0023844 | +0.0006146 | −0.3179970 | −0.3149981 |
| 0.3125 | −22.5° | −0.19211 | −0.3156126 | +0.0023844 | −0.0006146 | −0.3132283 | −0.3162272 |
| 0.3125 | 45° | −0.17276 | −0.3157085 | 0 | 0 | −0.3157085 | −0.3157085 |
| 0.15625 | 0° | −0.05292 | −0.3160374 | 0 | 0 | −0.3160374 | −0.3160374 |
| 0.15625 | +22.5° | −0.04807 | −0.3160614 | −0.0005982 | +0.0001568 | −0.3166597 | −0.3159046 |
| 0.15625 | −22.5° | −0.04807 | −0.3160614 | +0.0005982 | −0.0001568 | −0.3154632 | −0.3162182 |
| 0.15625 | 45° | −0.04322 | −0.3160855 | 0 | 0 | −0.3160855 | −0.3160855 |

At ±22.5° the initial Z bias shrinks by about four with each halving of h. It can hide a rate error. For example, at −22.5° on the original grid, two intervals give **0.18707% too little integrated loss**. Dividing by a Zₕ that is **0.19211% too small** makes the fractional decay look **0.00505% too fast**. This near cancellation changes with spacing.

## Deriving the physical reference

Use the same axes X,Y along the ellipse and semiaxes a = 24 mm, b = 16 mm as in R305. Set α = 1/a² and β = 1/b². The stream function is f(q) = −C max(1−q,0)⁸, with C = 0.000389117068 m²/s and q = αX² + βY². Velocity in those axes is (−ψ_Y, ψ_X), so

```text
ω = Δψ = 2(α+β) f′(q) + 4(α²X² + β²Y²) f″(q)
  = 16 C (1−q)⁶ [(α+β)(1−q) − 14(α²X² + β²Y²)]       for q < 1.
```

Outside the ellipse ω is zero. At the center ω = +35.12862417 s⁻¹. In unit disk coordinates ξ = X/a, η = Y/b write L = α ∂ξξ + β ∂ηη and let Δ₀ be the unit disk Laplacian. Integrating by parts gives 2Z = ab ∫ f L² f and −D/ν = −ab ∫ f L³ f in these coordinates. All boundary terms vanish because f and its first seven derivatives vanish at q = 1.

Rotating the axes of L inside either integral leaves it unchanged because f is radial on the disk. Average the operator over those rotations. On replacing the derivatives by components of a vector, the averaged polynomial of degree 2n is the vector length to power 2n times the angular average of (α cos²φ + β sin²φ)ⁿ. Hence the averaged operator is Mₙ Δ₀ⁿ, with

```text
M₂ = (3α² + 2αβ + 3β²)/8
M₃ = (5α³ + 3α²β + 3αβ² + 5β³)/16.
```

The radial Laplacian g = Δ₀ f = 32 C (1−q)⁶ (1−8q) has derivative g′ = 448 C (1−q)⁵ (4q−1). A full annulus has unit disk area π dq. Moving derivatives back onto both factors gives

```text
Z = ½ πab M₂ ∫₀¹ g² dq           =  πab C² (3584/195) M₂
D = −ν πab M₃ ∫₀¹ 4q (g′)² dq    = −ν πab C² (258048/143) M₃.
```

For an independent check the [calculation](../../physics_first/elliptic_enstrophy.py) differentiates f in physical Cartesian coordinates and integrates ω²/2, −ω **u**·∇ω, νωΔω and −ν|∇ω|² directly. Sixteen Gauss points in q and 32 equally spaced angles resolve these polynomials and angular harmonics. Both viscous integrals and Z agree with the closed forms within 1.12 × 10⁻¹⁵ relative. The integrated advection is below 3.48 × 10⁻¹⁸ m²/s³ in magnitude.

## Checks fixed before the grid comparison

1. Repeat [R305 and its prerequisites](r305/REPLAY.md) with their original limits. Use the same ±35 mm patch, three spacings, four angles, both weights, water, constant pressure and stream function differences for normal face means. Keep four empty input layers. Check the unused last column of u and last row of v before removal. Require empty margins on the rates, stress and corner fields. The outer square supplies no wall or flux.
2. Apply the [unfiltered finite curl](../../physics_first/disk_circulation.py) to the stored velocities and separately to the [transport acceleration](../../physics_first/flux_work.py) (ṁ − u ρ̇_face)/ρ and the R297 stress acceleration. The face density rate comes from the two adjacent mass equations. As in [R303](CIRCULAR_TRANSFER.md#how-much-circulation-do-the-samples-represent), the velocity means run across the loop edges. Their loop need not equal a true line integral. Denote the resulting curl by ωₕ. Compute Zₕ = h² Σ ωₕ²/2 and each change as h² Σ ωₕ curlₕ(acceleration).
3. Check the whole-patch sum of each curl times h² against zero. Curl annihilates the gradient term in the stress. The remainder gives the five-point Laplacian of ωₕ times ν. Summation by parts therefore requires Dₕ = −ν Σ [(δₓωₕ)² + (δᵧωₕ)²] with **undivided** nearest-neighbor differences. All exterior jumps vanish. Independently differentiate the scalar sum of squared loops in momentum and density coordinates by a complex step. Check transport, stress and their sum separately.
4. Reflect the ellipse and reverse the flow to keep positive spin. Vorticity and its viscous change are even under this combined operation at corresponding locations. The quadratic transport acceleration is unchanged by velocity reversal, and its curl changes sign under reflection. Thus Zₕ and Dₕ must agree at opposite tilts, while Aₕ must reverse. At 0° and 45° grid symmetry forces Aₕ to vanish.
5. Require positive Z and negative viscous change. Stop on a failed check. Require absolute residuals divided by the following scales below 10⁻¹³, including the independent continuum checks. Use exact Z and |D| for enstrophy and viscous change. Use ZΩ for advective and combined derivative checks, with Ω the center vorticity. Scale circulation by aW, its advective change by aWΩ and its viscous change by νΩ, with W the [R305 peak speed](ELLIPTIC_TORQUE.md#comparison-fixed-before-measurement). The grid biases relative to the continuum are measurements and have no fitted threshold.

## Decision

All 24 cases passed. The largest scaled grid residual was below 1.33 × 10⁻¹⁵. Net circulation stayed within 1.78 × 10⁻¹⁹ m²/s of zero. The viscous summation by parts and the three independent scalar derivatives agreed within 1.92 × 10⁻¹⁶ and 3.83 × 10⁻¹⁶ of their respective scales. The two-interval rule can create enstrophy through transport at +22.5° even as it [removes angular momentum](ELLIPTIC_TORQUE.md) there. The one-interval rule gives zero net torque and a larger false enstrophy change of the opposite sign.

**Stop for review.** Neither rule predicts net growth on this matrix. The integral can hide local errors of opposite sign. It cannot establish a shrinking core, resolve the [76 circular-vortex reversals](CIRCULAR_TRANSFER.md), or qualify an evolution. The [next check](../../SESSION_HANDOFF.md#next-task) asks whether an observer following the water would see false local strengthening in this ellipse.
