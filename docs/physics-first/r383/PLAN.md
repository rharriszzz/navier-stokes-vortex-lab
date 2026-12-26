# R383 · What if both outlines are misplaced by a micrometre?

**Request R408 · 25 December 2026.** PC/WSL2 daisy, synchronized at
6fa7f60, published start eee5622. Verified 3,629 R339–R382 entries,
29 R374 interruption hashes and 732 prerequisite tests. Recovered
all 13 R375 and R376 direct tables and all 54 generated R379–R382
files byte for byte. Freeze this plan and [inputs](inputs.sha256)
before the displaced measurements.

## Five offsets on ten maps

Use the [original 9 mm observations](../r375/direct_observations.csv),
including the four [point repeats](../r376/direct_observations.csv).
Keep the same native nodes, widths, placements, 0.500 mm pitch h and
full-square correction. Use the existing half-circulation contours of
the left ring at release, facing clockwise and far counterclockwise.
Translate both by the same vector in laboratory x,z. Use only zero,
(±0.001,0) and (0,±0.001) mm. One micrometre is a probe. Do not fit
an outline, change the reference circulation or infer a tolerance.

1. Keep the velocity map fixed. Separately translate the contours,
   grid and windows together, retaining the same data. The shared
   translation preserves local coordinates, normal elements, signed
   weights, net flows and circulation for arbitrary common inputs.
   Check its geometry, both integrals and windows numerically. Neither
   test [samples a new grid](../RING_PHASE.md). Recover all source
   digests and the R379–R382 readings and decisions at zero.
2. Before integrating, check the whole translated curve against native
   4 by 4 stencil support and verify orientation. Recompute grid cuts
   from extrema and crossings including tangencies, knots and wrap.
   Check both origins, the trigonometric curve and independent periodic
   Cartesian spline. Verify complete cells and integer addresses, with
   relabeling by (3,−2), uniform drift (250,−125) mm/s, affine moments
   and a manufactured field with analytically translated flux and
   circulation of both senses. Require same-representation, geometry,
   drift, label, product and manufactured errors below 1e−8 in mm,
   mm², mm/s, mm²/s or percentage points as applicable. Compare the
   independent cuts within 2e−5 radians. No extrapolation.
3. Integrate the signed full-square coefficients at all original
   settings. Keep 128/256/512 sources, radial 8/12/16, angular 32/64/128,
   level digits 5/9/14, Gauss 4/8/12, both origins and the independent
   512-piece spline moment projection. Keep the original point and
   square checks including orders 4/6/8. Verify forward interpolation
   and quadrature separately on each side and their difference.
   Compare every fine product at zero to its R382 counterpart and
   preserve the original charged R375 intervals.
4. Check the small change directly on the same data. On the union
   of original and displaced cuts integrate the signed divided
   difference of the corrected cubic basis per cell of displacement.
   Use the polynomial derivative integrated analytically up to a cell
   boundary and from that boundary if necessary. Continuity at a grid
   line is essential. If t is the signed displacement divided by h and
   Q this new vector in mm, verify t Q = W(displaced) − W(original)
   against the two separately integrated weight vectors. Independently
   project the difference on the spline. Check direct velocity
   differences on common arcs, and subtraction at common addresses
   before summing. This is a finite difference, with no linearization
   and no extra physical offsets.
5. Keep two uncertainty calculations visible. For each weight vector
   use the sum of absolute coefficient changes. For each forward flux
   use absolute changes. Retain the 0.00002 floors in mm and mm²/s,
   all final refinement changes, independent check, drift, relabeling,
   larger origin subtotal and origin difference. Require each final
   change below the respective floor. Carry the R380 velocity cost V,
   maximum component U, full node charge A and velocity-weight product.
   For norm W and radius R keep R U + max(W V, 2 A) + R V or more.
   Show the conservative cost for separately computed endpoints with
   both whole product budgets, even when it cannot decide a margin.
   For the common data, integrate Q as its own functional and keep
   at least the sum of both full weight radii on Q. Multiply its
   product cost by |t|. Retain both unscaled forward flux budgets,
   all node allowances and numerical discrepancies on the change.
   Never cancel two error bars by subtraction. Zero and shared
   translation retain the original intervals by identity.
6. With the original K and E use S = 100 K/E and ΔP = S(ΔF−ΔB).
   Add both section costs scaled by the largest |S|, the largest scale
   deviation times |ΔF|+|ΔB| and forward discrepancies. Check every
   K,E corner. Keep the original P interval plus the signed change
   and its outward cost. Preserve both tests 4l−3m > 0 and 5m−4u > 0
   for each signed margin 1±P with center m and limits l,u. Require
   both reversed sign tests for a resolved miss. Keep equality and
   ambiguous signs unresolved. Report central estimates, changes,
   bounds and both decisions. Use exact fractions for stored inputs
   and decisions, with outward rounding. Supply tables, tests, a figure
   and a clean byte replay.

Separate producing the same release from measuring the initial slowing.
Actual launch variability, optics, noise, timing, tracer slip, locating
outlines, wall effects and duration remain open. No camera requirement
or physical failure follows. Leave continuous tolerances, other
directions and independent placement errors open.

Stop at these five offsets on ten observations or earlier on failed
prerequisites or independent controls, lost identity, support or
resolution, unresolved contradiction, resource limit or necessary
owner decision. Disk scratch, one numerical thread, 1,536 MiB address
space and 420 s per command. No new release, design, search, retuning,
added velocity error, simulated noise, outline fitting, time advance,
3D, pressure replay, solver work, hardware, FEM or historical allocation.
Keep the [R291 limits](../r291/PROTOCOL.md), deferred pressure study,
volume baseline, full inversion reference, R323 rejection, both R329
failures and rotating-water stops.
