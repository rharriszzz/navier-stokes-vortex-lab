# How close can two different movement readings come?

Scientific R408 · Request R421 · Step 2 · 27 December 2026

## Question and scope

[Saving both image coordinates before projection](../RING_COMPONENTS.md)
kept every opposite-group comparison distinct through 1 µm. Even so,
the Wide example at ¾ µm left a gap of just 3(2 − √3)/8 µm for some
offsets. Is this the closest approach? A small gap could matter if we
retain only a few digits of the final movement.

Verify 16,733 earlier entries, 29 R374 interruption hashes and the
R407 clean replay. For this uninterrupted continuation, recheck the
published science files, inputs and results against that export.
Bind this plan and inputs. Recover the six R407 tables, R395 groups,
R397 signed links, R398–R399 assignments and exclusions and the
R400–R406 controls. Retain the ten 9 mm maps, five positions, both
origins, placements, widths, point repeats, 0.500 mm pitch and
correction, traversals, support, decisions, numerical allowances and
residuals. Keep the 1,831 other pairs, two unresolved original readings
and ten unchanged references outside the groups.

## What counts as a gap?

Keep g = 0 and the [R407 rule](../r407/REPLAY.md#why-the-components-can-be-compared-separately).
Use 0 < δ ≤ 1 µm, a common increment and separate phase choices for
x and z. Each phase is fixed on both sides across every drawing on
its map. Save the nearest marks with ties up, including the common
original, and reuse them. Project along flight exactly. Keep the
outlines, sampled velocities, slowing and signed circulation fixed.
No warning inputs from labels or true errors. No distribution of
phases. No rounding or new errors after projection in the calculation.

On a single map compare the two signed movements in an alert
record with those in an accurate record. Use the larger absolute
difference, in µm, between their facing readings and between their
far readings. For pairs only, permit reversal of both movements and
both signed circulation changes together. Check movements alone and
then also require agreement of both signed circulation changes in
the existing numerical model. Compare drawings against a known
original separately from pairs. Allow one order at a time.

## Predictions and checks

Find the infimum over all increments and both phases for each
eligible order. Summarize per map and over the ten maps. Include
the exact gap at ¾ µm, the Wide comparison, δ = 1 µm and the true
displacements. Retain every limiting order, pattern and phase
range, distinguish attainable from excluded endpoints and preserve
cases without a signed link.

I expect the smallest gap to be strictly positive, but an increment
just above a rounding transition could leave less margin than the
¾ µm example. Bound the effect of all component errors for small δ.
Compare with a common shortening of the true movements when the
three marks on each axis are equally spaced around zero. Justify
a finite search down to a safe positive cutoff, including what
happens as δ tends to zero. On each fixed mark pattern both
movements scale with δ. Check coincident ties and both sides of
each boundary. Verify coverage independently with raw coordinates
and rational bounds on √3. Explain the implication for two closed
intervals with a common half-width around the final readings.
Distinguish that statement from a deterministic saving rule.

Revisit the repeatability of gap, tilt, circulation and core profiles
at a common age across launches. For measurement, consider how much
precision survives coordinate storage and final reporting, separately
from checking reference drift and redrawing. No experimental tolerance
or failure rate follows.

Supply worked examples, tables, a figure, tests and a clean replay
including 1,495 prerequisite tests, all 295 earlier generated products
and 13 direct tables. Stop at the comparison of closest approaches or
earlier at a failed prerequisite or independent control, lost identity,
support or resolution, unresolved contradiction, resource limit or
necessary owner decision. Disk scratch, one numerical thread, 1,536 MiB
address space and 420 s per command. No new sample, release, design,
placement search, retuning, added velocity error, simulated noise,
outline fit, evolution, 3D, pressure replay, solver change or qualification,
hardware, FEM or historical allocation. Preserve [R291](../r291/PROTOCOL.md)
and all earlier stops.
