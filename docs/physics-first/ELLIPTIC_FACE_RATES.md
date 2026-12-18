# Would exact face rates give the correct change in circulation?

**Scientific R309 · Request R326 · 18 December 2026.** Even with exact changes in the stored velocities, the grid predicted **28 false increases and 35 false decreases** among 5,212 moving patches at 0.3125 mm. The grid averages velocity across each side of a patch. Physical circulation measures it along the side. Changing the direction of travel switched 94 signs with exact face rates. The true change following each patch is independent of travel.

At 0.3125 mm with two intervals, the error in measuring the effect of travel was **44 times** the error in evolving the face means, by root mean square (RMS). For one interval, evolution was the larger source by a factor of seven. Both calculations describe one instant in the same plane water vortex.

![Two diagonal neighbors should gain circulation. With positive travel, exact face rates restore growth in A and still give decay in B.](r309/patches.png)

[Signed measurements](r309/controls.json) · [Fields and replay](r309/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Why neighboring patches give different answers

In patch A, the [R308 marker](ELLIPTIC_TRANSLATION.md#how-travel-reverses-a-diagnosis), the reversal **disappears** with exact face rates. At +0.08 m/s, using the transverse averages consumes most of the true growth. The remaining error in the two-interval momentum and stress rates pushes the estimate below zero. In the diagonal neighbor B, measurement alone reverses the sign. B has the largest true rate magnitude among the patches both calculations misclassify at this spacing and speed.

| Patch | Travel (m/s) | True rate | Measurement error | Rate with exact faces | Evolution error | Two-interval rate |
|:---|---:|---:|---:|---:|---:|---:|
| A | −0.08 | +0.06509 | −0.00461 | +0.06047 | −0.01676 | +0.04372 |
| A | 0 | +0.06509 | −0.02781 | +0.03727 | −0.01694 | +0.02034 |
| A | +0.08 | +0.06509 | −0.05102 | +0.01407 | −0.01711 | −0.00304 |
| B | +0.08 | +0.04465 | −0.04865 | −0.00399 | −0.01673 | −0.02072 |

All rates and signed errors are in s⁻¹ per true initial circulation Γ. At A the change from zero to positive speed was −0.02338 s⁻¹. Measurement contributed −0.02320 and evolution −0.00018. Most of the **evolution** error at positive speed was already present at rest. This explains how the grid can be accurate about the *effect* of translation on the stored velocities yet get the sign wrong.

## How often do the errors cancel?

For each transport or stress term let P be its true fixed-square rate, S the loop of exact face rates and G the loop of numerical accelerations. The following differences are signed.

```text
measurement = (S − P)/Γ       evolution = (G − S)/Γ
total error = (G − P)/Γ      = measurement + evolution.
```

Sum both terms and add the same [exact outward flux](ELLIPTIC_CIRCULATION.md#a-patch-carried-by-the-water) before dividing by Γ for each material diagnosis. The true transport cancels the outward flux. The true rate is D/Γ from diffusion. For the effect of travel, subtract the zero-speed value of each contribution on that square. Evolution here means the instantaneous error in the face rates. No patch has been advanced in time.

At +0.08 m/s and 0.3125 mm, two intervals kept **58** of the 63 wrong signs from measurement, corrected **5** and introduced **15**, leaving **73**. At 45° near (4.21875, −1.09375) mm, the physical rate was +0.01394. Measurement reduced it to −0.00040. An evolution error of +0.00389 restored the positive sign. A correct sign can therefore hide substantial error.

On **314** of those 5,212 squares the two-interval total error was smaller in magnitude than either contribution. The greatest cancellation occurred at 45° near (5.15625, −0.78125) mm. Measurement contributed −0.02075 and evolution +0.01611, leaving −0.00465 against true growth of +0.29347. One interval had 140 such cancellations. Near (−2.34375, −6.71875) mm at 45°, +0.01978 and −0.01920 left just +0.00058.

## Sign counts

The columns headed by a method give all wrong signs, with wrong signs among strong signals in parentheses. Strong means |D/Γ| ≥ 0.08512376 s⁻¹ using the unrounded half-center threshold. Each moving row describes either speed separately. The opposite speed gives equal counts on the rotated squares.

| h (mm) | Travel (m/s) | Patches (strong) | Exact faces, false growth / decay | Exact faces | One interval | Two intervals |
|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 0 | 1,306 (1,048) | 28 / 14 | 42 (4) | 304 (194) | 64 (14) |
| 0.625 | ±0.08 | 1,306 (1,048) | 40 / 20 | 60 (7) | 379 (267) | 81 (23) |
| 0.3125 | 0 | 5,212 (4,168) | 16 / 24 | 40 (0) | 394 (100) | 62 (0) |
| 0.3125 | ±0.08 | 5,212 (4,168) | 28 / 35 | 63 (0) | 546 (190) | 73 (0) |
| 0.15625 | 0 | 20,842 (16,734) | 14 / 16 | 30 (0) | 384 (0) | 50 (0) |
| 0.15625 | ±0.08 | 20,842 (16,734) | 24 / 29 | 53 (0) | 523 (2) | 64 (0) |

All exact face signs were resolved. The only unresolved results were the [one fine two-interval square per nonzero speed](ELLIPTIC_TRANSLATION.md#which-patches-changed-sign). A magnitude at or below 10⁻⁶ s⁻¹ on either side excludes a pair from sign changes.

At 0.3125 mm, going from zero to positive speed introduced 35 errors with exact faces, corrected 12 and retained 28. Reversing travel directly changed 94 signs with exact faces and 106 with two intervals. **80 squares changed in both**. The symmetric counts at opposite speeds hide different diagnoses for individual patches.

## What refinement separates

Each entry gives **RMS / maximum magnitude** in s⁻¹, pooling all four angles with equal weight per square. The first two groups compare material rates with physical diffusion. The last group isolates the change from zero to +0.08 m/s. Norms of the separate contributions need not add to the total.

| Comparison | h (mm) | Measurement | Evolution, one interval | Evolution, two intervals | Total, two intervals |
|:---|---:|---:|---:|---:|---:|
| No travel | 0.625 | 0.033113 / 0.154167 | 0.237388 / 1.045106 | 0.018364 / 0.099097 | 0.050386 / 0.234482 |
| No travel | 0.3125 | 0.008147 / 0.040112 | 0.059171 / 0.273312 | 0.003191 / 0.018521 | 0.010860 / 0.054778 |
| No travel | 0.15625 | 0.002017 / 0.010220 | 0.014690 / 0.069551 | 0.000710 / 0.004253 | 0.002587 / 0.013569 |
| Moving | 0.625 | 0.046904 / 0.228842 | 0.330370 / 1.515197 | 0.018608 / 0.102868 | 0.061839 / 0.331277 |
| Moving | 0.3125 | 0.011585 / 0.059169 | 0.082651 / 0.401396 | 0.003196 / 0.019235 | 0.013730 / 0.077888 |
| Moving | 0.15625 | 0.002867 / 0.015037 | 0.020507 / 0.103677 | 0.000710 / 0.004306 | 0.003299 / 0.019288 |
| Change | 0.625 | 0.033219 / 0.177426 | 0.229763 / 1.168223 | 0.003003 / 0.017375 | 0.035851 / 0.193054 |
| Change | 0.3125 | 0.008237 / 0.043670 | 0.057705 / 0.288347 | 0.000189 / 0.001071 | 0.008400 / 0.044652 |
| Change | 0.15625 | 0.002038 / 0.011350 | 0.014309 / 0.075142 | 0.000012 / 0.000071 | 0.002048 / 0.011413 |

For the change due to travel alone, successive halvings gave RMS orders **2.01 and 2.02 for measurement**, 1.99 and 2.01 for one-interval evolution, and **3.99 and 4.01 for two-interval evolution**. The last two maximum orders were 4.02 and 3.92. This agrees with [R308's derivative prediction](ELLIPTIC_TRANSLATION.md#what-the-momentum-transfers-predict). The fourth-order result is specific to the change. Two-interval evolution for the full moving flow gave RMS orders 2.54 and 2.17.

Transport dominates. At 0.3125 mm in motion, transport RMS contributions were 0.011585 from measurement and 0.003186 from two-interval evolution. The corresponding viscous errors were 0.000112 and 0.000253. Across spacings the latter pair fell at approximately second order. Translation left the exact viscous loop unchanged and changed the numerical viscous contribution by less than 1.18 × 10⁻¹¹ s⁻¹. The [complete norms and counts](r309/controls.json) include both rules, both signs of U and all terms.


## Two ways to integrate one acceleration

Keep the [R307 ellipse and squares](ELLIPTIC_CIRCULATION.md#a-patch-carried-by-the-water) and [R308 speeds](ELLIPTIC_TRANSLATION.md#why-the-exact-rate-stays-the-same). At this instant density and pressure are uniform and velocity is divergence free. The pressure and dilatational terms vanish. Let J rotate a vector counterclockwise by 90°, eₓ point right, q = **x**ᵀM**x**, g = ∇q = H**x**, H = 2M and ψ = f(q) = −C(1−q)⁸ inside q < 1. M has principal values a⁻² and b⁻². For velocity **w** + U eₓ with **w** = f′ Jg, the Eulerian rates are

```text
a₀ = −(w·∇)w = −(f′)² JH Jg = (f′)² det(H) x
aᵁ = −U ∂ₓw  = −U J [ f″ gₓ g + f′ H eₓ ]
aν = ν Δw    = ν J [ f‴ |g|² g + f″ (tr(H) g + 2Hg) ].
```

Here x on the first line is the position vector. Along **w**, q is constant, and JH JH = −det(H) I. For viscosity differentiate Δψ = f″ |g|² + f′ tr(H). There is no derivative of the added constant. These are partial time derivatives at fixed points. A fixed face mean differentiates by averaging each rate over the same face.

At a square center z, let Mₓ and Mᵧ average along segments of length h centered at their argument. Let δₓ and δᵧ take the difference at ±h/2 divided by h. For any vector field **a**, the stored y component on the right is Mₓ aᵧ(z + h eₓ/2), whereas the true right edge uses Mᵧ aᵧ there. Both loops are counterclockwise.

```text
true loop     L(a) = h² [ δₓ Mᵧ aᵧ − δᵧ Mₓ aₓ ]
sampled loop  S(a) = h² [ δₓ Mₓ aᵧ − δᵧ Mᵧ aₓ ]
S(a) − L(a) = h⁴ (∂ₓ² − ∂ᵧ²)(∂ₓaᵧ + ∂ᵧaₓ)/24 + O(h⁶).
```

The expansion follows from Mₓ = 1 + h²∂ₓ²/24 + O(h⁴) and the analogous y formula. S uses four transverse segments radiating from the center out to distance h. Dividing by circulation Γ of order h² leaves a second-order error in general.

For any scalar p, S(J∇p) is the sum of p at the four axial neighbors minus four times its center value. Call this difference Kp. It gives independent checks S(**w**) = Kψ = Γₕ, S(aᵁ) = −U K(∂ₓψ) = −U ∂ₓΓₕ and S(aν) = ν Kω. The derivative moves the entire stencil at fixed h. It is distinct from the [grid derivative](ELLIPTIC_TRANSLATION.md#what-the-momentum-transfers-predict) of neighboring sampled loops.

## Checks fixed before measurement

1. Reproduce R308 and its prerequisites. Keep the exact selected indices, positive area Γ, exact outward flux F, both momentum transfers including the face density derivative, unchanged stress, four angles, three spacings and U = 0, ±0.08 m/s. Retain the [R307 sign resolution and strong threshold](ELLIPTIC_CIRCULATION.md#checks-fixed-before-measurement).
2. Require q < 1 at the four actual vertices **and** the four axial endpoints at distance h. Convexity covers every integration segment. Use 16 Gauss–Legendre nodes per segment for **w**, a₀, aᵁ and aν of degree at most 15, 29, 14 and 13. Repeat with 20 nodes and extended precision arithmetic for the integrands. Compare the four actual edge integrals with the corresponding independent area integrals. Require discrepancies below 2 × 10⁻¹¹ times h²Ω for Γ, h²Ω² for each transport term and h²νΩ/b² for diffusion.
3. Check the three K identities, wider precision and symmetry separately. A half-turn negates the translation increment alone. Reflecting y and reversing the base flow at opposite tilts negates the stationary advective loop alone at fixed U. Require agreement within 10⁻⁹ of Γ for circulation and 10⁻⁷ s⁻¹ after division by Γ for rates.
4. For each term split (grid − physical)/Γ into evolution (grid − sampled)/Γ and measurement (sampled − physical)/Γ. Check the sum on every square for transport, stress, the full material rate and their changes from zero speed against the same rate limit. Use the exact outward flux to compute material signs. Stop on a failed control. Orders, sign counts and cancellation are measurements.

## Checks and decision

All 12 geometries and 72 combinations of geometry, speed and rule passed. The largest endpoint q was 0.158 to three decimals. The scaled true-edge discrepancies were below 6.49 × 10⁻¹⁵ for circulation, 2.73 × 10⁻¹⁵ for stationary transport, 3.66 × 10⁻¹⁵ for translation and 2.55 × 10⁻¹³ for diffusion. The sampled loop agreed with the original grid to 6.28 × 10⁻¹² of Γ. Differentiating the stream samples agreed with the sampled translation to 1.41 × 10⁻¹⁰ s⁻¹. The wider integrands and symmetry checks differed by less than 5.15 × 10⁻¹⁴ of Γ for circulation and 6.84 × 10⁻¹³ s⁻¹ for rates. All signed sums including the changes from zero closed within 1.37 × 10⁻¹² s⁻¹.

**Stop for review.** Even perfect evolution of the face means leaves false changes under translation. For two intervals, the largest remaining source in that comparison is the way the loop measures circulation. The [next task](../../SESSION_HANDOFF.md#next-task) asks whether a more accurate measurement can preserve [exact cancellation of pressure around each loop](DISK_CIRCULATION.md#what-changed). No correction was applied. The [torque defect](ISOLATED_TORQUE.md), [circular sign errors](CIRCULAR_TRANSFER.md), stability, wall and compressible energy balance remain open.
