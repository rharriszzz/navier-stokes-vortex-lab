# The longer transfer corrected 400 of 476 wrong signs in a circular vortex

**Scientific R303 · R319–R320 · 17 December 2026.** At one instant in a smooth vortex, the [R302 momentum rule](TWO_INTERVAL.md) with face averages reduced wrong signs of vorticity change from **476 to 76** among the original 3,560 cells, with no new reversals. Radial acceleration RMS fell from 0.000261 to **0.000148 m/s²**, below the 0.001 limit. We stopped for review before any wall, water release or time advance.

A water parcel travels along a circle of constant vorticity. Its direction changes as it goes, but carrying the vorticity around the circle should give zero local change. Viscosity weakens the center and feeds the surrounding ring. Near the transition at about 8.92 mm the viscous signal is so small that even the reduced transport error can reverse its sign. All 76 remaining reversals lie between **8.742 and 9.092 mm** from the axis.

![The original grid has broad arcs of false decay and growth. With longer transfers these shrink to a narrow band near the radius where the diffusion curve crosses zero.](r303/signs.png)

The black line joins the integrated diffusion rates for the sampled cells. Each dot gives the new total at a cell near the transition. Symmetry puts several dots on top of each other. For the R302 face averages, adding the predicted leading advection error to the reference gets the computed sign right in **all 3,560 cells**, including every wrong sign.

