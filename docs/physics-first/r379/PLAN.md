# R379 · How accurately must the map give each velocity component?

**Request R404 · 24 December 2026.** Clean fast-forward at 7a3d207,
published start ce7252d. Verified 2,926 R339–R378 checksum entries, 29
R374 interruption hashes and 587 prerequisite tests. Freeze this plan
and the [inputs](inputs.sha256) before calculating the response.

## One comparison at release

Use only the [ten R375 measurements](../r375/direct_observations.csv) at
the 9 mm gap. Reproduce the charged intervals and decisions, including
all seven direct tables and the [six R376 point tables](../r376/REPLAY.md).
The four point checks are repeats. Keep the signed half-circulation
outlines, K from the nominal release, E from this pair and isolation,
both origins, all refinements, floors, grid phases, source digests and
actual widths. Keep h = 0.500 mm and the correction for full squares.
Check the earlier all-position limits separately. They assume exact
readings and do not supply the margins for this study.

1. Integrate the full-square tensor cubic basis against the signed
   outward line elements, in mm, on each rim. Split at grid crossings
   and knots. Net flow is linear and needs no split at flow reversals.
   Keep 4, 8 and 12 Gauss points per arc. Use the 12-point peak result.
   Check independently by projecting cell moments on the periodic
   Cartesian spline, using its own intersections and 12 Gauss points.
   Verify the affine moments, displaced disk, both orientations,
   drift and integer relabeling. Check the original velocities and
   the signed products against the direct flows and their intervals.
2. Use a single pair of integer grid indices for each physical node.
   Accumulate repeated uses, subtract far from facing at the same node
   and only then sum absolute x and z coefficients. Include shared
   nodes once. Keep both origins' weight vectors. Check the response
   to a constant vector and both signs of the maximizing unit pattern
   by applying the original interpolator and independent integration.
   Exact closure predicts zero response to a constant offset.
3. Charge absolute coefficient changes, including source, radial,
   angular and level refinements, Gauss order, independent projection,
   relabeling and drift. Per side keep the larger origin subtotal plus
   their difference, with a 0.00002 mm floor for unit mm/s error. Require
   final vector changes and the independent and origin differences in
   the sum of absolute values below that floor. Keep the original flux
   floors, 1e-8 drift control and all direct-reading costs. Protect sums
   of stored numbers outward and propagate the whole interval of 100 K/E.
4. For each sign of the 1% margin keep its original center m and limits
   l,u. For component errors at most b mm/s, separate the possible
   deterministic shift G b from its numerical sensitivity D b. G is
   the central absolute scale times the sum of absolute weights. D must
   cover the change of the entire scaled vector in that norm. Require
   both 4l−3m and 5m−4u to exceed (G+4D)b for both signs. Use exact
   fractions of stored inputs, exclude equality and report sufficient
   inclusive values rounded down to multiples of 0.00000001 mm/s.
   Preserve any unresolved limit. Verify products, tests and rounding
   independently. Supply weights, a figure and a clean byte replay.

Revisit release repeatability and measurement separately. No inference
about other grid shifts, probability, camera requirements, measured
failure or duration. Stop after these ten observations or earlier on
failed prerequisites or independent controls, lost identity or resolution,
unresolved contradiction, resource limit or necessary owner review.
Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command. No new release, design, placement search, retuning,
simulated noise, fitting, time advance, 3D run, pressure replay, solver
change or qualification, hardware, FEM or historical allocation. Keep
the [R291 limits](../r291/PROTOCOL.md), deferred pressure study, volume
baseline, full inversion reference, R323 rejection, both R329 failures
and rotating-water stops.
