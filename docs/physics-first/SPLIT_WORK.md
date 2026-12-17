# Testing the force and the energy separately

**Scientific R300 · Request R311 · 17 December 2026.** Static Cartesian comparison on the unit periodic square. [Test proposed by the literature review](FORCE_ENERGY_REVIEW.md#one-static-test-with-a-predicted-sign) · [R299 obstruction](TILTED_SHEAR.md) · [R298 operators](DISK_KINETIC.md#why-the-sums-agree)

**The new force keeps tilted layers much straighter, but the two formulas together create or remove energy.** On the 512² mixed profile the false acceleration fell by a factor of **452** relative to R298. A small disturbance made the numerical force add energy in one direction and remove it in the other. The measured response agreed with the prediction to **0.000045%**. Keep this pair as a diagnostic. It fails the instantaneous energy balance needed for compressible water.

![False acceleration falls faster under refinement with separate formulas. On the same perturbed inputs, measured kinetic power changes sign and follows the predicted slope. The matched control gives zero power.](r300/work.png)

[Recorded measurements](r300/controls.json) · [Tests, definitions and replay](r300/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What the two tests measure

Imagine layers sliding alongside each other. With constant pressure and viscosity switched off, each layer should keep moving in a straight line at constant speed. A grid that accelerates the layers sideways introduces a force error. In the undisturbed test the amount of mass in each cell also stays constant. That makes the test blind to an error in accounting for kinetic energy as mass moves between cells.

The second test adds a small velocity disturbance that changes the mass in individual cells while leaving the initial discrete vorticity unchanged. We compare two formulas for the force on **identical inputs**, including the same disturbance. The split uses one formula for force and another for stored kinetic energy. The matched control uses the energy formula for both. In this periodic, inviscid test uniform pressure does zero net work, so the instantaneous integrated kinetic power should vanish for each input.

## Derivation before measurement

For a smooth parallel shear write (u,v) = (−b,a) f(ξ), ξ = κ(ax + by),
a² + b² = 1, s = a²b², H = f²/2 and z = κh. Primes denote phase
derivatives. R299 requires a vertex potential P = H − z² H″/24 up to a
spatial constant at order two. Use the same transverse face means, mass M
and filtered rotation R as R298. Do not include R298's two corrections
to the energy sum in the force.

Start with K₀, the R298 transverse triples shared equally between the
endpoints of each edge. Face integration and the triple give
−h²(u²)ᵧᵧ/48 for the horizontal component. Sharing adds h²(u²)ₓₓ/16.
Exchange x and y for the vertical component. Adding the four contributions gives

```text
K₀ = H + z² [−(a⁴+b⁴)/24 + 2s/8] H″ + O(z⁴)
   = P + z² s H″/3 + O(z⁴).
```

Let (U,V) = B e be the filtered velocities used by R at cell centers.
Take the undivided mixed difference of their product around a vertex,
with positive northeast and southwest cells and negative northwest and
southeast cells. Since UV = −2ab H + O(z⁴),

```text
δₓδᵧ(UV) = −2s z² H″ + O(z⁴).
K_F = K₀ + δₓδᵧ(UV)/6 = P + O(z⁴).
```

The coefficient is **+1/6** for any nonaxial orientation. This predicts
fourth-order acceleration for fixed smooth profiles. The correction vanishes
on axial shear and is constant in rigid rotation. Its periodic sum vanishes
on all inputs. Changing a potential alone cannot improve acceleration curl
because M⁻¹G = G and CG = 0.

## Energy and signed prediction

With S = h C and L = SᵀS, distribute each edge amount e²/2 + (Le)²/36
equally to its two ends, and each cell amount (Se)²/24 to its four corners.
The result K_E is nonnegative and sums to eᵀM e/2. For this diagnostic use
T(r,e) = h² Σ rᵢ K_E,i, so K_ρ = K_E at fixed velocity. This is a choice of
density dependence. At uniform density ρ, power delivered by the force is
ρ h² Σ K_F D e. Continuity contributes −ρ h² Σ K_E D e to the derivative
of T. The two terms must be measured together.

On the mixed shear e₀ the divergence vanishes. Freeze g = G(K_F − K_E)
at e₀, η = √(h² gᵀg), w = −g/η. Use w for both formulas and both signs.
For a nonzero signal the following relation follows from D = −Gᵀ.

```text
W(e) = ρ h² Σ (K_F − K_E) D e
dW(e₀ + εw)/dε at ε = 0  =  −ρ h² gᵀw  =  +ρ η.
```

A second prediction checks scale independently. The leading correction in
K_E is z²[(1−2s) f f″/24 + s H″/4 + f′²/24] from face integration, endpoint
sharing and circulation. Thus

```text
K_F − K_E = −z² [(1+2s) H″ + s f′²]/12 + O(z⁴).
```

The bracket varies for the mixed shear, predicting a nonzero η of order h².
Setting the force potential equal to K_E should close the integrated work.
It also changes the acceleration by exactly g at the base shear. Check that
field directly, including its sign. A positive slope with the split and zero
work with the matched control would expose an energy defect in the split.

## What passed before the disturbance

The [original checks](DISK_KINETIC.md#what-passed) ran at their original
thresholds. All ten rational axial shears canceled exactly with K_F. The
rejected filter still gave −1/3 and the original R297 gave zero. The peak
scaled floating-point acceleration was 3.19 × 10⁻¹⁶. The other checks used
all 50,625 random periodic vertices or the original finite patch, as appropriate.

| Control | Worst defect | Limit |
|---|---:|---:|
| Affine gradient, divergence, curl and mass | 3.27 × 10⁻¹³ | 10⁻⁹ |
| Pressure loop on 28,968 core cells | 5.68 × 10⁻¹⁶ | 10⁻⁹ |
| Relative change in pressure acceleration | 8.28 × 10⁻¹⁷ | 10⁻¹³ |
| Relative rotational work after inversion | 6.43 × 10⁻¹⁸ | 10⁻¹³ |
| Relative full power at fixed density | 0 measured | 10⁻¹³ |
| Relative mass solve residual | 4.52 × 10⁻¹⁶ | 10⁻¹³ |
| Rigid acceleration at Ω = ±10 s⁻¹ | 7.33 × 10⁻¹⁴ m/s² | 10⁻¹⁰ m/s² |

Fixed-density full power checks ρh² eᵀM ė against h² Σ (p + ρ K_F) D e.
The mass sum uses K_E. These are separate identities. The measured relative
sum error was zero on the random field and at most 2.23 × 10⁻¹⁶ across the
waves. K_E stayed positive on these samples. In the finest mixture its
minimum was 0.00004168, while K_F reached −0.0004340. Their grid means
were 0.27783047 and 0.27777791. Only spatial variation in their difference
can drive the integrated work defect.

## Tilted layers before pressure projection

Use the exact R299 face averages of f = sin ξ and f = sin ξ + ⅓ sin 2ξ
at mode (3,4). The table gives dimensionless acceleration RMS after the
mass solve, and the curl RMS of the split acceleration. Changing the
potential leaves this curl the same for all three choices to roundoff.

| Profile | Cells per side | R298 | Separate formulas | Matched control | Curl RMS |
|---|---:|---:|---:|---:|---:|
| Sine | 64 | 0.806647 | 0.0474627 | 1.22795 | 2.20581 |
| Sine | 128 | 0.223521 | 0.00330097 | 0.339901 | 0.162533 |
| Sine | 256 | 0.0573218 | 0.000211235 | 0.0871416 | 0.0105201 |
| Sine | 512 | 0.0144218 | 0.0000132766 | 0.0219226 | 0.000662971 |
| Mixture | 64 | 1.78349 | 0.229528 | 2.71781 | 14.1106 |
| Mixture | 128 | 0.556882 | 0.0193504 | 0.849060 | 1.51490 |
| Mixture | 256 | 0.147189 | 0.00129969 | 0.224447 | 0.106691 |
| Mixture | 512 | 0.0373141 | 0.0000825707 | 0.0569011 | 0.00684604 |

On the last doubling the split acceleration fell **15.91-fold** for the sine
and **15.74-fold** for the mixture, close to the predicted factor of 16.
The matched control had larger acceleration than R298 on both profiles.
Across all levels the RMS of the signed field a_matched − a_split − g
stayed below 8 × 10⁻¹⁶. For the finest mixture the third sine coefficients
of (aₓ,aᵧ) changed from (+0.027075,+0.036210) in R298 to
(−0.00009407,−0.000001391) in the split. The third cosine coefficient
of curl stayed at +0.00700788. The archive gives all four output harmonics
at the native edge and cell locations. The RMS discrepancy from the leading
K_F − K_E formula fell from 0.00003008 to 0.000001888 on the last doubling.

## What the disturbance exposed

The mixed base flow had maximum absolute divergence below 3.76 × 10⁻¹³.
Its split power stayed below 2.88 × 10⁻¹⁶ in magnitude. At 512² the probe
had unit RMS, curl below 1.14 × 10⁻¹³ and divergence RMS 94.53, before
multiplying by ε. For unit density the predicted slope was **+0.05694876317**.
The following values use the original flow direction.

| ε | Power at +ε | Power at −ε | Centered slope | Relative slope error |
|---:|---:|---:|---:|---:|
| 1/64 | +0.000884683 | −0.000894915 | 0.05694714284 | 2.85 × 10⁻⁵ |
| 1/128 | +0.000443630 | −0.000446188 | 0.05694835809 | 7.11 × 10⁻⁶ |
| 1/256 | +0.000222136 | −0.000222775 | 0.05694866190 | 1.78 × 10⁻⁶ |
| 1/512 | +0.000111148 | −0.000111308 | 0.05694873785 | 4.45 × 10⁻⁷ |

Each halving reduced the slope error fourfold. The even part of the power
fell from −5.116 × 10⁻⁶ to −7.993 × 10⁻⁸. Reversing the base velocity
reversed the even part and preserved the slope. The slopes predicted on
64², 128² and 256² were +2.87358, +0.860587 and +0.225201. The defect
shrinks under refinement, approximately fourfold at the finest doubling.
It is a spatial error in these equations, visible without a time integrator.

For the positive 1/512 disturbance on 512², the actual mass solve gave
force power +0.02869700115. Continuity gave −0.02858585308. The difference
is the +0.00011114807 above. For the matched control the force power was
+0.02858585308. Its residual was 6.94 × 10⁻¹⁷. Across all 72 inputs the
matched residual stayed below 3.63 × 10⁻¹⁶. Independently differencing the
scalar T along the solved acceleration and continuity tendencies agreed
with both power measurements within 2.84 × 10⁻¹⁴ after extrapolation.
This check includes the change in density even at an initially uniform state.

## Decision and next comparison

Stop at this static result. The split fails the kinetic balance under the
specified density extension. The matched control pays for its balance with
a large shear error. Neither qualifies the rotating water calculation.
The probe deliberately maximizes the first-order signal. It cannot say how
often such a disturbance occurs in water or how much error would accumulate
in a tank. The sign changes exclude treating this residual as viscous heating.
The [476 wrong signs in the vortex](DISK_CIRCULATION.md) remain unresolved.

Compare the [R294 staggered momentum flux](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations)
on the same static inputs next. It shares mass flux across momentum volumes
and uses a different kinetic sum. Derive its own work balance using the
density change on each momentum face, then measure both signed acceleration
and energy. Keep the R300 disturbance fixed so that a weaker response
cannot be attributed to using a different probe. [Bounded next task](../../SESSION_HANDOFF.md#next-task)
