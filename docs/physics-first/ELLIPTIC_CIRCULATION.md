# Can a patch of water appear to spin up while it weakens?

**Scientific R307 · Request R324 · 18 December 2026.** Yes. At 0.3125 mm, one interval of momentum transfer gave **264 false increases and 130 false decreases** among 5,212 patches of water. Two intervals gave **28 false increases and 34 false decreases**. The [whole vortex lost enstrophy in every case](ELLIPTIC_ENSTROPHY.md). That global result concealed errors in both directions.

**Where diffusion was strong**, the one-interval rule got 100 of 4,168 signs wrong at this spacing. Two intervals got all 4,168 right, but still reversed 14 strong signals on the coarse grid. Here strong means at least half the magnitude of the fractional decay at the center. The comparison uses the exact flux through the edge of each patch at one instant.

![At positive tilt the grid mostly invents growth near the edge of the core. Negative tilt gives mostly false decay. Two intervals reduce both errors.](r307/signs.png)

[Patch measurements](r307/controls.json) · [Cell arrays and replay](r307/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Why a small error can reverse the sign

Take the square centered at (7.65625, −2.34375) mm in the axis-aligned ellipse. This is the largest absolute rate error with two intervals on the original grid. At this instant more vorticity flows out of this **fixed square** than flows in. The water occupying it should weaken at **−0.04346 s⁻¹**. To recover that small change we have to cancel a much larger transport term. All entries are rates per true initial circulation in s⁻¹.

| Calculation | Fixed transport | Outward flux | Remainder | Viscosity | Following water |
|---|---:|---:|---:|---:|---:|
| Exact | −14.09014 | +14.09014 | 0 | −0.04346 | **−0.04346** |
| One interval | −13.80345 | +14.09014 | +0.28669 | −0.04319 | **+0.24350** |
| Two intervals | −14.03563 | +14.09014 | +0.05451 | −0.04319 | **+0.01131** |

With two intervals the transport magnitude is low by just 0.39%. Its remainder exceeds the entire viscous loss. The viscous error is only +0.00027 s⁻¹. In fact, **viscosity alone gave every sign correctly at this spacing**. Dividing by the true initial circulation keeps the loop sampling error separate.

The worst one-interval error occurred at −22.5° near (5.78125, 1.71875) mm. The true rate was **+0.18065 s⁻¹**. A transport remainder of −0.30575 and a viscous contribution of +0.18033 gave **−0.12542 s⁻¹**. Two intervals reduced the remainder to −0.05096 and restored growth at +0.12937. At the mirrored location with +22.5° tilt the transport remainder changes sign while viscosity stays the same. That explains the different colors on the two rows of the map.

## Which signs changed?

Each spacing pools four orientations. The two rules see identical patches at any one spacing. A fraction counts errors as a share of all selected squares, including both physical growth and decay. No sign was unresolved. The last column gives the largest magnitude of the true rate among reversals.

| h (mm) | Intervals | Squares | False growth | False decay | Wrong | Wrong where strong | Largest reversed (s⁻¹) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 1 | 1,306 | 248 (18.99%) | 56 (4.29%) | 304 (23.28%) | 194 of 1,048 | 0.35640 |
| 0.625 | 2 | 1,306 | 44 (3.37%) | 20 (1.53%) | 64 (4.90%) | 14 of 1,048 | 0.15163 |
| 0.3125 | 1 | 5,212 | 264 (5.07%) | 130 (2.49%) | 394 (7.56%) | 100 of 4,168 | 0.19393 |
| 0.3125 | 2 | 5,212 | 28 (0.54%) | 34 (0.65%) | 62 (1.19%) | 0 of 4,168 | 0.04346 |
| 0.15625 | 1 | 20,842 | 202 (0.97%) | 182 (0.87%) | 384 (1.84%) | 0 of 16,734 | 0.06852 |
| 0.15625 | 2 | 20,842 | 22 (0.11%) | 28 (0.13%) | 50 (0.24%) | 0 of 16,734 | 0.00827 |

At the original spacing, moving to two intervals corrected 336 signs, left 58 wrong and introduced four new errors. Those four were two false decreases at +22.5° and two false increases at 45°. At ±22.5° the exact rate and measured viscous contribution agree across reflected patches separately, while the transport errors are opposite. Counts need not match across the two tilts.

| Tilt at 0.3125 mm | Squares | True growth | One interval, false growth / decay | Two intervals, false growth / decay |
|---:|---:|---:|---:|---:|
| 0° | 1,300 | 148 | 100 / 26 | 8 / 10 |
| +22.5° | 1,300 | 150 | 102 / 0 | 12 / 2 |
| −22.5° | 1,300 | 150 | 20 / 86 | 0 / 16 |
| 45° | 1,312 | 150 | 42 / 18 | 8 / 6 |

The pointwise central viscous rate is −0.17024752 s⁻¹, giving the strong threshold 0.08512376 s⁻¹. The remaining reversals can still be physically meaningful. At the original spacing, 18 of the 62 two-interval reversals had |d| ≥ 0.02 s⁻¹. At the finest spacing, none did. The strongest reversed signal there was +0.00827 s⁻¹ at −22.5°. The [earlier 0.02 s⁻¹ time-step criterion](DISK_MASS_BALANCE.md#the-matched-12-ns-comparison) belongs to a different test.

## Does refinement help?

The RMS loop bias is dimensionless, shown in percent. All other columns are error magnitudes in s⁻¹. Each square has equal weight. The transport error dominates the stress error with either rule. The largest error can occur where the predicted sign is correct.

| h (mm) | Intervals | RMS loop bias | RMS transport | RMS stress | RMS total | Max total |
|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 1 | 0.16207% | 0.269210 | 0.001429 | 0.269214 | 1.172310 |
| 0.625 | 2 | 0.16207% | 0.050366 | 0.001429 | 0.050386 | 0.234482 |
| 0.3125 | 1 | 0.03970% | 0.066995 | 0.000356 | 0.066996 | 0.306075 |
| 0.3125 | 2 | 0.03970% | 0.010854 | 0.000356 | 0.010860 | 0.054778 |
| 0.15625 | 1 | 0.01007% | 0.016624 | 0.000091 | 0.016624 | 0.077848 |
| 0.15625 | 2 | 0.01007% | 0.002585 | 0.000091 | 0.002587 | 0.013569 |

Successive halvings gave RMS orders 2.01 and 2.01 with one interval and 2.21 and 2.07 with two. Maximum errors gave orders 1.94 and 1.98 versus 2.10 and 2.01. This is consistent with second-order convergence over the core. Halving h changes the sampled locations and nearly quadruples the number of patches. Counts alone can obscure the improvement. For instance, the one-interval count changed from 394 to 384 while the fraction fell from 7.56% to 1.84%.

## A patch carried by the water

At one instant, mark the water inside a square S of side h. The [R305 isolated ellipse](ELLIPTIC_TORQUE.md) has uniform density, constant pressure and zero divergence. In two dimensions the vorticity equation at this instant is ∂ₜω = −∇·(ω **u**) + ν Δω. Let n be the outer normal and t = (−nᵧ, nₓ) the counterclockwise tangent. For the **fixed square**,

```text
Γ = ∫ₛ ω dA            = ∮ u·t ds                 [m²/s]
A = −∫ₛ u·∇ω dA        = −∮ ω u·n ds = −F         [m²/s²]
D = ν ∫ₛ Δω dA         = ν ∮ ∇ω·n ds              [m²/s²]
dΓfixed/dt = A + D.
```

In a short time dt, a boundary element of the **moving patch** sweeps out signed area (**u**·n) ds dt. Its contribution is +F dt. Thus dΓmoving/dt = A + D + F = D. Net area change is zero at this instant. The sign also describes the change in the patch's mean vorticity. A positive Γ can increase by diffusion if neighboring water supplies more vorticity than leaves. This test asks whether the sign is right.

The [one-interval rule](FLUX_WORK.md) and [two-interval rule](TWO_INTERVAL.md) use transport weights 0 and −1/6. The [R306 grid](ELLIPTIC_ENSTROPHY.md) gives Γₕ, Aₕ and Dₕ from h² times the unfiltered corner curls of velocity, momentum transport acceleration and viscous acceleration. The stored velocities average **across** each loop segment, which [biases the initial circulation](CIRCULAR_TRANSFER.md#how-much-circulation-do-the-samples-represent). Record Γₕ/Γ − 1 separately. The material diagnostic and its errors are

```text
physical rate       d = D / Γ
diagnosed rate      m = (Aₕ + F + Dₕ) / Γ
transport error    eA = (Aₕ + F) / Γ
stress error       eD = (Dₕ − D) / Γ
total error         e = m − d = eA + eD.
```

All five have units s⁻¹. Using the exact outward flux avoids a second error from approximating how the boundary moves. No square has been advanced or constrained to stay square. A numerical trajectory, compressible release and evolution remain untested.

## Independent integrations

In principal coordinates X,Y write α = a⁻², β = b⁻², T = α + β, q = αX² + βY², B = α²X² + β²Y² and G = α³X² + β³Y². Inside the support ψ = f(q) = −C(1−q)⁸, **u** = (−ψᵧ, ψₓ). Differentiating in the principal frame gives

```text
ω = Δψ = 2T f′ + 4B f″
−u·∇ω = 16 αβ (α−β) XY f′ f″
Δω = [4T² + 8(α²+β²)] f″ + (16TB + 32G) f‴ + 16B² f⁗.
```

At the center ν Δω/Ω = −14ν [T² + 2(α²+β²)]/T. For advection the terms containing ∇q vanish against **u**. For diffusion use ΔB = 2(α² + β²) and ∇B·∇q = 4G. Independently on each edge, form the rotated quadratic matrix M so q = **x**ᵀM**x**. Use ∇ψ = 8C(1−q)⁷ ∇q for the normal and tangential velocity. Evaluate ω = 16C(1−q)⁶ [T(1−q) − 14|M**x**|²] and differentiate this product along n for the diffusive flux. This boundary calculation supplies F directly.

## Checks fixed before measurement

- Retain all [R306 prerequisites](r306/REPLAY.md), both momentum rules, angles, spacings, water properties and margins. Keep the face density derivative in (ṁ − u ρ̇)/ρ. Each curl square lies between four adjacent pressure centers. Require q < 1 at all four vertices. Convexity then puts the whole square inside. Keep exactly those squares with Γ/h² ≥ 0.1 Ω, where Ω = 35.12862417 s⁻¹ is the center vorticity. Both integrations must select the same squares, shared by both rules.
- Use 15 × 15 Gauss–Legendre points for the area and 16 on each edge. The largest polynomial degrees are 28 inside and 29 on an edge, within the respective exactness limits of 29 and 31. For all interior squares require discrepancies in Γ, A + F and D below 2 × 10⁻¹¹ times h²Ω, h²Ω² and h²νΩ/b² respectively. Use area Γ and D as reference.
- Reflect y and reverse the velocity to keep both tilts counterclockwise. At corresponding patches Γ, Γₕ, D and Dₕ must agree, while A, F and Aₕ reverse. Check each term against the positive-tilt Γ, to 10⁻⁹ for loops and 10⁻⁷ s⁻¹ for rates. Independently resample ψ and repeat the grid calculation in extended precision with the same tolerances. Stop on a failed control.
- Treat either sign as unresolved if the corresponding rate has magnitude at most 10⁻⁶ s⁻¹. Count reversals only for resolved pairs. Define strong diffusion by |d| ≥ half the center point's |ν Δω(0)/Ω|. Also count reversals at |d| ≥ 0.02 s⁻¹ for [R303 context](CIRCULAR_TRANSFER.md), without treating it as a time integration test. Report the strongest physical signal reversed to avoid dependence on one cutoff. Compare RMS and maximum absolute errors over all selected squares on each grid. No fitted correction or sign target.

## Decision

All 24 comparisons passed the controls. The largest scaled area versus edge discrepancies were 6.49 × 10⁻¹⁵ or less for circulation, 3.87 × 10⁻¹⁵ for transport and 2.80 × 10⁻¹³ for diffusion. Reflection residuals were below 8.35 × 10⁻¹⁶ for loops and 1.24 × 10⁻¹¹ s⁻¹ for rates. Extended precision changed the loops by at most 6.28 × 10⁻¹² of Γ and the separate rates by less than 2.77 × 10⁻⁹ s⁻¹. The smallest physical and diagnosed rate magnitudes were 2.16 × 10⁻⁶ and 9.68 × 10⁻⁶ s⁻¹.

**Stop for review.** Two intervals improve the local sign and magnitude estimates, with residual false strengthening at every spacing. The [torque defect](ISOLATED_TORQUE.md), [76 circular-vortex sign errors](CIRCULAR_TRANSFER.md), stability and compressible energy balance remain open. The [next check](../../SESSION_HANDOFF.md#next-task) asks whether translating the vortex uniformly changes the inferred strengthening of the same patches.
