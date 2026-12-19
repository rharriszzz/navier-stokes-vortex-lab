# R326 centered transport of water cell averages, fixed before measurement

[Assignment](../../../SESSION_HANDOFF.md#historical-r325-transport-question-completed-by-scientific-r326) · [R325 cell averages](../WATER_AVERAGES.md) · [R320 point states](../WATER_TRANSLATION.md) · [R323 decision](../ISOBAR_MOMENTS.md)

Replay R325 and its prerequisites before measurement. Require positive evidence of completion, elapsed time, peak RSS, exit status and all comparisons for the R325 replay. Keep the original monitoring gap in the record. Bind the inputs and this plan by digest. One numerical thread, disk scratch, at most 1,536 MiB address space and 420 s per new command. Stop at the instantaneous comparison, a failed prerequisite or independent control, unresolved contradiction or resource limit. No flux or storage redesign, fit, production change, Q, new vortex, stress, wall, release, time advance, 3D or FEM. The R323 rejection stands.

## Comparison

Use the R325 square of side 0.10 m at n = 64, 128, 256, h = 0.10/n, κ = 2π/0.10 and θ = κ(x+2y). Centers (ih,jh) sample the wave T = 293.15 + 2 cos θ K translating at (u,v) = (1/16,1/32) m/s with physical pressure 101325 Pa. Import its signed mean density R, mean shifted internal energy per volume J and exact boundary rates. The two exact directional rates are equal because u = 2v. Check this split independently by integrating and differentiating the Fourier series of the R320 input table.

In each direction multiply the adjacent arithmetic means of R and J by the speed. Difference the shared face fluxes. Use physical pressure work and kinetic energy |w|²R/2 with the same transport as mass. No inferred pressure in momentum. Apply the **same** local pressure differential at (R,J) to exact rates, centered rates and their difference. Save the signed results by phase, including x and y contributions, both scalar effects in the original datum, RMS, extrema, orders, sign comparisons, cancellation and the mean square cross term. Never insert the R320 point-state rates into this budget.

For m = 1,2 with speed w = u,v the leading transport error in pressure rate is

    −h² w (mκ)³ B [3 G″ r_θ r_θθ + G‴ r_θ³]/6.

Here r, G(r) = r(e−e₀) and B = pₑ/r are center quantities on the physical isobar. Derive this prediction by centered differencing. Check the full chain rule independently with third Fourier derivatives of r and G from R320. Combine the prediction with the saved R325 leading reference only for the centered total. Report signed measured minus predicted fields. Call the approximation close if transport in each direction, summed transport and the centered total have RMS gaps below 1% of the respective measured RMS on 256².

## Checks

* Use 56-digit decimal arithmetic. Check both seams, independent receipts and direct centered differences, velocity reversal, adding 65536 J/kg to the energy variable, the kinetic split and periodic mass, momentum and energy sums to 10⁻¹⁸ in SI units. Require the same tolerance for pressure budget closure, including the scalar terms, before rounding. Verify uniform, affine and quadratic manufactured cases against the analytic Fourier response to 10⁻¹². Check a uniform water state too.
* Keep R325 limits on independent harmonic means and rates in each direction, 10⁻¹² kg/m³, 10⁻⁶ J/m³, 10⁻¹¹ kg/m³/s and 10⁻⁵ W/m³. Recheck the saved thermodynamic states and reference rate. Check analytic rates by symmetric pressure inversions at ±10⁻¹⁰ s along the centered and transport directions, with no time advance. Compare independent liquid HEOS derivatives on the same means following R325, including its 0.2 Pa/s binary64 rate limit. R325 pressure and rate floors of 10⁻⁷ Pa and 10⁻⁵ Pa/s apply to decimal cross-checks, including the independent leading prediction. Treat rates at or below the floor as unresolved and omit corresponding orders. Compare positive, negative and unresolved phases. Save controls, signed fields, figure, timing and replay.
