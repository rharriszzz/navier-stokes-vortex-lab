# R324 smooth translation comparison fixed before measurement

[Assignment](../../../SESSION_HANDOFF.md#historical-r323-smooth-patch-question-completed-by-scientific-r324) · [R320 water](../WATER_TRANSLATION.md) · [R322 tangents](../ISOBAR_PAIR.md) · [R323 moments](../ISOBAR_MOMENTS.md)

Replay R323 and prerequisites before measuring. Bind inputs by digest. One numerical thread, 1,536 MiB address space and 420 s per new command, ignored disk scratch. Stop at the instantaneous comparison, failed prerequisite or independent control, unresolved contradiction or resource limit. No repair search, momentum redesign, production change, fit, Q, new vortex, stress, wall, release, time step, 3D or FEM. Keep the R323 rejection for exact balance.

## Fixed inputs

Use a square from −48 to +48 mm in both directions, sampled at cell centers including both endpoints. Outer samples in the moving uniform exterior are guards. Use 24, 48, 96 and 192 intervals, h = 4, 2, 1 and 0.5 mm. Put the ellipse at the origin with semiaxes a = 24 mm and b = 12 mm. Set z = (x/a)² + (y/b)² and temperature in °C to 22 − 4 exp[−z/(1−z)] for z < 1, otherwise 22. Use point states, pressure 101325 Pa, velocity (u,v) = (1/16,1/32) m/s. Exchange axes and speeds together. Check a circle of radius b with the original speeds. Run the R320 centered volume control and R322 on all three shapes at every spacing. Keep R294 momentum positions and face masses, use the mass actually transported on all dual cuts, matched kinetic work and absolute pressure work. No viscosity, conduction or pressure recovery.

## Precision and prediction

Use the R320 Helmholtz expression and 20 °C energy datum, decimal liquid roots and the R322 derivative intervals at 56 digits. Use the verified R322 isothermal pressure derivative and curvature bounds. Check R320 values at 18, 20 and 22 °C and fresh HEOS liquid states throughout the grid table within the R320 limits (10⁻⁸ kg/m³ density, 10⁻⁶ J/kg absolute specific energy and 10⁻⁸ relative for derivatives and slope). Enclose density, shifted internal energy density and slope at each true sample, including the exponential tail. For numerical transfers allow samples within 10⁻¹⁵ K of the exterior to use the exterior state. Use the exact R322 transfer on rational inputs before rounding for the grid. Bound each true displacement with the interval tangent formula and the half-jump bracket from strict curvature. Include all unresolved and rounded tails in directed sums. Give no sign or order where a bound includes zero. Report numerical precision separately from physical uncertainty.

Integrate in z independently of grid sums. For each direction the leading integrated displacement is h² times the other semiaxis divided by its own times

    C = (π/6) ∫₀¹ z (dρ/dz)² G‴/G″ dz.

Also integrate excess mass. Compare Gauss–Legendre rules of 64 and 112 points and a derivative check by integration by parts using log |G″|. Require relative agreement within 10⁻⁶. Report measured departures from this prediction, including any lack of convergence. Call the leading prediction accurate to 5% on the finest ellipse only if both integrated errors and torque are within 5% of their respective leading values. No accuracy criterion for passing conservation.

## Independent controls

Use at least 64 significand bits for grid rates. Check the two outer layers of all fields, cuts and rates against the uniform translating exterior. Remove that exterior from every inventory and cut before finite receipts without wrap. Check local mass and dual continuity, momentum, velocity, differentiated kinetic storage and kinetic flux, pressure work and total and internal energy. Compare the direct pressure differential and the isobar tangent. Require peak velocity rate below 10⁻¹³ m/s² and coupled pressure rate below 10⁻⁵ Pa/s. Measure the centered pressure error separately. Use absolute limits 10⁻¹⁰ on mass, momentum and kinetic rates and 10⁻⁵ on energy rates in SI units, including integrated sums. Compare first moments from cell rates, staggered momentum, fluxes and the independent decimal displacement sums to 10⁻¹⁶ kg/s. Compare torque from staggered rates, both cross transfers and the first errors to 10⁻¹⁷ N. Require centered mechanical errors, axis exchange discrepancies and circular torque below those same limits. Include these tolerances in sign and order checks. Save signed results, dimensional and relative center velocity errors, orders, prediction discrepancies, precision bounds, plot and replay.
