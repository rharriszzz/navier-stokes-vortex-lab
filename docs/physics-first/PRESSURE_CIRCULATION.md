# Can we measure weak rotation under a much larger pressure force?

**Scientific R310 · Request R329 · 18 December 2026.**

Keep the pressure force separate when measuring circulation. In a test with pressure acceleration 10,000 times the rotational acceleration, that approach gave **all 4,096 signs right** on a 64 × 64 grid. The original loop missed six. Applying the same reconstruction to the combined acceleration missed **2,010**. This is a calculation on prescribed waves. We have yet to try it on the moving water vortex.

![In three maps of the same squares, the original loop reverses six signs, reconstruction of the total reverses 2,010, and keeping pressure separate reverses none.](r310/pressure.png)

The circled square has the strongest true signal that the original loop reversed on this grid. Its correct rate is **+0.042960**. The original loop gives **−0.004548**. The reconstruction of the total gives **−245.049** because it interprets part of the pressure force as rotation. Separating pressure gives **+0.041995**. The true rate comes from integrating around the four sides of the square.

[Proof](#why-every-such-measurement-fails-on-some-pressure) · [Comparison](#how-pressure-changes-the-result) · [Measurements](r310/mixtures.json) · [Replay](r310/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What a face value means

Use the uniform Cartesian interior and constant density of [R297](DISK_CIRCULATION.md#operator-and-checks-chosen-before-the-smooth-comparison). A horizontal edge stores the mean of u over the **vertical** segment of length h through its midpoint. The circulation around the square needs the mean of u along the **horizontal** edge. Likewise v needs a vertical mean in place of the stored horizontal one. Follow [R309](ELLIPTIC_FACE_RATES.md#two-ways-to-integrate-one-acceleration) and divide counterclockwise circulation by h² throughout. For acceleration this gives a circulation rate per area.

Write Mᵢ for a centered length-h mean and δᵢ for the difference at ±h/2 divided by h. With A(u,v) = (Mᵧu, Mₓv), the unmodified grid loop C and physical target T are

```text
C A = δₓ Mₓ v − δᵧ Mᵧ u
  T = δₓ Mᵧ v − δᵧ Mₓ u.
```

Consider any translation-invariant sum of stored face values with fixed dimensionless weights divided by h, on a finite set of offsets in grid units. Center a unit square at the origin. For each component separately, the sum of weights times the **stored segment means** of xⁱyʲ must give the following moments for i+j ≤ 4.

| Component | Linear | Pure cubic | Mixed cubic | All others |
|---|---|---|---|---|
| u | y → −1 | y³ → −1/4 | x²y → −1/12 | 0 |
| v | x → +1 | x³ → +1/4 | xy² → +1/12 | 0 |

These numbers integrate the monomials on the true edges. For example the integral of y² across the right edge is 1/12. Rescaling a term of degree d multiplies it by h^(d−1). Hence the table is necessary and, by Taylor expansion through degree four with bounded fifth derivatives, sufficient for O(h⁴) error for arbitrary smooth fields.

Let Δᵢ be the undivided centered second difference on the corresponding face lattice. One realization F of the change of averaging direction is

```text
Fₓ = I + (Δₓ − Δᵧ)/24       Fᵧ = I + (Δᵧ − Δₓ)/24
B e = C (Fₓ eₓ, Fᵧ eᵧ).
```

Indeed Mᵢ = I + h² ∂ᵢ²/24 + O(h⁴) and Δᵢ = h² ∂ᵢ² + O(h⁴). With smooth data Fₓ Mᵧ agrees with Mₓ through order h², and conversely for v. The translation-invariant differences commute with the averages and derivatives. The remaining smooth error contributes O(h⁴) to the loop per area.

## Why every such measurement fails on some pressure

Set φ = −p/ρ. The unchanged pressure acceleration Gφ takes **endpoint differences** (δₓφ, δᵧφ) on the two edge lattices. CGφ vanishes by telescoping. Take φ = x³y. At their respective edge midpoints the two inputs are

```text
Gφ      = (3x²y + h²y/4, x³)
A ∇φ    = (3x²y, x³ + h²x/4)
Gφ−A ∇φ = (h²/4) A(y, −x).
```

The physical loop of ∇φ is zero. The loop of (y, −x) per area is −2. Thus **any** linear measurement satisfying the moments returns −h²/2 on Gφ. Even allowing asymptotic fourth-order accuracy on these two fixed fields would force −h²/2 + O(h⁴). Exact cancellation for every discrete pressure is impossible under the stated assumptions. Swapping x and y reverses the sign. For the particular B above, commutation gives the exact leakage formula

```text
B Gφ = (Δᵧ − Δₓ) δₓ δᵧ φ / 12.
```

The contradiction concerns arbitrary smooth vectors and the unchanged pressure difference. A different pressure rule, a restricted class of fields or additional force data changes the question. There is no change to the pressure or momentum equations here.

## First controls fixed before measurement

Use rational arithmetic for all 30 component moments, both quartic potentials at h = 1 and 1/2, and the original pressure loop. Require exact agreement. Then use the nondimensional unit square with n = 32, 64, 128 and 256, h = 1/n, plus two extra cells on every side. Evaluate all n² interior squares without wrapping. The outermost transverse endpoints used are at most 2h from a measured center.

Use k = 2π(2,1), K = |k|, θ = k·x + 0.37 and φ = −cos θ/K. Test Gφ, A∇φ and the transverse means of J∇φ with J a counterclockwise quarter-turn. Integrate each true edge by the endpoint antiderivative and check against the area average of the analytic curl. For each index i set zᵢ = kᵢh/2 and sᵢ = sin(zᵢ)/zᵢ. The mean of a sine gains sᵢ and its centered derivative gains kᵢsᵢ times the cosine. For a face sine with vector coefficients (a,b), the independent prediction at a square center is

```text
C = [kₓsₓ b − kᵧsᵧ a] cos θ
B = [kₓsₓ b (1+d) − kᵧsᵧ a (1−d)] cos θ
d = (sin² zₓ − sin² zᵧ)/6.
```

For Gφ the coefficients are (kₓsₓ,kᵧsᵧ)/K, for A∇φ they are (kₓsᵧ,kᵧsₓ)/K and for AJ∇φ they are (−kᵧsᵧ,kₓsₓ)/K. The area results are zero, zero and K sₓsᵧ cos θ. Require absolute discrepancies ≤ 2 × 10⁻¹¹ everywhere for the reference, original pressure loop and both signed predictions. Check second-order RMS convergence of the B pressure leak and both C face errors, and fourth order for both B face errors, within 0.15 per halving. Save signed errors at the first interior square. A failed control stops the comparison.

## First decision

All 30 exact moments and the two quartics at both spacings agree. At h = 1, φ = x³y gives **−1/2** for B on endpoint differences and **zero** on transverse means of the true gradient. C returns **zero** and **+1/2** respectively. On the 64² wave the first square shows the same distinction with opposite signs. The B errors are +0.0116992 for discrete pressure and −0.00005182 for true gradient means. For true rotational means C gives −0.0088044 and B gives −0.00004764. On the last halving the B RMS orders are 2.00, 4.00 and 4.00 respectively. The signed wave predictions agree within 2.78 × 10⁻¹². [All moments and wave errors](r310/compatibility.json)

Two implementation details mattered. A zero array of Python integers turned rational 1/12 into a float during division. The exact check now requires Fraction results, including zeros. Direct binary64 subtraction of vertex cosines in the perimeter reference lost accuracy after division by h². At 256² the rotational area discrepancy was 4.151 × 10⁻¹¹. We retained that measurement and evaluated the same endpoint difference as 2 cos(θ) sin²(step/2) + sin(θ) sin(step), with θ at the lower or left endpoint. We also checked direct endpoint subtraction in extended precision. The stable perimeter and area agree within 1.45 × 10⁻¹². Both controls passed the original 2 × 10⁻¹¹ limit before the second test.

The moments and cancellation are incompatible. For the second test, keep the pressure contribution available separately.

## Second test fixed before measurement

Compare C e, B e and **B(e − g) + C g** on exactly the same squares. All receive the same binary64 sum e of pressure and rotation. Only the third receives the actual g = Gφ used to form that sum. It subtracts g from e after rounding, so the experiment includes subtraction error. There is no access to the true rotation in this diagnostic. The original C acts on g even when its answer is expected to vanish.

Use the same four unit-square meshes and two-cell margins. Each wave below uses k = 2π times its listed integer pair, K = |k|, θ = k·x plus its listed phase and the same exact segment means and endpoint reference as above.

| Term | Pair | Phase (rad) | Continuum acceleration |
|---|---|---:|---|
| Pressure | (3, −1) | −0.41 | R k sin θ / K |
| Rotation 1 | (1, 2) | 0.23 | σ (2/√5) Jk sin θ / K |
| Rotation 2 | (4, −1) | 1.17 | σ (1/√5) Jk sin θ / K |

For pressure use φ = −R cos θ / K at vertices and difference it with G. For rotation store the exact transverse means. The two rotational waves cross so that an error in their relative amplitudes can reverse a sign. Use R = 0, 1, 100, 10000 and σ = +1, −1. Add pure pressure at each nonzero R with σ = 0. Orthogonality on the unit square makes R the continuum vector RMS acceleration ratio for a mixture. Save the actual sampled RMS ratio using one horizontal and one vertical edge per square. These are manufactured, dimensionless accelerations. Neither the pressure ratios nor the thresholds estimate water conditions.

- Compare the stable endpoint perimeter with the analytic area and an extended-precision direct perimeter for each unit mode separately within 2 × 10⁻¹¹. True pressure circulation is zero. Use the signed rotational perimeter as reference. Compare each measured field with the independent wave symbols and a full extended-precision repeat within 2 × 10⁻¹¹ max(1,R). Include the telescoping loop on pressure alone.
- For each method take the change from R = 0 at fixed σ. Check linear superposition against the measured pressure-only field to 64 ε n max(1,R), where ε = 2⁻⁵². Use the same bound to flag sensitivity beyond roundoff. Save the RMS and largest magnitude of both change and error. Use log₂ ratios on halving h for norms above the precision limit on both grids. No order or sign target for candidates.
- A comparison is unresolved if either the reference or estimate has magnitude ≤ 10⁻⁶. Count both directions of resolved reversal. Pure pressure has no true sign, so count resolved nonzero estimates there as false signals. Require agreement of sign classes under the wider repeat. Save the largest true magnitude reversed by each method and the values of all three on that square.

## How pressure changes the result

With **pure pressure** all true rates are zero. Every square is therefore unresolved as a sign comparison. The original loop and the separated measurement gave no resolved false signals. Their largest residual at R = 10,000 was 4.66 × 10⁻¹⁰. The reconstruction of the total produced a false signal on every square at all three nonzero amplitudes. At R = 1 the RMS / maximum leakage was 0.103216 / 0.145947 at 32², 0.026758 / 0.037836 at 64², 0.006750 / 0.009545 at 128² and 0.001691 / 0.002392 at 256². Both orders on the last halving were 2.00. Increasing R multiplies the leakage by the same factor to roundoff.

With **rotation held fixed**, the original and separated measurements changed by at most 9.80 × 10⁻¹⁰ and 9.84 × 10⁻¹⁰ respectively over the pressure sweep, below 5% of the corresponding roundoff allowances. Reconstructing the total changed the estimate beyond roundoff at every nonzero pressure level. The change agreed with the pressure-only leakage. In the 64² example, the strongest reversed signal for that method is at indices (50, 53). A true −24.0367 becomes +345.779, while the separated estimate is −24.0355.

### Wrong signs per grid

For each row the original and separated counts were unchanged across all four R. Each entry is for **one** rotation sign. Reversing both rotational modes gave the same counts. Shifting by half the domain along both axes reverses both modes and leaves the pressure wave unchanged. No comparison with rotation present was unresolved.

| Squares | Original | Reconstruct total, R = 0 | R = 1 | R = 100 | R = 10,000 | Separate pressure |
|---:|---:|---:|---:|---:|---:|---:|
| 1,024 | 10 | 2 | 4 | 266 | 512 | 2 |
| 4,096 | 6 | 0 | 6 | 369 | 2,010 | 0 |
| 16,384 | 8 | 0 | 8 | 403 | 7,657 | 0 |
| 65,536 | 0 | 0 | 1 | 375 | 23,114 | 0 |

The two coarse reversals with separate pressure also occurred with rotation alone. At (22, 18) on 32², σ = +1, R = 10,000, the true rate was −0.000921 and the estimate +0.013411. Errors in measuring the two rotational modes can still upset their near cancellation. Conversely, zero reversals on a grid does not establish exact rates.

### Error at the largest ratio

Entries are RMS / maximum absolute error for σ = +1, R = 10,000. The sampled acceleration ratio ranged from 9,960.03 to 9,999.38. With pressure absent the two reconstructions coincide. The finest maximum error then falls to 4.62187 × 10⁻⁶.

| n | Original loop | Reconstruct total | Separate pressure |
|---:|---:|---:|---:|
| 32 | 0.169985 / 0.272609 | 1,032.16 / 1,459.49 | 0.0120484 / 0.0177246 |
| 64 | 0.0436315 / 0.0700433 | 267.582 / 378.363 | 0.000790524 / 0.00116498 |
| 128 | 0.0109797 / 0.0176282 | 67.5035 / 95.4501 | 0.0000500105 / 0.0000737237 |
| 256 | 0.00274944 / 0.00441424 | 16.9141 / 23.9195 | 0.00000313514 / 0.00000462209 |

The separated RMS orders were **3.93, 3.98, 4.00**, and the maximum orders were 3.93, 3.98, 4.00. The original gave 1.96, 1.99, 2.00 in both. Reconstructing the total gave 1.95, 1.99, 2.00 in both. At 64² the separated RMS error was 55 times smaller than the original. At 256² it was 877 times smaller.

All 44 cases passed the reference, precision, sign stability and superposition checks. Unit perimeters agreed with area and wider direct endpoints within 1.42 × 10⁻¹². The largest discrepancy with wave predictions or wider arithmetic was 1.051 × 10⁻⁸, with all cases within 10% of their respective limits. Superposition discrepancies stayed below 1.32 × 10⁻⁹. The [complete record](r310/mixtures.json) includes both directions of error and signed examples.

## Decision for the moving water vortex

**Test the separated diagnostic next, retaining the original loop as a control.** A solver can supply g while computing the pressure part of its instantaneous acceleration. This requires the same discrete values, sign, density and rounding used in the force sum. Reconstructing g from a velocity snapshot is outside this test. An error η in the supplied g adds (C − B)η to the estimate. At variable density even the physical pressure acceleration can have curl. This proof uses constant density.

In [R309](ELLIPTIC_FACE_RATES.md#what-refinement-separates), pressure was uniform. There g is zero and the benefit to test is entirely the change of averaging direction. For smooth **exact** transverse means the cubic correction removes the leading measurement error. Whether it reduces the 63 wrong signs on moving patches, or the 73 with numerical two-interval rates, remains unknown. The wider stencil also acts on errors in momentum transfer and viscosity. Earlier cancellation between errors may disappear.

Stop at this static decision. The solver is unchanged. These waves establish no improvement in [torque](ISOLATED_TORQUE.md), the [76 circular reversals](CIRCULAR_TRANSFER.md), stability, wall behavior or compressible energy transport.
