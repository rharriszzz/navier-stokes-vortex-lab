# R336 · Does the neighbor estimate remove the false pressure rate?

[Assignment](../../../SESSION_HANDOFF.md#r336-assignment) · [R335 estimate](../WATER_COVARIANCE.md) · [R325 exact motion](../WATER_AVERAGES.md) · [R326 centered transport](../WATER_TRANSPORT.md)

Before measuring require one [ordered replay](../r335/REPLAY.md#run-in-order) from R330 through R335, all 157 targeted tests, successful exits, 18 byte matches and both signed R329 violations at 62 and 66 of −1.2390082702040672 × 10⁻⁵ Pa. Keep the full R329 driver stopped. Bind the inputs, plan, calculation, checker and preflight by digest. Use disk scratch, one numerical thread, 1,536 MiB address space and 420 s per command. Use one command per grid, in ascending order, since every directional difference requires new liquid inversions and Hessians. Preserve partial results on failure.

## Derivative and predictions fixed before measurement

Use the same smooth periodic wave, spacing h = 0.10 m/n and n = 64, 128, 256. Phase k = (i + 2j) mod n. Subtract R|w|²/2 and its matching rate from shifted total energy density and power with w = (1/16, 1/32) m/s. Use only U = (R,J), mean density and shifted internal energy per volume, and their rates V in a five-cell stencil. Invert for liquid pressure p. No physical pressure, phase, point samples, isobar or saved temperature in the reading. For gᵢ = DᵢU, bᵢ = DᵢV use centered differences across that cell. At fixed h let H = p″, T = p‴ in (R,J). Compute all terms in Pa/s.

    F = p′ V
    L = h²/24 Σᵢ T(V,gᵢ,gᵢ)       changing Hessian
    M = h²/12 Σᵢ H(gᵢ,bᵢ)         changing gradients
    Ė = L + M                      change in the R335 estimate
    S = F + Ė                      adjusted pressure rate

Evaluate each term on exact boundary rates, centered volume rates and their signed difference (centered minus exact). Consistently change the rates at all five cells. Keep the x and y spatial contractions separate from the two directions of transport. Require linear closure in rates and verify each local addition before comparing RMS. No pressure feedback.

Write the point state as q(θ), a = p′(q), θ = κ(x+2y), κ = 2π/(0.10 m), ω = κ(wₓ+2wᵧ). Subscripts θ indicate phase derivatives. The leading L and M for either transport rule are −5ω(κh)²/24 times

    T(qθ,qθ,qθ) = −a·qθθθ − 3 aθ·qθθ
    2 H(qθ,qθθ) = 2 aθ·qθθ

respectively. These follow by differentiating constant point pressure three times. Evaluate independently by Fourier differentiation of [R320 point data](../r320/isobar.csv). Their sum must agree with the negative R325 leading rate. For transport direction m = 1,2 the extra F has leading term −h² wₘ (mκ)³ a·qθθθ/6. Require agreement with R326 in both directions. Changes to L and M from the transport error start at fourth order since the rate difference and its smooth spatial gradient are already second order.

Predict fourth order for exact S and the change in Ė due to transport, second order for centered S and for centered minus exact S, both with the R326 transport coefficient. Require both resolved successive RMS orders within 0.25 of each predicted order for support. For cancellation also require exact RMS(S)/RMS(F) to shrink twice. For survival require the two adjusted transport predictions to be close. Call a prediction close below 1% RMS of measured values for the signed gap on 256². Report gaps for L, M and Ė separately. A missed prediction is a result to explain.

## Independent controls

* Check the R325 and R326 tables by phase. Rebuild the centered shared face transfers and the independent harmonic means and boundary rates. Check both periodic seams, x and y, reversal, inventories, kinetic split and signed pressure budgets. Keep the [R325 tolerances](../r325/PLAN.md#measurements-and-checks) and [R326 controls](../r326/PLAN.md#checks). Reproduce R335 pressures and Hessians. Use 10⁻¹⁸ SI for identities, local additions, reflection, reversal, datum changes and mean square balances. Test uniform liquid, mixed cubic pressure terms, independent gradient and Hessian changes and a nonlinear energy coordinate.
* Use 56 decimal digits. Recheck liquid inversion, analytic pressure derivatives, Hessian, third derivatives and derivative sums at 72 digits. Require positive heat capacity and stiffness, single-phase liquid, energy residual below 10⁻¹⁸ J/kg and the same R325 binary64 liquid checks, including 0.2 Pa/s on the full rates. Change J and its rate by 65536 times R and its rate, compensating the specific energy datum. Transform the derivatives too.
* At 72 digits difference the complete R335 pressure reading at U ± εV with ε = 10⁻¹⁰ s for both rules. Perturb all five means only to differentiate. Repeat with just the center and just the neighbors perturbed to isolate L and M in the estimate. Check the difference between the two rules as well. Use absolute decimal floors 10⁻⁷ Pa and 10⁻⁵ Pa/s for comparisons, including predictions against saved coefficients, precision and signs. Require relative agreement within 10⁻¹² for nonzero Hessian and third derivative entries across precisions. Leave unresolved orders blank. Archive signed fields, extrema and positions, sign counts, cross terms, RMS, orders, timings, figure and reproduction steps.

Stop at this instantaneous decision, changed or missing production failure, failed prerequisite or independent control, unresolved contradiction or resource limit. Keep the volume baseline, full inversion and [R323 rejection](../ISOBAR_MOMENTS.md). No production edit or qualification, pressure feedback, flux or storage redesign, fit, Q, new vortex, stress, wall, release, time advance, 3D or FEM.
