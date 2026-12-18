# Why does a stationary water vortex still show false growth and decay?

**Scientific R312 · Request R331 · 18 December 2026.**

**The leading transport error located all 20 wrong signs in 5,212 patches at 0.3125 mm, with six false alarms.** At half that spacing it located all 14 with no false alarms. At double the spacing it missed 12 of 26, including the strongest reversal. The prediction explains the main error under refinement. It cannot certify individual weak signals.

In this plane vortex, physical diffusion increases circulation on some patches and reduces it on others. Momentum transport should cancel the exact flux of vorticity out of each patch when we follow the water. The grid leaves a small difference. Where diffusion is weak, that difference can change growth into decay or vice versa. The vortex has **no added translation** here. Its water is still moving. This is one instant at uniform density and pressure with the [R311 reconstructed measurement](ELLIPTIC_RECONSTRUCTION.md). No patch was advanced.

![The map shows eight grid reversals and two false alarms at 45 degrees. The two marked patches show why the higher-order remainder matters for weak growth and decay.](r312/signs.png)

[Signed measurements](r312/controls.json) · [Fields and replay](r312/REPLAY.md) · [Derivation](#which-errors-survive-the-longer-transfer) · [Next task](../../SESSION_HANDOFF.md#next-task)

## How often did the prediction find a reversal?

Substitute the leading transport error into the material rate while retaining the measured errors in the loop and viscous stress. Compare the predicted and observed locations with the **same true sign**. A hit means both predict the opposite of the physical sign. A false alarm means only the approximation reverses it. The reference, prediction and numerical result were resolved on every square in this table.

| Intervals | h (mm) | Patches | Grid reversals | Strong | Hits | Misses | False alarms |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.625 | 1,306 | 288 | 178 | 288 | 0 | 2 |
| 1 | 0.3125 | 5,212 | 350 | 66 | 350 | 0 | 6 |
| 1 | 0.15625 | 20,842 | 344 | 0 | 344 | 0 | 0 |
| 2 | 0.625 | 1,306 | 26 | 0 | 14 | 12 | 6 |
| 2 | 0.3125 | 5,212 | 20 | 0 | 20 | 0 | 6 |
| 2 | 0.15625 | 20,842 | 14 | 0 | 14 | 0 | 0 |

At 0.3125 mm the two-interval grid gave six false growth and 14 false decay signals. It missed four physical signs at each of 0°, +22.5° and −22.5°, and eight at 45°. The forecast added four false alarms at +22.5° and two at 45°. Using just physical diffusion plus the leading error also located all 20, with four false alarms. Dropping small terms can change which weak signs look correct.

**What the signs measure matters.** On the same grid, the predicted *transport error itself* pointed the wrong way on 948 squares, with 88 unresolved comparisons. Those 948 contributed just 0.0851% of the sum of squared transport errors. None was among the 20 material reversals. On the coarse grid, four of the 26 reversals had a transport error opposite to the leading prediction. A good RMS estimate can hide local failures.

## Why the answer changes near zero

Each row adds the signed errors to the physical rate, in s⁻¹. M is the error with exact face accelerations, S the additional stress error, P the leading transport error and R the transport remainder. The prediction includes everything except R. Values are rounded after summation.

| Patch | Physical | M | S | P | Predicted | R | Grid |
|:---|---:|---:|---:|---:|---:|---:|---:|
| C | +0.004752 | +0.000034 | −0.000113 | −0.005272 | −0.000600 | +0.000522 | −0.000078 |
| D | −0.003546 | −0.000065 | −0.000111 | +0.004015 | +0.000293 | −0.000899 | −0.000606 |
| Coarse | +0.077101 | −0.002277 | −0.000275 | −0.059434 | +0.015115 | −0.035353 | −0.020238 |

- **C**, the [same patch as in R311](ELLIPTIC_RECONSTRUCTION.md#two-recovered-signs-and-a-new-error), is at (−2.03125, −6.40625) mm and 45°. It has the largest true rate magnitude among the 20 reversals. With exact faces the loop reads +0.004786. The actual transport error of −0.004750 leaves +0.000036. Stress takes that last bit of growth away. The leading prediction gets the sign right for the grid but overstates the decay.
- **D** at (−6.71875, −2.65625) mm and 45° is the strongest false alarm at this spacing. The leading term exceeds what it takes to turn decay into growth. The remainder is three times the resulting positive margin and has the opposite sign. The full grid keeps the sign of decay.
- **Coarse** at (−6.5625, −0.9375) mm and −22.5° is the strongest two-interval reversal across spacings. The actual transport error is −0.094787. The leading term accounts for only 63% of its magnitude. With one interval the strongest reversal overall is also on the coarse grid, at (−4.0625, −2.8125) mm and −22.5°. There physical growth of +0.202940 becomes −0.424875, close to the predicted −0.434666.

At 0.3125 mm with two intervals, adding the actual transport error to the exact-face measurement reversed 18 of the 20. Adding stress alone reversed none. Removing M from the full rate retained the same 20. On the coarse grid removing M retained only 24 of 26. On the fine grid exact faces left two unresolved signals. Adding stress alone there reversed four signs, two shared with the full result. These are overlapping contributions.

## Which errors survive the longer transfer?

Use [R302's two cuts](TWO_INTERVAL.md#what-crosses-each-interface) and the actual [flux calculation](../../physics_first/flux_work.py). Keep the same uniform initial density ρ, constant pressure and [stationary R311 patches](ELLIPTIC_RECONSTRUCTION.md#which-signs-changed). Work at one instant. In component i and transport direction j write u = uᵢ, v = uⱼ. Subscripts on u and v below indicate derivatives. Let t be perpendicular to i and s perpendicular to j. The stored velocity is W = Mₜu, with M a segment mean of length h. The dual mass flux divided by ρ at the cut is F = BᵢMₛv, with B the mean of two samples at ±h/2.

The mass derivative is essential. For momentum density m and face density r, the acceleration is (ṁ − Wṙ)/ρ. The face density rate from the primal divergence equals −ρ times the dual flux divergence because averaging commutes with differencing. Thus the short-link contribution about a face at 0 is exactly

```text
−[F(+h/2) (W(h)−W(0)) + F(−h/2) (W(0)−W(−h))] / (2h).
```

Offsets here are along j. This identity holds even on divergent data. The smooth ellipse has zero mass derivative in exact arithmetic. For the longer links the mass derivative stays the same. Subtracting the short flux leaves the [R302 momentum correction](TWO_INTERVAL.md#which-weight-cancels-the-error) per ρ of λh²(v uⱼⱼ + vⱼ uⱼ/2) at each cut through second order. Take its negative difference. The comparison target is **−Mₜ(v uⱼ)**, the [transverse average of the actual acceleration](ELLIPTIC_FACE_RATES.md#two-ways-to-integrate-one-acceleration).

Use W = u + h²uₜₜ/24 and F = v + h²(vₛₛ/24 + vᵢᵢ/8) through second order. The uⱼₜₜ term cancels against the target. These are signed coefficients of h² in grid minus target for each direction, before summing over j.

```text
face averages     (vₜₜ − vₛₛ) uⱼ/24 + vₜ uⱼₜ/12
interpolation     −vᵢᵢ uⱼ/8
short links       −vⱼⱼ uⱼ/8 − vⱼ uⱼⱼ/4 − v uⱼⱼⱼ/6
long correction   −λ (vⱼⱼ uⱼ/2 + 3 vⱼ uⱼⱼ/2 + v uⱼⱼⱼ)
```

For one interval λ = 0. For two intervals λ = −1/6, so both terms involving uⱼⱼ and uⱼⱼⱼ cancel. Since ∂ₛ² + ∂ⱼ² = ∂ₜ² + ∂ᵢ², the remaining coefficient is

```text
Eᵢ = Σⱼ [ −vᵢᵢ uⱼ/6  +  vₜ uⱼₜ/12 ].
           curvature     covariance
```

The first term couples curvature of the transporting velocity in the i direction to a change in the transported component. The second comes from averaging a product across a face. The product of the means misses how the two factors vary together. Adding a constant velocity to the flow changes neither term. Both vanish on parallel layers with a common fixed direction because the directional derivative along the layer vanishes. A vortex turns across the grid and need not satisfy that condition.

## From acceleration to a sign prediction

The [reconstructed loop](PRESSURE_CIRCULATION.md#what-a-face-value-means) differs from centered curl per area by a second-order filter. On the smooth h² error this affects order four. For each signed term, differentiate the products at the square center. The transport evolution error in s⁻¹ is

```text
T = (grid transport − exact-face transport) / Γ
  = P + O(h⁴),    P = h⁴ (∂ₓ Eᵧ − ∂ᵧ Eₓ) / Γ .
```

Γ is the true circulation and scales as h² on the selected core. For (−ψᵧ, ψₓ), products of third derivatives cancel in the two-interval curl, leaving a second evaluation of its coefficient.

```text
12 curl E = (ψₓₓ − 2ψᵧᵧ) ψₓₓₓᵧ + (2ψₓₓ − ψᵧᵧ) ψₓᵧᵧᵧ + ψₓᵧ (ψᵧᵧᵧᵧ − ψₓₓₓₓ)
```

Use the [R311 expansion of the stream polynomial](../../physics_first/elliptic_reconstruction.py) for derivatives. Keep physical diffusion d = D/Γ, the exact-face measurement error M, and the stress evolution error S separate. The measured material rate is d + M + T + S using the exact outward flux. Predict its sign with d + M + P + S, replacing only T. Also test d + P alone. A wrong sign is a resolved sign opposite to d. Compare predictions to the grid on identical squares. Rank reversals by |d|.

## Controls fixed before comparison

1. Repeat the [R311 replay](r311/REPLAY.md). Use the same 24 × 16 mm semiaxes, all four tilts, three spacings, zero translation and both weights. Preserve the core, Γ, outward flux, pressure and stress. The five-layer margin must cover the entire stencil. Require q < 1 at all four corners of each box extending five spacings about its center. Convexity then covers the box.
2. On three pairs of mixed quartics with changing density, use exact rational transverse integrals for velocity and acceleration and the actual momentum rule. Check both face components and the reconstructed curl at the origin with five layers clear. The error is even in h and has degree at most six after differencing. Extract the h² coefficient by evaluating the quadratic in h² for error/h² at zero from h = 1, 2, 3. Require exact equality for both weights.
3. Use a smooth divergence-free stream function cos(2x+y+0.37) + 0.35 cos(−x+3y−0.61) on a 2π square. Integrate the products analytically by sum and difference frequencies. Check the periodic face components at their own locations and the reconstructed curl five layers inside on 64², 128² and 256². Require divergence below 64 N machine epsilons. For the signed residual after removing the prediction, require RMS and maximum orders above 3.7 at each halving and final norms below 7% of the corresponding prediction norms.
4. Retain the R311 absolute limits of 10⁻⁹ of Γ on circulation, 10⁻⁷ s⁻¹ on rate checks and 10⁻⁶ s⁻¹ for sign resolution. Keep the unrounded half-center strong threshold. Check extended precision, unchanged sign classifications, half-turn symmetry, opposite transport signs under y reflection at opposite tilts, the reduced curl and signed sums. Weight squares equally within each spacing. Orders and reversal counts on the ellipse are outcomes. Stop on a failed control.

## How quickly does the remainder fall?

The first table gives RMS / maximum magnitude for the signed transport evolution error per Γ in s⁻¹. Each norm is taken **after** forming the indicated difference on each square. Orders are log₂ ratios to the previous grid for the measured error and remainder respectively.

| Intervals | h (mm) | Transport T | Prediction P | Remainder T − P | T orders | Remainder orders |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.625 | 0.239398 / 1.05232 | 0.243833 / 1.07025 | 0.00451602 / 0.0179268 | — | — |
| 1 | 0.3125 | 0.0592949 / 0.273512 | 0.0595642 / 0.274639 | 0.000274058 / 0.00112693 | 2.01 / 1.94 | 4.04 / 3.99 |
| 1 | 0.15625 | 0.0146974 / 0.0694873 | 0.0147141 / 0.0695579 | 1.695e−5 / 7.06751e−5 | 2.01 / 1.98 | 4.02 / 4.00 |
| 2 | 0.625 | 0.0186882 / 0.0996155 | 0.0113419 / 0.062187 | 0.00967269 / 0.0374284 | — | — |
| 2 | 0.3125 | 0.00319438 / 0.0182607 | 0.00281429 / 0.016421 | 0.000600658 / 0.002432 | 2.55 / 2.45 | 4.01 / 3.94 |
| 2 | 0.15625 | 0.00070805 / 0.00414938 | 0.000686561 / 0.00406574 | 3.75286e−5 / 0.000153803 | 2.17 / 2.14 | 4.00 / 3.98 |

The same comparison on the **face accelerations** gives RMS / maximum magnitude in m/s². Each distinct face bordering a selected square enters once within a geometry. This gives 2,790, 10,778 and 42,398 faces across the four tilts on successive grids. Extra neighbors needed only for reconstruction are excluded.

| Intervals | h (mm) | Face error | Prediction | Remainder | Error orders | Remainder orders |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.625 | 0.00500176 / 0.0133998 | 0.0050478 / 0.0135523 | 4.96455e−5 / 0.000152477 | — | — |
| 1 | 0.3125 | 0.00127888 / 0.00338749 | 0.00128181 / 0.00339709 | 3.15205e−6 / 9.59797e−6 | 1.97 / 1.98 | 3.98 / 3.99 |
| 1 | 0.15625 | 0.00032241 / 0.000848998 | 0.000322595 / 0.000849598 | 1.98138e−7 / 6.00677e−7 | 1.99 / 2.00 | 3.99 / 4.00 |
| 2 | 0.625 | 0.00251553 / 0.00497716 | 0.00248977 / 0.00497031 | 7.3096e−5 / 0.000241044 | — | — |
| 2 | 0.3125 | 0.000632702 / 0.00124597 | 0.000631025 / 0.00124556 | 4.69464e−6 / 1.54589e−5 | 1.99 / 2.00 | 3.96 / 3.96 |
| 2 | 0.15625 | 0.000158893 / 0.000311323 | 0.000158787 / 0.000311295 | 2.95042e−7 / 9.72027e−7 | 1.99 / 2.00 | 3.99 / 3.99 |

With two intervals the transport remainder fell from 51.8% to 18.8% to 5.30% of the measured RMS. Its fourth-order decay explains why the full transport error approaches second order from above. At the original spacing the face remainder is only 0.74% of the face error in RMS. Taking a circulation weights spatial variation, so accurate prediction of the acceleration magnitude alone gives little assurance about its curl.

## Which term merits attention?

**Examine the curvature term first, keeping the covariance term alongside it.** At 0.3125 mm the signed link terms largely offset. The short contribution has RMS 0.060992 s⁻¹ and the long correction 0.057679 s⁻¹. Face averaging and interpolation contribute 0.004272 and 0.002544 s⁻¹. Their signed sum with both link terms has RMS 0.002814 s⁻¹. These norms cannot be added as magnitudes.

The reduced expression makes that sum easier to interpret. The curvature term has RMS 0.003392 s⁻¹ and covariance 0.002084 s⁻¹. They oppose on 3,976 of 5,212 patches, with 120 comparisons unresolved. Curvature is larger on 14 of the 20 reversals. Holding M and S fixed, curvature alone locates 12 of the 20 and covariance alone locates four. On C, however, covariance supplies −0.004664 of the −0.005272 prediction. On D it supplies +0.006923 against a curvature contribution of −0.002908. Correcting either in isolation could remove useful cancellation.

All 18 rational coefficients matched exactly. The smooth control gave residual orders from 3.95 to 4.01, with final relative norms below 3%. The 12 vortex geometries had at least 42 clear layers and maximum box q below 0.318. The exact and numerical stationary transport and stress rates matched the R311 archives exactly. The reduced curl, symmetry checks and leading precision differences stayed below 10⁻¹⁵ s⁻¹. Wider evaluation changed the signed budgets by less than 3.32 × 10⁻⁹ s⁻¹ with identical classifications. The forecast plus remainder closed within 2.23 × 10⁻¹⁶ s⁻¹.

Stop at this static attribution. The [next task](../../SESSION_HANDOFF.md#next-task) asks what the curvature and covariance terms contribute to work and torque before changing any transfer. The [known torque defect](ISOLATED_TORQUE.md), [circular reversals](CIRCULAR_TRANSFER.md), variable-density pressure, time stability and compressible energy balance remain open.
