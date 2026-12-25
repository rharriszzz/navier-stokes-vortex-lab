# R377 · One correction for nine modeled releases

**R402 · 24 December 2026.** Freeze this comparison after the clean sync
at 536a292 and published start c76b29b. Verified 2,471 entries for
R339–R376, the 29 R374 interruption hashes and 526 targeted tests.
Use the [input list](inputs.sha256) and keep earlier archives unchanged.

## Question and decision

At release, can one correction keep the error in the estimated slowing
of spreading below 1% even if the actual averaging width is unknown?
Use the [nominal calibration K](../r353/comparison.csv) throughout.
At the 8 mm gap use nominal and the six existing changes to circulation,
core scale or tilt, one at a time. Preserve the [7 mm](../r374/REPLAY.md)
and [9 mm](../r376/REPLAY.md) results as separate controls. Keep each
release’s signed half-circulation outlines, velocities and reference E.
Both sides and both components share one aligned grid of pitch h = 0.500 mm,
one translation and one centered square width w in [0,h]. Always use the
full-square inverse on both axes for the new estimates. The readings are
exact in this model.

1. Rebuild both signed error limits at matched index 16 from the
   [nominal](../r364/widths.csv) and [six other](../r366/axis_widths.csv)
   signed terms, sector extrema, all numerical sensitivities and analytic
   allowances. Check the original sums and budget any additional rounding
   outward. Use the patch and core of each release. Retain one uniform
   spatial remainder per side on the change in **value**.
2. Use the [R373 method](../r373/REPLAY.md#signed-center-and-remainder) at
   assumed index 2. Differentiate the represented polynomial in λ = (w/h)²
   at fixed translation. Retain the common true index 0 through 31 on
   both sides. Check the three radius terms and the signed center against
   exact arithmetic on the stored inputs. Keep both origins, 16,384 angles,
   independent projection on 8,192 displaced angles, all refinements and
   the 0.00002 mm²/s floor per side. Preserve the original changes when
   taking outward sums. Repeat manufactured mode and disk controls.
3. Use the four [R365 nominal grids](../r365/comparison.csv) and the
   [R366 samples](../r366/samples.csv) for the six changes. At every
   distinct phase pair check split integrals at λ = 0, 1/4, 1/2 and 1,
   both origins, independent projection and inversion, 8 and 12 Gauss
   points, constant drift and integer relabeling. Check the 16-point
   integral of the derivative against the difference at the two ends.
   Also check the original two intermediate nominal widths directly.
4. Recover the 34 original matched comparisons, including the R359
   point rules, before applying the fixed correction to the same arrays.
   Check grid identity, both contour descriptions, refinements, direct
   averages, moment inversion and the full 17/12 norm on each axis.
   Compare the direct intervals with their own width-specific limits.
   Charge validation differences on values separately from those on
   derivatives. Repeat the circulation scaling controls on like quantities
   and compare the new side derivatives before normalizing.
5. For lower and upper full-square limits L,U and derivative limits d,e
   use margins 1+L−te and 1−U+td with t = 1−λ. Test both ends of t
   without assuming a sign. For each center m and limits l,u require
   4l−3m > 0 and 5m−4u > 0. Use exact fractions for the tests. Failure
   to certify a bound alone is inconclusive. A measured miss requires a
   resolved negative direct margin. Preserve prior misses and unresolved
   signs. Report one nine-release table, tests, figure and byte replay.

Stop after this one comparison, including an inconclusive outcome. Stop on
a failed prerequisite or independent control, lost identity or resolution,
unresolved contradiction, resource limit or a necessary owner decision.
Use disk scratch, one numerical thread, 1,536 MiB address space and 420 s
per command. Separate releases as needed. No new release, design, search,
measurement noise, outline fitting, time evolution, 3D run, pressure replay,
solver change or qualification, hardware, FEM or historical allocation.
Preserve the [R291 requirements](../r291/PROTOCOL.md), deferred translation
study, volume baseline, full inversion reference, R323 rejection, both
R329 failures and rotating-water stops. Discuss producing and measuring
the flow separately using only the evidence in scope.
