# How much does the flow response bend over 1 µm?

Scientific R393 · Request R411, step 8 · 26 December 2026

## Decision before looking

The [translation derivative](../RING_TANGENT.md) predicts a clear sign
for 40 changes that remain open as finite measurements. Check the
departure from this slope over the actual moves. Can the directly
integrated remainder compete with the linear term? Is curvature within
one interpolation cell enough to account for it? What changes when
the normal velocity slope jumps across a grid line? Compare both
directions, including the [part unchanged on reversal](../RING_PARITY.md).
Keep every existing measurement, allowance and classification.

Verify 7,189 earlier entries, 29 R374 interruption hashes and 1,057
prerequisite tests. Freeze this plan and the input hashes. Reproduce
all 162 R379–R392 products and 13 direct tables. Preserve the 9 mm
release at the same instant, ten velocity maps, four point repeats,
native grid and supports, 0.500 mm pitch and full-square correction,
all five positions, signed sections, origins, paths and controls.

## Exact remainder

Work in the same grid coordinates as R392. The signed steps t are
±1/500 of a cell on one axis at a time. Form the mean second derivative
2[N(t)−N(0)−tN′(0)]/t² directly. Integrate the within-cell second
derivative with the triangular weight 2(1−s), 0 ≤ s ≤ 1. At each
crossing add 2(1−s)/t times the signed change in slope. Preserve the
two stencils and the transverse factor. Derive and independently
check the relation to the fourth difference of neighboring readings.
No new velocity samples, outline positions or fitted derivatives.

Test sign, orientation, units, both directions, no crossing, exact
contacts, corner and seam behavior, a nonzero analytic slope jump
and smooth disks with tangencies. Check drift, all affine moments,
native cuts, relabeling, both origins and all refinements. Use an
independent polynomial moment calculation, Cartesian spline and
forward evaluation. Compare with common-cut divided differences
and the integrated first derivative, the endpoint projections on
their own cuts and exact nodal products from the saved positions.
Keep the 10⁻⁸ limits on identities in the native units, the physical
change and matching forward and weight products. Check agreement
of the direct second derivative formulas on common arcs. Charge any
magnification when comparing separate native projections after
division. Keep coarse refinements as diagnostics as in R383–R392.

## Costs and comparisons

Give the two mean curvature components independent complete budgets
in grid coordinates. Retain the weight and forward floors of 0.000020,
the last changes and drift, origins, relabeling, full velocity and
node charges and product cross terms, and check against the earlier
weight radii. Include projection and identity discrepancies using
absolute costs. Convert each term back to flow using t²/2. Preserve
the R392 slope charge, include the full numerical discrepancies of
the total, and compare with the independent finite changes under
all three earlier budgets. Do not remove any original endpoint
charges or reclassify an original measurement based on the slope.

Check 80 signed moves, 40 opposing pairs, 200 section changes, 250
assignments, 3,000 pair differences and the 40 open cases in detail.
Use both strict tests in both directions. Separate identical reused
terms, unresolved values and measured differences. Supply a worked
example, figure, code, independent audit and byte replay. Distinguish
launch repeatability from measuring one release, and a piecewise
interpolant from the underlying water.

Stop at the finite comparison or earlier at a failed prerequisite or
independent control, lost identity, support or resolution, unresolved
contradiction, resource limit or necessary owner decision. One
numerical thread, disk scratch, 1,536 MiB address space and 420 s
per command. No new physical samples, release, design, placement
search, retuning, added velocity error, simulated noise, outline fit,
evolution, 3D, pressure replay, solver change or qualification, hardware,
FEM or historical allocation. Earlier stops stand.
