# R330 · Which operation changed the pressure?

[Assignment](../../../SESSION_HANDOFF.md#r330-assignment) · [R329 limits](../r329/PLAN.md) · [Failure](../r329/failure.txt) · [Two input paths](../r329/REPLAY.md#what-the-check-compares)

Fix this plan before measuring. Check the R329 source and data chain, transcripts, exits, replay evidence and 18 preflight tests. Use the same water Python and libraries, disk scratch, one numerical thread, 1,536 MiB address space and 420 s per command. Stop at diagnosis, a different or missing failure, failed prerequisite or independent control, unresolved contradiction or resource limit. Preserve the failure and limits. No R329 driver, other grid measurement, mechanics, correction, production edit, flux or storage redesign, fit, Q, new vortex, stress, wall, release, evolution, 3D or FEM.

## Fixed experiment

Use only n = 128, k = (i + 2j) mod 128, on the R325 wave with constant physical pressure 101325 Pa. Keep its means, 293.15 K reference, exact mean kinetic subtraction and shifted internal energy datum. Check the phase sequence, reflection, compensated 65536 J/kg shift, kinetic subtraction and density reconstruction at the R329 10⁻¹⁸ SI tolerance. Evaluate the direct and repacked inputs in R329 order with the unchanged Liquid.thermo. Subtract the exact binary64 outputs as decimals. Require the archived maximum 1.2390082702040672e-05 Pa at the precision of the original check. Keep every signed difference, including every violation of the original strict < 10⁻⁵ Pa test. This is the target failure.

Require identical binary results for reflected phases, reversed batch and call order, fresh one-element calls and scalar reconstruction with fresh liquid states. Record both increments, actual tangent locations, raw pressure and energy derivatives, native pressure derivatives and signed outputs with round-trip precision. At violating phases also exchange just one increment at a time, checking both orders. These exchanges diagnose the nonlinear response without introducing another wave.

## Controls

* Keep direct conversion below 10⁻¹⁵ kg/m³ and 10⁻¹¹ J/kg, repacked conversion below 2 × 10⁻¹³ kg/m³ and 2 × 10⁻¹¹ J/kg. Require the direct conversion effect below 10⁻⁸ Pa. Keep the R329 direct solver comparisons with both the unrounded and directly rounded decimal readings below 10⁻⁵ Pa. Report the repacked solver error on its own exact input separately. Do not subtract a common pressure bias to obtain a pass.
* Use R329's 56-digit centered differences with step 10⁻¹⁰ and repeat with 72 digits and 10⁻¹². Require pressure agreement within 10⁻¹² Pa on unrounded and both exact binary inputs, including decimal evaluations at actual binary tangent locations. Check the independent Helmholtz series at ambient and phases 0, 16, 32, 64 and each violation to 10⁻¹² relative. Check the transformed decimal differential to 10⁻¹⁸ Pa.
* Re-invert all 65 distinct means to 10⁻¹² Pa and energy residual below 10⁻¹⁸ J/kg. Keep the R329 independent HEOS path and endpoint checks on both routes, with eight quadrature nodes, 0.003 Pa and 10⁻⁷ K. Require liquid phase, positive heat capacity and stiffness. Check independent HEOS pressure derivatives at fixed energy and fixed density to 10⁻⁸ relative and their contraction against the binary result within 10⁻⁵ Pa. Require the signed difference of the native contractions to match the measured difference to 10⁻⁸ Pa.

## Attribution in Pa

Use repacked minus direct throughout. Write x = (dr,de) and let C be the pressure differential at the decimal tangent midpoint for that exact x. Write G for the decimal differential at the solver's actual binary midpoint, H for the same transformation of its four binary derivative values using decimal arithmetic, and P for its returned pressure. Split the change in C x into the direct C times each input change plus the change of C applied to the repacked x. Then add the changes in (G−C)x, (H−G)x and P−Hx. This separates smooth input sensitivity, location arithmetic and reference, derivative evaluation at identical coordinates, and final arithmetic. Check the sum to 10⁻¹⁸ Pa.

Also split the change in Hx by replacing inputs first, then p_ρ at fixed T, p_T, e_ρ at fixed T and cᵥ in that order. Check this independent sum with final arithmetic to 10⁻¹⁸ Pa. Report the order of attribution, individual signs and any unresolved origin inside the property library. No inference about a revised force tolerance.
