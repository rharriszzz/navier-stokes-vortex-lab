# Saving the two image coordinates before projection

Scientific R407 · Request R421 · Step 1 · 27 December 2026

## What would change the answer?

Can the [Wide comparison](../r406/REPLAY.md#the-first-phase-interval-on-wide)
13 → 17 against 23 → 12 still match at a ¾ µm increment if we save
the two components first? Find the infimum of the increment allowing
one opposite-group match, on each map and anywhere across maps.
Distinguish a limit from an attainable value. Preserve all first
orders and their phase ranges. Check the two signed movements alone
and together with both signed circulation changes, for pairs and for
drawings against a known original.

## Inputs and rules

Verify 15,951 earlier entries and 29 R374 interruption hashes. Bind
this plan and the earlier inputs before the new comparison. Check
1,458 targeted tests, 288 R379–R406 products and 13 direct tables
in a clean export. Recover the R395 groups, R397 signed links,
R398–R399 assignments and exclusions, R400–R405 bounds and R406
comparison. Preserve all ten 9 mm maps, placements, widths, both
origins, point repeats, 0.500 mm pitch and correction, traversals,
support, decisions, numerical allowances and residuals. Keep 1,831
other pairs, two unresolved original readings and ten unchanged
references outside the groups.

Use the [signed horizontal and vertical displacements](../r387/assignments.csv)
relative to the original on each side, in µm. Set reference drift
g = 0. Use one increment δ > 0 per map and two offsets, each in
[0, δ). For each axis choose its phase φ once and record component s
at the nearest mark

    φ + δ floor((s − φ)/δ + ½).

Round ties up. Reuse all values, including the saved zero, across
both sides of all drawings. Project as (x + √3 z)/2 without further
rounding. Subtract the first tracing from the second. Reverse both
movements and both circulation signs together only for pairs. The
warning sees neither labels nor true errors. Keep physical outlines,
flow, sampled velocities, circulation and slowing fixed. Assume no
distribution of phases or camera model.

## Predictions and checks

The component values on one axis are −1, 0 and 1. I expect their
order to stay strict at increments up to and including 1 µm and
the Wide match to fail at ¾ µm. Test whether unequal movements
can still give equal readings. Prove what an irrational projection
preserves, derive the distinct patterns that need testing and
check the [R405 bound at zero shift](../r405/bounds.csv) for each
order with h = (1 + √3)δ/2. Use the component spans to bound the
search. At δ = 3 µm with both phases zero, verify that all positions
map to the same mark. Preserve missing signed links.

Obtain exact phase intervals and all ties, without assuming that a
match persists at larger increments. Give worked examples, tables,
a figure, tests and a clean replay. Independently rebuild boundaries
and their intersections, check both sides and simultaneous ties,
recover signs and movements from the saved original and verify
coverage and exclusions.

Ask what keeps launches from repeating the gap, tilt, circulation
and core profiles at a common age. For measurement, distinguish
saving known displacements before or after projection from tracking
a fixed reference and redrawing. No camera tolerance or failure rate
follows.

Stop at this first-match comparison or earlier at a failed prerequisite
or independent control, lost identity, support or resolution, unresolved
contradiction, resource limit or necessary owner decision. Use disk
scratch, one numerical thread, 1,536 MiB address space and 420 s per
command. No new sample, release, design, placement search, retuning,
added velocity error, noise simulation, outline fit, evolution, 3D,
pressure replay, solver change or qualification, hardware, FEM or
historical allocation. Preserve the [R291 limits](../r291/PROTOCOL.md)
and all earlier stops.
