# R331 · Does changing just the four derivatives meet the pressure limit?

[Assignment](../../../SESSION_HANDOFF.md#r331-assignment) · [R330 diagnosis](../WATER_REPACKING.md) · [R329 checks](../r329/PLAN.md#numerical-checks)

Fix this plan before measuring the alternate reading. Use the R330 software, disk scratch, one numerical thread, 1,536 MiB address space and 420 s per command. Verify the R330 inputs, exits and record, run both preflights, replay the separate R330 diagnosis once and check the archive, signed fields, controls and figure byte for byte. Require the two original signed violations at 62 and 66, each −1.2390082702040672 × 10⁻⁵ Pa. Stop on a changed or missing failure, failed prerequisite or independent control, unresolved contradiction or resource limit. Stop at the 128² pressure decision. No R329 driver, other grid measurement, mechanics, correction, production edit, redesign, fit, Q, new vortex, stress, wall, release, evolution, 3D or FEM.

## Hold the solver arithmetic fixed

Use the same R325 wave, n = 128, 101325 Pa, 293.15 K reference, exact mean kinetic subtraction, shifted energy datum and compensated 65536 J/kg control. Keep the [direct and repacked inputs](../r329/REPLAY.md#what-the-check-compares), HEOS ambient tangent and actual binary64 midpoint coordinates. Reconstruct both binary64 temperature and pressure readings from the four original coefficients at every phase and both single-input exchanges at each violation. Require bitwise agreement before the alternate calculation. Check the exact density tie, phase order and reflection. Check both orders of changing the increments.

With specific Helmholtz energy f in J/kg use p = ρ² f_ρ and e = f − T f_T. Use [analytic Taylor derivatives](../../../physics_first/isobar_curvature.py) at the exact stored coordinates. Calculate

    p_ρ|T = 2ρ f_ρ + ρ² f_ρρ      p_T|ρ = ρ² f_ρT
    e_ρ|T = f_ρ − T f_ρT          cᵥ = −T f_TT.

Use 56 and 72 decimal digits, forming the water constants at each precision. Require both interval endpoints at both precisions to round to the same binary64 value for each coefficient. Round the four quantities separately, once, before the unchanged scalar operations

    dT = (de − e_ρ|T × dr) / cᵥ
    dp = p_ρ|T × dr + p_T|ρ × dT.

Keep the existing reference values and multiplication order. No fitted terms, change of coordinates, compensation or offset subtraction. Check the decimal and solver ambient states, uniform zero, manufactured polynomial controls, positive stiffness, p_T, cᵥ, transformed pressure slopes, negative e_ρ on this wave and the single-phase liquid branch. Require resolved pressure signs to agree with the matching decimal reference above the R329 10⁻⁷ Pa floor.

## Controls and decision

* Repeat the R330 input and datum checks. Keep the R329/R330 inversion, endpoint and eight-node liquid path controls on both routes. Check the actual native pressure derivatives against the transformed analytic derivatives to 10⁻⁸ relative, and the native contraction against each new reading to 10⁻⁵ Pa. The R330 10⁻⁸ Pa difference check concerns the original two native and production changes and stays in the replay.
* Compare all four analytic coefficients, p_ρ at fixed e and p_e at fixed ρ against the centered decimal calculation at identical coordinates to 10⁻¹² relative. Retain the 56/72-digit, 10⁻¹⁰/10⁻¹² step checks, 10⁻¹² Pa pressure agreement, transformed contraction and signed budgets within 10⁻¹⁸ Pa. Record signed derivative errors, temperature and pressure, separating location, analytic versus centered, coefficient rounding and final arithmetic from the ideal decimal midpoint on each exact input.
* Require the direct conversion effect below 10⁻⁸ Pa. Apply the strict 10⁻⁵ Pa tests at **every phase** to each alternate reading versus its own decimal midpoint and the unrounded midpoint, and to repacked minus direct. Record all signed values and the worst phases. Only a pass with all controls supports a separate static comparison of approximation and full inversion. A pass cannot qualify production, reverse R329, replace the R328 reference, change the volume baseline or reverse the R323 rejection.
