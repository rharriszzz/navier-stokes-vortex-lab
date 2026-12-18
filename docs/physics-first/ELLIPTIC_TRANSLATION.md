# Does uniform travel change which patches appear to strengthen?

**Scientific R308 · Request R325 · 18 December 2026.** Yes. Reversing the travel direction changed the predicted sign of circulation change on **106 of 5,212 patches** with two intervals of momentum transfer at 0.3125 mm. Either direction gave 73 wrong signs. The same water should strengthen or weaken at the same rate in all three frames.

The stronger signals were more reliable. Two intervals got all 4,168 strong signs right at this spacing, at zero and both nonzero speeds. One interval reversed 190 strong signals under translation and 100 without it. This is an instantaneous test on a smooth water vortex with an exact moving-boundary flux.

![The same water patch should gain circulation at 0.06509 per second. The two-interval estimate falls from positive to negative as travel changes from left to right.](r308/translation.png)

[Signed measurements](r308/controls.json) · [Patch data and replay](r308/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## How travel reverses a diagnosis

In the −22.5° ellipse, mark the square centered at (6.71875, 0.78125) mm. Diffusion supplies vorticity faster than it leaves. The true fractional growth is **+0.06509 s⁻¹**. Without translation the two-interval rule already underestimates growth, giving +0.02034 s⁻¹. Adding +0.08 m/s increases the grid's fixed transport rate by +88.35829 s⁻¹ and changes the exact outward flux by −88.38167 s⁻¹. The small difference **−0.02338 s⁻¹** turns the predicted growth into decay, −0.00304 s⁻¹. At −0.08 m/s the difference reverses and the prediction is +0.04372 s⁻¹. The grid's viscous contribution is +0.06522 s⁻¹ in all three cases.

That square had the largest translation effect among newly wrong two-interval signs at this spacing. The largest effect overall occurred at 45°, near (−3.90625, 2.34375) mm. For +0.08 m/s the grid transport increment of −141.14996 s⁻¹ and flux increment of +141.19461 s⁻¹ raised the estimate from +0.36230 to +0.40696 s⁻¹. The leading prediction was +0.04372 s⁻¹ against an observed **+0.04465 s⁻¹** change. Here the true +0.34505 s⁻¹ sign survived.

## Which patches changed sign?

Each row pools four orientations at **one** speed. The two speeds have the same counts by half-turn symmetry. New, corrected and retained compare each speed with zero on identical squares. The last column directly compares opposite speeds and counts resolved disagreements. No patch is double-counted within a column.

| h (mm) | Intervals | Squares | Wrong at zero | New | Corrected | Retained | Wrong moving | Opposite speeds disagree |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 1 | 1,306 | 304 | 161 | 86 | 218 | 379 | 494 |
| 0.625 | 2 | 1,306 | 64 | 34 | 17 | 47 | 81 | 102 |
| 0.3125 | 1 | 5,212 | 394 | 264 | 112 | 282 | 546 | 752 |
| 0.3125 | 2 | 5,212 | 62 | 32 | 21 | 41 | 73 | 106 |
| 0.15625 | 1 | 20,842 | 384 | 253 | 114 | 270 | 523 | 734 |
| 0.15625 | 2 | 20,842 | 50 | 30 | 16 | 34 | 64 | 92 |

| h (mm) | Intervals | False growth | False decay | Wrong (%) | Wrong where strong | Largest reversed magnitude (s⁻¹) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 1 | 316 | 63 | 29.02 | 267 of 1,048 | 0.35640 |
| 0.625 | 2 | 56 | 25 | 6.20 | 23 of 1,048 | 0.15968 |
| 0.3125 | 1 | 375 | 171 | 10.48 | 190 of 4,168 | 0.34505 |
| 0.3125 | 2 | 34 | 39 | 1.40 | 0 of 4,168 | 0.06509 |
| 0.15625 | 1 | 288 | 235 | 2.51 | 2 of 16,734 | 0.10096 |
| 0.15625 | 2 | 31 | 33 | 0.31 | 0 of 16,734 | 0.01232 |

The fine two-interval grid had **one unresolved sign at each speed**. At +0.08 m/s in the +22.5° ellipse, (−0.234375, −4.140625) mm gave −2.86 × 10⁻⁷ s⁻¹ against a physical +0.00203 s⁻¹. At −0.08 m/s its opposite square was unresolved. Both are below the grid sign resolution. Fractions use all selected squares. Every other comparison was resolved. On the coarse grid two intervals introduced 12 strong reversals, corrected three and retained 11. On the fine grid both strong reversals with one interval were new.

## What refinement removes

The change column isolates travel by subtracting the diagnosed rate at zero from the diagnosed rate in motion on each square. The total error compares the moving diagnosis with physical diffusion. The remainder subtracts the [signed leading prediction](#two-sources-of-error) from the change. All entries are in s⁻¹, with equal weight per square.

| h (mm) | Intervals | RMS error at zero | RMS change | Max change magnitude | RMS total error | Max total error | RMS remainder |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 1 | 0.269214 | 0.260585 | 1.334777 | 0.374674 | 1.730069 | 0.002103 |
| 0.625 | 2 | 0.050386 | 0.035851 | 0.193054 | 0.061839 | 0.331277 | 0.002871 |
| 0.3125 | 1 | 0.066996 | 0.065289 | 0.329879 | 0.093547 | 0.457572 | 0.000131 |
| 0.3125 | 2 | 0.010860 | 0.008400 | 0.044652 | 0.013730 | 0.077888 | 0.000181 |
| 0.15625 | 1 | 0.016624 | 0.016186 | 0.085731 | 0.023203 | 0.118423 | 0.000008 |
| 0.15625 | 2 | 0.002587 | 0.002048 | 0.011413 | 0.003299 | 0.019288 | 0.000011 |

With one interval the RMS change fell at orders 2.00 and 2.01. Two intervals gave 2.09 and 2.04. The maximum change fell at orders 2.02 and 1.94 versus 2.11 and 1.97. The RMS remainders fell at orders 3.99–4.01 across both rules. At 0.3125 mm, two intervals cut the RMS effect of translation by a factor of 7.77. The residual second-order error is consistent with using face means across the segments of the circulation loop.


## Why the exact rate stays the same

Use the [R307 squares](ELLIPTIC_CIRCULATION.md#a-patch-carried-by-the-water) at a single instant. Add (U, 0) everywhere, including outside the ellipse. The [R290 ring](RING_EVOLUTION.md#what-moved-stretched-and-spread) traveled 1.631 mm in 20 ms at its vorticity ridge. That gives a rounded speed scale of 0.08 m/s for this frame test. A ridge need not follow a fluid particle. This test uses a plane ellipse with no vortex stretching.

The translation leaves vorticity ω, true circulation Γ and viscous contribution D unchanged. It changes the fixed-square advective rate A and outward flux F by

```text
ΔA = −U ∫ₛ ∂ₓω dA
ΔF = +U ∫ [ω(right, y) − ω(left, y)] dy.
```

These cancel by integration along x. Both the original and added terms cancel separately. The water in the square still has fractional rate d = D/Γ. For the area calculation write ψ = f(q), with the [R307 principal coordinates](ELLIPTIC_CIRCULATION.md#independent-integrations). Then ∂ₓω = (2T f″ + 4B f‴) qₓ + 4 f″ Bₓ. Evaluate ΔF independently from the two vertical edges in grid coordinates.

## What the momentum transfers predict

Each link transports the mean of its endpoint velocities. Adding U to the transported x component adds U times its dual mass flux to the momentum flux. Its divergence cancels the corresponding U times the face density rate in the acceleration. This step works even for a divergent perturbation. Adding U to the transporting velocity also adds ρU to each x cut. In the [two-interval construction](TWO_INTERVAL.md#what-crosses-each-interface) the long links each gain λρU and the short ones gain (1−2λ)ρU. The product of the two constant increments has zero divergence.

For either velocity component w, subtract incoming from outgoing links. The center values cancel. With δₖw = [w(x+kh) − w(x−kh)]/(2kh),

```text
Δa = −U Lλ w                  Lλ = (1−2λ) δ₁ + 2λ δ₂
Lλ = ∂ₓ + (1/6 + λ) h² ∂ₓ³ + O(h⁴).
```

The unfiltered interior curl commutes with this difference. Thus the **exact discrete prediction** for the change in fixed transport is −U Lλ Γₕ, applied to the initial measured loops. With Γₕ sampled on the grid and Γ integrated over the square, the change in the R307 material diagnostic is

```text
Δm = m(U) − m(0) = (−U Lλ Γₕ + ΔF)/Γ.
```

This is odd in U. The baseline error stays in m(0). A half-turn of the ellipse interchanges U and −U, so equal counts at opposite speeds can hide changes on individual squares.

## Two sources of error

The face means come from stream function differences. Taking the loop gives the five-point Laplacian of ψ times h². Taylor expansion at the center of the square gives

```text
Γₕ/h² = ω + h² (ψₓₓₓₓ + ψᵧᵧᵧᵧ)/12 + O(h⁴)
Γ /h² = ω + h² Δω/24 + O(h⁴)
(Γₕ − Γ)/h² = h² Bₗ + O(h⁴),     Bₗ = (∂ₓ² − ∂ᵧ²)² ψ / 24.
```

Since ΔF = U ∂ₓΓ, the **leading prediction** on a positive core square is

```text
Δm = −U h⁴ [ (1/6 + λ) ∂ₓ³ω + ∂ₓBₗ ] / Γ + O(h⁴).
```

Γ scales as h². At λ = 0 both terms contribute at second order. At λ = −1/6 only the loop term survives at that order. Evaluate the derivatives analytically, without fitting to grid data. The remainder after the signed leading prediction should fall as h⁴ for both rules.

## Checks set before the translated comparison

1. Reproduce [R307](r307/REPLAY.md) including its prerequisites at U = 0. Keep its water properties, constant pressure, four angles, three spacings, core indices, face averages, weights and positive area Γ. Keep its sign resolution of 10⁻⁶ s⁻¹ and strong threshold |d| ≥ 0.08512376 s⁻¹ using the unrounded half-center value.
2. Use 15 × 15 Gauss points for ∂ₓω (degree ≤13) and 16 along each vertical edge for ω (degree ≤14). Require |ΔA + ΔF| below 2 × 10⁻¹¹ h²Ω², separately from the R307 balance. Check the combined balance on the same scale. Never infer ΔF by negating ΔA.
3. Require four empty face layers on the perturbation, interior stencils on every sampled square, and exact zero mass and momentum rates, acceleration, stress and loop circulation on the uniform background. Transport uses full velocities and the face density rate. Use a constant exterior for the stress calculation. Check the mass and face density rates against 10⁻¹³ ρ(V + |U|)/h, with V the R305 peak speed. Check the change in viscous acceleration against 10⁻¹³ ν(V + |U|)/h² over the full finite grid.
4. Retain the R307 limits of 10⁻⁹ for circulation differences divided by Γ and 10⁻⁷ s⁻¹ for rate differences per Γ. Check unchanged loop and stress, the discrete transport prediction, extended precision, opposite increments on the same squares and half-turn symmetry. Stop on a failed control. Sign errors and observed orders are measurements. No coefficient adjustment or time step.

## Checks and decision

The prerequisite comparison reproduced the zero-speed results. All 24 pairs of opposite speeds passed the controls. The largest scaled discrepancy was below 7.48 × 10⁻¹⁵ for ΔA + ΔF and 7.92 × 10⁻¹⁵ for the combined balance. Scaled density rates and stress acceleration changes stayed below 3.76 × 10⁻¹⁶ and 9.13 × 10⁻¹⁶. Relative to Γ, the largest loop change was below 5.0 × 10⁻¹⁴. The stress rate changed by less than 1.18 × 10⁻¹¹ s⁻¹. The discrete prediction agreed to 1.71 × 10⁻¹⁰ s⁻¹, the speed reversal and rotation checks to 1.75 × 10⁻¹⁰ s⁻¹. Extended precision changed the loops by less than 6.30 × 10⁻¹² of Γ and the separate rates by less than 5.89 × 10⁻⁹ s⁻¹.

**Stop for review.** The two-interval rule is more accurate here, but the circulation diagnosis depends on the frame. The leading term points to a mismatch between a loop of stored face means and the physical circulation. The [next task](../../SESSION_HANDOFF.md#next-task) separates the error in evolving those face means from the error in reading them as a circulation. The [torque defect](ISOLATED_TORQUE.md), [circular sign errors](CIRCULAR_TRANSFER.md), stability, wall treatment and compressible energy balance remain open. No water patch was advanced.
