# Can the grid conserve force, torque and energy while getting circulation right?

**Scientific R315 · Request R335 · 18 December 2026.**

**Yes, through fourth order for the curl of the transport error.** One compact correction preserves total linear momentum, angular momentum and kinetic work exactly at uniform initial density. On smooth divergence-free flows its leading acceleration error is the gradient of a scalar. Integrate that gradient around a loop and the contributions cancel. At an individual face the force can still point the wrong way.

![The curl error falls to about 1/252 of its initial value over two halvings. At a stagnation point the positive exact face mean becomes negative on the corrected grid.](r315/tradeoff.png)

**Decision.** Keep the correction for a static comparison on the existing water vortex. Check local acceleration alongside circulation before considering a transfer design. The force reversal below is unavoidable for every solution in this family. For the flow and face shown, the true signal and its error both shrink with h², so refinement never fixes the sign.

[Water comparison in R316](ELLIPTIC_GRADIENT.md) · [Plan](r315/PLAN.md) · [Exact coefficients](r315/witness.json) · [Independent evidence](r315/controls.json) · [Replay](r315/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What a gradient can change

Keep [R314's grid, compact family and balances](COMPACT_MOMENTUM.md#what-conservation-requires) at one instant. Density ρ and pressure are uniform initially. Each velocity is a mean across its face. Keep the face density derivative and kinetic sum, add ρQ/h to the momentum rate and leave pressure and stress unchanged. With U = (u,v) and M the corresponding transverse mean, the new requirement on smooth divergence-free velocities is

```text
R301 acceleration + Q/h − M[−(U · ∇)U] = h² ∇Φ + O(h⁴).
```

The right side describes error in the full vector. The calculation never subtracts it. Evaluating ∇Φ at the face center or averaging across that face differs only at order h⁴ after multiplication by h². For fixed smooth fields the translation-invariant expansion can be differentiated. The two mixed derivatives in curl ∇Φ cancel. The [original and reconstructed loops](PRESSURE_CIRCULATION.md#what-a-face-value-means) both approximate curl to at least second order on that smooth coefficient. Acting on the **error** they therefore give O(h⁴) per area. The original loop on the **total** still has its own second-order sampling error.

Write the most general allowed scalar as

```text
Φ = a (uₓvᵧ − uᵧvₓ) + b (vₓ − uᵧ)² + c uₓ²
  + d (u uₓₓ + v vᵧᵧ) + e (u uᵧᵧ + v vₓₓ).
```

These five terms have units of inverse time squared. For one derivative on each factor, reflection flips both off-diagonal entries of ∇U and preserves the diagonal. Products mixing the two groups disappear. The diagonal leaves only uₓ² since vᵧ = −uₓ. Axis exchange permits uᵧ² + vₓ² and uᵧvₓ. The determinant and squared vorticity span these together with uₓ². With both derivatives on one factor, reflections and axis exchange allow the two displayed pairs and u vₓᵧ + v uₓᵧ, equal to the negative of the d pair. The three independent first derivatives and four independent second derivatives can be set freely at a point by the quadratic and cubic parts of a stream function. This proves independence, keeping all local terms, including total derivatives.

## A force error that every solution must have

In the [six R314 cross terms](COMPACT_MOMENTUM.md#six-responses-that-cannot-agree), take the stream convention U = (−ψᵧ,ψₓ). A cross term for p and q is the response to p+q less the two individual responses. The fourth column is the change to the **required correction**, with positive sign because the grid is allowed to exceed the exact acceleration by h² ∇Φ.

| Streams | Weight | Exact minus R301 | Added ∂ₓΦ |
|:---|---:|---:|---:|
| y, xy | −1/4 | 0 | 0 |
| y, xy³ | 1 | 0 | 6e |
| x, y⁴ | 1/4 | −4 | 0 |
| x, x⁴ | −1/4 | 0 | 24e |
| y², xy² | −3/2 | −2/3 | 8b |
| y², x³ | −1/2 | −2 | 12a + 24b |

The weighted sum must be zero by the [force, torque and work identity](COMPACT_MOMENTUM.md#a-direct-check-of-the-zero). The e terms cancel. This gives **0 = 1 − 6a − 24b**, or **a + 4b = 1/6**. The six responses allow a pure determinant term. They alone cannot settle all the equations.

Consider the dimensionless flow **u = (1−x)y, v = (x²+y²)/2**. Its divergence vanishes. At zero both velocities and their x derivatives vanish, so the d and e pairs contribute nothing to ∂ₓΦ. The determinant is x²−x−y² and the vorticity is 2x−1. Thus ∂ₓΦ = −a−4b = **−1/6**. The exact horizontal acceleration on x = 0 is y²/2, with mean h²/24. Every admissible solution gives h²/24 − h²/6 = **−h²/8**, in the opposite direction. This result is exact for this quadratic velocity because products have degree at most four and even total degrees cancel under a half-turn.

An earlier example in the [plan](r315/PLAN.md) used u = y and v = −x + x²/2. Its e term contributes −e because ∂ₓ(v vₓₓ) = −1 at zero. We caught the omitted term before solving and kept both checks. Only the first flow isolates the forced combination for arbitrary e.

## A correction that satisfies every equation

The [exact calculation](../../physics_first/gradient_momentum.py) found **Φ = det(∇U)/6**. The other four coefficients are zero. The determinant is unchanged by adding a constant velocity or rotating the axes. It vanishes for parallel shear, where the velocity gradient has rank at most one. This describes the leading error only. Higher orders may still depend on travel speed and orientation.

We kept all 210 signed product columns of [R314](COMPACT_MOMENTUM.md#how-the-exact-calculation-found-the-six-pairs). In the 22 equations of total velocity degree three, put **minus** the five scalar derivatives on the left. The right side stays exact minus R301. Two derivatives in Φ and the outer derivative require three in all, so the degree-one equations stay unchanged. The same half-turn argument kills even degrees. Stream polynomials through degree four span all the required velocity derivatives. This matches the full order-h² response on smooth solenoidal data, including every mixed product.

| Constraint on Q and Φ | Rows | Added pivots |
|:---|---:|---:|
| Zero work on stored velocities | 1,004 | 131 |
| Zero total force in each direction | 128 | 4 |
| Zero torque on finite supports | 112 | 5 |
| Degree one | 6 | 2 |
| Degree three | 22 | 9 |
| **Total** | **1,272** | **151** |

All 1,272 equations hold by rational substitution. With 215 unknowns there are 64 free coordinates. The [prespecified order](r315/PLAN.md) puts the determinant first among the scalar columns. Zeroing free coordinates yields one example, with 24 nonzero signed reflection groups and **90 products per component**. Each velocity lies within two grid spacings along each axis of its output face. No coefficients were fitted to a flow.

To read the [witness](r315/witness.json), put a horizontal output face at zero. For each entry of `products`, multiply the velocities at the first two offsets by the signed rational number in the third slot and sum once. Offsets are in half spacings. Even-even denotes u and odd-odd denotes v. For instance the first term contributes −v(−h/2,−h/2)²/16 to Qₓ. Exchange axes and components for Qᵧ. Add Q/h to the [one-interval acceleration](FLUX_WORK.md#an-unexpected-identity-with-r297).

## Independent checks

The [checker](../../physics_first/gradient_momentum_check.py) reads only the signed products and the scalar data from the witness. It does not import the elimination code.

- **Arbitrary velocities.** Set both positive faces in each cell of a 5 × 5 block independently and allow outputs in two surrounding layers. Sum actual polynomial coefficients with absolute moment arms. Any pair in force or torque and any triple in work spans at most four cell indices per axis, so a translation puts it inside the block. Zero force removes the origin dependence of torque. All 416 horizontal and 416 vertical force coefficients, 431 torque coefficients and 1,304 work coefficients encountered cancel exactly. This uses no incompressibility assumption.
- **Applied balances.** Verify both [R304 inputs](ISOLATED_TORQUE.md) and their reflections at two moment origins. With ρ = 3 and h = 1/2, the divergent compact example gives kinetic work contributions −3/4 from momentum and +3/4 from density. Total force and torque are zero. On divergent periodic 3 × 2 and 7 × 9 grids the force and net work vanish, including when periodicity identifies distinct samples. No periodic torque is assigned.
- **Accuracy.** Integrate velocities and convective accelerations across actual faces, call the original R301 code and evaluate the scalar separately at opposite points. After polarization its degree is at most two, so the centered derivative is exact. All 18 pure and 146 mixed cases through total velocity degree four match on the two axes. Omitting Q misses 12. The two explicit force examples give the predicted −h²/6 errors at h = 1, 1/2 and 1/4. At h = 1 the first example gives +1/24 exactly, −7/24 on R301 and −1/8 with Q.
- **Smooth waves.** Use the [R312 two-wave field](../../physics_first/transport_moments.py) with analytic transverse means. Center the two faces and the loop separately on each of four fixed points. Apply each curl to grid acceleration minus exact face acceleration, keeping the entire stencil in the interior. The wider calculation uses signed complex frequencies independently of the sine product formulas. Maximum difference between precisions was 5.68 × 10⁻¹² or less, against 2 × 10⁻⁹ allowed.

The numbers below are dimensionless RMS / maximum norms at those four points, with h = 2π/n. Vector magnitudes combine both components. Each loop is divided by its area.

| n | Acceleration error | Original curl of error | Reconstructed curl of error |
|---:|---:|---:|---:|
| 96 | 0.0256912 / 0.0351130 | 0.00237312 / 0.00395916 | 0.00244533 / 0.00413565 |
| 192 | 0.00641597 / 0.00882794 | 0.000150421 / 0.000250562 | 0.000154604 / 0.000261141 |
| 384 | 0.00160364 / 0.00221015 | 0.00000943448 / 0.0000157092 | 0.00000969057 / 0.0000163631 |
| Final order | 2.000 / 1.998 | 3.995 / 3.995 | 3.996 / 3.996 |

## What the result buys

The [leading curl error](ELLIPTIC_TRANSPORT.md#from-acceleration-to-a-sign-prediction) in the earlier transfer could reverse the predicted growth of weak circulation. The example here eliminates that order of transport error while retaining the three global balances. Whether that improves the [actual sign counts](ELLIPTIC_RECONSTRUCTION.md#which-signs-changed) depends also on the size of the higher terms, the circulation measurement and stress.

At uniform pressure the acceleration error has no compensating pressure force. The smooth gradient in this result does not imply [exact discrete pressure cancellation](PRESSURE_CIRCULATION.md#why-every-such-measurement-fails-on-some-pressure). A global work identity does not supply a local kinetic energy flux, a stable evolution or a compressible total-energy equation. We stopped at feasibility. No transfer was designed, no solver was changed and no new water case or time step was run.
