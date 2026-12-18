# R319 pressure work comparison fixed before measurement

[Task at 7f168a6](../../../SESSION_HANDOFF.md#historical-r318-pressure-work-proposal-completed-by-scientific-r319) · [R294 energy](../VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) · [R301 mass work](../FLUX_WORK.md#predictions-before-measurement) · [Cell placement](../LOCAL_TRANSFER.md#how-to-build-the-kinetic-flux) · [R318 residual](../CELL_ENERGY.md#removing-advection-and-physical-compression)

Complete the R318 replay and its prerequisites before the comparison. Bind the plan, R294 implementation, R301 and R318 helpers and R318 results by digest. Use one inviscid instant on a periodic square grid. Keep Q out. No fit, production changes, new vortex, stress, wall, release, time advance, 3D or FEM. Stop at the comparison, a failed prerequisite or independent control, unresolved contradiction or resource limit. Use ignored disk scratch, one process with one numerical thread, 1,536 MiB address space and 120 s per new command.

## Reference and controls

- Arithmetic means B take cell density ρ to each positive face. Mass flux m = (Bρ)w uses the signed normal velocity w. Keep the R294 momentum flux, including the **negative** forward pressure gradient in the rate. Differentiate half of each bordering face energy m²/(2Bρ) and retain mass work. Verify the R301 product flux C locally with unequal masses, including dual continuity. Use shifted internal energy s = e−e₀, absolute p = p₀ + π and p₀ = 101325 in algebraic units. Manufacture π = s/2 for the solver comparisons. This is a flux test without a water equation of state.
- Compare C + m B(s+p/ρ) and C + m Bs + w Bp. For both subtract the kinetic rate, the incoming transport of m Bs and local compression −p div w from the incoming total energy. Positive residual means excess gain. Also derive the change under w B(ρs) as reference. Keep signed rates per volume and distinguish global kinetic, compression and total rates.
- Verify the pressure identity exactly by face coefficients and independently by direct differentiation and incoming transfers on periodic rational fields. Use a 5 × 7 asymmetric divergent field with h = 1/2, its periodic shift across both seams, uniform density, uniform velocity, uniform pressure, constant p/ρ and fully constant variants. Include a column of density 2 at the wrap in a 3 × 7 grid of density 1, unit rightward translation, h = 1 and p = p₀. Require exact local identities and global cancellation, including pressure exchange between internal and kinetic energy. Check the cut balance for a subregion crossing both seams.
- Exercise the actual R294 slow and fluxes routines in binary64 with zero viscosity and conductivity. Replace only the kinetic transport in the returned energy flux for the first comparison. Check both pressure choices. For flux and rate differences use maximum absolute errors divided by the relevant peak flux with a floor of one, dividing the scale by h for rates. Require less than 10⁻¹². Check the split kinetic transport separately without a pressure scale. Reject nonfinite values or nonpositive densities.

## Smooth refinement

Use point samples at centers (ih,jh) and positive face midpoints on [0,2π)² with h = 2π/n, n = 64, 128, 256. Coordinates and variables are dimensionless. Evaluate velocities at their own face coordinates.

| Case | ρ | s/p₀ | u | v |
|---|---|---|---|---|
| Translation | 2 + cos(x+2y)/2 | 0 | 1 | −1/4 |
| Compression | 2 + cos(2x−y)/2 + sin(x+y)/4 | sin(x+2y)/2 | 1 − cos(x+2y)/2 | −1/4 + sin(2x−y)/4 |

Use binary64 for the direct total energy calculation. Compare the signed residual to the independently differenced jump product with at least 64 significand bits and separately generated samples. Require peak residual discrepancy and peak mean-pressure control below 10⁻⁹ in units of p₀ and global mean imbalance below 10⁻¹² in those units. Measure signed extrema, RMS and peak, refinement, the leading Taylor prediction and its remainder without a fitted accuracy threshold. Save signed fields and give one decision on pressure transport before a compressible trial. Do not infer temperature or finite-time pressure preservation.
