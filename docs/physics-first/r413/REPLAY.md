# Hidden alignment and an isolated report

[Report](../RING_HIDDEN.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_hidden_check.py) · [Checks](resources.txt)

## Two possible explanations

[Rebuild](../../../physics_first/ring_hidden_inputs.py) all nine
R412 tables including [the same 1,407 readings](../r412/readings.csv).
One problem compares 146 incompatible pairs with 1,023 pairs of
passes. The other compares 100 misses with 138 moved passes against
a known original. Retain 1,831 other pairs, two open readings and
ten unchanged references outside these groups. Compare on one map
at a time. Keep the two possible orders of each accurate pair,
reversing all signed quantities together. Against the identified
original use only the order starting at drawing 0.

Consider one unidentified record, with map and spacing δ known,
0 < δ ≤ 1 µm. Call the incompatible explanation a and the accurate
one b. Each can propose an alignment of its own. In either one
the same grid covers all drawings on the map, both sides and
the reference. Image coordinates go to the nearest mark, ties
to the higher one. Reuse a saved original. There is no drift,
g = 0. Changing a record's offset between its two drawings
would be a different test.

Retain the four directions, including zeros. Add one of the five
observations below. All sizes are from saved positions. The first
two keep the sides anonymous when reporting how large a move was.

- **answer** uses the [R412 three-way answer](../r412/REPLAY.md#inverse-for-one-record)
  about whether either vertical change covered 2 µm.
- **maximum** gives the larger absolute vertical step count.
- **vertical** gives both signed vertical counts, facing then far.
- **full** gives facing x and z followed by far x and z in
  signed steps.
- **projected** gives both signed projections along flight with
  no rounding after saving the image.

Require any supplied vertical reference reading to agree too.
Use the lower gap, upper gap, their equality, their sum or no
reference as in [R412](../r412/REPLAY.md#information-available).
All readings are conditional on the same grid for the actual
record and its reference. A match uses no hidden alignment, true
error or group label as a warning input. The search over possible
alignments is how we test whether the observation could have two
explanations.

In “position” use only these observations. “Combined” additionally
requires both signed circulation changes to agree for one common
numerical assignment under the [R397 links](../r397/REPLAY.md)
and their retained product assignments. Keep those same numerical
terms for each individual conflict. No independent error in
velocity is introduced. This is an agreement test under the
existing numerical model. A rule fixed across **different**
numerical assignments could face further conflicts.

## Why only seven patterns remain

A unit increase in either coordinate increases its mark index
floor((s − φ)/δ + ½) by at least one. Equal levels share a mark.
All signs are therefore [independent of phase](../r410/REPLAY.md#why-the-sign-survives)
even when each explanation has its own grid. Of 29,850 pair
orders, 66 agree in all four signs. Of the 1,380 known-original
orders none agree. The 66 have just seven sets of ordered endpoints
across the ten maps. In each, the incompatible pair has a vertical
change of 2 and the accurate pair has maximum 1, in µm.

For 0 < δ ≤ ⅔ and at δ = 1, [the two step counts cannot
overlap](../r412/REPLAY.md#exact-coverage) even on different grids.
The three-way answer also identifies the correct distance. The
exclusion covers arbitrarily small increments. For full and
vertical, agreement implies agreement of the maximum. For
projected, a signed count (x,z) contributes δ(x + z√3)/2.
Since δ is common and positive and √3 irrational, exact equality
requires both integer coefficients to agree. Conversely equal
step counts suffice. This is why full and projected have identical
matches. This conclusion concerns [component rounding](../RING_COMPONENTS.md)
with exact projection, before any decimal display.

### The open interval

With ⅔ < δ < 1 use the following three patterns for **each**
axis and explanation. The gaps count steps between −1, 0 and +1.
The mark offset φ is in [0, δ). The endpoint inclusions follow
from the [saved-zero intervals](../r411/REPLAY.md#exact-offset-ranges).
Examples use δ = 0.8.

| Cell | Gaps | Offset φ | Example φ |
|---|---|---|---:|
| A | 1 1 | [0, 3δ/2 − 1] or (1 − δ/2, δ) | 0 |
| B | 1 2 | (δ/2, 1 − δ/2] | 0.5 |
| C | 2 1 | (3δ/2 − 1, δ/2] | 0.3 |

For an axis pair code AB in the next table, explanation a uses
A and b uses B on that axis. “Any” means all nine choices for
that axis pair. Use either listed vertical alternative when two
are given. The table gives all offsets without a reference.
The first two and last two observations coincide on these orders.

| Geometry | Incompatible | Accurate in compared order | Maps | z pairs for maximum or answer | z pairs for vertical | x pairs for full or projected |
|---|---|---|---:|---|---|---|
| 22 | 3 → 19 | 23 → 0 | 10 | AB AC | AC | Any |
| 177 | 4 → 23 | 0 → 23 | 6 | AB AC | AC | Any |
| 481 | 9 → 13 | 0 → 13 | 10 | AC | AC | AB |
| 1425 | 15 → 23 | 0 → 23 | 10 | AB AC | AB | Any |
| 1577 | 17 → 21 | 0 → 21 | 10 | AB | AB | AC |
| 1893 | 19 → 20 | 0 → 23 | 10 | AB AC | AB | Any |
| 2205 | 19 → 23 | 0 → 23 | 10 | AB AC | — | — |

For full or projected use the z pair for vertical and also the
specified x pair. Horizontal offsets are unrestricted for answer,
maximum and vertical. Geometry 177 is absent at 0.5 mm width.
Only 1425 has signed circulation links, on the three Narrow maps.

### What each extra observation rules out

For the maximum to agree it must be two steps. The incompatible
pair must use A on z since a full move takes three elsewhere.
The accurate one must use B or C. Therefore knowing the lower
gap retains AB, knowing the upper gap retains AC. Gap equality
or the full span rules out both. At zero vertical offset only A
is possible. All conflicts admit zero offsets in a, none in b,
and none allow a common vertical offset. This also verifies the
common-grid control. With all four counts, 36 conflicts can use
a common horizontal offset. The 20 involving geometries 481 and
1577 also require differing horizontal offsets.

The R412 three-way answer gives the same conflicts as the maximum
in the table. A full move in B or C gives yes. A one-unit move
can give no or uncertain, never yes. With a full move in A
the one-unit record must also show two steps for any agreement.
Any supplied reference must admit both interpretations, in which
case both give uncertain.

On [Narrow](narrow.csv) order 13285 compares 15 → 23 with
0 → 23. At δ = 0.8 take both horizontal offsets zero. At vertical
offsets 0 and 0.5 the counts in both explanations are (0,2,0,−1).
The projections are 4√3/5 and −2√3/5 µm. The lower gap takes one
step on both grids. The upper gap takes one and two. At 0 and 0.3
the upper gap instead agrees, and both maxima are two. But the
accurate explanation gives (0,1,0,−2), so saving both vertical
movements resolves that alternative. Identical counts apply to
orders 16435 and 19375. [Earlier links and products](../r411/REPLAY.md#the-narrow-record)
remain required.

In geometry 481 the first explanation at two zero offsets gives
(2,0,0,−2). Only x pair AB with z pair AC lets the second give
the same. For example at δ = 0.8 use offsets 0.5 and 0.3 for
the accurate record. Signed circulation does not agree here.

## Individual and disjoint conflicts

View each record in the two groups as a vertex. A conflict joins
an incompatible and an accurate record. A set of links with no
shared endpoint proves a lower bound on the maximum number of
disjoint conflicts. A set of vertices touching every link proves
an upper bound. In [summary](summary.csv) the matching column
lists order IDs for the former, cover_alert and cover_accurate
give record IDs for the latter. The two sizes agree in every
case. Use [the same checked construction](../../../physics_first/ring_order.py)
as in R395. Disjointness concerns records. It does not require
their individual drawings to be distinct. All witnesses are
individual possibilities, without joint attainability assumed.

The following table uses all four signed counts. Each remaining
comparison uses exactly one order. Before measuring the movements
there are 14,925 pair comparisons, supporting 377 signed links.
Against a known original there are 49 signed links. Neither Upper
map has any, shown as a dash.

| Map | Width (mm) | Conflicts | Disjoint | With lower gap | With upper gap | Also circulation, no reference |
|---|---:|---:|---:|---:|---:|---:|
| Lower | 0 | 6 | 3 | 3 | 3 | 0 |
| Lower | 0.5 | 5 | 3 | 3 | 2 | 0 |
| Upper | 0 | 6 | 3 | 3 | 3 | — |
| Upper | 0.5 | 5 | 3 | 3 | 2 | — |
| Narrow | 0 | 6 | 3 | 3 | 3 | 1 |
| Narrow | 0.1875 | 6 | 3 | 3 | 3 | 1 |
| Narrow | 0.5 | 5 | 3 | 3 | 2 | 1 |
| Wide | 0 | 6 | 3 | 3 | 3 | 0 |
| Wide | 0.46875 | 6 | 3 | 3 | 3 | 0 |
| Wide | 0.5 | 5 | 3 | 3 | 2 | 0 |
| All | | 56 | 30 | 30 | 26 | 3 |

Either one-sided reference alone leaves 20 disjoint conflicts
across the ten maps with full counts. At each map the maximum
disjoint set has size two in each of the AB and AC vertical
subsets, and three in their union. This explains how the two
subsets can matter even when their vertical offsets cannot
occur together.

## Reading the archive

- [Grids](grids.csv) names each grid by x and then z **within
  one explanation**. The sample intervals are for the saved zero
  modulo δ. Use the [open interval formulas](#the-open-interval)
  above to recover the entire range at another spacing.
- [Scenarios](scenarios.csv) gives both ordered movements and
  the agreeing fields under each reference in all 7 × 9 × 9
  cases. Blank means none. Both grid names use x then z.
- [Conflicts](conflicts.csv) joins every nonempty order and
  reading selection to its scenario IDs, including signed
  product IDs if applicable. Its x_pairs and z_pairs columns
  give the corresponding **two explanations on one axis**.
  Scenario IDs retain the full joint assignment.
- [Summary](summary.csv) counts eligible orders, direction
  agreements, surviving orders and distinct comparisons before
  and after requiring a circulation link. Shared, shared_x and
  shared_z give order counts with common phases on both axes,
  x only or z only. Zero_a and zero_b set both offsets in the
  indicated explanation to zero. Limit is the largest spacing
  through which no conflict occurs, inclusive. It is absent for
  missing links. Separation always returns at 1.
- [Offsets](offsets.csv) holds the counts and disjoint certificates
  for each z pair across all maps. [Controls](controls.csv)
  repeats the checks at ten spacings with no reference and
  counts **grid combinations** by geometry. [Narrow](narrow.csv)
  fixes zero horizontal offsets at δ = 0.8.

## Look up an observation

From the repository root use the [standard-library reader](../../../physics_first/ring_hidden_query.py)
with a decimal or fractional spacing in µm. It reads R405 endpoint
IDs. Choose any subset of offsets to fix, or require one shared
grid. It lists qualifying orders and by default one example with
one product of phase intervals. Coordinates labeled x or z on
each line refer to the explanation on that line. The examples
include the complete counts and projections even when the query
retains only part of that information.

    python -BS -m physics_first.ring_hidden_query --increment .8 --order 13285 --xa 0 --xb 0
    python -BS -m physics_first.ring_hidden_query --increment .8 --za 0 --zb .3 --readout maximum --reference upper
    python -BS -m physics_first.ring_hidden_query --increment .8 --reference upper
    python -BS -m physics_first.ring_hidden_query --increment .8 --reference lower --readout projected --limit 0
    python -BS -m physics_first.ring_hidden_query --increment .8 --measurement position --limit 0
    python -BS -m physics_first.ring_hidden_query --increment .8 --measurement position --order 481 --all-grids
    python -BS -m physics_first.ring_hidden_query --increment 2/3 --measurement position
    python -BS -m physics_first.ring_hidden_query --increment 3/4 --measurement position --reference equal
    python -BS -m physics_first.ring_hidden_query --increment .8 --shared
    python -BS -m physics_first.ring_hidden_query --increment .8 --problem original

## Independent checks

The [archive tests](../../../tests/test_ring_hidden_archive.py)
read the original drawings, compare distances to actual marks
at each phase tie and between ties, check sample increments
below 1/24, and take signed differences after marking each
position. Project absolute marks at both ends of the earlier
rational enclosure of √3 before differencing. Index every
accurate record at each possible alignment by its signs, supplied
reference and retained fields. Insert reversed orders for pairs.
Look up each incompatible report at each alignment. Check every
witness and every omission against the recorded products,
including the R412 inverse and signed assignments. Verify all
matchings and covers and independently try every subset on each
map to recover the disjoint maxima. [Method tests](../../../tests/test_ring_hidden.py)
also probe offset ties, reversals, spacing boundaries and the reader.

## Clean replay

Use a fresh disk export and execute the commands separately from
the repository root. Use one numerical thread, 1,536 MiB address
space and 420 s per command, including each whole phase. The
[driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Use WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON for other
paths as needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw logs local.

    timeout 420 bash docs/physics-first/r413/replay.sh maps
    timeout 420 bash docs/physics-first/r413/replay.sh traces
    timeout 420 bash docs/physics-first/r413/replay.sh comparisons
    timeout 420 bash docs/physics-first/r413/replay.sh response
    timeout 420 bash docs/physics-first/r413/replay.sh rounding
    timeout 420 bash docs/physics-first/r413/replay.sh recording

Before and after each phase verify 20,952 earlier entries, 29 R374
interruption hashes, 888 bound inputs and 20 result hashes. Require
1,648 prerequisite and 1,679 targeted tests. Recover seven R375
and six R376 direct tables. Compare 343 generated files byte for
byte from R379 through R413. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410. Recording
covers R411, R412, the seven new tables with 2,897 data rows,
the [figure](hidden.png) and the expanded tests. Preserve the
[stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
