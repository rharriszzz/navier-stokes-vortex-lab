# Which scale supplies the endpoints?

Scientific R438 · Request R454 · 1 January 2027 UTC

If the scale used for the zero readings also locates both
endpoints of every calibration step, does its displacement
matter? Compare two interpretations of **one** saved record.
Keep the physical bound on the zero independent of that scale.

## Before the comparison

Verify 51,322 entries and the 29 separate R374 interruption
hashes. Reproduce [R437](../r437/REPLAY.md#clean-replay) from
a fresh disk export of the published start. Include 25 phases,
111 extended parts and all 151 reader commands with printed
answer checks. Preserve any interrupted calls separately.
Bind this plan and the input list before calculating results.
Rebuild the 26 R437 tables, checking every field of 284,273
rows before relying on the earlier comparison.

Retain the [ten 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths and point repeats, five positions
per outline, both origins, 0.500 mm pitch and correction,
traversals, support, decisions and numerical allowances. Keep
all 31,230 order identities, signed links, joint products, common
numerical assignments, residuals, exclusions and controls.

## One saved record

Use [both same-map problems](../r437/REPLAY.md#what-must-be-told-apart-on-a-single-map).
Compare incompatible and accurate pairs in both relative orders.
Reverse both sides and both signed changes in circulation together.
Keep an identified original first when comparing a miss with a
moved pass. Preserve the 1,831 other pairs, two open readings
and ten unchanged originals as exclusions. Test positions alone
and positions with both signed changes, with horizontal alignment
known and hidden. Use only the fields saved. Compare no extra
counts, the lower facing count, that count with the upper far
count and all four.

Use µm throughout the calibration. Keep the 0.8 grid, h = 0.4,
g = 0, ties up, reuse, both starting heights and four signed
movements. Each explanation uses one stationary grid, its own s
in the same closed [a,b] and both centers at −s. One true offset
in each explanation must satisfy the bound, direction and circular
reading with its original error. Keep the phase and direction
references fixed. One closed band [−m,p] with m,p in [0,h] applies
to all checks and both explanations. Preserve any given edges.
Both signs at the half step give −h.

## Two endpoint references

Keep every occurrence of the [ordered checks](../r437/REPLAY.md#raw-positions-at-each-check).
Fix ρ and κ in [0,h] and ε₀ in [0,2ρ]. At check i take one
physical zero zᵢ in [−ρ,ρ]. When supplied, cᵢ is in [−ρ,ρ]
and requires |zᵢ−cᵢ−u| ≤ ε₀. One signed u applies to the whole
sequence, |u| ≤ β. Vary only β in [0,2ρ].

Take indicated positions a₊ᵢ and a₋ᵢ in their respective recorded
intervals. Compare these rules, including at checks with no cᵢ.

| Reference | Physical endpoints | Zero used with indicated endpoints |
|---|---|---|
| Fixed, as in R437 with a common correction | r₊ᵢ = a₊ᵢ and r₋ᵢ = a₋ᵢ | wᵢ = zᵢ |
| Same scale | r₊ᵢ = a₊ᵢ+u and r₋ᵢ = a₋ᵢ+u | wᵢ = zᵢ−u |

In both cases xᵢ = r₊ᵢ−zᵢ and yᵢ = zᵢ−r₋ᵢ. Preserve the
bracket, |xᵢ−yᵢ| ≤ κ, directions and wrapped readings. Impose
no external cap on change beyond the radius. Estimate no error,
path, approach effect or drift from the target.

## Predictions and controls

* At β = 0 the two models must agree. Translating endpoints,
  indications **and** the allowed physical interval together
  must leave measurements, changes and decisions invariant.
  In the same-scale model a supplied reading bounds wᵢ directly.
  Check whether the physical interval still restricts a common
  translation of **all** the wᵢ. Do not clip wᵢ to the physical
  radius or to a wrapped phase interval.
* Use all 267 [R437 comparisons](../r437/cases.csv) unchanged.
  Keep the two Narrow records, including all 32 subsets of their
  five zero readings at ε₀ = 0.010 as separate tests. Revisit
  the strict corner, direction despite equal absolute changes,
  excluded limits and the 16, 20 and 26 disjoint matches.
* Keep four additional controls separate in the totals. Use
  `B-shared` and `four-counts` at ρ = 0.010, ε₀ = 0.015,
  and `A-middle-missing` and `B-middle-missing` at ρ = 0.020,
  ε₀ = 0. Leave every other field fixed. Test whether the two
  references can permit exactly the same physical sequences and
  corrections yet give different decisions in either direction.
  Compare signed transitions as well as absolute ones.
* Check empty, single, repeated and contradictory histories,
  missing and displaced readings, both mismatch extremes, ρ = 0,
  ε₀ = 0 and 2ρ, strict and isolated contacts, zero and the wrap.
  Include indicated positions outside the wrapped interval. Do
  not presume nesting between the two reference choices.

## What would settle it?

1. Give the sharp upper limit of the largest absolute consecutive
   change before applying the target, throughout β. Include contact.
   Use zero for a feasible history with fewer than two checks. Supply
   actual fits, including ones approaching excluded limits. Distinguish
   a quiet fit from a guarantee over every fit.
2. Give exact history, target, match and least-choice thresholds
   throughout β. Distinguish impossible history, impossible target,
   missing signed link, separation and match. Compare the union with
   attainable lists and maxima using one band, correction and sequence
   across maps. Check reversal.
3. Independently verify the continuum, corrections, physical and
   indicated endpoints, signed steps, residuals, exclusions, absolute
   marks, signed products, identities, matching and cover certificates
   and minima. Provide a reader, figure, tables, tests and clean replay
   with 2,993 prerequisites, 659 earlier products, 13 direct R375 and
   R376 tables and the R405 audit. Split phases to retain the limits.

## What is hardest to do in water?

For production, compare gap, tilt, circulation and core profiles
together across launches at a common age. For measurement, could
a through-tank check distinguish a displacement of the whole scale
from motion against an independent reference? Identify which
reference supplies each endpoint, zero indication and radius.
Keep positions, intervals, uncertainties, indications, times, order,
directions and circular readings. Check approach, drift, horizontal
alignment and independent redrawing separately. Infer no measured
accuracy, probability or equipment tolerance.

Use local disk scratch, one numerical thread, 1,536 MiB and 420 s
per command and phase with separate sequential callers. Preserve
and verify each result before the next caller. Keep raw logs local
with UTC times and elapsed clocks. Stop at this comparison, including
a verified finding of no change, or earlier at a failed prerequisite
or independent control, lost identity, support or resolution,
unresolved contradiction, resource limit or necessary owner decision.
No new sample, release, design, placement search, retuning, added
velocity error, noise simulation, outline fit, evolution, 3D,
pressure replay, solver change or qualification, hardware, FEM or
historical allocation. Preserve the [R291 limits](../r291/PROTOCOL.md),
[deferred pressure study](../../../SESSION_HANDOFF.md#deferred-translation),
volume baseline, full inversion reference, R323 rejection, both R329
failures and rotating-water stops.
