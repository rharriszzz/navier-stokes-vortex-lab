# R384 · What if the two tracings move in opposite directions?

**Request R409 · 26 December 2026.** PC/WSL2 daisy. Clean synchronization
at 949ad2e and published start 05ed078. Verify 3,880 R339–R383 entries,
29 R374 interruption hashes and 767 prerequisite tests. Rebuild the
13 R375 and R376 direct tables and all 72 generated R379–R383 files.
Freeze this plan and [inputs](inputs.sha256) before measuring the new
combinations.

## One comparison at release

Use the [same ten readings](../r375/direct_observations.csv) at the 9 mm
gap, including the [four point repeats](../r376/direct_observations.csv).
Keep the two known half-circulation outlines of the left ring at release,
the four placements, native addresses, actual sampling widths, 0.500 mm
pitch and full-square correction. No change to velocity values, physical
gap, circulation reference, calibration K or signed effect E. Work in
laboratory x (right) and z (up). Use d = zero, left, right, down or up
by 1 µm. Move the facing outline by d and the far outline by −d on the
fixed grid. The change of the facing-minus-far position vector is 2d.
It is zero for the [equal shifts](../RING_OUTLINE.md). This vector is
distinct from the scalar distance between the two centers.

1. Recover the original observations and decisions, including the two
   unresolved equal shifts at Lower with point readings. Reuse the
   signed [section integrals](../r383/integrals.csv), [node and divided
   weights](../r383/weights.csv), [velocity pairs](../r379/velocities.csv)
   and [section costs](../r383/uncertainty.csv). Preserve both origins,
   the angular contour and independent Cartesian spline, source
   128/256/512, radial 8/12/16, angular 32/64/128, level digits 5/9/14,
   Gauss 4/8/12 and averaging checks at 4/6/8. Keep all previous controls,
   floors, native support and refinement requirements.
2. For F facing and B far, form F(d) − B(−d). Check the same subtraction
   by combining weights at each physical address before applying velocities.
   Verify the zero contrast and both signs of each change. With t the signed
   shift in cells, the divided weight for the change is t times the **sum**
   of the two divided vectors at d and −d. Verify against the separate
   projections and the exact central section changes. Do not assume the
   changes are odd in d.
3. Independently invert the four square means in each coordinate by
   finite differences. Integrate the forward interpolants on their own
   split arcs, including knots, seam and grid contacts. Verify orientation,
   clearance, all settings, both flux and circulation, integer relabeling,
   uniform drift and matched translations of the entire measurement.
   Check a pair of opposite orientations on the same manufactured polynomial
   field with analytic circle integrals and shared addresses. Keep the
   R383 agreement limit of 1e−8 in the corresponding units and the 2e−5 rad
   independent cut limit. No extrapolation.
4. Independently test cancellation. In the difference between opposite
   and equal assignments the facing change disappears exactly. Integrate
   B(d) − B(−d) on the union of both sets of cuts by subtracting velocities
   first. Check the corresponding facing identity and the sum of the two
   sign assignments. Compare the magnitudes of the changes in percentage
   points, showing central ratios separately from conservative comparisons
   with four times the numerical charges. Use only these finite shifts.
5. Carry both R383 costs forward without reducing either. The primary
   calculation uses the same nodes and translated copies of each curve.
   Retain its divided product, both unscaled forward costs and discrepancies.
   Show separately the more conservative charge for unrelated endpoint
   errors. Preserve the 0.00002 floors, node and velocity charges and all
   weight products. Add the two section costs outward, bound K and
   S = 100 K/E over the original limits and check every corner. Keep the
   R375 charged estimate and percentage interval. Add the signed changes
   K(ΔF−ΔB) and S(ΔF−ΔB) and their respective outward costs. Keep the
   original limits exactly at zero and for matched translations.
6. Use exact fractions of stored values for the tests. Require both
   4l−3m > 0 and 5m−4u > 0 for each margin 1±P with center m and
   limits l,u. For a resolved miss require both tests on (−m,−u,−l)
   for either margin. Keep equality or insufficient clearance unresolved.
   Preserve each result, signed change, estimate, interval and both sets
   of tests in tables. Supply figure, independent tests and clean byte replay.

Separate producing the release from measuring the initial slowing. Explain
what to compare in repeated tracings. No inference about actual camera
accuracy, launch variability, optics, timing, tracers, noise or duration.

Stop after these assignments on the ten readings or earlier at failed
prerequisites or independent controls, lost identity, support or resolution,
unresolved contradiction, resource limit or necessary owner decision.
Disk scratch, one numerical thread, 1,536 MiB address space and 420 s per
command. No new samples, release, design, placement search, retuning,
added velocity error, simulated noise, outline fit, time advance, 3D,
pressure replay, solver work, hardware, FEM or historical allocation.
Keep the [R291 limits](../r291/PROTOCOL.md), deferred pressure study,
volume baseline, full inversion reference, R323 rejection, both R329
failures and rotating-water stops. Leave other directions, arbitrary
independent shifts, continuous tolerances, shape errors and finding
the outlines from data open.
