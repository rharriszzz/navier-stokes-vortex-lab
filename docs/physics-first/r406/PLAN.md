# Can rounding on one ruler hide the difference between two tracings?

Scientific R406 · Request R420 · 26 December 2026

## Question and controls

At a steady reference, can the [Wide comparison](../r405/REPLAY.md#the-half-shift-example)
13 → 17 against 23 → 12 give equal readings if we round to the
nearest ½ µm? Find the infimum of the increment allowing **one**
opposite-group comparison to match at some common phase. Determine
whether that value works and keep every first or limiting order.
Check each map and the earliest result anywhere, comparing only
records within one map. Compare pairs and, separately, drawings
against the known original. Test both signed movements alone and
then together with both signed circulation changes.

Verify 15,189 earlier entries and 29 R374 interruption hashes. Bind
this plan and the earlier inputs. In a clean export check 1,420
targeted tests, 280 R379–R405 products and 13 direct tables. Recover
the [R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time),
R397 signed links, R398–R399 assignments and exclusions and the
R400–R405 bounds for spacing, movements and reference shifts.
Keep the ten 9 mm maps, placements, widths, point repeats, both
origins, 0.500 mm pitch and correction, traversals, support,
decisions, numerical allowances and residuals. Keep the 1,831 other
pairs and two unresolved original readings outside the groups.

## One recording rule

Retain the five positions along flight, relative to the original on
each side, in µm. In center, left, right, down, up order these are
q = (0, −½, ½, −√3/2, √3/2). Set g = 0. For every position on one
map use the same increment δ > 0 and phase 0 ≤ φ < δ. Record

    φ + δ floor((q − φ)/δ + ½).

Round exact ties to the higher mark. Reuse every recorded value,
including the common original, on both sides of all drawings.
Take the second tracing minus the first. Reverse the two movement
signs and the two circulation signs together only for pairs. The
warning sees neither group labels nor actual errors. Keep the
physical outlines, flow, sampled velocities, circulation and
slowing fixed. Assume no distribution of phases or camera model.

## Predictions and checks

Each coordinate is within δ/2 of its true value. Use [R405 at
zero shift](../r405/summary.csv) with h = δ as a lower bound for
each order. Expect the Wide equality at ½ µm to fail because the
earlier construction requires opposite extremes of the error
range. Determine independently which orders can approach it.
At 2 µm a mark at zero can cover the entire span. Preserve every
case without a signed circulation link.

Enumerate possible integer differences from the rounded original.
Intersect all five requirements on the same phase, tracking which
endpoints are included. Derive exact intervals of δ and phase,
including phase zero and ties, without assuming monotonicity.
Substitute the saved marks into both movements. Check the full
search independently by following the rounding boundaries, testing
their intersections and both sides, and reconstructing the signed
comparisons from the earlier data. Give examples, exclusion
evidence, tables, a figure, tests and a clean replay.

Ask separately whether releases repeat gap, tilt, circulation and
core profiles at a common age and how to test saving known positions
apart from reference drift and redrawing. No equipment tolerance or
failure rate follows.

Stop at this first-match comparison or earlier at a failed
prerequisite or independent control, lost identity, support or
resolution, unresolved contradiction, resource limit or necessary
owner decision. Use disk scratch, one numerical thread, 1,536 MiB
address space and 420 s per command. No new sample, release, design,
placement search, retuning, added velocity error, noise simulation,
outline fit, evolution, 3D, pressure replay, solver change or
qualification, hardware, FEM or historical allocation. Preserve the
[R291 limits](../r291/PROTOCOL.md) and all earlier stops.
