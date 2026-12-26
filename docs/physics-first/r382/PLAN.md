# R382 · What happens when the grid and the velocities shear together?

**Request R407 · 25 December 2026.** On daisy, synchronized at aed4678,
published start f712452. Verified 3,413 R339–R381 checksum entries, the
29 R374 interruption hashes and 696 prerequisite tests. Freeze this plan
and the [input manifest](inputs.sha256) before the comparison.

## One shear on the existing measurements

Reproduce the 13 R375 and R376 direct tables, including the four point
repeats, and all generated [R379](../r379/REPLAY.md), [R380](../r380/REPLAY.md)
and [R381](../r381/REPLAY.md) files byte for byte. Keep the ten 9 mm
readings, the two signed half-circulation outlines on the left ring at
release, four native phases, 0.500 mm pitch, actual widths, full-square
correction, K and E. No extra gain or rotation.

Use the single dimensionless coefficient k in u′ = (uₓ + k u_z, u_z)
on both sections. For the positions use (x′,z′) = (x + g z,z) with
g = 0 for the fixed grid and g = k for the whole measurement.

1. The oriented normal element is σ(−dz,dx) with σ = +1 facing and −1
   far. With H = −σ ∮ u_z dz, expect N′ − N = (k−g)H in net outward
   flow. Compare signed products wₓ u_z at the same integer addresses
   with the negative of the first crossed term in the R381 projections
   and products. Subtract far from facing before taking magnitudes.
   Recheck the baseline N = X+Z, where X and Z are the original axis
   contributions. Check Euclidean circulation independently against
   C′ = C + σ(k Z − g X − kg H). Preserve the original outlines.
2. Show the area, normal element, weights and flux transformations for
   the determinant-one map. For every shared k prove the flux identity
   on the same uncertain data. Do not infer exactness from two measured
   terms canceling. Check the transformed grid, sampling supports
   (including points), native interpolation, outline, tangent, outward
   normal, area and integer labels. Keep all native cell cuts, knots
   and the 16-node reconstruction. No new physical samples. Compare
   direct interpolation of the transformed velocities and quadrature
   to the predictions on each origin and curve. Include zero, both
   signed reported endpoints and ±1/16 as controls of the geometry
   and quadratic circulation term. Check drift (250,−125) mm/s and
   relabeling (3,−2). Check a displaced circle with unequal diagonal
   gradients and cubic swirl in both orientations, including an
   independent integration of its means over the transformed squares.
3. Retain all prior refinements including 128/256/512 sources, radial
   order 8/12/16, angular count 32/64/128, level digits 5/9/14, Gauss
   4/8/12, peak and line origins, Cartesian spline projection and
   point or square averaging checks. Compare the forward H measurement
   for each setting to the R381 horizontal crossed component with
   reversed sign. Require same-representation, label, drift, geometry,
   manufactured and fine prediction errors below 1e−8 in the respective
   units (mm, mm², mm/s or mm²/s). Keep the earlier 0.00002 floors
   and final-change limits. Check changes in the two-section estimate
   against their numerical sensitivity, allowing 1e−8 points for direct
   evaluation at zero change. Keep such residuals separate from the
   exact common-map identity.
4. Keep the original P intervals intact. For the velocity-only response
   use S = 100 K/E and B = S(H_f − H_b). On each side retain at least
   the whole R381 crossed section charge, including the full R379
   weight sensitivity, velocity and node costs, their product, both
   forward component budgets and charged circulation check. Check the
   H-only forward budget separately. Sum the larger costs on both
   sections. Multiply by the largest |S|, add the largest scale change
   times |H_f|+|H_b| and the discrepancy with the direct forward slope.
   Check all four K,E corners. Use outward costs D and require the
   two section signs and scaled sign to clear four times their costs.
5. At |k| ≤ b the largest deterministic loss for **each** signed
   margin is |B|b. The extra numerical deviation is Db. For original
   margin m with limits l,u require both 4l−3m and 5m−4u to exceed
   (|B|+4D)b. For the shared map check both tests on the unchanged
   margins over the same range. Use exact fractions of saved binary64
   inputs. Report the open cutoff and round down to an inclusive
   multiple of 10⁻¹⁰ (0.0001 parts per million). Verify the next
   step and excluded equality independently. Preserve unresolved cases.
   Supply signed tables, tests, a figure and a clean byte replay.

Revisit production repeatability and measurement of the initial slowing
separately. Actual optics, timing, tracer slip, noise, outlines, wall
effects, launch variability and duration remain open. No instrument
requirement, measured failure or result at other placements.

Stop at the ten observations or earlier on a failed prerequisite or
independent control, lost identity or resolution, unresolved contradiction,
resource limit or necessary owner decision. Disk scratch, one numerical
thread, 1,536 MiB address space and 420 s per command. No new release,
design, search, retuning, simulated noise, outline fit, evolution, 3D,
pressure replay, solver change or qualification, hardware, FEM or
historical allocation. Keep the [R291 limits](../r291/PROTOCOL.md),
deferred pressure study, volume baseline, full inversion reference, R323
rejection, both R329 failures and rotating-water stops.
