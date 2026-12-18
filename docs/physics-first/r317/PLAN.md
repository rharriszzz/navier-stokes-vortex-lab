# R317 bounds fixed before constructing the transfers

[Task from 71a91b6](../../../SESSION_HANDOFF.md#historical-r316-local-transfer-proposal-completed-by-scientific-r317) · [R315 signed products](../r315/witness.json) · [R316](../ELLIPTIC_GRADIENT.md)

Replay R316 and its prescribed prerequisites first. Keep one instant at uniform positive density and uniform pressure. Use the exact saved Q, R301 mass derivative and kinetic sum on arbitrary velocities, including divergent ones. No fitting, other vortex comparison, production solver change, pressure or stress change, wall, release, time step, 3D or FEM.

## Finite construction

- Measure positions in half spacings. Cells have even coordinates. Store u on the right face and v on the top. Orient cuts in the positive coordinate directions. The rate equals incoming minus outgoing flux divided by h. Use rational quadratic momentum fluxes on the original dual cuts and rational cubic kinetic fluxes on primal cuts. Factor out ρ. Require translation invariance, reflections and axis exchange. Bound each input face center by 5h/2 in either coordinate from its cut center, independently of grid size. Report actual reach and number of nonzero products.
- Group identical input pairs up to translation. Use zero load and first moments to construct a shared cross flux at every corner. Specify its row and column sums by cumulative transverse loads. Spread the margins using the nearest corner coordinates to the input midpoint, sharing ties equally. Recover the two normal fluxes by one-dimensional sums. This tests a stronger local symmetry than the required global torque.
- Split each face's kinetic energy equally between its two cells. Include both components before taking the energy balance. Group work by translated triples and route the balanced cell coefficients along shortest grid paths, sharing the two axis orders equally. Keep the same split for R301. Check whether a component alone can exchange work with the other.
- Require exact equality of all coefficients. Verify independently of routing by expanding both cuts around a single target, on both components and for the cell sum. Check the combined R301 and corrected balances including changing face mass. Test signs, parity, symmetry, constant velocities, shared cross flux and deliberate damage. For any obstruction check the offending coefficient or bound independently and restrict the claim to the specified conditions.

## Independent physical checks and stop

Compare a direct boundary sum with rates from the original R301 and independent R315 evaluation. Use ρ = 3, h = 1/2. Check every singleton, unions with internal cuts, irregular sets and full domains. Use both R304 inputs and x reflections, plus an unequal overlapping u,v pair to test component exchange. Use exterior zero extension with at least four clear input layers and one clear output layer. Require exact force and work, and torque from cuts and loads at (0,0) and (7/3,−5/4) on compact supports. Check divergent periodic 3 × 2 and 7 × 9 inputs, including seam crossings and aliased samples. No periodic torque. Record signed examples separately for Q and the combination. No rounding tolerances.

Use ignored disk scratch, one process and one numerical thread, 1,536 MiB address space and 120 seconds per new command. Stop at a failed prerequisite or independent control, unresolved contradiction, resource limit or verified construction or bounded obstruction. Give one decision on local implementation. This check cannot qualify a compressible total-energy equation or stability.
