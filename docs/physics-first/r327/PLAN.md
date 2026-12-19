# R327 · Comparing the two energy fluxes on identical cell averages

[Assignment](../../../SESSION_HANDOFF.md#historical-r326-energy-question-completed-by-scientific-r327) · [R320 rules](../WATER_TRANSLATION.md) · [R325 means](../WATER_AVERAGES.md) · [R326 baseline](../WATER_TRANSPORT.md)

Fix this plan and the input digests before measuring water. Replay R308 through R326 once in order, including the earlier checks in R308. Require the tests and file comparisons, successful exits and both R325 and R326 completion records with elapsed time and peak RSS. Preserve any missing or failed record and inspect the service and logs before proceeding. Use one numerical thread, disk scratch, 1,536 MiB of address space and 420 s per new command. Stop at the instantaneous comparison, failed prerequisite or independent control, unresolved contradiction or resource limit. No new flux design, storage change, fit, production edit, Q, new vortex, stress, wall, release, time advance, 3D or FEM. Retain the [R323 rejection](../ISOBAR_MOMENTS.md).

## Fixed inputs and predictions

Use the R325 inviscid square of side L = 0.10 m, n = 64, 128, 256, h = L/n, κ = 2π/L, θ = κ(x+2y) and T = 293.15 + 2 cos θ K. Use its full signed density and shifted energy means R,J and exact boundary rates. Each direction gives half the exact rate at velocities (1/16,1/32) m/s. Use physical pressure 101325 Pa for work and |**w**|²/2 times transported mass for kinetic transport. No pressure feedback. Use R326's differential A,B at each mean state. Keep the earlier point rates out of this budget.

For normal speed w, bar denoting the adjacent arithmetic mean, S = J/R and Δ the right minus left jump, subtract the volume flux w bar(J) from the specific flux w bar(R) bar(S). Expect −w ΔR ΔS/4. Independently difference this jump product and compare to the difference of the two rates. With direction factor m = 1,2 let H = h² w (mκ)³. For point density r, shifted energy I and s = I/r, primes denoting phase derivatives, predict

    volume energy error   −H I‴/6
    specific minus volume  H (r″ s′ + r′ s″)/4
    added pressure         −H (A r‴ + B I‴)/6 for volume, plus B times the change for specific.

These leading terms use center sensitivities. Check third derivatives against the R326 leading pressure field and the product derivative using both I/r and independent harmonics of s. Record measured minus predicted fields. Call a leading description close if the finest RMS discrepancy is below 1% of measured RMS for x, y and their sum for each rule and their difference, separately for energy and added pressure.

## Independent checks and decision

* Use 56 digits. Compare both seams, opposing deposits, periodic inventories, kinetic and pressure work, reversal, shifting S by 65536 J/kg, independent flux and rate differences, pressure budgets and saved R326 fields to 10⁻¹⁸ in SI units. Repeat face and rate arithmetic at 72 digits. Use uniform water and uniform, proportional, affine with intercept and quadratic manufactured states. Require analytic controls within 10⁻¹². Include a literal two-dimensional periodic test.
* Recheck the exact means and both exact rates with the R325 independent Fourier integrals and limits. Compare the saved differential with liquid HEOS at every distinct mean, using R325 limits on phase, pressure, temperature, derivatives and projected rate. Check the pressure rate change with symmetric energy perturbations along the flux difference at ±10⁻¹⁰ s. The R326 replay already checks the volume directions. Limit the new derivative and independent leading discrepancies to 10⁻⁵ Pa/s or 10⁻⁵ W/m³.
* Save signed errors relative to exact motion, extrema, RMS, refinement orders, signs and local improvements. Use 10⁻⁵ W/m³ and 10⁻⁵ Pa/s as sign and improvement floors, and omit orders at or below each floor. Compare errors in J in the original R325 datum. Also compare (δJ̇ − S δṘ)/R in W/kg, invariant to a change of datum, with a 10⁻⁸ W/kg floor. Decompose the change in mean square pressure error between the energy term alone and its cross term with density. Report whether a lower pressure error also improves energy transport on all three grids. Recommend further testing based on both quantities, without inferring general superiority from this wave.
