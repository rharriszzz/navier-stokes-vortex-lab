# How far can the zero move between checks?

Scientific R435 · Request R448 · 30 December 2026 UTC

[One shared zero](../RING_LAG_ZERO.md) can rule out a match
that would be possible if each observation had its own zero.
What does the same record tell us if we know only a bound on
the change from one check to the next?

## Before changing the calculation

Verify 46,598 entries and 29 separate R374 interruption hashes.
Reproduce [R434](../r434/REPLAY.md#clean-replay) in a fresh disk
export, including all 32 extended parts and 75 reader commands.
Bind the plan and earlier inputs and results. Reconstruct the
18 R434 tables with 50,137 rows field by field. Retain the 31,230
order identities, signed links, joint products, common numerical
assignments, residuals, exclusions and controls.

Keep the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, point repeats, five positions per
outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances. Retain the two
[same-map problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time).

* Compare incompatible pairs of tracings with accurate pairs.
  Keep both orders, reversing both sides and both signed changes
  in circulation together. Exclude the other 1,831 pairs.
* Keep the identified original first and compare misses with
  moved passes. Exclude two open readings and ten unchanged originals.

## What stays fixed

Use the [R434 record](../r434/REPLAY.md#what-the-record-contains)
in µm. Keep the 0.8 µm grid, h = 0.4, g = 0, ties up, reuse,
both starting heights, four signed movements and the selected
reference counts. Each explanation has a stationary grid and
can choose its own s in the same closed [a,b] with both centers
at −s. Test positions alone and with both signed circulation
changes, with horizontal alignment known or hidden.

Compare no counts, lower facing alone, lower facing with upper
far and all four. Use only fields actually saved. Each explanation
has to satisfy the true offset bound, direction and closed
circular reading interval at one true offset. Use one direction
band [−m,p] including both ends, with m,p in [0,h]. Both half
steps wrap to −h. Retain any supplied edges as constraints.
The direction and phase references stay fixed.

## The one varying bound

On the [separate position scale](../r434/REPLAY.md#raw-positions-on-a-linear-scale),
keep a finite ordered history. Fix ρ,κ in [0,h]. In observation
i require one zᵢ in [−ρ,ρ] for both endpoints. Each occurrence
has its own endpoints in the two stated closed intervals. The
two magnitudes xᵢ = r₊ᵢ − zᵢ and yᵢ = zᵢ − r₋ᵢ must meet that
pair's common bracket, both directions and circular readings,
and |xᵢ − yᵢ| ≤ κ. Require

    |zᵢ₊₁ − zᵢ| ≤ Δ        at every transition,    0 ≤ Δ ≤ 2ρ.

Vary only Δ for each comparison. This is a supplied limit per
transition. Fit no drift, rate, bias or approach effect.

## Decisions and checks

1. Give the exact first history, target and each match with
   endpoint flags, and the least sufficient choice on the whole
   interval of Δ. Separate impossible history, impossible target,
   missing signed link, separation and match. Recover R434
   shared at 0 and separate at 2ρ. Include ρ = 0, κ = 0 and h,
   empty and single histories, unrestricted positions, supplied
   edges, repeats, contradictions, isolated contacts, exact zero
   and the wrap.
2. Check [Narrow B](../r434/REPLAY.md#one-count-or-four),
   [both original records](../r434/REPLAY.md#both-original-records)
   and [the 26-order record](../r434/REPLAY.md#twenty-out-of-twenty-six).
   Test whole-history reversal separately from permuting
   intermediate checks. Determine which [edge-range and
   attainment results](../r434/REPLAY.md#which-shortcuts-survive)
   survive. Separate the union of possible matches from the
   lists and disjoint maxima achievable with one sequence and
   one band. Preserve the same setting across maps.
3. Verify the continuum independently. Reconstruct actual
   sequences, endpoint positions, step magnitudes, absolute marks,
   signed products, reversals, order IDs and costs. Check matching
   and cover certificates by map and overall. Supply a reader,
   figure, tables, tests and fresh replay with 2,666 prerequisite
   tests, 586 earlier products, the 13 direct R375 and R376 tables,
   R405 primal and dual audit and new evidence.

## What is hardest to do in water?

For production, compare gap, tilt, circulation and core profiles
across launches at a common age. For measurement, could independent
timed zero checks through the filled tank support the required
bound? Keep the raw endpoints, times, directions, readings and
their order. Check approach, drift, horizontal alignment and
independent redrawing separately. Infer no measured accuracy,
probability or equipment tolerance.

Use disk scratch, one numerical thread, 1,536 MiB address space
and 420 s per command and phase with separate sequential callers.
Keep raw logs local and record elapsed clocks and UTC. Stop at
this comparison, including a verified finding of no change, or
earlier at a failed prerequisite or independent control, lost
identity, support or resolution, unresolved contradiction,
resource limit or necessary owner decision. No new sample,
release, design, placement search, retuning, added velocity
error, noise simulation, outline fit, evolution, 3D, pressure
replay, solver change or qualification, hardware, FEM or
historical allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops.
