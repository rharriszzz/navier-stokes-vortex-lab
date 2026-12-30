# How closely must the two calibration steps agree?

Scientific R433 · Request R446 · 30 December 2026 UTC

We may be able to bound how much two opposite displacements
differ through a filled tank. What would such a bound establish
about one saved record? Keep the assumptions for the record
separate from those for the calibration observations.

## Evidence to recover

Verify 43,658 entries plus the 29 separate R374 interruption
hashes. Reproduce [R432](../r432/REPLAY.md#clean-replay) from a
fresh disk export including its 14 extended checks and 50 reader
commands before the new calculation. Bind this plan, the preceding
inputs and results. Reconstruct all 16 tables and compare all
17,374 rows field by field. Retain all 31,230 order identities,
signed links, joint products, common numerical assignments,
residuals, exclusions and controls.

Keep the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, point repeats, five positions per
outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances. Keep the [two
same-map comparisons](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
distinct. Compare incompatible pairs with accurate pairs, and
misses with moved passes when the original is identified. Keep the
original first. For pairs reverse both sides and both signed changes
together. Preserve the exclusions of 1,831 other pairs, two open
readings and ten unchanged originals.

## Observations and question

Keep the [record](../r432/REPLAY.md#what-the-record-contains).
Use µm. Keep δ = 0.8, h = 0.4, g = 0, ties up and reuse on one
stationary grid per explanation. Use a shift s in the same closed
[a,b] for each explanation independently, with both centers at −s.
Use both starting heights, four signed movements and the selected
reference counts. Test no counts, lower facing, lower facing with
upper far, and all four. Keep positions alone and positions with
both signed changes in circulation, with known and hidden horizontal
alignment. Audit only fields actually saved.

Keep an independently checked zero and one fixed pair of distances
m,p in [0,h] for every observation. Use [−h,h) for wrapped offsets.
Negative means below −m, positive means above p and unresolved
includes both edges. Readings have their own closed circular error
bounds. For the one observed target, each explanation must meet
the true offset bound, direction and reading at its own true offset.

* For any finite list of opposite pairs, each pair supplies a closed
  bracket [l,u] in [0,h] for both x₊ and x₋. Use |x₊−x₋| ≤ κ
  with the same 0 ≤ κ ≤ h throughout. Each pair can have its own
  magnitudes. Apply the two direction and reading tests at wrap(+x₊)
  and wrap(−x₋) respectively, including **both** half steps at −h.
  Infer no bias, approach dependence or drift.
* Give exact conditions on the edge pairs and the least sufficient
  choices as κ varies. Find the threshold and endpoint flag for
  history feasibility, target feasibility and each possible match.
  Distinguish impossible history, impossible target, missing signed
  link, separation and a match. Test whether one band can still
  attain the union of all lists for one target and whether tight
  individual edge ranges preserve that guarantee after joint fitting.
* Recover the [two earlier limits](../r432/REPLAY.md#three-different-relaxations)
  at κ = 0 and κ = h. Compare the 51 earlier cases. Include both
  [Narrow records](../r432/REPLAY.md#worked-narrow-records), mixed
  directions, contradictory repeats, positive slack, exact steps,
  open ends, isolated contacts, zero, fixed edges and the wrap.
  Preserve finite and impossible cases even if nothing changes.
* Verify the continuum independently. Check actual step assignments,
  target offsets, absolute marks, reversals, signed products, order
  identities, minima, matching and cover certificates by map and
  overall. Include reader, figure, tables, tests and a clean replay
  with 2,523 prerequisite tests, 550 earlier products, the 13 direct
  R375 and R376 tables, R405 primal and dual audit and new evidence.

## Water and stopping point

For production compare launch gap, tilt, circulation and core profiles
at the same age. For measurement ask how to bound the difference in
the opposite displacements through the filled tank. Keep raw positions
and both endpoints. Check zero, approach, drift, horizontal alignment
and independent redrawing separately. Infer no measured accuracy,
probability or equipment tolerance.

Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command and phase. Use separate sequential callers. Keep
raw logs local. Stop at this mismatch comparison or earlier for a
failed prerequisite or independent control, lost identity, support
or resolution, unresolved contradiction, resource limit or decision
requiring the owner. No new sample, release, design, placement search,
retuning, added velocity error, noise simulation, outline fit,
evolution, 3D, pressure replay, solver change or qualification,
hardware, FEM or historical allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection, both
R329 failures and rotating-water stops.
