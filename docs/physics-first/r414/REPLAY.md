# When two fixed grids could fit one report

[Report](../RING_ALIGNMENT.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_alignment_check.py) · [Checks](resources.txt)

## Which records are compared?

[Recover](../../../physics_first/ring_alignment_inputs.py) all
seven R413 tables and check the [phase combinations](../r413/REPLAY.md#the-open-interval)
for the 56 comparisons that survive with four signed step counts.
Use facing x and z then far x and z. The observer knows the
map, the spacing and now a vertical offset report. No reference
gaps are supplied. The grid stays fixed within either explanation,
g = 0. Reuse a saved original. We compare an unidentified record
against both groups, **one comparison at a time**.

Keep the earlier [readings and exclusions](../r413/REPLAY.md#two-possible-explanations).
For pairs there are 146 incompatible and 1,023 accurate records
across the ten maps. Compare within a map, allowing both orders
of the accurate pair and reversing all signed changes together.
The other problem uses 100 misses and 138 moved passes, always
starting from the known original. The 1,831 remaining pairs,
two open readings and ten unchanged references stay outside.

Position uses the movement counts and alignment information.
Combined also requires both signed circulation changes to agree
under one common numerical assignment for that comparison.
Retain the [links and their products](../r397/REPLAY.md). There
is no new velocity error. A single rule spanning different
possible numerical assignments could face additional conflicts.
The true levels, actual offset, group and true error are never
inputs to a warning.

## Three cells are sufficient

Measure distances in µm. For 0 < δ ≤ ⅔ or δ = 1, [R413](../r413/REPLAY.md#why-only-seven-patterns-remain)
already excludes every conflict even without an offset report.
For **⅔ < δ < 1** put h = δ/2, t = 3δ/2 − 1, w = 1 − δ = h − t.
For levels −1, 0 and 1, record nearest mark indices
floor((level − φ)/δ + ½). Ties go up. As φ increases, an index
changes just after a tie. Here are the three patterns for either
axis, with half-open intervals taken modulo δ.

| Cell | Offset φ | Lower gap in steps | Upper gap in steps |
|---|---|---:|---:|
| A | (−t, t] | 1 | 1 |
| B | (h, δ − t] | 1 | 2 |
| C | (t, h] | 2 | 1 |

The [orders](orders.csv) require just **AB** or **AC** on z.
AB means A in the incompatible explanation, B in the accurate
one. Each order permits either all nine x pairs, or a particular
unequal pair AB or AC on x. All combinations with its specified
z pair have been checked against the R413 scenario IDs. Thus
knowing any common horizontal offset keeps exactly the orders
with all nine choices. The value of that known offset cannot
change membership. We use zero as an example.

## A report with bounded uncertainty

Take the same report 0 ≤ q < δ and uncertainty 0 ≤ ε ≤ h in
both explanations. Each true vertical offset must lie within
circular distance ε of q, endpoints included. These are
alternative constant alignments. Nothing moves between readings.

For cell J = (l, u] its admissible reports are precisely

    q ∈ (l − ε, u + ε]   modulo δ.

Indeed, [q − ε, q + ε] must meet a copy of J. This requires
q + ε > l and q − ε ≤ u on that copy. The expanded interval
covers the whole circle when its length reaches δ. In
particular there is no isolated hole at equality. Intersect
the report intervals for A and B to obtain AB, and likewise
for AC. Intersect with the applicable orders. This rule covers
every real spacing, report and uncertainty in scope.

At fixed ε split the report circle at 0 and at all six expanded
endpoints modulo δ. Use (lower, upper] and identify δ with
zero. At a simultaneous boundary all changed conditions have
their left-hand values. At fixed q we can instead ask for the
**first uncertainty** for a cell. For each copy shifted by
−δ, 0 or δ let l and u denote its shifted ends. These copies
suffice since each original interval is within (−δ/2, δ)
and the report band lies in [−δ/2, 3δ/2). Further copies cannot
improve the nearest distance. Compute

    r = max(0, l − q, q − u).
    Equality at r works exactly when q + r > l.

Use the smallest r over copies. At equal minima either
inclusive copy is enough. For a pair of cells take the larger
of the two bounds. Equal bounds must both be included for
equality to work. For any conflict among several allowed
families take the earliest, retaining equality if any tied
family admits it. If no family survives there is no onset.
[Exact implementation](../../../physics_first/ring_alignment.py)
uses rational arithmetic and recovers witnesses by direct
intersection of the original intervals with the report band.

### Boundary reports

The following entries are infima. A closed entry admits
equality. An open one requires strictly more uncertainty.

| Report q | AB infimum | Equality for AB | AC infimum | Equality for AC |
|---|---:|---|---:|---|
| 0 | t | closed | t | open |
| t | min(2t, w) | if 2t ≤ w | 0 | open |
| h | w | closed | w | closed |
| δ − t | 0 | open | min(2t, w) | if w ≤ 2t |

For example at t we already have A. We reach the right end
of B by moving 2t to the left, or its open left end by moving
w to the right. At δ − t we already have B. Reaching A needs
any positive amount. Reaching C via h includes equality at
w while the route through t excludes equality at 2t.
At δ = ¾ both routes tie and the closed end suffices in each
case. At h, A can use its included endpoint t and B can use
any sufficiently small positive movement from h.

At ε = 0 only one cell is possible, agreeing with the shared
vertical control. At ε = h every cell is possible and we recover
the unreported alignment result, filtering x if known.
For every **positive** ε, q = δ − t admits AB and q = t admits
AC. Thus no positive uncertainty guarantees separation
uniformly in q where a family is present. Some individual
reports have a positive margin. At zero report the infimum
in either family equals 3δ/2 − 1 and is attained only in AB.

## Counts and disjoint sets

Read the following rows only when that family or combination
is admitted. Count each comparison once. Each has one surviving
order. Within each count the second number gives the maximum
number sharing no record. Missing links are kept separate from
separations after adding movement information.

| Admitted families | Position, x hidden | Position, x known | Combined, either x condition |
|---|---:|---:|---:|
| Neither | 0 / 0 | 0 / 0 | 0 / 0 |
| AB only | 30 / 20 | 20 / 10 | 3 / 3 |
| AC only | 26 / 20 | 16 / 10 | 0 / 0 |
| Both | 56 / 30 | 36 / 10 | 3 / 3 |

There are 14,925 eligible pair comparisons, 29,850 orders and
377 signed links. The 1,380 known-original comparisons have
49 signed links. None match in all directions with a known
original. A dash indicates no eligible signed link. In the
next table AB and AC are separate counts, even if a single
report admits both.

| Map | Width (mm) | AB hidden | AC hidden | AB known | AC known | Pair links | Combined AB | Original links |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lower | 0 | 3 | 3 | 2 | 2 | 9 | 0 | 3 |
| Lower | 0.5 | 3 | 2 | 2 | 1 | 17 | 0 | 4 |
| Upper | 0 | 3 | 3 | 2 | 2 | — | — | — |
| Upper | 0.5 | 3 | 2 | 2 | 1 | — | — | — |
| Narrow | 0 | 3 | 3 | 2 | 2 | 112 | 1 | 10 |
| Narrow | 0.1875 | 3 | 3 | 2 | 2 | 112 | 1 | 10 |
| Narrow | 0.5 | 3 | 2 | 2 | 1 | 105 | 1 | 10 |
| Wide | 0 | 3 | 3 | 2 | 2 | 8 | 0 | 4 |
| Wide | 0.46875 | 3 | 3 | 2 | 2 | 8 | 0 | 4 |
| Wide | 0.5 | 3 | 2 | 2 | 1 | 6 | 0 | 4 |

On each map with hidden x there are two disjoint conflicts
in AB, two in AC and three in the union. With known x there
is just one in each nonempty selection. Each of the three
Narrow links uses its own two records. In [states](states.csv),
matching lists disjoint order IDs, and cover_alert plus
cover_accurate list records together touching every conflict
for that selection. Equality of these sizes certifies each
maximum. These are individual possibilities, with no claim
of simultaneous realization of distinct conflicts on one grid.

### Narrow

For δ = 0.8, q = 0.6, ε = 0.001 the [witnesses](narrow.csv)
0.6005 and 0.5995 yield (0,2,0,−1) for 15 → 23 and 0 → 23.
This is order 13285 and likewise orders 16435 and 19375 at
the other widths. The [signed products](../r411/REPLAY.md#the-narrow-record)
still apply. At ε = 0.05 with this spacing AB occurs precisely
for q in (0.55, 0.65] and AC for q in (0.15, 0.25]. Only AB
has any signed conflict. At q = 0 the pair 0 and 0.6 is first
admitted at ε = 0.2 by circular distance. At q = 0.2 and
ε = 0.2, AC is possible but AB is still excluded.

## Archive and reader

- [Summary](summary.csv) gives the denominator, conflicts
  with full vertical uncertainty, families and limiting
  results by map and across maps. Uniform_limit is the largest
  spacing through which separation holds at every q and ε.
  Separation also holds at 1. Uniform_inf and zero coefficients
  apply to matching selections only in the open spacing range.
  Use zero_slope × δ + zero_constant at q = 0.
- [Thresholds](thresholds.csv) gives cell and family onsets
  at selected reports including all ties in that range.
  First takes the earlier family before filtering orders.
  [Radii](radii.csv) separates every endpoint from adjacent
  open intervals. Phase columns give admissible true offsets
  at the listed sample uncertainty when applicable.
- [Reports](reports.csv) lists the half-open report intervals
  at selected uncertainties. Each state names the geometric
  families before filtering. A row ending at δ includes zero.
  Changes in individual cell support can split equal states.

From the repository root run the [standard-library reader](../../../physics_first/ring_alignment_query.py).
It rebuilds the orders from R405. Use decimal numbers or exact
fractions in µm. Supply only an uncertainty for all reports,
only a report for all uncertainties, or both to print witnesses.
Without either it takes q = 0. Combined is the default.

    python -BS -m physics_first.ring_alignment_query --increment .8 --reported 0 --uncertainty .2 --order 13285 --horizontal known
    python -BS -m physics_first.ring_alignment_query --increment .8 --reported 0 --measurement position
    python -BS -m physics_first.ring_alignment_query --increment .8 --uncertainty .05 --measurement position
    python -BS -m physics_first.ring_alignment_query --increment .8 --reported .6 --uncertainty .001
    python -BS -m physics_first.ring_alignment_query --increment .8 --reported .2 --uncertainty .2
    python -BS -m physics_first.ring_alignment_query --increment .8 --reported .4 --uncertainty .2 --measurement position --horizontal known --limit 0
    python -BS -m physics_first.ring_alignment_query --increment 3/4 --reported 1/8
    python -BS -m physics_first.ring_alignment_query --increment 2/3 --reported 0
    python -BS -m physics_first.ring_alignment_query --increment .8 --reported 0 --problem original

## Independent checks

The [archive tests](../../../tests/test_ring_alignment_archive.py)
take distances to actual image marks, split at their raw ties
and both edges of the uncertainty band, and evaluate endpoints
and interiors. They compare movements from the drawings on
all seven common-direction geometries and check the first
uncertainties independently by sweeping the distances to
the raw ties. Check both horizontal conditions, all eligible
records, links, assignments, missing links and every certificate.
Try subsets on each map to verify disjoint maxima.
[Method tests](../../../tests/test_ring_alignment.py) include
simultaneous events, arbitrarily small rational displacements,
wraparound, invalid inputs and reader behavior.

## Clean replay

Use a fresh disk export and execute the commands separately from
the repository root. Use one numerical thread, 1,536 MiB address
space and 420 s per command, including each whole phase. The
[driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for other
paths as needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r414/replay.sh maps
    timeout 420 bash docs/physics-first/r414/replay.sh traces
    timeout 420 bash docs/physics-first/r414/replay.sh comparisons
    timeout 420 bash docs/physics-first/r414/replay.sh response
    timeout 420 bash docs/physics-first/r414/replay.sh rounding
    timeout 420 bash docs/physics-first/r414/replay.sh recording

Before and after each phase verify 21,860 earlier entries, 29 R374
interruption hashes, 909 bound inputs and 20 result hashes. Require
1,679 prerequisite and 1,709 targeted tests. Recover seven R375
and six R376 direct tables. Compare 351 generated files byte for
byte from R379 through R414. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410. Recording
covers R411–R413, the seven new tables with 900 data rows, the
[figure](alignment.png) and the expanded tests. Preserve all
[stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
