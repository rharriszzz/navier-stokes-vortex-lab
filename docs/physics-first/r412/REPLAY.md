# Interpreting a maximum vertical count

[Report](../RING_ANCHORS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_anchors_check.py) · [Checks](resources.txt)

## Information available

[Rebuild](../../../physics_first/ring_anchors_inputs.py) all seven
R411 tables. Keep [the same observations](../r411/REPLAY.md#what-the-observer-retains),
including 146 incompatible pairs, 1,023 pairs with both estimates
accurate, 100 misses and 138 moved passes with the original known.
Keep out the other 1,831 pairs, two open readings and ten unchanged
references. The signed controls retain the [numerical links and
common terms](../r397/REPLAY.md), product assignments and exclusions.

All lengths below are in µm. Use the nearest marks on a fixed
grid with one known spacing 0 < δ ≤ 1, one offset per axis on
the whole map, ties to the higher mark and g = 0. Keep the
four signs of the horizontal and vertical differences on the
facing and far sides. The horizontal offset can be anything since
[the signs survive](../r410/REPLAY.md#why-the-sign-survives).
Take the largest absolute vertical step count on the two sides,
called n below. Use no projections.

For interpreting a distance **use only n, δ, the reference
problem and the specified grid information**. Do not infer it
from directions, movement endpoints, velocity estimates, group
labels or knowledge of the true offset. On each map suppose a
reference uses the very same vertical grid as both sides. The
gaps a and b count the steps from −1 to 0 and 0 to 1 respectively.
This is a conditional reading of existing marked levels. It
supplies no position for an original when comparing two arbitrary
drawings. Consider the following information separately.

| Reference | Value | Possible gap patterns when the value is supplied, for ⅔ < δ < 1 |
|---|---|---|
| none | omitted | A B C |
| lower | a = 1 | A B |
| lower | a = 2 | C |
| upper | b = 1 | A C |
| upper | b = 2 | B |
| equal | 1 | A |
| equal | 0 | B C |
| span | 2 | A |
| span | 3 | B C |

## Inverse for one record

With adjacent gaps a and b, both strictly positive, the step
count on each side is one of 0, a, b or a+b. So is the maximum.
Every value can occur. Move one outline and hold the other fixed.
The corresponding true maximum is 0, 1, 1 or 2. With an identified
original, both outlines start at center. Reuse the saved original
and omit the full span from the list. Every permitted count then
means a true maximum of at most 1.

For a single record, take all gap patterns compatible with δ
and the supplied reference. In each pattern that admits n, list
its true maximum. For the question of whether the maximum is 2,
return yes when all possibilities give 2, no when none do and
uncertain otherwise. Reject an impossible count or reference.
For example a count of three is impossible at δ = 1. At δ = 0.8,
an original-known record with two steps cannot come from equal
gaps. The [reader](../../../physics_first/ring_anchors_query.py)
gives all supporting phase ranges for any legal rational spacing.

### Exact coverage

The index of the saved vertical level s is floor((s − φ)/δ + ½)
for a vertical offset φ in [0, δ). Thus a and b are each the
floor or ceiling of 1/δ. Their sum is the floor or ceiling of
2/δ. The possible counts for true 1 and true 2 are disjoint
for 0 < δ ≤ ⅔ by [the midpoint proof](../r411/REPLAY.md#only-three-distances-matter),
including both endpoints ½ and ⅔. At exactly 1 the two gaps
are 1 each, so the full count is 2. This covers the fine and
unit rows of [phases](phases.csv). The example δ = ½ represents
the decision in the fine range. The actual counts there can
be arbitrarily large.

Strictly between ⅔ and 1 the three [offset ranges](../r411/REPLAY.md#exact-offset-ranges)
are as follows. A coordinate tie goes to the higher mark, which
fixes each end below. The example offsets use δ = 0.8.

| Cell | a | b | φ | Example φ | Count for true 1 | Count for true 2 |
|---|---:|---:|---|---:|---|---:|
| A | 1 | 1 | [0, 3δ/2 − 1] or (1 − δ/2, δ) | 0 | 1 | 2 |
| B | 1 | 2 | (δ/2, 1 − δ/2] | 0.5 | 1 or 2 | 3 |
| C | 2 | 1 | (3δ/2 − 1, δ/2] | 0.3 | 1 or 2 | 3 |

Only **n = 2** can have two meanings. That requires A together
with B or C. This explains why one gap can fail and why gap
equality suffices. In fact the full span follows from equality
at **every** spacing. The two adjacent counts differ by at
most one. Their sum is even exactly when they agree. If the
floor and ceiling of 2/δ differ, they are consecutive integers
and equality identifies which to use. Otherwise the sum is
already fixed. The argument applies down to arbitrarily small
positive spacings. It requires the same offset for the reference
and both readings.

## Comparing records on one actual grid

A different question is whether two records could give exactly
the same signs and distance report on one map. For each order,
mark all endpoints on **one actual grid**. Interpret each count
separately as above. Compare three ways to keep the answer.

- **three** keeps yes, no or uncertain.
- **certain** gives yes only for certain full moves, folding
  uncertain into no.
- **possible** gives yes whenever a full move remains possible,
  folding uncertain into yes.

Reverse all signed quantities, including the two circulation
changes, together for the second pair in the reversed order.
This leaves the absolute counts alone. Against an identified
original only the forward order applies. “Position” requires
the signs and reports to agree. “Combined” also requires a
signed circulation link. Each order stands alone.

All 66 [common-direction orders](../r411/residuals.csv) have
a true 2 on one side in the incompatible pair and no vertical
change over 1 in the accurate pair. In A these give counts 2
and 1. Without a reference they report uncertain and no. In B
and C the counts are 3 and either 1 or 2, giving yes and either
no or uncertain. Additional reference information can only
resolve uncertainty toward the truth. Thus **no same-grid order
agrees with all three answers available**. This statement
compares records. It supplies no classification of an isolated
uncertain observation on an unspecified grid.

The following position counts are orders and also distinct
comparisons. Each row gives the three cells for each binary
report and the union over cells. The two one-sided reference
choices can leave the same number of matches on different offsets.

| Reference | Certain A | B | C | Union | Possible A | B | C | Union |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none | 66 | 0 | 0 | 66 | 0 | 56 | 56 | 66 |
| lower | 66 | 0 | 0 | 66 | 0 | 56 | 0 | 56 |
| upper | 66 | 0 | 0 | 66 | 0 | 0 | 56 | 56 |
| equal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| span | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Each nonzero cell contains the same three signed matches. No
order matches at every offset. At zero offset only A applies
in this interval. Every selection with any match first admits
one immediately **above** ⅔, never at ⅔, and separates again
at 1. All other selections with eligible orders separate through
1. The known-original problem has 1,380 orders and 49 signed
links. Its direction agreements are empty.

### Map totals

Count distinct pairs of drawings with uncertain distance for
some offset and no reference, then opposite-group comparisons
with the uncertain answer changed to yes. The two one-gap cases
have identical totals in this table. The zero in a comparison
column with a signed link means tested and separated. A dash
means no link available.

| Map | Width (mm) | Uncertain incompatible | Uncertain accurate | Matches | Matches with one gap | Signed matches with one gap |
|---|---:|---:|---:|---:|---:|---:|
| Lower | 0 | 15 | 62 | 7 | 6 | 0 |
| Lower | 0.5 | 14 | 84 | 6 | 5 | 0 |
| Upper | 0 | 15 | 84 | 7 | 6 | — |
| Upper | 0.5 | 14 | 84 | 6 | 5 | — |
| Narrow | 0 | 15 | 84 | 7 | 6 | 1 |
| Narrow | 0.1875 | 15 | 84 | 7 | 6 | 1 |
| Narrow | 0.5 | 14 | 84 | 6 | 5 | 1 |
| Wide | 0 | 15 | 84 | 7 | 6 | 0 |
| Wide | 0.46875 | 15 | 84 | 7 | 6 | 0 |
| Wide | 0.5 | 14 | 84 | 6 | 5 | 0 |
| All | | 146 | 818 | 66 | 56 | 3 |

On A, uncertainty without a reference affects the 106 incompatible
and 85 accurate records with a true full movement. On B it
affects 30 and 445 with true maximum 1. On C it affects 30 and
437 with true maximum 1. The latter two sets overlap. The
per-map totals count unions, never frequencies in water.

## Narrow and the two questions

Orders 13285, 16435 and 19375 compare 15 → 23 with 0 → 23 at
the three Narrow widths. Both facing movements are up with no
horizontal change. Both far movements are down with no horizontal
change. The first maximum is a+b and the second is max(a,b).
Both signed circulation changes can agree under [R411's
assignments](../r411/REPLAY.md#the-narrow-record). The [worked
table](narrow.csv) gives every answer and reference. For example
at δ = 0.8, the step counts on A are 2 and 1 and those on B
are 3 and 2. The incompatible pair on A has the same count as
the accurate pair on B. These two alignments are different
possibilities for interpreting a single observation. Crossing
them is outside the same-grid comparison.

## Reading the evidence

- [Phases](phases.csv) gives representative spacings and offsets
  and intervals for the saved zero in (−δ/2, δ/2]. The order of
  vector entries elsewhere is fine, A, B, C, unit.
- [Meanings](meanings.csv) takes the reference and count for a
  given example cell. Support lists **all** possible cells for
  this observation at that spacing, lengths their true maxima
  in the same order, and possible_um the distinct lengths.
- [Readings](readings.csv) maps every retained R395 record to its
  [two routes](../r411/REPLAY.md#only-three-distances-matter),
  true maximum, marked counts and answers for all five references.
  [Uncertainty](uncertainty.csv) counts uncertain records by group
  and gives the union in rows labeled any.
- [Residuals](residuals.csv) keeps each common-direction order,
  signed products, both answer vectors and matching cell names
  per report. A blank list means none. [Profile](profile.csv)
  counts orders and distinct comparisons per cell and selection.
  [Summary](summary.csv) gives eligibility, direction agreement,
  union, intersection and zero-offset counts for the open spacing
  interval (⅔, 1). Limit is the largest spacing through which
  every offset separates, included when present. A missing limit
  means no signed link to test.
- [Midpoint](midpoint.csv) checks the earlier either-side results
  using the maximum step count times δ under both cutoff rules.
  It includes all ten maps and pooled totals at six spacings.

## Read one count or compare records

The [standard-library reader](../../../physics_first/ring_anchors_query.py)
takes a decimal or a fraction. With steps supplied, give the
observed reference value, or omit both reference arguments to
work from the count alone. Otherwise it simulates each actual
grid, including a fixed offset if specified, using R405 orders.
The offset is never given to the count interpreter. The default
compares all three answers with signed circulation required.
An order argument shows both records even if distinguished.

    python -BS -m physics_first.ring_anchors_query --increment .8 --steps 2
    python -BS -m physics_first.ring_anchors_query --increment .8 --steps 2 --reference lower --value 1
    python -BS -m physics_first.ring_anchors_query --increment .8 --steps 2 --reference equal --value 1
    python -BS -m physics_first.ring_anchors_query --increment .8 --steps 2 --reference equal --value 0
    python -BS -m physics_first.ring_anchors_query --increment .8 --order 13285
    python -BS -m physics_first.ring_anchors_query --increment .8 --z .5 --report possible --order 13285
    python -BS -m physics_first.ring_anchors_query --increment .8 --reference lower --measurement position --report possible --limit 0
    python -BS -m physics_first.ring_anchors_query --increment 3/4 --reference equal --measurement position --limit 0
    python -BS -m physics_first.ring_anchors_query --increment 2/3 --problem original

## Independent checks

The [archive tests](../../../tests/test_ring_anchors_archive.py)
use standard-library readers and the raw [R387 drawings](../r387/assignments.csv).
Check the coordinates on all maps. Compute each possible marked
movement by distance to the grid at every offset tie and between
ties. For each representative spacing, group all 625 ordered
pairs including stationary controls and all 25 changes from the
original by reference and maximum count. Compare the entire
inverse set, including every ambiguous value. Only the selected
R395 groups enter the comparison counts. Regroup them by observed
signs and reports. Compare all readings, links, matches and
examples with the tables. Independently check the spacing sweep
through R408 boundaries, samples below 1/24 and the earlier
midpoint decisions. [Method tests](../../../tests/test_ring_anchors.py)
cover reference validation, the reader, impossible observations,
tiny spacings, exact endpoints and reversal.

## Clean replay

Start with a fresh disk export. Run each command separately
from the repository root with the usual one numerical thread,
1,536 MiB address space and 420 s per command including the phase.
The [driver](replay.sh) uses the [shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for
other interpreter and library paths as needed. On daisy the
[signal observer](../../workflow/REPLAY_SIGNALS.md) is optional.
Keep its raw logs local.

    timeout 420 bash docs/physics-first/r412/replay.sh maps
    timeout 420 bash docs/physics-first/r412/replay.sh traces
    timeout 420 bash docs/physics-first/r412/replay.sh comparisons
    timeout 420 bash docs/physics-first/r412/replay.sh response
    timeout 420 bash docs/physics-first/r412/replay.sh rounding
    timeout 420 bash docs/physics-first/r412/replay.sh recording

Before and after each phase verify 20,065 earlier entries, 29 R374
interruption hashes, 865 bound inputs and 22 result hashes. Require
1,615 prerequisite and 1,648 targeted tests. Recover seven R375
and six R376 direct tables. Compare 335 generated files byte for
byte from R379 through R412. Response includes the R405 exact
optimization checks. Separate the last comparisons for timing
headroom. Rounding reproduces R406–R410. Recording covers R411,
the nine R412 tables with 7,720 data rows, the [figure](anchors.png)
and the expanded test selection. Keep all [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
