# What can independent readings of the zero guarantee?

Scientific R436 · Request R451 · 31 December 2026 UTC

In [R435](../RING_LAG_SEQUENCE.md) we supplied a limit on the
change from one calibration check to the next. If a fit is
possible, how much motion could the observations still hide?
Would it be safe to keep only a bound on that motion?

## Before changing the calculation

Verify 48,128 entries and the 29 separate R374 interruption
hashes. Reproduce [R435](../r435/REPLAY.md#clean-replay)
in a fresh disk export of the published start, including
22 phases, 52 extended parts and 103 reader commands.
Bind this plan and the archived inputs. Reconstruct the
20 R435 tables with 60,671 rows field by field.

Retain the [ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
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

Keep [the saved record](../r435/REPLAY.md#what-the-record-contains).
Lengths here are in µm. Use the 0.8 grid, h = 0.4, g = 0, ties
up, reuse, both starting heights and four signed movements.
Each explanation has a stationary grid and its own s from the
same closed [a,b] with both centers at −s. Compare positions
alone and with both signed changes in circulation, horizontal
alignment known and hidden. Test no counts, lower facing,
lower facing and upper far, and all four. Use only fields
actually saved. In each explanation require the same true
offset to meet the bound, direction and closed circular reading.
One fixed band [−m,p] including its ends applies to all checks
and the target. Keep m,p in [0,h] and any supplied values.
Both half steps give −h.

Keep the finite [ordered observations](../r435/REPLAY.md#ordered-positions-on-a-separate-scale)
and the separate fixed phase and direction references. Fix ρ
and κ in [0,h]. Each occurrence has its own two raw endpoint
intervals and one physical zero zᵢ in [−ρ,ρ]. The steps xᵢ and yᵢ
are r₊ᵢ − zᵢ and zᵢ − r₋ᵢ. Retain their common bracket, separate
directions and circular readings and |xᵢ−yᵢ| ≤ κ. There is no
external restriction on motion beyond the radius.

## Vary just the error of the zero readings

At a fixed subset of observations supply independent readings
cᵢ in [−ρ,ρ]. At those checks only, require |zᵢ−cᵢ| ≤ ε.
Use the entire closed range 0 ≤ ε ≤ 2ρ. Fix each vector of
readings before comparing results. Fit no path, rate, bias
or approach effect.

* Start with the 72 R435 histories, an indicated zero of 0
  everywhere, and the control with no readings. Recover the
  unrestricted endpoint Δ = 2ρ both with no readings and at
  ε = 2ρ. Include empty, single, repeated and contradictory
  histories, ρ = 0, both cap extremes, isolated points, zero
  and the wrap.
* For the five checks in [A and B](../r435/REPLAY.md#five-checks-in-two-orders)
  also keep just the middle reading or omit it, and displace
  the informative reading by +0.01 or −0.01. Preserve the
  [strict corner](../r435/REPLAY.md#the-narrow-b-corner) and
  [20 or 26](../r435/REPLAY.md#twenty-or-twenty-six). Include
  fixed displaced checks on either side of +0.01. Use explicit
  additional controls to test common-band constraints and open
  limits. Preserve the data for every worked example.

## Decisions and independent checks

1. For each feasible history find the supremum of the largest
   absolute consecutive change over all its sequences and bands,
   with a flag for equality. Use zero for fewer than two checks.
   Compare with the [interval bound](../r435/REPLAY.md#what-is-hardest-to-do-in-water).
   Keep a fit with small changes separate from a bound on all fits.
   Show how to obtain actual assignments arbitrarily close to
   any excluded limit.
2. Keep the individual readings in the joint test. Compare with
   R435 after discarding the readings and imposing just the
   sharp bound, preserving its contact flag. Also test what
   happens if an open limit is closed. Only summarize a feasible
   history. Compute history, target and match thresholds and
   least choices throughout ε, including contacts. Distinguish
   impossible history, impossible target, missing signed link,
   separation and match.
3. Check simultaneous lists and disjoint maxima at one band
   and one sequence across maps. Verify the continuum independently,
   including actual step and target assignments, exclusions,
   absolute marks, signed products, reversals, order IDs, minima,
   matching and cover certificates. Include a reader, figure,
   tables, tests and a clean replay with 2,757 prerequisites,
   607 earlier products, the 13 direct R375 and R376 tables,
   the R405 primal and dual audit and new evidence.

## What is hardest to do in water?

For production compare gap, tilt, circulation and core profiles
together at the same age across launches. For measurement could
independent through-tank readings locate the same physical zero
at the relevant instants? Keep times, order, raw positions,
both endpoints, uncertainties, directions and readings. Check
approach, drift, horizontal alignment and independent redrawing
separately. Infer no measured accuracy, probability or equipment
tolerance.

Use disk scratch, one numerical thread, 1,536 MiB address space
and 420 s per command and phase with separate sequential callers.
Keep raw logs local. Record UTC and elapsed clocks. Preserve
each result before the next caller. Stop at this comparison,
including a verified finding of no change, or earlier at a
failed prerequisite or independent control, lost identity,
support or resolution, unresolved contradiction, resource
limit or necessary owner decision. No new sample, release,
design, placement search, retuning, added velocity error,
noise simulation, outline fit, evolution, 3D, pressure replay,
solver change or qualification, hardware, FEM or historical
allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection,
both R329 failures and rotating-water stops.
