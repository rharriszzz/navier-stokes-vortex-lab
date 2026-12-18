# Does reconstructing the circulation help in a moving water vortex?

**Scientific R311 · Request R330 · 18 December 2026.**

**Retain the reconstructed loop as a diagnostic.** At 0.3125 mm, it recovered the correct sign of circulation change on **all 5,212 moving water patches** when given exact rates of change of the stored velocities. The original loop missed 63. With numerical momentum transfer over two intervals, reconstruction reduced the errors **from 73 to 22**. Reversing travel changed eight signs, down from 106. All 4,168 strong signals kept the correct sign.

This tests one instant in a plane vortex at uniform density and pressure. The velocity stored on a face is an average **across** a side of the circulation loop. Physical circulation needs the velocity **along** that side. [R310](PRESSURE_CIRCULATION.md#what-a-face-value-means) uses nearby faces to estimate the missing average. The separate pressure force vanishes here. The comparison leaves the momentum, pressure and viscous forces unchanged.

![Both neighboring patches A and B recover growth. On patch C the reconstructed loop measures growth accurately with exact rates, but numerical momentum transfer turns it into decay.](r311/patches.png)

[Signed measurements](r311/controls.json) · [Fields and reproduction](r311/REPLAY.md) · [Prediction](#prediction-before-the-comparison) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Two recovered signs and a new error

Use the [R309 split](ELLIPTIC_FACE_RATES.md#how-often-do-the-errors-cancel). Take the fixed-square circulation rate, add the **exact outward vorticity flux** to follow the water, then divide by the true initial circulation Γ. Physically, transport cancels the flux. The true fractional change is the diffusion rate D/Γ. The error remaining with exact face rates measures the effect of the loop. Replacing those rates with numerical accelerations adds the evolution error. No water patch was advanced.

The table gives signed rates in s⁻¹ at +0.08 m/s. Add the last two signed errors to the reconstructed exact-face rate to obtain the two-interval result.

| Patch | True rate | Original with exact faces | Reconstructed with exact faces | Transport error added | Stress error added | Result |
|:---|---:|---:|---:|---:|---:|---:|
| A | +0.065086 | +0.014070 | +0.064883 | −0.017159 | −0.000026 | +0.047697 |
| B | +0.044654 | −0.003994 | +0.044457 | −0.016845 | +0.000053 | +0.027664 |
| C | +0.004752 | +0.015075 | +0.004785 | −0.004998 | −0.000113 | −0.000327 |

- **A and B** are the [diagonal neighbors](ELLIPTIC_FACE_RATES.md#why-neighboring-patches-give-different-answers) at (6.71875, 0.78125) and (7.03125, 0.46875) mm, tilt −22.5°. With exact faces, the original loop consumed most of A's growth and already showed decay at B. Both measurement errors shrink below 0.000204 s⁻¹. The transport errors are still large, but both patches have enough growth left to keep their signs.
- **C** at (−2.03125, −6.40625) mm, tilt 45°, has the largest true rate magnitude among the 22 wrong signs. It is one of six new errors. The original measurement added +0.010323 s⁻¹. That masked a negative evolution error and left a positive +0.009916 s⁻¹. Reconstruction cuts the measurement bias to +0.000032 s⁻¹. The transport error now exceeds the true growth. At rest the reconstructed grid rate was already −0.000078 s⁻¹. Reversing travel gives +0.000171 s⁻¹.
- The strongest error **shared by both loops** here is at (6.40625, 2.96875) mm, tilt 0°. The physical +0.004153 becomes +0.004007 with exact faces. Transport and stress add −0.010526 and −0.000130, leaving −0.006648 s⁻¹.

In all 22 reversals, the absolute evolution error from transport exceeded that from stress. Adding just the transport error to the reconstructed exact-face rate already reversed **20** of them. The other two needed both contributions. In one, +0.001968 fell to +0.000190 after transport, then to −0.000024 s⁻¹ after stress. Stress alone reversed none of the 22. These sums use the [saved terms](r311/REPLAY.md#recover-a-patch).

## Which signs changed

Entries show wrong signs with the original and reconstructed loops. Parentheses count strong reversals among the reconstructed results. Both directions of travel have the same counts on opposite patches. Each row with ± gives counts for **one** direction.

| h (mm) | U (m/s) | Patches (strong) | Exact faces | One interval | Two intervals |
|---:|---:|---:|---:|---:|---:|
| 0.625 | 0 | 1,306 (1,048) | 42 → 0 (0) | 304 → 288 (178) | 64 → 26 (0) |
| 0.625 | ±0.08 | 1,306 (1,048) | 60 → 0 (0) | 379 → 359 (246) | 81 → 25 (0) |
| 0.3125 | 0 | 5,212 (4,168) | 40 → 0 (0) | 394 → 350 (66) | 62 → 20 (0) |
| 0.3125 | ±0.08 | 5,212 (4,168) | 63 → 0 (0) | 546 → 491 (144) | 73 → 22 (0) |
| 0.15625 | 0 | 20,842 (16,734) | 30 → 0 (0) | 384 → 344 (0) | 50 → 14 (0) |
| 0.15625 | ±0.08 | 20,842 (16,734) | 53 → 1 (0) | 523 → 461 (0) | 64 → 14 (0) |

At 0.3125 mm in motion, reconstruction corrected 57 two-interval errors, retained 16 and introduced six. Seven patches showed false growth and 15 false decay. With one interval it corrected 58, retained 488 and introduced three. The two-interval result at zero speed had 20 wrong signs. Adding positive speed corrected one, introduced three and retained 19. On the coarse moving grid reconstruction corrected all 23 strong two-interval errors. The largest remaining two-interval reversal across spacings was there, at −22.5° near (−6.5625, −0.9375) mm. True growth of +0.077101 became +0.075803 with exact rates, then −0.016280 s⁻¹ after evolution errors of −0.091808 from transport and −0.000275 from stress.

**Resolution matters.** The fine grid samples closer to the transition between growth and decay. At 45° and (−0.078125, −5.078125) mm, true growth of +2.164 × 10⁻⁶ s⁻¹ gave +0.857 × 10⁻⁶ at rest with reconstructed exact rates, then −1.027 × 10⁻⁶ at positive speed. The former is unresolved and the latter just clears the sign cutoff. The wider calculation confirms both classifications. Exact rates left two unresolved signs at rest and one at each nonzero speed on this grid. All reconstructed numerical diagnoses were resolved. The original two-interval fine grid had one unresolved result per nonzero speed. Paired comparisons exclude an unresolved result on either side.

| h (mm) | Signs changed when reversing travel, exact faces | One interval | Two intervals |
|---:|---:|---:|---:|
| 0.625 | 100 → 0 | 494 → 466 | 102 → 6 |
| 0.3125 | 94 → 0 | 752 → 658 | 106 → 8 |
| 0.15625 | 90 → 2 | 734 → 654 | 92 → 0 |

Zero changes under reversal can coexist with persistent errors. The reconstructed two-interval calculation on the fine grid misclassified the same 14 patches at all three speeds.

## What refinement removes

Each pair gives RMS / maximum magnitude in s⁻¹ for the reconstructed loop. The moving rows use +0.08 m/s. The change rows subtract zero speed on each square. All errors are relative to physical diffusion in the full rates and to zero for the change.

| Comparison | h (mm) | Measurement | Evolution, one interval | Evolution, two intervals | Total, two intervals |
|:---|---:|---:|---:|---:|---:|
| At rest | 0.625 | 0.000650 / 0.002934 | 0.239400 / 1.053449 | 0.018716 / 0.100740 | 0.019313 / 0.103120 |
| At rest | 0.3125 | 0.0000401 / 0.000190 | 0.059295 / 0.273867 | 0.003204 / 0.018616 | 0.003236 / 0.018767 |
| At rest | 0.15625 | 0.00000249 / 0.0000120 | 0.014698 / 0.069586 | 0.000711 / 0.004254 | 0.000713 / 0.004258 |
| Moving | 0.625 | 0.000734 / 0.003427 | 0.332025 / 1.519418 | 0.018956 / 0.104517 | 0.019591 / 0.107931 |
| Moving | 0.3125 | 0.0000453 / 0.000219 | 0.082752 / 0.401682 | 0.003210 / 0.019264 | 0.003243 / 0.019430 |
| Moving | 0.15625 | 0.00000281 / 0.0000138 | 0.020513 / 0.103697 | 0.000711 / 0.004307 | 0.000713 / 0.004314 |
| Change | 0.625 | 0.000341 / 0.001737 | 0.230062 / 1.170203 | 0.003008 / 0.017408 | 0.003291 / 0.019135 |
| Change | 0.3125 | 0.0000211 / 0.000108 | 0.057723 / 0.288470 | 0.000189 / 0.001071 | 0.000207 / 0.001179 |
| Change | 0.15625 | 0.00000131 / 0.00000696 | 0.014310 / 0.075150 | 0.0000117 / 0.0000705 | 0.0000128 / 0.0000775 |

**Travel alone.** With two intervals at 0.3125 mm the RMS change fell by a factor of 40.6 from the [original 0.008400](ELLIPTIC_FACE_RATES.md#what-refinement-separates). The two halvings gave RMS orders 4.02 and 4.01 for measurement, 3.99 and 4.01 for two-interval evolution, and 1.99 and 2.01 for one-interval evolution. Maximum orders were 4.01 and 3.95, 4.02 and 3.92, and 2.02 and 1.94 respectively. Removing the signed leading prediction below left two-interval total RMS residuals of 4.53 × 10⁻⁵, 7.09 × 10⁻⁷ and 1.10 × 10⁻⁸ s⁻¹. The last is below the comparison tolerance. The one-interval residual fell at orders 4.00 and 4.02.

**Full moving flow.** At 0.3125 mm measurement RMS fell 256-fold, yet the two-interval total improved only 4.23-fold. Measurement converged at RMS orders 4.02 and 4.01. Two-interval evolution gave 2.56 and 2.17. The corresponding maximum orders were 3.97 and 3.99 for measurement and 2.44 and 2.16 for evolution. The transport part of two-interval evolution had RMS 0.003200 s⁻¹ against 0.000253 for stress. The one-interval total RMS improved only 1.13-fold.

**Cancellation.** Of 5,212 moving patches with two intervals, measurement and evolution errors had opposite signs on 1,448. On 47 the total error was smaller than either contribution, down from 314 with the original loop. With one interval this count fell from 140 to zero. Improving the measurement changes which errors offset each other.

## Prediction before the comparison

Use the [R309 face integrals](ELLIPTIC_FACE_RATES.md#two-ways-to-integrate-one-acceleration) and the [R310 operators](PRESSURE_CIRCULATION.md#what-a-face-value-means). Write X = ∂ₓ² and Y = ∂ᵧ². Mₓ averages along x, Δₓ takes an undivided centered second difference and Fᵧ changes the averaging direction for the stored y component. Expand the residual on a smooth vector (u,v) about each edge midpoint.

```text
Mₓ = 1 + h²X/24 + h⁴X²/1920 + O(h⁶)
Δₓ = h²X + h⁴X²/12 + O(h⁶)
Fᵧ Mₓ − Mᵧ = h⁴ (Y−X)(17Y+27X)/5760 + O(h⁶)
```

Interchange X and Y for u. The centered first differences can now be replaced by first derivatives in the leading term. The reconstructed minus true loop **per area** is

```text
B A(u,v) − T(u,v) =
    h⁴ (Y−X) [(17Y+27X) ∂ₓv + (17X+27Y) ∂ᵧu] / 5760 + O(h⁶).
```

For velocity (−ψᵧ,ψₓ), ω = (X+Y)ψ. Let Γᴮ be the reconstructed loop and Γ the true initial circulation, both in m²/s. Substituting the stream derivatives gives

```text
Γᴮ − Γ = −(3/640) h⁶ (X−Y)² ω + O(h⁸).
Γᴮ = Kᴮ ψ,    Kᴮ = Δₓ + Δᵧ − (Δₓ−Δᵧ)²/24.
```

The second line is exact. Each transverse integral of a velocity component is a stream difference. The unfiltered contributions to the loop are Δₓψ and Δᵧψ. Applying Fᵧ and Fₓ to them gives Kᴮ. Thus the exact fixed-square increment under travel is −U Kᴮ ψₓ for the reconstructed measurement. This differentiates the entire initial stencil at fixed h. Independently check it against integrated acceleration. The outward increment is +U ∂ₓΓ.

For numerical transport, the [R308 translation identity](ELLIPTIC_TRANSLATION.md#what-the-momentum-transfers-predict) commutes with the reconstruction in the interior. The increment is −U Lλ Γᴮ where

```text
Lλ = ∂ₓ + (1/6+λ) h² ∂ₓ³ + (1+30λ) h⁴ ∂ₓ⁵/120 + O(h⁶).
```

Subtract the stationary result on each square. The predictions for the signed errors **in this change** are

```text
measurement             +3 U h⁶ ∂ₓ (X−Y)² ω / (640 Γ) + O(h⁶)
one-interval evolution   −U h⁴ ∂ₓ³ω / (6 Γ)          + O(h⁴)
two-interval evolution   +U h⁶ ∂ₓ⁵ω / (30 Γ)         + O(h⁶).
```

Γ scales as h² on the core. Expect fourth order in measurement and in two-interval evolution under translation, second order in one-interval evolution. This makes no fourth-order prediction for the **full** numerical rate. A stationary error can dominate it. Evaluate the displayed derivatives from the polynomial ψ, independently of the sampled rates.

## Checks fixed before measurement

1. Recover R307–R309 with all earlier controls including perimeter versus area and independent outward flux. Run R310's moments, pressure waves and mixtures. Keep the 24 × 16 mm semiaxes, four angles, three spacings, U = 0 and ±0.08 m/s, core mask, water properties, Γ denominator, 10⁻⁶ s⁻¹ sign resolution and unrounded half-center strong threshold. Uniform pressure must give exactly zero acceleration and loop. No variable-density pressure test is implied.
2. Require five clear square layers at the finite grid cut. This covers one ring for reconstruction, two steps for the longest link or translated difference and two more for staggered faces and stream differences. Check q < 1 at both ends of every transverse segment used by the central and neighboring faces. Convexity covers each intervening point. Integrate all required means with 16 Gauss nodes and repeat with 20 and wider arithmetic. Recover the original loop on the same inputs before comparing B.
3. Keep the R309 absolute limits of 10⁻⁹ of Γ for circulation and 10⁻⁷ s⁻¹ for each rate discrepancy per Γ. Check the stream identities, wider arithmetic, half-turn with reversed speed, opposite tilts, speed-independent viscous terms and signed discrete translation prediction. Under y reflection at opposite tilts only the stationary transport loop changes sign. Compare sign classes across precision. Retain both unchanged momentum rules including the density derivative and stress.
4. Check the [signed splits](ELLIPTIC_FACE_RATES.md#how-often-do-the-errors-cancel) for transport, stress, total and each change from zero on every patch. Compare old and new diagnoses on identical squares, counting corrections and new errors only for pairs with both signs resolved. Weight each square equally within each spacing. Rank reversals by |D/Γ|. Stop at a failed control. Orders, cancellation and sign counts are results.

## Checks and decision

All 12 geometries and 72 combinations of geometry, speed and transfer passed. The maximum endpoint q was 0.17934 rounded up. The nearest grid cut was 42 layers away. The original exact-face rates agreed with R309 within 5.14 × 10⁻¹³ s⁻¹. The original numerical transport and stress loops matched exactly. The Kᴮ translation check differed by at most 1.47 × 10⁻¹⁰ s⁻¹ and the numerical increment by 1.70 × 10⁻¹⁰ s⁻¹. Symmetry residuals stayed below 1.59 × 10⁻¹⁰ s⁻¹. Wider arithmetic changed circulation by less than 6.58 × 10⁻¹² of Γ and rates by less than 5.90 × 10⁻⁹ s⁻¹, with identical sign classes. The signed sums closed within 1.37 × 10⁻¹² s⁻¹. [Replay and checks](r311/REPLAY.md)

**Keep the diagnostic with the original loop alongside it.** It separates a measurement bias from errors already present in the forces. Here even the coarse two-interval result preserves all strong signs. Weak reversals persist, and the calculation still uses exact outward flux. Uniform pressure exercises only the zero-force case. The [R310 pressure tests](PRESSURE_CIRCULATION.md#how-pressure-changes-the-result) and their constant-density limitation still apply.

Stop for review. The [next task](../../SESSION_HANDOFF.md#next-task) is to explain the dominant stationary transport error before considering a change to momentum transfer. The [torque defect](ISOLATED_TORQUE.md), [circular reversals](CIRCULAR_TRANSFER.md), stability, curved wall and compressible energy transport remain open.
