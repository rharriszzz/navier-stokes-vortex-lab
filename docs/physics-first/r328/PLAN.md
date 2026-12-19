# R328 · Mechanical effect of pressure inferred from water cell averages

[Assignment](../../../SESSION_HANDOFF.md#historical-r327-mechanical-question-completed-by-scientific-r328) · [R294 pressure force](../VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) · [R325 means](../WATER_AVERAGES.md) · [R327 decision](../WATER_ENERGY.md)

Fix this plan and the source and data digests before measurement. Replay R308 through R327 once in order, including the earlier checks in R308. Require tests, byte comparisons, successful exits and the R325–R327 verified completion records with elapsed time and peak RSS. Preserve any failure and inspect the service and logs before further action. Use disk scratch, one numerical thread, 1,536 MiB address space and 420 s per new command. Stop at the static mechanical comparison, a failed prerequisite or independent control, unresolved contradiction or resource limit. No pressure correction, flux or storage redesign, fit, production edit, Q, new vortex, stress, wall, release, time advance, 3D or FEM. Retain the volume baseline and the [R323 rejection](../ISOBAR_MOMENTS.md).

## Test and predictions

Use the inviscid R325 wave, L = 0.10 m, n = 64, 128, 256, h = L/n, κ = 2π/L, t = κh, θ = t(i+2j), T = 293.15 + 2 cos θ K. Use the saved mean density R, shifted internal energy per volume J and pressure bias P at 101325 Pa physical pressure. Subtract the exact mean kinetic energy R|**w**|²/2 with **w** = (1/16,1/32) m/s. Use no pressure rates, midpoint EOS or transport errors in the force.

For m = 1, 2 at the positive x and y faces take F = (Pₖ − Pₖ₊ₘ)/h and a = 2F/(Rₖ + Rₖ₊ₘ). Physical values are zero. Around the square of centers k → k+1 → k+3 → k+2 → k, sum h times the oriented components. Expect exact cancellation for F. For a, measure the circulation rate and its quotient by h², the discrete curl. A common phase gives zero continuous curl. Test for a discrete signal.

Let r be point density and b the R325 leading bias divided by t². Use the 256-point cosine series for r and b, differentiated with respect to phase. At the **face midpoint** predict F = −m κ t² b′ and a = F/r to leading order. For the acceleration loop predict at its **center**

    circulation rate = (t⁶/2) d/dθ [(b′ r″ − b″ r′)/r² + b′ (r′)²/r³] + O(t⁸).

This follows from comparing each edge to the integral of −dP/R. Expect second-order acceleration, fourth-order curl and sixth-order circulation rate. Use observed orders without fitting. Call each leading description close if the finest RMS of the signed gap is below 1% of the measured RMS. Report each axis separately. For the overall acceleration use the square root of the sum of both mean squares on their own face lattices. Do not form a pointwise vector from offset samples.

## Controls and resolution

* Use 56 decimal digits. Repeat face and loop arithmetic at 72 digits. Require agreement, offset invariance, periodic net force, kinetic work, zero force loop, reference-density subtraction in the acceleration loop, reflection and the kinetic split within 10⁻¹⁸ in SI units. Check uniform liquid, constant pressure and density separately, a quadratic pressure potential, a known nonzero signed loop, and a manufactured smooth wave with an analytic leading coefficient. Require exact identities within 10⁻¹⁸ and analytic trigonometric checks within 10⁻¹². Check both seams on a literal two-dimensional square with the R294 gradient and density operators in extended precision.
* Independently integrate the R320 table with the R325 Fourier square factors. Check R,J within 10⁻¹² kg/m³ and 10⁻⁶ J/m³. Invert those means after shifting the energy by 65536 J/kg and compensating the datum. Require pressure agreement to 10⁻¹² Pa and energy residual below 10⁻¹⁸ J/kg. Compare forces and acceleration from both evaluations and from the R294 square at the floors below. Check the predicted center derivative against the R325 leading rate to 10⁻⁵ Pa/s. Never integrate a rate.
* Use sign and order floors of 10⁻⁸ N/m³ for F, 10⁻¹¹ m/s² for a, 10⁻¹⁸ m²/s² for the acceleration loop and 10⁻¹¹ s⁻² for curl, absolute throughout. Report unresolved signs and omit orders at or below the floors. Record the signed fields, extrema, RMS, signs, orders, discrepancies, checks and replay. Decide whether the pressure would accelerate water locally or generate circulation, even if total force and work vanish. Make no prediction of a finite-time velocity.
