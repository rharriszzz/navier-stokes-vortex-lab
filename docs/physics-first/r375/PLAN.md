# R375 · Can the full correction also cover the 9 mm gap?

Use only the existing gap_high transfer at release, h = 0.500 mm,
the [original factor and effect](../r353/comparison.csv), and the known
signed half-circulation outlines. On both sides use the **same** aligned
grid and actual square width w from 0 through h. Hold the assumed width
at h throughout the decision. No width or placement search.

1. Verify R339–R374 and 477 targeted tests. Replay the [7 mm control](../r374/REPLAY.md)
   separately. Verify the full-width endpoint at index 16 of
   [R364](../r364/widths.csv) from its signed components. Keep the complete
   original numerical and analytic charges, including the uniform spatial
   error once on values. The matched-width curve away from index 16
   answers a different question.
2. Use the R373 and R374 polynomial routines. Keep control 11 (index 2) for
   the fixed correction and all 32 controls of the derivative in λ = (w/h)².
   Keep the center, the signed one-axis terms at point width, bounds on
   their changes and the mixed term. Verify the stored residual endpoints
   against exact sums of the five recorded terms. Use both origins, both
   local expansions, the independent inversion, refinements, displaced
   rules, drift, integer relabeling, fourth and sixth powers, the cubic
   disk, the angular, assignment and seam allowances, and every numerical
   floor. Retain 65,536 angles and 32,768 knots per axis. Split at grid
   crossings, checking near turns and wrap as well as the prior probes.
3. Use all four [R365 placements](../r365/comparison.csv) chosen before
   this study. At each check direct rates at λ = 0, 1/4, 1/2, 1 and the
   16-point integral of the derivative against the endpoint difference.
   Integrate the small centered products directly at zero width. For
   off-knot positions include the interpolation allowance. Reproduce
   the original node records and matched measurements as controls.
   Compare the fixed correction on point and full readings at each site
   and on the original two intermediate readings. Use the direct Gaussian
   line field, the full-correction weight bound even for points, both
   contour descriptions and original budget checks. Charge new value
   discrepancies separately from rate sensitivity.
4. With lower and upper endpoint bounds L,U and derivative bounds d,e,
   use L−(1−λ)e and U−(1−λ)d. Check **both** asymmetric quarter conditions
   on each of the two margins at λ = 0 and 1 using exact fractions of the
   stored values. Require strict resolution for all signs used. A loose
   enclosure is inconclusive. A measured miss requires a direct, resolved
   negative margin. Retain earlier misses, unresolved cases and the
   [R291 restrictions](../r291/PROTOCOL.md). Save checks, tables, figure,
   tests and byte replay. Stop at this one comparison.

Disk scratch, one numerical thread, 1,536 MiB address space and 420 s per
command. Stop on a failed prerequisite or independent control, lost
identity or resolution, unresolved contradiction, resource refusal or an
owner decision. No new release, noise, outline fitting, time evolution,
3D calculation, pressure replay, solver change or qualification, hardware,
FEM or historical allocation.
