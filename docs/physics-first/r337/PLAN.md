# R337 · Can more accurate transport keep the pressure reading steady?

[Assignment](../../../SESSION_HANDOFF.md#r337-assignment) · [Mass moments](../ISOBAR_MOMENTS.md) · [Exact rates](../WATER_AVERAGES.md) · [Volume baseline](../WATER_TRANSPORT.md) · [Pressure derivative](../WATER_COVARIANCE_RATE.md)

Before the new measurements require one [ordered R336 replay](../r336/REPLAY.md#run-in-order) including R330 through R335. Require seven verified completions, 179 tests, 21 byte matches and both production violations of −1.2390082702040672 × 10⁻⁵ Pa at 62 and 66. Leave the R329 driver stopped. Bind the plan, inputs, calculation, driver and preflight by digest. Use a fresh disk directory, one numerical thread, 1,536 MiB address space and 420 s per command. Check compatibility first. Use separate sequential commands for the three grids and preserve partial results.

## Compatibility before the wave

Apply −wᵢ times the centered derivative with offsets (−2,−1,1,2) and weights (1,−8,8,−1)/(12h) to density R and shifted internal energy per volume J. At the positive face the equivalent scalar weights at (−1,0,1,2) are (−1,7,7,−1)/12. Shared transfers carry each scalar times speed. Include absolute constant pressure work wᵢp and the matching kinetic flux. At uniform velocity the mean kinetic density is K R where K = |w|²/2, so its flux and rate are K times those of mass. Check staggered kinetic storage separately by averaging to momentum faces and sharing back with its own matched flux.

On an isolated variation subtract the translating exterior everywhere. Since each face weight sum is one, predict first mass moment rates equal to the integrated R294 momenta and zero torque. Check the actual staggered momentum rates, cross transfers, zero acceleration, absolute pressure work, both kinetic splits and inventories. Use exact fractions for the [R323 patterns](../r323/PLAN.md) including the two water cells and the cubic case. Check uniform input, axis exchange, displacement, two origins, reversal, single cell, axial motion and crossing both periodic seams. Allow two extra layers of unchanged exterior for the displaced case. Check finite receipts without wrap before evaluating moments. Compare to the saved centered moments and retain the nonzero R322 counterexample. Stop on verified incompatibility. This test prescribes no motion at variable velocity.

## Predictions fixed before measurement

Use only the R325 wave and its 64², 128², 256² means and exact boundary rates, h = 0.10 m/n, w = (1/16,1/32) m/s. Keep the R326 centered volume baseline. Use the R336 five-cell pressure derivative with the **same** chosen rate at all five positions. Compute the changes to the Hessian and gradients separately. Keep the original centered differences in the pressure estimate. Compare full and adjusted readings with exact motion, both totals and their signed differences from exact motion. Save both scalar errors, shifted total energy errors, directional contributions, pressure sums, extrema, signs, cross terms, RMS, orders and signed gaps from prediction.

Let θ = κ(x+2y), κ = 2π/(0.10 m), t = κh, ω = κ(wₓ+2wᵧ). Primes below mean phase derivatives. Use Fourier derivatives of the R320 point series q = (ρ,ρ(e−e₀)) and point pressure gradient c. The derivative's first missed moment gives the added rate of U = (R,J) for direction m = 1,2

    ΔVₘ = wₘ (mκ)⁵ h⁴ q⁽⁵⁾/30 + O(h⁶).

Project each leading term on c to predict the added pressure rate. The estimate changes this projection only at order six because its prefactor is h² and ΔV is smooth. Compare the actual rates also to the finite-spacing Fourier response with both square sinc factors and symbol (8 sin z − sin 2z)/(6h).

Predict the adjusted exact rate separately. Put a = 5/24, b = 91/5760 and H = p″ in stored coordinates at the **point** state. Expand the mean as q + a t² q″ + b t⁴ q⁽⁴⁾. Expand the original centered gradient in the estimate through its first error. Use Hq′ = c′ and the derivative of this identity to eliminate the pressure third derivative. The adjusted exact rate at leading order is −ω t⁴ times the phase derivative of

    b c·q⁽⁴⁾ + (31/96)c′·q‴ + a² [c″·q″ − H(q″,q″)/2].

Differentiate this coefficient on all 256 point positions before sampling the three grids. Fifth derivatives amplify rounding in the original extended-precision cosine. After the moment checks, evaluate those same R320 point states using decimal cosines and analytic pressure slopes. Check against the printed half-wave within 10⁻¹² kg/m³, 10⁻⁶ J/m³ and 10⁻⁸ relative for the pressure derivatives, check Hq′ = c′ within 10⁻¹⁸ and save the coefficients before measuring any grid. Keep the original printed point series for the separate finite-spacing symbol check. Sum the two leading contributions for the adjusted total. No fits or wave information in the pressure reading.

Expect order two for baseline errors and the fourth-order transport total **with uniform-cell pressure**, four for new scalar errors, both added pressure rates and the adjusted exact and total rates, six for the transport change in the estimate. Call a predicted order supported when both resolved successive RMS orders are within 0.25. Call a prediction close if the RMS signed gap is below 1% of measured RMS on 256². Compare RMS magnitudes for dominance and check signed reinforcement separately. A missed prediction is a finding to explain.

## Independent controls

* Require exact polynomial and isolated balances. Test the derivative through degree four and the sign of the fifth-degree miss. Check manufactured harmonics and the adjusted coefficient on a curved isobar. Compare shared cuts to the direct two-dimensional stencil including both seams. Require 10⁻¹⁸ SI for identities, inventories, reflection, reversal, kinetic split, change of energy datum by 65536 J/kg, signed sums and mean squares.
* Keep [R325 limits](../r325/PLAN.md#measurements-and-checks) for independent means and rates. Use 10⁻¹¹ kg/m³/s and 10⁻⁵ W/m³ for scalar signs and orders, 10⁻⁷ Pa and 10⁻⁵ Pa/s for pressure and rate. Values at or below the floors remain unresolved. Keep [R336 controls](../r336/PLAN.md#independent-controls) including 56 and 72 digits, liquid branch, HEOS, uniform and mixed terms. Recompute the R335 Hessian and R336 third derivatives, and compare the exact and centered rates with their archives. Check the fourth-order total and the added rate by symmetric differences of the complete reading at ±10⁻¹⁰ s times each input direction. These perturbations only differentiate the reading.
* Independently rebuild rates, sums, signs, cross terms, RMS, orders and the decision from the archives. Save the signed profiles, controls, timings, figure, report and replay instructions.

Stop at the instantaneous decision, verified incompatibility, changed or missing production failure, failed prerequisite or independent control, unresolved contradiction or resource limit. Keep R323, full inversion and the volume baseline. No production change or qualification, variable-velocity flux or storage design, pressure feedback, fit, Q, new vortex, stress, wall, release, time advance, 3D or FEM.
