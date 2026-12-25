# R380 · One velocity scale or a separate scale on each axis?

**Request R405 · 24 December 2026.** Synchronized at 239a05f on daisy,
published start e4377d5. The 3,064 R339–R379 checksum entries, 29 R374
interruption hashes and 622 prerequisite tests passed. Freeze this plan
and the [inputs](inputs.sha256) before calculating the new contributions.

## One comparison

Use only the [ten existing 9 mm readings](../r375/direct_observations.csv).
Keep every phase, actual width, h = 0.500 mm, full-square correction,
the two signed half-circulation outlines on the left ring at release,
the [original K and E](../r375/endpoint.csv) and both origins. Apply
each fractional gain to velocities only, constant over both patches.
Keep K fixed even for a common gain. Recover the charged R375 tables,
the R376 point repeats and the [R379 data](../r379/REPLAY.md), including
the original decision costs, drift, affine and disk tests, integer
relabeling, projection, refinements, source digests and signed weights.

1. At the same integer addresses subtract far from facing before forming
   signed products with the laboratory velocities. Sum separately to get
   Cx and Cz in mm²/s. Check each section and their difference. Use exact
   fractions of the stored binary64 inputs. With S = 100 K/E < 0, the
   two responses in percentage points per unit fractional error are
   X = S Cx and Z = S Cz. The largest absolute change per unit error is
   G = |X+Z| for one gain or G = |X|+|Z| for separate gains. Recover the
   estimate and check ΔP = g(P+100) against the original percentage P.
   A difference between limits requires an explanation in the signs
   and sensitivities of the contributions.
2. Independently pass each component through the original interpolator
   and signed net line integral. Use both origins, the angular and spline
   curves, 4/8/12 Gauss nodes, 128/256/512 sources, radial 8/12/16,
   angular 32/64/128 and level digits 5/9/14. Retain the original
   square integration checks. Require agreement of fine products and
   forward integrals within 1e-8 mm²/s for the same representation.
   Keep drift under 1e-8, the integer shift (3,−2) and the 0.00002 mm²/s
   floor per section and component for final changes and the alternate
   integration. Verify both diagonal signs and all four corners of the
   separate box by scaling the actual maps, including both extrema.
3. Bound the total change of the two signed coefficients without canceling
   their errors. On each section use the R379 full weight change in the
   sum of absolute values, the largest absolute velocity component and
   the velocity change from the last source refinement and node checks.
   Include the weight × velocity uncertainty product. Retain at least
   the original full-correction node costs. Independently charge each
   component's forward changes, projection, drift, relabeling, floor,
   larger origin subtotal, origin shift and node cost. Use the larger
   section budget from the two routes and retain the direct flux radius.
   Add the two section budgets. Propagate the entire interval of 100 K/E
   including cross terms. Include any central discrepancy with P+100 and
   cover the original percentage sensitivity. Use a common conservative
   numerical cost D for both models to isolate the effect of the signs.
4. For either margin 1±P with original center m and limits l,u, require
   both 4l−3m and 5m−4u to exceed (G+4D)b at fractional allowance b.
   Separate the deterministic shift G b from added sensitivity D b.
   Use outward sums, exact strict comparisons and the greatest 0.01 ppm
   step strictly below the open cutoff. Check the next step, equality,
   and every reported bound independently. Preserve unresolved limits.
   Supply contributions, controls, a figure and a clean byte replay.

Revisit production and measurement separately. This estimates slowing at
release on known outlines. It cannot establish actual calibration, noise,
timing, tracer slip, optical distortion, launch variability, duration,
a camera specification, a measured failure or a result at other shifts.

Stop after these ten or earlier on a failed prerequisite or independent
control, lost identity or resolution, unresolved contradiction, resource
limit or necessary owner decision. Disk scratch, one numerical thread,
1,536 MiB address space, 420 s per command. No new release, design,
placement search, retuning, simulated noise, outline fit, time advance,
3D, pressure replay, solver work or qualification, hardware, FEM or
historical allocation. Keep the [R291 limits](../r291/PROTOCOL.md), the
deferred pressure study, volume baseline, full inversion reference, R323
rejection, both R329 failures and rotating-water stops.
