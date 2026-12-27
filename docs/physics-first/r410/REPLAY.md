# Which directional readings distinguish the two groups?

[Report](../RING_ARROWS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_arrows_check.py) · [Checks](resources.txt)

## A record of one redraw

Keep [the earlier ten maps and observations](../r409/REPLAY.md#from-a-drawing-to-a-report).
[Rebuild](../../../physics_first/ring_arrows_inputs.py) all seven
R409 tables. The paired records include 146 incompatible pairs
and 1,023 pairs of passes. With the original known, compare 100
misses with 138 moved passes. Keep 1,831 other pairs, two open
readings and ten unchanged references outside these groups. A
warning has no access to group labels or true errors.

Compare records on one map. A movement is the second position
minus the first in a pair of tracings. With the original known,
always start at drawing 0. For pairs only, test both orders of
the accurate pair. A reversal flips all directions, both displayed
movements and both signed circulation changes together. Zero
stays zero. Each comparison stands alone.

Save image coordinates at nearest marks with 0 < δ ≤ 1 µm between
marks, one increment, a separate phase on each axis fixed across
both sides and all drawings, coordinate ties up and g = 0.
Reuse the saved original. Each movement has four components in
the order facing x, facing z, far x, far z. On x retain left,
still or right. On z retain down, still or up. “Still” on one
axis permits a movement on the other.

For each subset of these four signs try three choices of additional
readings. Keep no movement sizes, both signed projections along
flight shown to 0.1 µm, or both shown to 0.01 µm. The projections
use the saved image coordinates and the [R409 decimal rule](../r409/REPLAY.md)
with a fixed zero and final ties to even. Check all three with
and without requiring both signed circulation changes to agree
under the existing common numerical terms. The latter requirement
keeps the [R397 links](../r397/REPLAY.md), [R398 assignments](../r398/readings.csv)
and [R399 exclusions](../r399/REPLAY.md). No other errors are added.
In the tables “position” omits circulation and “combined” requires it.

## Why the sign survives

On either axis the possible coordinates s in µm are −1, 0 and 1.
The mark index is floor((s − φ)/δ + ½). When s increases by 1,
the argument of the floor increases by 1/δ ≥ 1. The index
therefore increases by at least one, including at simultaneous
ties, however small the positive increment. Equal coordinates
always use the same mark. Differences thus have **the same sign
as the true changes**, including zero. The calculation checks all
625 movements on each of the 300 [R408 patterns](../r408/bands.csv).
The proof covers the entire interval down to zero, which the
finite archive only samples from 1/24 upward. A larger increment
can [merge two positions](../RING_COMPONENTS.md).

Take the four signs for both records of each [R405 order](../r405/orders.csv).
Write D for the set of components where the signs differ. With
K the retained directions, the two reports agree on them exactly
when D and K have no common element. This test removes an entire
order or keeps it for every allowed grid. With tenths retained,
the surviving [R409 windows](../r409/windows.csv) and their phase
arcs therefore carry over **without clipping**. At hundredths
the earlier match list was empty. It stays empty.

## Minimal records over all maps

Use the field names below to specify the selection. The four
weights sum to a mask from 0 through 15. The empty selection 0
retains all eligible orders before testing any displays. Map
counts and overall counts are distinct. An overall separation
requires the same selection to work for every map. We never
compare a record on one map with a record on another.

| Field | Meaning | Weight |
|---|---|---:|
| fx | Facing horizontal | 1 |
| fz | Facing vertical | 2 |
| bx | Far horizontal | 4 |
| bz | Far vertical | 8 |

A sufficient selection leaves no match. It is inclusion-minimal
if removing any one retained sign restores a match. Keeping extra
signs can only rule out more orders, which proves that checking
single removals suffices. [All minimal sets](minimal.csv) gives
every inclusion-minimal selection, even when their sizes differ.
For each necessary sign, [removals](removals.csv) gives an order
that comes back without it. Each of these orders agrees on all
remaining signs and differs on the sign just removed.

| Reference | Sizes retained | No circulation | With signed circulation |
|---|---|---|---|
| Pairs | None | All four fail | All four fail |
| Pairs | Tenths | fx bx | fx |
| Pairs | Hundredths | Empty | Empty |
| Original | None | fx fz bx bz | fx fz bz |
| Original | Tenths | fx bx, fx bz, fz bx, fz bz | Empty |
| Original | Hundredths | Empty | Empty |

Commas separate alternative minimal selections. “Empty” means the
other retained information already suffices. “All four fail” means
there is a counterexample even with every available direction.
Across both references, all readouts, both circulation tests and
ten maps plus the combined lists, 105 of 132 scopes admit sufficient
selections. Another 15 retain matches even with all signs. The
remaining 12 have no signed link on the two Upper maps. A missing
link is reported separately from the empty selection.

With the original known, the two directions on each side tell
which of the five positions was chosen. Without sizes or
circulation, four signs locate the drawing uniquely. Removing
any one allows a match. When using signed circulation, dropping
bx is possible. If we then drop fx, fz or bz we recover orders
30843, 30489 or 29864 respectively. With tenths, one axis on
each side suffices even without circulation. Keeping both axes
on just one side still leaves 19 matches.

## What the shared directions hide

Without movement sizes or circulation, the four signs leave
66 ordered matches, also 66 distinct comparisons. They involve
66 different incompatible pairs and 30 different accurate pairs.
These are the seven geometries. The vectors give actual movements
in µm in the order fx, fz, bx, bz **before taking signs**.

| Geometry | Alert record | Accurate record | Alert vector | Accurate vector | Maps |
|---:|---|---|---|---|---:|
| 22 | 3 → 19 | 23 → 0 | 0, −1, 0, 2 | 0, −1, 0, 1 | 10 |
| 177 | 4 → 23 | 0 → 23 | 0, 1, 0, −2 | 0, 1, 0, −1 | 6 |
| 481 | 9 → 13 | 0 → 13 | 2, 0, 0, −2 | 1, 0, 0, −1 | 10 |
| 1425 | 15 → 23 | 0 → 23 | 0, 2, 0, −1 | 0, 1, 0, −1 | 10 |
| 1577 | 17 → 21 | 0 → 21 | 0, 2, −2, 0 | 0, 1, −1, 0 | 10 |
| 1893 | 19 → 20 | 0 → 23 | 0, 2, 0, −1 | 0, 1, 0, −1 | 10 |
| 2205 | 19 → 23 | 0 → 23 | 0, 2, 0, −2 | 0, 1, 0, −1 | 10 |

Every row has a vertical move of 2 µm on at least one side in
the incompatible pair and no such move in the accurate pair.
These are changes of **actual drawings**. The values in the saved
file can differ. Keeping a sign alone always loses the distinction
between crossing center and reaching it from the same direction.

Geometry 1425 supplies the only three matches after requiring
circulation. On Narrow at widths 0, 0.1875 and 0.5 mm they are
orders 13285, 16435 and 19375. The signed links are 76, 76 and
69 respectively, with product codes 1/1 and 1/2. Drawing 15
misses and 0 and 23 pass in each. At the point placement,
[R387](../r387/assignments.csv) gives 8.146291, 8.203170 and
8.314964 mm²/s in the order 15, 0, 23. The two facing movements
along flight are √3 and √3/2 µm before recording. Both far
movements are −√3/2 µm. At δ = 1 the marks preserve these values
for any phases. Even at other increments the two facing movements
stay at least √3/4 µm apart by [R408](../r408/geometry.csv).

## How the tenths cases differ

Only two pair geometries survive the tenths display. These
[windows](../r409/REPLAY.md#the-three-pair-ranges) need appropriate
offsets on both axes. The directions differ in only one field.

| Geometry | Alert record | Accurate record | Sign that differs | Comparisons | With signed circulation |
|---:|---|---|---|---:|---:|
| 1216 | 13 → 17 | 23 → 12 | fx | 10 | 3 |
| 2533 | 9 → 21 | 6 → 23 | bx | 9 | 0 |

Both records in geometry 2533 have the facing direction up and
right. The far arrows both point down, one left and one right.
These nine comparisons require bx. Geometry 1216 requires fx.
No vertical sign can replace either. Only geometry 1216 has
signed links, all on Wide. The figure uses order 22246 and
[the 0.54 µm example](../r409/wide.csv).

## Look up the matches

Use the [standard-library reader](../../../physics_first/ring_arrows_query.py)
from the repository root. Default to all four signs and signed
circulation without a movement display. Use an empty keep argument
to retain no signs. The full directions shown in examples include
the omitted signs for inspection. For tenths without a specified
increment the reader prints R409 window IDs. With an increment
it calculates the decimal codes directly. Fix one or both phases
in µm or allow all shared offsets.

    python -BS -m physics_first.ring_arrows_query --limit 1
    python -BS -m physics_first.ring_arrows_query --readout tenths --keep --limit 1
    python -BS -m physics_first.ring_arrows_query --readout tenths --keep fx --increment .54 --x .23 --z .31
    python -BS -m physics_first.ring_arrows_query --readout tenths --keep fx --measurement position --limit 1
    python -BS -m physics_first.ring_arrows_query --readout tenths --keep fx bx --measurement position
    python -BS -m physics_first.ring_arrows_query --problem original --keep fx fz bz

[Subsets](subsets.csv) names all sign selections. [Geometry](geometry.csv)
gives oriented movements, signs and all agreeing masks for each
R405 geometry. In [summary](summary.csv) count each order once,
then count distinct pairs of alert and accurate record IDs. For
example, the empty selection for pairs without sizes or circulation
gives 29,850 orders but 14,925 comparisons. [Examples](examples.csv)
gives all 66 matches with all signs and all 77 matches with tenths
before any signs. These two lists are disjoint. For each surviving
tenths order and mask use its windows column to recover the exact
image increments and the [phase formulas](../r409/REPLAY.md#reading-the-tables).
The list of masks in agrees is exhaustive. With no sizes the
sign decision holds over the entire image range.

## Independent checks

Reconstruct the signed circulation links and product assignments,
the two groups, both directions of comparison for pairs and the
single direction against the known original. Start from the raw
[R387 positions](../r387/assignments.csv). At each image tie and
each gap between ties in the R408 phase sweep choose the nearest
mark by distance. Check strict ordering, equality of identical
levels, all joint patterns and sample increments below the cutoff.
Invert the R409 display intervals independently using both rational
bounds on √3 and recheck the hundredths exclusions.

For every subset, group accurate records by their selected tuple
of signs. For pairs also insert the reversed tuple. Find alert
records in these groups, intersect with the signed and display
requirements and check every surviving order, count and distinct
comparison. Enumerate all proper subsets independently to check
minimality. Verify the example that makes each single removal
fail and compare the estimates in every example with R387.
[Archive tests](../../../tests/test_ring_arrows_archive.py) use
only the standard library and earlier independent readers.
[Method tests](../../../tests/test_ring_arrows.py) include
the boundary where two positions would merge outside this scope.

## Clean replay

Use a fresh disk export of the repository root and run the following
commands separately in order. Keep one numerical thread, 1,536 MiB
address space and 420 s per command including the outer limit for each
phase. The [driver](replay.sh) uses the [shared setup](../r387/phases.sh).
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the interpreter and library paths if needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw output local.

    timeout 420 bash docs/physics-first/r410/replay.sh maps
    timeout 420 bash docs/physics-first/r410/replay.sh traces
    timeout 420 bash docs/physics-first/r410/replay.sh comparisons
    timeout 420 bash docs/physics-first/r410/replay.sh response
    timeout 420 bash docs/physics-first/r410/replay.sh rounding

Before and after each phase verify 18,358 earlier entries, 29 R374
interruption hashes, 824 bound inputs and 19 result hashes. Require
1,556 prerequisite and 1,585 targeted tests. Recover the seven R375
and six R376 direct tables. Compare 317 generated files byte for
byte, from R379 through R410. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R409 and the six
new tables with 5,880 data rows and [the figure](arrows.png).
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
