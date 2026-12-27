# A fixed midpoint on rounded vertical positions

[Report](../RING_VERTICAL.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_vertical_check.py) · [Checks](resources.txt)

## What the observer retains

[Recover](../../../physics_first/ring_vertical_inputs.py) the six R410 tables
and [the original groups and controls](../r410/REPLAY.md#a-record-of-one-redraw).
Keep 146 incompatible pairs and 1,023 pairs with two passes.
Against an identified original keep 100 misses and 138 moved
passes. Exclude 1,831 other pairs, two open readings and ten
unchanged references. Compare within one of the ten 9 mm maps.
Each comparison stands alone. Keep both orders of an accurate
pair, reversing the four signed movements and two signed circulation
changes together. For a known original only use the order starting
at drawing 0. Reuse the original saved position.

The two observations must agree on the retained information.
Keep all four movement signs from R410, or none. Retain no
projections. On each side compare the absolute difference of
saved z coordinates with 1.5 µm. Record a 1 for strictly above,
a 0 otherwise. Also try including equality. Keep just the larger
of the two bits (either side), or the two bits separately, facing
then far. For “position” stop there. For “combined” also require
a signed circulation link with [the same common numerical terms
and assignments](../r397/REPLAY.md). Use the true movements for
a control only. No group or true error enters the observation.

All lengths below are in µm. Save coordinates on one grid,
nearest mark with ties to the higher one, 0 < δ ≤ 1 and g = 0.
The offsets are independent by axis and fixed across the map.
The horizontal offset is unrestricted because [all four signs
are invariant](../r410/REPLAY.md#why-the-sign-survives). On z
let φ be the offset in [0, δ). For a true position s the stored
mark index is floor((s − φ)/δ + ½). The absolute length of a
movement is the number of marks between its endpoints times δ.

## Only three distances matter

The true levels are −1, 0 and +1. Write a for the steps from
−1 to 0, b from 0 to +1. **Both are positive.** On either side
the saved vertical length is 0, aδ, bδ or (a+b)δ, routes 0 to 3
in [geometry](geometry.csv). A code of three digits gives the
flags for the last three routes in that order. A stationary
component always has flag 0. The true lengths give 001.

The mark error for each position is in (−δ/2, δ/2]. The error
of a difference is strictly less than δ in magnitude. Thus for
0 < δ ≤ ½ the midpoint classifies every move correctly, including
at ½. For ½ < δ ≤ ⅔, each adjacent gap spans one or two steps
since the floor arguments differ by 1/δ. The full gap spans at
least three steps since 2/δ ≥ 3. Therefore an adjacent gap is
at most 4/3, while the full gap is at least 3δ > 1.5. This proves
the first region down to arbitrarily small δ, without relying on
a finite search.

## Exact offset ranges

For ⅔ < δ < 1, a and b each take one or two steps. Their sum
is two or three. The three possibilities occupy the following
intervals modulo δ. At the left endpoint an interval excludes
the tie. At the right endpoint it includes the tie.

| Pattern | a | b | Vertical offset φ |
|---|---:|---:|---|
| A | 1 | 1 | [0, 3δ/2 − 1] or (1 − δ/2, δ) |
| B | 1 | 2 | (δ/2, 1 − δ/2] |
| C | 2 | 1 | (3δ/2 − 1, δ/2] |

For a direct derivation use the [saved zero](../r407/REPLAY.md)
u in (−δ/2, δ/2] congruent to φ. The three errors are
u − (aδ − 1), u and u − (1 − bδ). Intersect the three allowed
error intervals to obtain the ranges above. At 1 exactly, a
and b are both 1 for every offset. At ⅔ exactly the full gap
always spans three steps.

Multiplying these small integers by δ, the only undecided
length is **2δ**. It reaches the cutoff at ¾. The [phase table](phases.csv)
splits the full domain into five regions with explicit endpoint
inclusion. A cell records one pattern and rule in its region.
The last four columns give a sample increment, the interval
for u there and an example φ. The row with pattern “any”
combines all offsets in region 1. The zero column marks the cell
containing zero offset.

| Region | Spacing | Strict codes | Inclusive codes |
|---|---|---|---|
| 1 | (0, ⅔] | 001 | 001 |
| 2 | (⅔, ¾) | 000 001 001 | 000 001 001 |
| 3 | {¾} | 000 001 001 | 001 011 101 |
| 4 | (¾, 1) | 001 011 101 | 001 011 101 |
| 5 | {1} | 001 | 001 |

The triples in regions 2–4 are in **A, B, C** order. Zero
offset selects A. The ¾ rule changes which cells fail even where
it leaves the count over all offsets unchanged. The colored
areas in the [figure](vertical.png) show the interiors. Use the
tables for exact edge membership.

## Counting orders and comparisons

For an oriented [R405 order](../r405/orders.csv) read the routes
of both records in [geometry](geometry.csv). Choose the either
or separate column to find the compatible codes before requiring
any directions. If keeping the four signs, require signs_agree.
The 66 survivors before the midpoint check have their codes and
signed assignments listed in [residuals](residuals.csv). Keep
leading zeros in the code fields. Intersect these codes with the
regions and arcs above for the exact match set of any order,
including empty sets. Each retained order must use **one common
code** for all four movements.

The [state counts](states.csv) give one example per nonempty
selection. With all signs kept every surviving pair comparison
has only one order. In the table below the first two columns of
counts ignore circulation. The other two require the signed link.

| Code | Either | Separate | Either and circulation | Separate and circulation |
|---|---:|---:|---:|---:|
| 000 | 66 | 66 | 3 | 3 |
| 001 | 0 | 0 | 0 | 0 |
| 011 | 56 | 20 | 3 | 3 |
| 101 | 56 | 16 | 3 | 0 |

In [profile](profile.csv), any counts a union of orders over the
offsets in a region. Every counts the intersection. Zero fixes
φ = 0. Count distinct (incompatible, accurate) IDs after forming
the sets. At 0.8 spacing the either sets for B and C overlap
in 46 comparisons, so 56 and 56 yield 66. The separate sets are
disjoint, giving 36. No order with directions survives at every
offset since code 001 is always available. Pooled counts add
within-map comparisons. A choice of offset for one example need
not work for another.

The following counts are for pairs with all directions. The
first column of counts also gives the result for either answer
layout in region 2. The next two give any-offset comparisons in
region 4. The last two columns show all signed links before using
directions and then the ones left for some offset in region 2 or
4 with either layout. An em dash indicates no link to test.

| Map | Width (mm) | Signs alone | Either | Separate | Links | Remaining links |
|---|---:|---:|---:|---:|---:|---:|
| Lower | 0 | 7 | 7 | 4 | 9 | 0 |
| Lower | 0.5 | 6 | 6 | 3 | 17 | 0 |
| Upper | 0 | 7 | 7 | 4 | 0 | — |
| Upper | 0.5 | 6 | 6 | 3 | 0 | — |
| Narrow | 0 | 7 | 7 | 4 | 112 | 1 |
| Narrow | 0.1875 | 7 | 7 | 4 | 112 | 1 |
| Narrow | 0.5 | 6 | 6 | 3 | 105 | 1 |
| Wide | 0 | 7 | 7 | 4 | 8 | 0 |
| Wide | 0.46875 | 7 | 7 | 4 | 8 | 0 |
| Wide | 0.5 | 6 | 6 | 3 | 6 | 0 |
| All | | 66 | 66 | 36 | 377 | 3 |

In [summary](summary.csv), eligible precedes directions and flags,
before applies any direction requirement, true uses code 001,
and any allows every possible spacing and offset. Limit gives the
right endpoint of the first range with no matching orders for
**any** offsets. Included marks a closed right end. A limit of
zero means no initial interval. Missing values mean no signed
link. Safe regions list all the returns to separation. Zero
prefixes fix only the vertical offset.

With all directions, position alone on every map and combined
on Narrow guarantee separation through ⅔ and again at 1. With
φ = 0 the later safe range starts just above ¾ for strict and at
¾ for inclusive. Combined on Lower and Wide separates throughout.
With a known original, all four directions alone suffice on all
maps and for all 49 signed links. Upper has no signed link for
either problem.

Without directions there is **no initial interval** for any
selection with links to test or for positions alone. For example,
the true flags on pairs leave 9,302 orders or 4,651 comparisons
with either, 8,250 orders or 4,125 comparisons with separate.
Requiring circulation reduces those counts to 175 and 140
respectively, one order each. With a known original all moves
from center are at most one unit. True flags alone leave all
1,380 comparisons including all 49 links.

## The Narrow record

Orders 13285, 16435 and 19375 use geometry 1425 across all three
Narrow widths. Signed links 76, 76 and 69 admit product assignments
1/1 and 1/2 as in [R410](../r410/REPLAY.md#what-the-shared-directions-hide).
The two pairs have vertical routes (3, 1) and (2, 1). Their
absolute lengths are ((a+b)δ, aδ) and (bδ, aδ). For 000 both
answers are always clear. For 011 both facing flags are set.
For 101 the facing flags differ but both far flags are set.
Separate answers recover only this last case among the three.
For 001 the facing flags differ and both far flags are clear.

The [worked examples](narrow.csv) include the two threshold rules
and layouts at six spacings. At ¾ and φ = 0, the two facing lengths
are 1.5 and 0.75. At φ = ½ they are 2.25 and 1.5. Including the
tie changes which example survives. At 0.8 the separate flags
distinguish the records at φ = 0.3 but still agree at φ = 0.5.
The complete lengths would differ on the facing side in every
example because a is positive.

## Read the marked movements

From the repository root use the [standard-library reader](../../../physics_first/ring_vertical_query.py).
Supply a decimal or fraction in µm. The reader takes the endpoint
IDs from R405 and marks them directly. It defaults to all directions
and signed circulation, either side strictly over 1.5 and the full
range of vertical offsets. Fix an order to see both movements
even if distinguished. Limit controls examples per offset interval.

    python -BS -m physics_first.ring_vertical_query --increment 2/3
    python -BS -m physics_first.ring_vertical_query --increment .7 --z 0 --order 13285
    python -BS -m physics_first.ring_vertical_query --increment .75 --rule inclusive --layout separate --limit 0
    python -BS -m physics_first.ring_vertical_query --increment .8 --layout separate --order 13285
    python -BS -m physics_first.ring_vertical_query --increment .8 --z .3 --layout either --limit 0
    python -BS -m physics_first.ring_vertical_query --increment .8 --measurement position --layout separate --limit 0
    python -BS -m physics_first.ring_vertical_query --increment 1 --map upper 0
    python -BS -m physics_first.ring_vertical_query --increment 1 --problem original --no-signs --limit 0

## Independent checks

The [archive checks](../../../tests/test_ring_vertical_archive.py)
compare distances to actual marks at the ties and between them,
including the seam. They check the phase ranges on the R408
increment sweep, ¾ exactly and samples below 1/24. Starting from
the [R387 positions](../r387/assignments.csv), mark the endpoints,
take differences and group accurate records by their directions
and flag values at a representative of each code. Insert both
sign orientations for pairs. Look up incompatible records,
require the earlier signed links where applicable and compare
all 3,290 geometries, 31,230 oriented orders, state counts,
profiles, safe regions and examples. These tests use the standard
library and earlier independent readers. The [method tests](../../../tests/test_ring_vertical.py)
also probe arbitrarily close to the cutoffs, both tie conventions,
reversal and the reader.

## Clean replay

Use a fresh disk export of the repository root and run the commands
below separately in order. Keep one numerical thread, 1,536 MiB
address space and 420 s per command including the outer limit for
each phase. The [driver](replay.sh) uses [the shared setup](../r387/phases.sh).
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the interpreter and library paths if needed. On daisy the [signal
observer](../../workflow/REPLAY_SIGNALS.md) is optional. Keep its
raw output local.

    timeout 420 bash docs/physics-first/r411/replay.sh maps
    timeout 420 bash docs/physics-first/r411/replay.sh traces
    timeout 420 bash docs/physics-first/r411/replay.sh comparisons
    timeout 420 bash docs/physics-first/r411/replay.sh response
    timeout 420 bash docs/physics-first/r411/replay.sh rounding

Before and after each phase verify 19,201 earlier entries, 29 R374
interruption hashes, 844 bound inputs and 20 result hashes. Require
1,585 prerequisite and 1,615 targeted tests. Recover seven R375
and six R376 direct tables. Compare 325 generated files byte for
byte from R379 through R411. Response includes the R405 exact
optimization checks. Rounding reproduces R406–R410 and the seven
new tables with 6,250 data rows and [the phase diagram](vertical.png).
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
