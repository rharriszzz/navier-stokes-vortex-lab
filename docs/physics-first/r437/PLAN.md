# What if all the zero readings share one error?

Scientific R437 · Request R452 · 31 December 2026 UTC

A single offset of a reference scale can move every indication by
the same amount while preserving differences. When testing the
same observations, what do we lose by letting those shifts vary
independently?

## Before changing the calculation

Verify the 49,702 entries and the 29 separate R374 interruption
hashes. Reproduce [R436](../r436/REPLAY.md#clean-replay) from a
fresh disk export of the published start, including 23 phases,
63 extended parts and 120 documented reader commands. Bind this
plan and the archived inputs. Reconstruct the 24 R436 tables
with 159,799 rows field by field.

Keep the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths and point repeats, five positions
per outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances. Preserve all 31,230
order identities, signed links, joint products, common numerical
assignments, residuals, exclusions and controls. Keep the
[two same-map problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time).
For pairs compare incompatible with accurate pairs in both orders.
Reverse both sides and both signed changes in circulation together.
Exclude the other 1,831 pairs. For identified originals compare
misses with moved passes, keeping the original first. Exclude
the two open readings and ten unchanged originals.

## What stays fixed

Use [the saved record](../r436/REPLAY.md#what-the-record-contains).
Lengths here are in µm. Use the 0.8 grid, h = 0.4, g = 0, ties up,
reuse, both starting heights and four signed movements. Each
explanation has a stationary grid and its own s in the same closed
[a,b] with both centers at −s. Use positions alone and with both
signed changes in circulation, horizontal alignment known and
hidden. Test no counts, lower facing, lower facing and upper far,
and all four. Use only fields actually saved. In each explanation
the same true offset must meet its bound, direction and closed
circular reading. One fixed band [−m,p] including its ends applies
to the whole history and target, with m,p in [0,h]. Keep any
known widths. Both half steps give −h.

Retain the [ordered observations](../r436/REPLAY.md#independent-zero-readings)
and separate fixed phase and direction references. Fix ρ and κ
in [0,h]. Each occurrence has its own two raw endpoint intervals
and one zᵢ in [−ρ,ρ]. The steps xᵢ and yᵢ are r₊ᵢ − zᵢ and
zᵢ − r₋ᵢ. Preserve their common bracket, separate directions
and circular readings and |xᵢ−yᵢ| ≤ κ. There is no external
restriction on changes beyond the radius.

## Vary only the correction bound

Keep each supplied cᵢ in [−ρ,ρ] and fix ε₀ in [0,2ρ] before each
comparison. Test one common u with |u| ≤ β and |zᵢ−cᵢ−u| ≤ ε₀ at
every measured check. A missing reading supplies no such row.
Apply u only to the linear zero readings. Leave the raw endpoints,
phase and direction references alone. Compare with a separate
correction at each measured check, equivalent to the R436
allowance min(2ρ, ε₀+β). Recover R436 at β = 0. Cover every
real β in [0,2ρ]. Fit no bias, path, drift or approach effect
from the target.

* Start with all 98 [R436 examples](../r436/cases.csv) at
  ε₀ = 0 and every positive-radius case also at 0.010. Include
  empty, single, repeated and contradictory histories, missing
  and displaced readings, ρ = 0, both cap extremes, strict and
  isolated contacts, zero and the wrap.
* Also use ε₀ = 0.005, 0.015, 0.020, 0.030, 10⁻¹⁸ and 2ρ
  (once each) for A-middle, B-middle, B-shared, B-shared-line,
  four-counts, B-open-limit, B-open-reverse, displaced-band,
  A-isolated, B-isolated, B-singleton and full-change-swap.
  Preserve the [two Narrow records](../r436/REPLAY.md#the-informative-check),
  [strict corner](../r436/REPLAY.md#the-narrow-b-corner),
  [excluded motion limit](../r436/REPLAY.md#why-contact-matters)
  and [16, 20 and 26](../r436/REPLAY.md#sixteen-twenty-or-twenty-six).
  Keep additional checks of limiting cases separate from the fixed
  examples.

## What to verify

1. Compute the sharp supremum of the largest absolute consecutive
   change over all feasible bands, corrections and sequences before
   using a target, including equality. Use zero for fewer than two
   observations. Exhibit actual assignments near any excluded limit.
   Separate a small-change fit from a guarantee covering every fit.
2. Give exact history, target, match and least-choice thresholds
   throughout β for both interpretations of the correction. Keep
   impossible history, impossible target, missing signed link,
   separation and match distinct. Distinguish a union from a list
   or a disjoint maximum attainable with one band, one correction
   choice and one sequence across maps.
3. Verify the continuum independently. Check corrections, actual
   raw positions and steps, target witnesses, exclusions, absolute
   marks, signed products, reversals, order IDs, minima, matchings
   and covers. Include a reader, figure, tables, tests and a clean
   replay with 2,862 prerequisites, 632 earlier products, 13 direct
   R375 and R376 tables and the R405 primal and dual audit.

## What is hardest to do in water?

For production compare gap, tilt, circulation and core profiles
together across launches at a common age. For measurement, could
a through-tank reference distinguish a common offset in the zero
readings from uncertainty at each check? Preserve raw endpoints,
positions and intervals, readings, uncertainty sources, order,
directions and times. Check approach, drift, horizontal alignment
and independent redrawing separately. Infer no measured accuracy,
probability or equipment tolerance.

Use disk scratch, one numerical thread, 1,536 MiB address space
and 420 s per command and phase with separate sequential callers.
Keep raw logs local. Record UTC and elapsed clocks. Preserve each
result before the next caller. Stop at this comparison, including
a verified finding of no change, or earlier at a failed prerequisite
or independent control, lost identity, support or resolution,
unresolved contradiction, resource limit or necessary owner
decision. No new sample, release, design, placement search,
retuning, added velocity error, noise simulation, outline fit,
evolution, 3D, pressure replay, solver change or qualification,
hardware, FEM or historical allocation. Preserve the
[R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops.