[Signed rates and checks](r303/controls.json) · [Cell fields](r303/core.npz) · [Replay](r303/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What made the difference?

One interval means λ = 0. Two intervals use the weight λ = −1/6 derived for straight shear, unchanged here. Each row uses the same pressure potential and stress formula and the same integrated diffusion reference. Corrections and new errors are relative to the original [R297 midpoint result](DISK_CIRCULATION.md). Rates are fractional changes in circulation per second.

| Input | Intervals | False growth | False decay | Wrong | Corrected | New | RMS error (s⁻¹) | Max error (s⁻¹) | Above 0.02 s⁻¹ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Midpoint | One | 176 | 300 | 476 | 0 | 0 | 0.007785 | 0.021065 | 24 |
| Midpoint | Two | 36 | 36 | 72 | 404 | 0 | 0.001179 | 0.003286 | 0 |
| Face mean | One | 176 | 308 | 484 | 0 | 8 | 0.007923 | 0.021601 | 56 |
| Face mean | Two | 40 | 36 | 76 | 400 | 0 | 0.001323 | 0.003833 | 0 |

**The longer transfer accounts for the improvement.** Face averaging alone added eight false decays. With two intervals, midpoints gave four fewer wrong signs than face means. Face averages have a separate physical advantage. They make the initial mass balance agree with the divergence-free continuum flow to roundoff. The largest absolute face density rate divided by density was 0.000423 s⁻¹ for midpoints and 1.25 × 10⁻¹³ s⁻¹ for face means. Both calculations include that rate when converting momentum to velocity.

### Which force changes the sign?

Cell 27695, at (9.84375, 3.59375) mm, should gain vorticity at **+0.0191315 s⁻¹**. It was the [R296 worst cell](DISK_SPOKES.md#which-force-changes-the-sign). The table gives signed contributions to its measured rate. The pressure loop closed exactly here. Across the mask the maximum pressure contribution was below 2.80 × 10⁻¹⁴ s⁻¹. Viscosity by itself gave every sign correctly, with maximum error 0.00003483 s⁻¹ for midpoints and 0.00005331 s⁻¹ for face means.

| Input | Intervals | Pressure | Advection | Viscosity | Total |
|---|---|---:|---:|---:|---:|
| Midpoint | One | 0 | −0.0210467 | +0.0191137 | −0.0019330 |
| Midpoint | Two | 0 | −0.0032686 | +0.0191137 | +0.0158451 |
| Face mean | One | 0 | −0.0215703 | +0.0191010 | −0.0024693 |
| Face mean | Two | 0 | −0.0038024 | +0.0191010 | +0.0152986 |

The largest absolute errors occurred at symmetry partners of that cell, 18043 at (3.59375, −9.84375) mm for midpoints and 32132 at (−3.59375, 9.84375) mm for face means. For a surviving reversal, take cell **31012** at (−3.59375, 8.28125) mm. Its expected +0.0011953 s⁻¹ is small. With R302 face means, zero pressure, −0.0023498 advection and +0.0011730 viscosity give **−0.0011768 s⁻¹**. The 0.02 s⁻¹ scale in the first table compares [time integrators](DISK_MASS_BALANCE.md#the-matched-12-ns-comparison) in a different experiment. That gate remains untested here.

### Radial balance

Use the [R297 radial reconstruction](DISK_CIRCULATION.md#operator-and-checks-chosen-before-the-smooth-comparison) only for this diagnostic. Each edge carries one component. To take a radial dot product, interpolate the other from the four nearest perpendicular edges. The native columns use only the actual stored components. Every entry except the count is in m/s². The radial gate applies to the RMS over 57,896 original edges within 30 mm.

| Input | Intervals | Inviscid native RMS | Total native RMS | Total radial RMS | Max radial magnitude | Edges above 0.001 |
|---|---|---:|---:|---:|---:|---:|
| Midpoint | One | 0.00018809 | 0.00085165 | 0.00026055 | 0.00103342 | 236 |
| Midpoint | Two | 0.00004667 | 0.00083193 | 0.00006309 | 0.00024329 | 0 |
| Face mean | One | 0.00024458 | 0.00086576 | 0.00034053 | 0.00133922 | 2,516 |
| Face mean | Two | 0.00010771 | 0.00083744 | 0.00014807 | 0.00055004 | 0 |

The native total includes tangential slowing from viscosity. With R302 face means the largest radial residual was inward at (5.78125, 0) mm. The signed circulation rates above use no transverse reconstruction.

## Prediction before measurement

Take the [R297](DISK_CIRCULATION.md#why-an-error-can-survive-exact-pressure-cancellation) velocity **u** = (−y f(s), x f(s)), with s = x² + y² and vorticity g = 2(f + s f′). Primes are derivatives in s. The advective acceleration points outward in the local velocity equation and balances the inward pressure force. Its curl must vanish. Define X = xy(x²−y²) = r⁴ sin(4θ)/4. The predicted discrete advective curl at a cell center is

```text
C a = h² X [ B + m M + λ L ] + O(h⁴)
B   = 4 f f‴/3 − (g f″)′ + 4 (g f)‴/3
M   = 4 f f‴/3 − (g f″)′/3
L   = 16s f f⁗ + 48s f′ f‴ + 32s (f″)² + 76 f f‴ + 172 f′ f″ .
```

Here m is zero for midpoint velocities and one for transverse face averages. Divide the leading curl by g for the fractional circulation rate. Both initial circulation estimates per unit area equal g to order h². Since the continuum advective curl vanishes, the denominator error enters this rate at order h⁴.

**Original term B.** For λ = 0 the [R301 identity](FLUX_WORK.md#an-unexpected-identity-with-r297) gives R297 on identical data, including divergent samples. Compute acceleration as (momentum rate − velocity × face density rate)/ρ. A uniform density at this instant does not imply a zero density rate. The kinetic gradient drops out of the loop. The remaining curl is minus the centered divergence of cell vorticity times the pair of cell velocities. R297 gives the three terms of B from the discrete loop, transverse interpolation and centered differentiation respectively.

**Input term M.** A transverse face average adds h² **w**, where **w** = (∂yy u, ∂xx v)/24, plus terms of order h⁴. Only the continuum response enters at this order. Varying −div(g **u**) gives −div(**u** curl **w**) − div(g **w**). Write

```text
curl w = T = f′/2 + s f″ + (x⁴+y⁴) f‴/3
24 w   = (−y (6 f′ + 4 y² f″), x (6 f′ + 4 x² f″)).
```

Differentiating along the circle kills the radial terms of T. The two divergences with their minus signs give X times 4 f f‴/3 and −(g f″)′/3. The same T appears once in the midpoint loop through the centered difference and once more with transverse means. The actual circulation divided by area averages g over the cell, giving g + h² Δg/24 + O(h⁴). The measured loop bias per area is therefore h² [(1 + m) T − Δg/24] to leading order. A true line integral would average each component **along** the edge.

**Flux term L.** [R302](TWO_INTERVAL.md#which-weight-cancels-the-error) leaves the mass rate unchanged. Divide its additional momentum flux by density and λh². Only the leading velocity samples enter, independently of m. For component i and transport direction j this gives

```text
Pᵢⱼ = uⱼ ∂ⱼⱼuᵢ + (∂ⱼuⱼ)(∂ⱼuᵢ)/2            (no sum)
Hᵢ  = Σⱼ [uⱼ ∂ⱼⱼⱼuᵢ + 3(∂ⱼuⱼ)(∂ⱼⱼuᵢ)/2 + (∂ⱼⱼuⱼ)(∂ⱼuᵢ)/2]
X L = ∂y Hₓ − ∂x Hᵧ .
```

For example ∂x u = −2xy f′ and ∂xx v = 6x f′ + 4x³ f″. Applying the product rule with ∂x f = 2x f′ and ∂y f = 2y f′ gives L above. At λ = −1/6 the fourth derivatives cancel, leaving

```text
midpoint    B − L/6     = (2/3)[s(f′ f‴ + (f″)²) + 11 f′ f″]
face mean   B + M − L/6 = (2/3) f f‴ + 6 f′ f″ .
```

For the untapered Gaussian core, f = F ∫₀¹ exp(−ts/a²) dt, with F = Γ∞/(2πa²). Successive derivatives alternate in sign. The face-mean coefficient is strictly negative. Thus even the conservative face data with R302 predict alternating errors around a circle. Expect a factor near nine on dividing h by three where the leading term survives. The straight shear cancellation alone cannot remove this error.

## Comparison fixed before the run

Keep the R297 and R302 controls and thresholds. Recover the 476 midpoint errors at zero weight on the same 3,560 strong cells. Compare λ = 0 and −1/6 for both inputs on the original 225² square. Keep pressure, stress, the original integrated diffusion reference, the signed unfiltered loop, and all 57,896 edge identities within 30 mm. Check the face integrals independently with a stream function and the true circulation by both line and area integration. Keep the 0.001 m/s² radial RMS gate and report the stored components separately. Treat 0.02 s⁻¹ only as a diagnostic scale.

For the curl check use h/3 on a centered patch. Odd refinement puts a fine cell center at every original strong cell center. Keep a margin wider than the stencil and compare the same locations without interpolation. No fit or projection. Stop at a failed prerequisite or radial gate, or after this static comparison for review. No wall, compressible release or time step.

## How closely did the errors follow the prediction?

The original spacing h is 0.3125 mm. The second grid uses h/3 at the same 3,560 physical locations. Curl is the circulation rate per unit area in s⁻², before dividing by the measured initial vorticity. Order is the logarithm of the RMS ratio divided by log 3. The last two columns compare the signed fractional rates to the leading prediction, using the norm of the residual divided by the norm of measured advection.

| Input | Intervals | Curl RMS at h | Curl RMS at h/3 | Ratio | Order | Residual at h | Residual at h/3 |
|---|---|---:|---:|---:|---:|---:|---:|
| Midpoint | One | 0.0953731 | 0.0106175 | 8.983 | 1.998 | 0.209% | 0.023% |
| Midpoint | Two | 0.0142992 | 0.0015557 | 9.192 | 2.019 | 2.210% | 0.251% |
| Face mean | One | 0.0967846 | 0.0107797 | 8.978 | 1.998 | 0.261% | 0.029% |
| Face mean | Two | 0.0157803 | 0.0017212 | 9.168 | 2.017 | 1.922% | 0.218% |

The two spacings support **second-order curl error in circular flow** for both rules. R302 reduces the coefficient. Its [fourth-order behavior on parallel layers](TWO_INTERVAL.md#measured-error-in-the-layers) depended on the geometry. For both one-interval cases and the two-interval face means, the leading term plus the integrated reference predicts every computed sign. For the two-interval midpoint samples that approximation misses four signs.

### How much circulation do the samples represent?

An independent stream function gave the same face means within 6.90 × 10⁻¹⁵ m/s on both grids. Integrating velocity along the four edges agreed with the Gaussian area integral within 7.20 × 10⁻¹⁴ relative. The measured loop uses the actual stored samples, so it has a larger, predictable bias. Units below are parts per million relative to the true integral. The prediction error is the largest absolute residual after subtracting the leading bias.

| Stored input | Minimum bias | Maximum bias | RMS bias | Prediction error at h | Prediction error at h/3 |
|---|---:|---:|---:|---:|---:|
| Midpoint | −52.02 | +51.09 | 27.72 | 0.02783 | 0.000344 |
| Face mean | −102.15 | +99.43 | 55.25 | 0.10018 | 0.001237 |

Both momentum rules use the same initial loop for each input. The changes in sign between rules therefore come from the accelerations. All prerequisites and radial checks passed. The code leaves the original R294 solver and R297 and R302 archives unchanged.

## Decision

**Stop for review.** A small rate near the diffusion transition can still have the wrong sign. These measurements describe a spatial operator on prescribed smooth data at one instant. Stability, wall torque, compressible energy transport and the time-dependent water experiment remain open.

The [next check](../../SESSION_HANDOFF.md#next-task) asks whether longer momentum transfers can change the total angular momentum of an isolated patch with no external torque. Conserving linear momentum and kinetic energy alone cannot settle that question. A symmetric circular vortex could hide a defect that an asymmetric flow would expose.
