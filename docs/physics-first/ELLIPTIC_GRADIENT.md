# What does better circulation cost in a moving water vortex?

**Scientific R316 · Request R336 · 18 December 2026.**

**Keep the fixed correction for a local transfer design.** At 0.3125 mm and +0.08 m/s, it reduced wrong signs of circulation change from **22 to 10 among 5,212 patches** with the reconstructed loop. All 4,168 strong signals kept the right sign. The RMS error in the full acceleration fell 6%, while the largest error rose 13%. Three of 10,778 face components pointed the wrong way. The correction also removed the [spurious torque of the two-interval rule](ELLIPTIC_TORQUE.md).

![Wrong signs fall from 25 to 22 on the coarse grid, 22 to 10 on the middle grid and 14 to 3 on the fine grid. The vertical force error on the middle grid closely follows the predicted gradient.](r316/comparison.png)

This is a calculation at one instant in water at uniform initial pressure and density. We know the exact flux of vorticity out of each square. Adding it to the rate on a fixed square tells us how circulation would change following the water. No square was advanced. The local momentum and energy transfers needed for a solver remain open.

[Plan](r316/PLAN.md) · [Signed fields](r316/errors.npz) · [Measurements](r316/controls.json) · [Checks and replay](r316/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Which patches change sign?

Use the [R311 squares and two circulation measurements](ELLIPTIC_RECONSTRUCTION.md#checks-fixed-before-measurement). The original loop uses the stored velocity mean across each face directly. Reconstruction estimates the mean along each side. Keep the pressure contribution separate. It vanishes here. Compare [exact transverse rates](ELLIPTIC_FACE_RATES.md#two-ways-to-integrate-one-acceleration), one interval of momentum transfer (R301), two intervals (R302), and **R301 plus Q/h** using the unchanged [90 products per component](r315/witness.json).

Each entry gives wrong signs with the **original → reconstructed** loop. A moving row describes one direction of travel. Reversing the speed gives equal counts on rotated patches. The last column compares reconstructed R302 with the reconstructed correction, in that order.

| h (mm) | Speed (m/s) | Patches | Exact faces | R301 | R302 | Corrected | Fixed / new / retained |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 0 | 1,306 | 42 → 0 | 304 → 288 | 64 → 26 | 66 → 20 | 12 / 6 / 14 |
| 0.625 | ±0.08 | 1,306 | 60 → 0 | 379 → 359 | 81 → 25 | 89 → 22 | 9 / 6 / 16 |
| 0.3125 | 0 | 5,212 | 40 → 0 | 394 → 350 | 62 → 20 | 46 → 10 | 14 / 4 / 6 |
| 0.3125 | ±0.08 | 5,212 | 63 → 0 | 546 → 491 | 73 → 22 | 67 → 10 | 15 / 3 / 7 |
| 0.15625 | 0 | 20,842 | 30 → 0 | 384 → 344 | 50 → 14 | 32 → 4 | 12 / 2 / 2 |
| 0.15625 | ±0.08 | 20,842 | 53 → 1 | 523 → 461 | 64 → 14 | 55 → 3 | 12 / 1 / 2 |

**Strong signals.** The unrounded half-center magnitude is about 0.08512376 s⁻¹. With reconstruction the correction and R302 preserved all 1,048, 4,168 and 16,734 strong signs per speed. On the coarse moving grid the original loop with the correction missed **21 strong signs** and had eight more total errors than R302. Its strongest reversal at −22.5° was already present with exact faces. True growth of +0.151627 s⁻¹ appeared as −0.076782 s⁻¹ before any grid force error.

**Weak signals.** With reconstruction the middle moving grid gave four false increases and six false decreases. Every corrected result was resolved on both loops. A magnitude at or below 10⁻⁶ s⁻¹ on either side excludes that pair from sign comparisons. On the fine grid, exact faces with reconstruction left two unresolved at rest and one at each nonzero speed. The original R302 loop left one unresolved per moving direction. The counts above exclude unresolved results from errors.

## Why the strongest reversals remain

Divide by the true initial circulation Γ. The physical rate d = D/Γ is due to diffusion. Write M for the error with exact face rates, T for the change due to numerical transport and S for the change due to numerical stress. Each diagnosis below is d + M + T + S in s⁻¹. The table selects the largest |d| among reconstructed reversals at +0.08 m/s on each grid.

| h (mm) | Tilt | Center (mm) | d | M | T | S | Result |
|---:|---:|:---|---:|---:|---:|---:|---:|
| 0.625 | 0° | (−7.8125, 2.1875) | −0.0607614 | +0.0034269 | +0.0571242 | +0.0008604 | +0.0006501 |
| 0.3125 | −22.5° | (6.40625, 0.78125) | +0.0027125 | −0.0001540 | −0.0029963 | +0.0000412 | −0.0003966 |
| 0.15625 | 45° | (−0.078125, −5.078125) | +0.00000216 | −0.00000319 | −0.00003763 | −0.00002456 | −0.00006321 |

On the coarse patch the grid still gives decay of −0.0002102 s⁻¹ with exact stress. Stress error then tips it into growth. At the middle spacing, adding T alone to the exact-face result already reverses all ten missed signs. Stress restores one other sign. On the fine grid stress alone added to the exact-face result gives four wrong signs including all three final errors. At the marked fine patch even the exact-face measurement just crosses the negative sign cutoff.

The next table gives **RMS / maximum absolute error** in s⁻¹ for the reconstructed loop, pooling the four tilts with equal weight per square. T is the curl of the transport acceleration error integrated around the square and divided by Γ. Full error includes M and S.

| h (mm) | Speed (m/s) | Corrected T | Stress S | Full R302 | Full corrected |
|---:|---:|---:|---:|---:|---:|
| 0.625 | 0 | .016553 / .062750 | .001012 / .003321 | .019313 / .103120 | .017173 / .066254 |
| 0.625 | +0.08 | .016824 / .066527 | .001012 / .003321 | .019591 / .107931 | .017485 / .071066 |
| 0.3125 | 0 | .001022 / .004077 | .000253 / .001095 | .003236 / .018767 | .001088 / .004584 |
| 0.3125 | +0.08 | .001040 / .004333 | .000253 / .001095 | .003243 / .019430 | .001108 / .004907 |
| 0.15625 | 0 | .0000640 / .000258 | .0000645 / .000332 | .000713 / .004258 | .0000925 / .000426 |
| 0.15625 | +0.08 | .0000651 / .000274 | .0000645 / .000332 | .000713 / .004314 | .0000934 / .000432 |

In motion, T fell at RMS orders 4.02 and 4.00. The stress error fell at orders 2.00 and 1.97, reaching almost the same RMS on the fine grid. Full error orders fell from 3.98 to 3.57. With the original loop, the corrected moving RMS full errors were 0.059512, 0.012324 and 0.002913 s⁻¹. Measurement alone contributes 0.011585 s⁻¹ at the middle spacing.

## The cost in local force

Use each distinct face bordering a selected square exactly once. At +0.08 m/s the first three error columns give full acceleration against the exact transverse mean, including stress. The last two give the signed prediction P for **transport** and the actual transport error minus P. All entries are RMS / maximum magnitude in m/s².

| h (mm) | Faces | R301 | R302 | Corrected | P | Remainder |
|---:|---:|---:|---:|---:|---:|---:|
| 0.625 | 2,790 | .005827 / .018734 | .002516 / .005005 | .002357 / .005507 | .002339 / .005614 | .000135 / .000367 |
| 0.3125 | 10,778 | .001485 / .004730 | .000633 / .001248 | .000595 / .001411 | .000594 / .001419 | .00000869 / .0000236 |
| 0.15625 | 42,398 | .000374 / .001185 | .000159 / .000311 | .000150 / .000355 | .000150 / .000355 | .000000547 / .00000148 |

On the middle grid the transport RMS error alone is 0.00059490 m/s² and stress contributes 0.00000643 m/s² RMS. The full error falls at orders 1.99 and 1.99. The remainder after accounting for the gradient falls at orders 3.96 and 3.99.

**Largest force error.** In the untilted vortex at (0, −2.8125) mm on the coarse grid the true vertical acceleration is −1.169335 m/s². The gradient predicts an error of +0.005550. The remainder is −0.000044 and stress is negligible. The resulting acceleration is still downward. On the middle grid the peak is +0.001411 m/s² at (0, −2.34375) mm. The vertical gradient is largest near the short axis because q changes faster there.

**Can the force reverse?** In a supplementary check after the planned comparison, count signs of the full component stored at each face. Exclude magnitudes at or below the existing 10⁻⁹ m/s² precision bound on either side. All were resolved. In motion the correction reverses 3, 3 and 2 components on successive grids, compared with 3, 3 and 3 for R302. At rest it reverses 0, 0 and 2. These are scalar components on staggered faces. A reversal need not reverse a collocated vector.

At −22.5° and (−1.40625, 0) mm on the middle grid, the exact horizontal transport and stress contributions of +0.0009503 and −0.0015470 m/s² leave −0.0005967. The predicted gradient is +0.0006390. The actual transport error is +0.0006487 and stress adds +0.0000023, giving **+0.0000543 m/s²**. The [R315 warning](GRADIENT_MOMENTUM.md#a-force-error-that-every-solution-must-have) matters even on this smooth water field.

## Two predictions checked before measuring water

**Acceleration.** Write the base velocity as (−ψᵧ, ψₓ), with ψ = f(q) = −C(1−q)⁸ in the ellipse. Let H be the constant Hessian of q and g = Hx. A uniform velocity has zero spatial derivative. The determinant of the velocity gradient equals the Hessian determinant of ψ. Expanding the determinant of f′H + f″ggᵀ and using gᵀH⁻¹g = 2q gives

```text
det ∇U = det(H) f′ (f′ + 2q f″) = (8C)² det(H) (1−q)¹³ (1−15q)
Pᵢ     = (h²/6) (8C)² det(H) (1−q)¹² (210q−28) gᵢ .
```

Evaluate Pᵢ at the face center with the sign **grid minus exact**. The correction leaves this error in the acceleration. Around a loop the leading gradient integrates to zero. The numerical loop adds its own sampling error.

**Translation.** Add U to each horizontal velocity. For any product ab in Q each horizontal slot contributes U times the other factor. Products with two horizontal slots also contribute U², whose coefficients sum to zero. Expand each remaining velocity in corner values of ψ/h with u = −Δᵧ⁻ψ/h and v = Δₓ⁻ψ/h, where Δ⁻ is an undivided backward difference. For example in Qₓ the v differences across y enter with weights +1/12 at x offsets ±h/2 and −1/12 at ±3h/2. Their negatives equal horizontal u differences by zero discrete divergence. Collecting all terms gives the same response on either component W, with subscripts in horizontal spacings.

```text
ΔQ       = U (W₂ − 2W₁ + 2W₋₁ − W₋₂)/12
Δa₃₀₁    = −U (W₁ − W₋₁)/(2h)
Δa_grid  = Δa₃₀₁ + ΔQ/h = U (W₂ − 8W₁ + 8W₋₁ − W₋₂)/(12h).
```

The [exact coefficient check](../../physics_first/elliptic_gradient.py) matches all stream entries on both lattices. This is precisely the [R302 change](ELLIPTIC_TRANSLATION.md#what-the-momentum-transfers-predict) on these solenoidal data. Consequently the two rules have the **same sensitivity to travel** even when their signs differ. At the middle spacing, adding +0.08 m/s changed the face transport error by 0.000002284 m/s² RMS and the reconstructed material rate by 0.0002068 s⁻¹ RMS. Reversing travel changed eight reconstructed signs with R302 and four with the correction. Different stationary errors put different patches close to zero. On the coarse and fine grids the corresponding counts were six versus eight and zero versus two.

## Checks and decision

- The [two waves](r316/PLAN.md#predictions-to-verify-first) independently gave a determinant proportional to the squared cross product of the two wave vectors times the product of the cosines. The signed force remainder had orders above 3.96 on both components at all speeds. The largest translation discrepancy was below 1.44 × 10⁻¹³ in dimensionless acceleration. All three uniform backgrounds gave zero force.
- All 12 geometries had at least 42 clear layers. Maximum q in the five-spacing boxes stayed below 0.318. Both loops recovered the archived baselines. In the wider calculation, acceleration changed by at most 2.10 × 10⁻¹² m/s² and rates by less than 6.24 × 10⁻⁹ s⁻¹. All sign classes for the full rates agreed. Half-turn and reflected-tilt discrepancies stayed below 1.14 × 10⁻¹³ m/s² and 1.59 × 10⁻¹⁰ s⁻¹. Signed budgets closed within 1.37 × 10⁻¹² s⁻¹.
- For the **complete stationary fields**, the largest absolute net force component, torque at either origin and inviscid kinetic power per depth were below 1.14 × 10⁻¹⁷ N/m, 2.67 × 10⁻¹⁹ N and 5.15 × 10⁻²⁰ W/m. These are roundoff residuals. The [exact global identities](GRADIENT_MOMENTUM.md#independent-checks) apply to inviscid transport. With stress included, kinetic power matched the negative sum of squared discrete curl and 4/3 times squared divergence, weighted by viscosity and area. At +22.5° and 0.3125 mm the loss was 57.37 µW/m. The largest scaled balance discrepancy was below 1.24 × 10⁻¹⁶.

The torque balance and improved reconstructed rates justify checking whether the fixed terms can be written as local exchanges of momentum and kinetic energy. Keep the peak acceleration and the component reversals visible in future comparisons. There is no demonstrated force tolerance for a solver here. Stop at this static comparison. [R317](LOCAL_TRANSFER.md) subsequently verified the local transfers at uniform density. [Cell energy accounting](../../SESSION_HANDOFF.md#next-task), variable-density pressure, computed boundary transport and stability remain open.
