# Can longer momentum transfers keep tilted layers steady?

**Scientific R302 · R314 resumed by R317–R318 · 17 December 2026.** Static, periodic, uniform initial density. Keep the [R301 staggered mass flux, face averages and kinetic sum](FLUX_WORK.md#predictions-before-measurement). Pressure and viscosity are absent from the shear test. A smooth parallel flow should have zero acceleration and zero change in vorticity.

**Yes, through the leading error term.** On the 512² mixed shear, sending a signed share of momentum across two intervals reduced false acceleration **187-fold** and false vorticity change **170-fold** relative to [R301](FLUX_WORK.md). Both errors fell by nearly sixteen when the grid spacing halved. Net kinetic power stayed within 2 × 10⁻¹⁶ of zero on all 72 work inputs.

The water in one straight layer moves at a different speed from its neighbors. Each fluid parcel should keep its own velocity because its path never crosses into a faster or slower layer. The previous grid calculation accelerated some layers at the expense of others. A longer transfer can offset that mistake while keeping the kinetic energy exchanged between each pair equal and opposite.

![On grid refinement the new vorticity error falls faster than the one-interval error. Both momentum rules balance kinetic energy under opposite disturbances, while the R300 split gains or loses energy.](r302/transfer.png)

[Measurements](r302/controls.json) · [Tests and replay](r302/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What crosses each interface

Fix momentum component i and transport direction j. Index the face velocities along j by k and denote them by uₖ. The dual mass flux Fₖ = Bᵢ mⱼ crosses from k to k+1. Here Bᵢ averages neighboring primal values in direction i. Route part of this flux to a second neighbor. Write J for the longer transfer and S for the remaining short one.

```text
Jₖ = λ (Fₖ + Fₖ₊₁)/2                 k → k+2
Sₖ = Fₖ − Jₖ₋₁ − Jₖ                  k → k+1
```

A long transfer crosses both intervening interfaces. At the cut immediately after k, the mass, momentum and kinetic fluxes are

```text
Mₖ = Sₖ + Jₖ₋₁ + Jₖ = Fₖ
Pₖ = [ Sₖ (uₖ + uₖ₊₁) + Jₖ₋₁ (uₖ₋₁ + uₖ₊₁) + Jₖ (uₖ + uₖ₊₂) ] / 2
Kₖ = [ Sₖ uₖ uₖ₊₁     + Jₖ₋₁ uₖ₋₁ uₖ₊₁     + Jₖ uₖ uₖ₊₂     ] / 2.
```

For each flux take minus the backward difference divided by h and sum over j. The same Jₖ contribution appears at cuts k and k+1, so the intermediate volume receives zero net deposit of all three quantities. In particular the face density rate remains Bᵢ times the original cell density rate because the average and difference commute. Momentum is locally conservative. A transfer q between velocities l and r takes q[l(l+r)/2 − l²/2] = qlr/2 out of the left kinetic energy and puts the same amount into the right. Thus the rate of mᵢ²/(2rᵢ) is locally −Σⱼ Dⱼ Kᵢⱼ even when the density changes. The sign of q is unrestricted. The unmodified pressure term adds integrated work h² Σ p div u on the periodic grid.

## Which weight cancels the error?

Subtract the R301 momentum flux from Pₖ. The exact difference is

```text
δPₖ = [ Jₖ (uₖ₊₂ − uₖ₊₁) − Jₖ₋₁ (uₖ − uₖ₋₁) ] / 2.
```

About cut k, the two J values sample λF at offsets ±h/2 to second order, while the two velocity increments sample h ∂ⱼu at offsets ±h. Their common second-order averaging errors cancel in the difference at the order needed. Symmetry leaves

```text
δP = λ h² [ F ∂ⱼⱼu + (∂ⱼF)(∂ⱼu)/2 ] + O(h⁴).
```

Let c = (a,b) be a unit normal, t = (−b,a), ξ = κ(ax+by), z = κh and velocity t f(ξ). Use exact normal velocity means over the faces. The cell mass rate vanishes by integration of divergence. Write A = Σⱼ tⱼ cⱼ³ = ab(b²−a²). In δP the leading samples F = ρ tⱼ f and u = tᵢ f suffice. The additional acceleration is −κ z² A t λ times the phase derivative of f f″ + (f′)²/2. Combining this with the [original error](FLUX_WORK.md#direction-of-the-leading-error) gives

```text
Qλ = (1/3 + 2λ) f′ f″ + (1/6 + λ) f f‴
acceleration = −κ z² A t Qλ  + O(κ z⁴)
curl         = −κ² z² A Qλ′ + O(κ² z⁴).
```

The curl uses cₓ tᵧ − cᵧ tₓ = 1. Centered differences of the smooth order-two term affect only order four and higher. The two profile terms can vary independently. At a point with f = 0 one can keep f′ f″ nonzero, and at a point with f′ = 0 one can keep f f‴ nonzero. Both coefficients require **λ = −1/6**. An axis or diagonal has A = 0 and cannot select a weight. No fitting enters the choice.

## Checks specified before the comparison

1. Run λ = 0 against the original [R301 controls and evidence](r301/REPLAY.md). Retain the R297 prerequisites, rational axial cancellation, relative flux, pressure, power and conservation limits of 10⁻¹³, affine and pressure loop limits of 10⁻⁹ and both rigid rotation limits of 10⁻¹⁰ m/s². Check the R294 flux directly at zero weight. For the new rule check the mass and kinetic fluxes across both cuts, and compare acceleration with R297 minus the divergence of δP divided by density, including divergent data. Use the original scales.
2. On the same (3,4) sine and mixture at 64² through 512², record both signed components and curl at their native phases. Expect errors to shrink by about sixteen on fine grid doubling if the fourth-order term is nonzero. Retain the divergence bound 64 N times machine epsilon and the absolute power bound 10⁻¹³. Set no fitted threshold on tilted accuracy.
3. Use both signs of the R300 mixed shear and its frozen disturbances. Require positive scalar derivative samples, net kinetic power below 10⁻¹³ in magnitude and independent derivative agreement within 10⁻¹². Stop at a failed prerequisite or after this static comparison for review. No circular vortex, wall, release or time evolution.

## Measured error in the layers

Use ξ = 2π(3x+4y) on a periodic unit square. The speeds are sin ξ and sin ξ + ⅓ sin 2ξ. Each column is a dimensionless RMS, with both native components included in acceleration. Curl is the rate of change of local vorticity. The [R300 split](SPLIT_WORK.md) gives another accuracy comparison.

| Profile | Cells per side | R301 acceleration | R302 acceleration | R301 curl | R300 split curl | R302 curl |
|---|---:|---:|---:|---:|---:|---:|
| Sine | 64 | 0.171154 | 0.0231744 | 10.5224 | 2.20581 | 1.42475 |
| Sine | 128 | 0.0444104 | 0.00154607 | 2.77531 | 0.162533 | 0.0966171 |
| Sine | 256 | 0.0112060 | 0.0000982146 | 0.703144 | 0.0105201 | 0.00616266 |
| Sine | 512 | 0.00280801 | 0.00000616342 | 0.176373 | 0.000662971 | 0.000387128 |
| Mixture | 64 | 0.434682 | 0.132131 | 38.2419 | 14.1106 | 12.5944 |
| Mixture | 128 | 0.118414 | 0.00984669 | 10.9459 | 1.51490 | 0.999063 |
| Mixture | 256 | 0.0302476 | 0.000643443 | 2.83119 | 0.106691 | 0.0663435 |
| Mixture | 512 | 0.00760274 | 0.0000406669 | 0.713852 | 0.00684604 | 0.00421004 |

On the final doubling, acceleration and curl dropped by factors of **15.94 and 15.92** for the sine and **15.82 and 15.76** for the mixture. This agrees with fourth-order error for these shears. At 512² the R300 split had 2.03 times the new mixed acceleration error and 1.63 times the new curl error.

The signs also matter. The third harmonic of the mixture comes from interaction between the two input waves. At 512² its x and y sine coefficients changed from (−0.00740535, +0.00555342) to (−0.0000381210, +0.0000285878). The curl cosine coefficient fell from +0.871725 to +0.00448744. The first curl harmonic is negative, −0.0000912470. All four harmonics at each native face and corner phase are in the [measurements](r302/controls.json).

### Independent signed check

For a single sine let dⱼ = z cⱼ/2, sⱼ = sin dⱼ, and Uⱼ = tⱼ sinc(d₁₋ⱼ) with indices 0 and 1 and sinc(x) = sin(x)/x. Thus Σ Uⱼ sⱼ = 0 by exact face integration. At a cut the product of the two averaged sines has second cosine coefficient −Uᵢ Uⱼ cos dᵢ cos dⱼ / 2. The two longer contributions in δP multiply that coefficient by an additional −2λ sin dⱼ sin(3dⱼ). Taking the negative flux difference yields the factor

```text
cos² dⱼ [1 + sin dⱼ sin(3dⱼ)/3] = 1 − 7 sⱼ⁴/3 + 4 sⱼ⁶/3
```

at λ = −1/6. The constant drops out of the sum. The exact coefficient of sin(2ξ) in acceleration is therefore

```text
Aᵢ = 2 Uᵢ cos dᵢ Σⱼ Uⱼ (7 sⱼ⁵ − 4 sⱼ⁷) / (3h).
```

The curl coefficient of cos(2ξ) is 2[sin(2dₓ) Aᵧ − sin(2dᵧ) Aₓ]/h. These expressions predict the signs and amplitudes without differencing a velocity array. [Tests](../../tests/test_two_interval.py) checked the full fields for six directions, including a reflection, an axis and a diagonal.

## Where the energy went

On the 512² mixture in its original direction, hold the [R300 disturbance](r300/REPLAY.md#reading-the-evidence) fixed. These are integrated instantaneous contributions to the kinetic power, evaluated at unit density. The small residuals use the unrounded terms.

| Amplitude | Momentum term | Density term | R302 net | R300 split net |
|---|---:|---:|---:|---:|
| +1/512 | −0.02860197905 | +0.02860197905 | −6.94 × 10⁻¹⁸ | +0.000111148 |
| −1/512 | +0.02860185026 | −0.02860185026 | +7.29 × 10⁻¹⁷ | −0.000111308 |

The momentum and density contributions must oppose each other even when the disturbance is compressive. The mass rate is unchanged, so its contribution is identical to R301. The new momentum transfers redistribute power locally. Across the eight base inputs and 64 disturbed inputs, the largest absolute net power was 1.98 × 10⁻¹⁶. The independent derivative of the scalar kinetic sum agreed within 1.15 × 10⁻¹⁶. The minimum density bound was 0.97456. The largest absolute centered slope was below 5.60 × 10⁻¹⁴.

## Control results and decision

All prerequisites passed. Zero weight reproduced the entire R301 measurement file byte for byte. Exact rational endpoint deposits matched every cut and volume on a nonsymmetric 5 × 7 grid. Each of ten rational axial shears canceled exactly. The largest scaled discrepancies on the random 225² input were 2.27 × 10⁻¹⁶ for mass across a cut, 3.99 × 10⁻¹⁶ for dual continuity and 6.43 × 10⁻¹⁶ for local kinetic work, rounded up. With pressure the total work was +0.265938698531599 against +0.265938698531578 predicted. The largest rigid residual was below 8.89 × 10⁻¹⁴ m/s². The corrected R297 identity held within 9.68 × 10⁻¹⁶ on the flux scale for the 72 work inputs.

**Stop at the static comparison.** The negative weight corrects a numerical flux. A positive F can give a backward J. The unchanged mass rate and instantaneous kinetic balance give no guarantee of positive density or stability over a finite step. Local thermal and total-energy transport, angular momentum balance, and the curved wall remain open. No water was advanced and no time integrator or production solver was changed.

The [earlier circular vortex](DISK_CIRCULATION.md) still has 476 wrong signs among 3,560 strong cells. A parcel moving in a circle needs centripetal acceleration even when its speed stays fixed. The cancellation for straight layers alone cannot establish whether that acceleration and its curl are correct. The [next proposed comparison](../../SESSION_HANDOFF.md#next-task) separates the effect of face averaging from the change in momentum transport.
