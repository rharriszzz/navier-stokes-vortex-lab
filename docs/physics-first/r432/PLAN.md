# What do paired calibration steps tell us about a saved record?

Scientific R432 · Request R445 · 30 December 2026 UTC

A calibration through a filled tank may supply only a bracket for
a step of a reference pattern. If the steps are equal and opposite,
the answers on the two sides must be consistent with **one magnitude**.
What can we conclude about a saved record when one direction band
has to fit every pair and the record in hand?

## Evidence and limits

First verify 42,243 entries plus the 29 R374 interruption hashes
and reproduce [R431](../r431/REPLAY.md#clean-replay) from a fresh
disk export, including all 92 extended checks and 37 documented
reader commands. Bind this plan, the previous inputs and results.
Rebuild the 15 tables with 35,743 rows. Retain the 31,230 order
identities, links, joint products, common numerical assignments,
residuals, exclusions and controls.

Keep the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, widths, point repeats, five positions per outline,
both origins, 0.500 mm pitch and correction, traversals, support,
decisions and numerical allowances. Keep the [two same-map
problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time) separate.
Compare incompatible against accurate pairs and misses against
moved passes. Reverse both sides and both signed changes together
for pairs. Keep the identified original first. Exclude the 1,831
other pairs, two open readings and ten unchanged originals.

Use the [R431 record](../r431/REPLAY.md#what-the-record-contains).
All lengths below are in µm. Keep δ = 0.8, h = 0.4, g = 0, ties
up and reuse on one stationary grid per explanation. Each explanation
has its own s from the same closed [a,b] inside [−h,h], with both
centers at −s. Retain the starting heights, four signed movements and
the selected counts. Audit none, lower facing, lower facing plus
upper far, and all four. Keep positions alone separate from
positions with both signed circulation changes. Compare known and
hidden horizontal alignment. No discarded fields can be recovered.

## Calibration and target

Use an independently checked zero. One pair of distances m = τ₋
and p = τ₊ in [0,h] holds throughout. For λ in [−h,h), negative
means λ < −m, positive means λ > p and unresolved includes both
edges. A reading ℓ in [−h,h) requires circular distance at most
η in [0,h]. Keep the direction and reading together.

* Allow any finite list of pairs. Each pair has its own x in a
  supplied closed [l,u] inside [0,h]. An exact step has l = u.
  The two answers, each with its own direction, reading and error
  radius, refer to wrap(+x) and wrap(−x). Check the step itself
  against both. Test x = 0 and x = h explicitly. Both half steps
  give −h. Do not infer bias, hysteresis or drift.
* Find all edge pairs consistent with the history. For the target
  use the given true bound |λ| ≤ ν, direction, reading and closed
  circular error. Each explanation must satisfy both answers with
  its own true offset at the same edge pair. Find where the target
  is possible and where a match survives for each choice. Give
  the least choice sufficient throughout the remaining possibilities.
  Distinguish impossible history, impossible target, missing signed
  link, separation and match.
* Compare separate step tests with one magnitude per pair. Separately
  ask what is lost by keeping only individual bounds on the edges.
  Distinguish a union of orders over edges from what can hold at a
  single edge pair. Verify the strongest simultaneous claim supported
  by the evidence, or exhibit a counterexample.
* Check both [Narrow examples](../r431/REPLAY.md#worked-narrow-records),
  unequal answers, contradictory repeats, exact and bracketed steps,
  strict and isolated contacts, zero, the seam and the known-edge
  limits. Give exact conditions over the continuum, with independent
  checks of step feasibility, absolute grid marks, true assignments,
  reversals, signed products, order IDs, minima and matching and cover
  certificates on each map and overall. Preserve included and excluded
  boundaries. A verified result of no change is useful.
* Supply a reader, tables, a figure, tests and a clean replay with
  2,458 prerequisite tests, 533 earlier products, the 13 direct R375
  and R376 tables, both R405 checks and the new evidence.

## Water and stopping point

For production ask whether gap, tilt, circulation and core profiles
repeat across launches at a common age. For measurement ask how
to verify equal magnitudes through the filled tank and which
repeated answers could rule out a stationary band. Keep both
calibration endpoints and raw positions. Check zero, approach,
drift, horizontal alignment and independent redrawing separately.
Infer no measured accuracy, probability or equipment tolerance.

Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command and phase in separate sequential callers. Keep
raw logs local. Stop at this calibration comparison or earlier for a
failed prerequisite or independent control, lost identity, support
or resolution, unresolved contradiction, resource limit or decision
requiring the owner. No new sample, release, design, placement search,
retuning, added velocity error, noise simulation, outline fit,
evolution, 3D, pressure replay, solver change or qualification,
hardware, FEM or historical allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection, both
R329 failures and rotating-water stops.
