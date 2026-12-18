# R314 feasibility test fixed before elimination

The [handoff](../../../SESSION_HANDOFF.md#next-task) at 46aca16 specifies one family. Work at one instant. Preserve [R301](../FLUX_WORK.md) at uniform density and pressure, including its mass derivative, kinetic sum and staggered face positions. Test an addition ρQ/h to the momentum rate. No pressure or stress term enters Q. Complete the [R313 replay](../r313/REPLAY.md) including its prerequisites before solving.

## Basis and bounds

- Use exact rational arithmetic. Locate the output x face at zero. In half spacings take all 25 even-even x offsets and 16 odd-odd y offsets in [−4,4]². Include every unordered product with repetition, 861 before symmetry. Impose signed x and y reflections, dropping only sign conflicts. Generate the other output by exchanging axes and components. Prefer short spans in pivot order, then smaller squared distances, then lexicographic order. Set any free coordinates to zero for a reproducible witness. Do not optimize or fit.
- Collect cubic work, two component force sums and one finite torque sum by translated monomial. Use the first sorted input as the moment origin for each pair. For work include the output velocity. Enforce the identities for all independent face values. Only work and force extend to periodic sums.
- Use stream monomials of degrees 1 through 4 with (u,v) = (−ψᵧ,ψₓ). Cross every pair with total **velocity** degree 1 or 3, including both orders in the product. Match the exact transverse acceleration less R301 for x. Axis exchange covers y. A half-turn cancels even total degrees. Use 28 moments, with no order-four matching condition on acceleration.
- At most 861 unknowns and 3 × 1,722 + 28 rows before removing redundancies. Use sparse rational elimination, recording the ranks and either a rational solution or a row combination giving a contradiction. Limit each new calculation to one process, one numerical thread, 120 seconds wall time and 1,536 MiB of address space. Use checkout scratch. All equalities must be exact. Stop on a failed prerequisite, independent control, unresolved contradiction or resource limit.

## Independent checks

For feasibility, substitute the witness in every equation. Check signed permutations and offsets on the expanded coefficients. Independently expand the sums for arbitrary velocities on a 5 × 5 block of cells with both positive faces per cell, including every affected output in the surrounding two layers. Any product in a sum spans at most four cell indices per axis, so every possible monomial fits after translation. Use absolute lever arms. Check force, work and torque on both [R304 inputs](../ISOLATED_TORQUE.md) and reflections with two origins, plus force and work on divergent rectangular periodic arrays including a period shorter than the stencil. Retain the density contribution to total work.

Check both components by integrating polynomial velocities and their convective accelerations directly and using the actual R301 implementation. Include all homogeneous stream pairs through total velocity degree four, pure squares and mixed terms. Use exact differences of the responses to sums and individual fields. Verify that dropping the correction exposes a nonzero error. Include negative controls for broken identities.

For incompatibility, verify the signed combination on every basis vector by a separate calculation using explicit input locations for monomial coefficients and direct polynomial integration for the target. The left side must cancel and the right side must be nonzero. Do not infer impossibility from a numerical rank or a failed search.

Stop at the decision on whether this family merits a later local transfer design. No local flux design, wider stencil, fitted repair, solver change, new water comparison, wall, release, time step, 3D or FEM.
