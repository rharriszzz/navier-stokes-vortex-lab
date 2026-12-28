# How much uncertainty can the offset reading tolerate?

Scientific R426 · Request R427 · 28 December 2026

In the [Narrow comparison](../RING_EXACT_LAG.md#if-we-already-know-the-offset)
the two chosen counts work at +0.201 µm and fail at +0.2005 µm.
An instrument could report a range containing both. It could also
leave a match between two **different** true offsets even if no
single value in the range can explain both records. Check both
possibilities and the first radius at which each occurs.

## What stays fixed

Before new science, verify 34,445 entries plus 29 R374 interruption
hashes. Reproduce [R425](../r425/REPLAY.md#clean-replay) from a fresh
disk export including the separate point, band and reader checks.
Bind this plan, its inputs and the R425 archive. Rebuild every field
of its eleven tables with 49,530 data rows. Recover 31,230 order
identities, signed links, products, common numerical assignments,
residuals, exclusions and controls.

Keep the ten 9 mm maps, placements, widths, point repeats, five
positions per outline, both origins, 0.500 mm pitch and correction,
traversals, support, decisions and numerical allowances. Compare
on the same map, first with positions alone and also requiring
both signed changes in circulation. Keep the [two problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate. Reverse facing and far movements and both signed changes
together only for pairs. Keep identified originals first. Keep
1,831 other pairs, two open readings and ten unchanged originals
outside the selected groups.

## Calibration

Use µm. Fix spacing δ = 0.8, h = 0.4, g = 0 and one stationary
grid in each explanation. Round to the nearest mark with ties up
and reuse every reading. Keep both starting heights and the four
signed movements. Keep the horizontal phase shared across sides,
either known or hidden. Centers sit at −s from their local zeros.
Each explanation chooses its own s within the same closed [a,b]
inside [−h,h]. Keep the four [choices of counts](../r425/REPLAY.md#what-the-record-contains).
Save none, lower facing, lower facing and upper far, or all four.
Do not use unsaved readings or hidden labels to distinguish records.

Report ℓ in [−h,h) and 0 ≤ η ≤ h. The lag λ is far minus facing
vertical phase, wrapped to [−h,h). Require its distance from ℓ
on the circle of circumference δ to be **at most η**. Compare

1. both explanations using ℓ exactly,
2. both using one common λ anywhere in the closed arc,
3. each using its own λ in the arc.

Derive necessary and sufficient conditions in a, b, ℓ and η,
the first radius allowing a match, whether it is attained,
the least sufficient count among the four choices and all
strict differences between the last two tests. Check arbitrarily
small positive radii, exact shifts, contact with zero and both
half shifts. Include both sides of the wrap and both raw half
steps. Check recovery of R425 for η = 0, [R423](../RING_INTERVALS.md)
for ℓ = 0 and for η = h at any ℓ. Establish the relation to
[R424](../RING_LAG_SIGN.md) on arcs confined to one sign.

## Checks and limits

Independently check the seven geometries, feasibility and boundary
attainment across the continuum. Verify absolute marks, reversal,
ties, saved readings, signed and missing links, counts and disjoint
sets with covers for each map and overall. Supply worked Narrow
records around +0.201, +0.399 and −0.4 µm, tables, a reader, a
figure, tests and a clean replay with 2,102 prerequisite tests,
448 earlier products, 13 direct tables, the R405 audit and the
new evidence.

For production, ask whether the gap, tilt, circulation and core
profiles repeat at the same age across launches. For measurement,
ask what known displacements through the filled tank could establish
near zero and at the wrap. Retain raw positions and both calibration
endpoints. Check drift, horizontal alignment and independent redrawing
separately. Infer no experimental accuracy, probability or hardware
tolerance from the radius.

Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command and phase. Stop at this finite calibration comparison
or earlier at a failed prerequisite or independent control, lost
identity, support or resolution, unresolved contradiction, resource
limit or necessary owner decision. No new sample, release, design,
placement search, retuning, added velocity error, noise simulation,
outline fit, evolution, 3D, pressure replay, solver change or qualification,
hardware, FEM or historical allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
deferred pressure study, volume baseline, full inversion reference,
R323 rejection, both R329 failures and rotating-water stops.
