# R381 · How closely do the velocity arrows need to align with the grid?

**Request R406 · 25 December 2026.** On daisy, synchronized at bdcdf8b,
published start 421cb4d. The 3,224 R339–R380 entries, 29 R374 interruption
hashes and 657 prerequisite tests passed. Freeze this plan and its
[inputs](inputs.sha256) before calculating the direction response.

## One change at release

Recover the 13 direct R375 and R376 tables, the [R379 maps and
weights](../r379/REPLAY.md) and [R380 signed components, costs and
decisions](../r380/REPLAY.md) by byte replay. Use only the same ten
[9 mm observations](../r375/direct_observations.csv). Keep both signed
half-circulation outlines on the left ring, the four phases of the aligned
0.500 mm grid, the actual widths, full-square correction, K and E fixed.
Use zero gain error. Rotate the reported (x,z) velocity pairs by the same
angle θ everywhere. Positive θ takes +x toward +z. Hold positions fixed.

1. With J(u) = (−u_z,u_x), the normal element σ(−dz,dx) gives J(u) a
   flux equal to σ times the oriented circulation. Check the loop direction,
   normal, area and flux sign separately for σ = +1 facing and −1 far.
   At the same laboratory addresses form both crossed products −w_x u_z
   and w_z u_x with exact fractions of stored binary64 values. Verify
   subtraction at shared addresses. Expect the two measured circulations
   to add in the sine coefficient of the contrast. Never substitute the
   target half-circulation for a measured integral.
2. Check the original net and loop integrals section by section on both
   origins and both curves against R375. Reconstruct angular weights and
   independent Cartesian projections. Pass each crossed component through
   the original forward interpolators. Retain 128/256/512 sources, radial
   8/12/16, angular 32/64/128, level digits 5/9/14, Gauss 4/8/12, all prior
   averaging checks, the (3,−2) label shift, (250,−125) mm/s drift and
   alternate integration. Require same-representation fine agreements,
   integer and drift checks within 1e−8 mm²/s. Keep the 0.00002 mm²/s
   limits and floors for final changes and independent integration.
   Test the actual maps at zero, both signs of the reported bound and
   ±1/16 rad as an algebra check of the cosine. Check both orientations
   of a displaced circle with known radial and tangential motion. Rotate
   the entire measurement including grid, data and outline consistently
   as a separate invariance control.
3. For S = 100 K/E and the original signed error P, write the change as
   A(cos θ−1) + B sin θ. Recover the signed R380 A and check A = P+100
   within 1e−8 points. B is S times the crossed contrast. Keep the R380
   numerical costs for A or larger. For the crossed terms keep the R379
   full weight sensitivity, maximum velocity component, velocity refinement,
   full node charges and weight × velocity term. Independently bound the
   two forward changes by adding the final refinements, floor per axis,
   projection, drift, relabeling, product residual, larger origin subtotal,
   origin shift and node charge. Use the largest of the two routes and
   coverage of the R375 charged loop interval per side. Add both sides.
   Propagate all K,E corners including cross terms. Use absolute changes
   throughout, retaining central discrepancies. Require resolved response
   signs with a factor of four over the numerical costs D_A,D_B.
4. For each original margin 1+dP (d = ±1), with center m and endpoints
   l,u, bound its deterministic loss over |θ| ≤ b by the maximum over
   0 ≤ t ≤ b of dA(1−cos t)+|B| sin t. Include zero and any interior
   maximum. Bound additional numerical sensitivity separately by
   D_A(1−cos b)+D_B sin b for b ≤ 1 rad. Require **both** 4l−3m and
   5m−4u to exceed loss plus four times that sensitivity. Use rational
   alternating bounds for sin and 1−cos, with exact comparisons. Bracket
   the open cutoff inside this domain. Report the greatest certified
   1e−10 rad step, verify the next step, and round its conversion down
   to 1e−9 degree using an enclosure of π. Exclude equality. Keep any
   undecided results visible. Supply signed tables, independent checks
   including a stationary maximum and an exact tie, a figure and a clean
   byte replay.

Revisit producing the release and measuring the initial slowing separately.
This comparison cannot establish actual calibration, outline locations,
timing, noise, tracer slip, wall optics, launch variability, duration,
a camera requirement, a measured failure or results at other positions.

Stop after these ten readings or earlier on a failed prerequisite or
independent control, lost identity or resolution, unresolved contradiction,
resource limit or necessary owner decision. Disk scratch, one numerical
thread, 1,536 MiB address space, 420 s per command. No new release or
design, placement search, retuning, simulated noise, fitting, evolution,
3D, pressure replay, solver work or qualification, hardware, FEM or
historical allocation. Keep the [R291 limits](../r291/PROTOCOL.md),
deferred pressure study, volume baseline, full inversion reference, R323
rejection, both R329 failures and rotating-water stops.
