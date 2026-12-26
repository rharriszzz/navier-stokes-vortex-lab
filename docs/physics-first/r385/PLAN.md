# R385 · Can a single misplaced outline spoil the estimate?

**Request R410 · 26 December 2026.** PC/WSL2 daisy. Synchronized at
7e5117f. Published start 77b8e6f. Freeze this plan and the [input
manifest](inputs.sha256) before calculating new pairs. Verify 4,155
R339–R384 entries, 29 R374 interruption hashes and 803 prerequisite
tests. Recover the 13 direct tables and 82 generated R379–R384 files.

## One table at release

Keep the [ten 9 mm observations](../r375/direct_observations.csv) and
[four point repeats](../r376/direct_observations.csv). Both sections
belong to the left ring. Keep the original signed half-circulation
reference at release, each shape, the four grid placements, native
addresses, velocities and actual widths, 0.500 mm pitch and full-square
correction. Hold the calibration K and effect E fixed with their
original limits. Move only the tracings over the velocities.

Give each outline five choices in the laboratory x,z plane. Use zero,
left, right, down or up by 1 µm, one axis at a time. Write a for the
facing displacement and b for the far displacement. Record both their
mean and a − b. For each map count zero once, four equal nonzero shifts,
four opposite shifts, four facing alone, four far alone and eight with
the shifts on different axes. Recover the [equal](../r383/summary.csv)
and [opposite](../r384/summary.csv) results under both uncertainty
models, including the two unresolved equal shifts. Retain the matched
translation of the whole measurement as a control.

## Independent checks

1. Use the [archived sections](../r383/integrals.csv) to form
   N(a,b) = F(a) − B(b), in mm²/s. Check signs, the original zeros
   and the [weights](../r383/weights.csv) at shared grid addresses.
   Subtract the signed weights first, then multiply by one velocity
   per address. For the change compare with t(a) Q_F(a) − t(b) Q_B(b)
   using each side's signed step in cells and divided vector. A fixed
   side contributes zero. Check the coefficients as well as the sum.
2. Independently integrate the forward interpolants on each section's
   own arcs. Keep both origins, angular and Cartesian spline curves,
   orientation, knots, seam, grid contacts, full native stencils and
   clearance. Retain source 128/256/512, radial 8/12/16, angular
   32/64/128, level digits 5/9/14, Gauss 4/8/12 and square averaging
   4/6/8. Check flux, circulation, uniform drift, integer relabeling
   and one common translation of all nodes, windows and curves.
   Retain the 1e−8 agreement limit in applicable units and 2e−5 rad
   independent cut limit. No extrapolation.
3. Require N(a,b) − N(a,0) − N(0,b) + N(0,0) = 0 for the exact
   node products. Test the same identity with forward values.
   Separately integrate each change by subtracting velocities before
   integration on the union of the two copies' cuts. Check the sum
   against N(a,b) − N(0,0). This assumes neither a linear response
   to displacement nor odd symmetry. Test all 25 assignments with
   oppositely oriented manufactured circles sharing the same addresses.
   Retain even polynomial terms for unequal displacements.
4. Retain each [section cost](../r383/uncertainty.csv) for its actual
   displacement. Use zero additional cost for an unchanged side.
   Keep the paired and separate endpoint calculations, all floors,
   node, velocity, weight and product charges and independent residuals.
   Add absolute costs outward even when signed changes cancel. Apply
   both K and 100 K/E to the change. Keep the original intervals and
   check all combinations of the two reference limits, the original
   flows and the two section changes. Use exact fractions of stored
   values for decisions. For both 1±P margins with center m and
   limits l,u require 4l−3m > 0 and 5m−4u > 0. A miss requires
   both tests on (−m,−u,−l) for at least one margin. Leave equality
   and insufficient separation unresolved.
5. Distinguish cancellation between tracings from cancellation against
   the original bias. For each passing pair, check both constituent
   single shifts under the same model. Record if either alone gives
   a resolved miss, keeping unresolved comparisons distinct. Separately
   flag a passing change whose magnitude exceeds one percentage point
   even after subtracting four times its numerical cost. Compare signs
   with the original error. Neither diagnostic changes a decision.
   Provide signed tables, figure, independent tests and clean byte replay.

Revisit [the physical questions](../RING_OPPOSITE.md#what-is-hardest-to-do-in-water).
Separate producing a repeatable launch from locating the two outlines
when measuring the slowing. Discuss what to check in repeated tracings
and whether fixing just one outline suffices. No physical tolerance,
probability, duration or measurement performance follows from these
finite shifts.

Stop after this table or earlier at failed prerequisites or independent
controls, lost identity, support or resolution, unresolved contradiction,
resource limit or a necessary owner decision. Disk scratch, one numerical
thread, 1,536 MiB address space and 420 s per command. No new samples,
release, design, placement search, retuning, added velocity error, simulated
noise, outline fit, time evolution, 3D, pressure replay, solver changes
or qualification, hardware, FEM or historical allocation. Keep the
[R291 limits](../r291/PROTOCOL.md), deferred pressure study, volume
baseline, full inversion reference, R323 rejection, both R329 failures
and rotating-water stops. Leave continuous displacements, other directions,
shape error and finding outlines from data open.
