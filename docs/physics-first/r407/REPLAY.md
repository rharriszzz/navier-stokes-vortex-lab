# First matches after saving the image coordinates

[Report](../RING_COMPONENTS.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_components_check.py) · [Checks](resources.txt)

## What the warning can use

A drawing t = 5f + b picks positions f on the facing side and b on
the far side of a ring. The displacements from the respective
originals, in µm, are

| Position | Index | x | z |
|---|---:|---:|---:|
| Center | 0 | 0 | 0 |
| Left | 1 | −1 | 0 |
| Right | 2 | 1 | 0 |
| Down | 3 | 0 | −1 |
| Up | 4 | 0 | 1 |

[Recovery](../../../physics_first/ring_components_inputs.py) checks
both sets of 250 [R387 assignments](../r387/assignments.csv) and
recovers the seven R406 tables with their earlier controls. Keep the
ten maps of the same 9 mm release, placements, widths, point repeats,
both origins, 0.500 mm pitch and correction, traversals, support,
decisions, numerical allowances and residuals. Retain the
[R395 groups](../r395/REPLAY.md#two-disjoint-groups-at-a-time).

| Reference | Alert | Accurate | Outside the comparison |
|---|---:|---:|---|
| Two drawings | 146 incompatible pairs | 1,023 pairs of passes | 1,831 others |
| Known original | 100 misses | 138 moved passes | 10 originals and 2 open |

On a single map take the second drawing minus the first on each
side. Compare both signed movements of an alert record with both
movements of an accurate record. The combined test also requires
both signed circulation changes to agree. For pairs we may reverse
the accurate record if **all four** signs change together. With
a known original both records start at drawing 0 and only the
forward direction is allowed. Each comparison stands alone.
A result across maps means the earliest match on any one map.

The warning uses neither group labels nor actual errors. The choices
of marks never change the outlines, sampled velocities, circulation
or slowing. Retain the [common numerical terms](../r397/REPLAY.md#equality-under-the-common-terms),
the [assignments](../r398/readings.csv) that realize the signed
links and the [exclusions](../r399/REPLAY.md). Of 29,850 pair orders
for 14,925 comparisons, 377 have a signed link. Of 1,380 orders with
the original known, 49 do. Nothing about how we save positions can
supply a missing circulation link.

## Why the components can be compared separately

Use one increment δ > 0 for both axes and independent choices of
phase φₓ and φ_z in [0, δ). Here independent means they can differ.
There is no assumed probability law. Hold each phase fixed over
both sides and all drawings on that map. Reference drift g is zero.
Save each displacement component s at the nearest mark

    φ + mδ,     m = floor((s − φ)/δ + ½).

A halfway tie goes to the higher mark even for a negative s.
Use the saved zero in a movement from the original. Subtracting
two saved positions cancels both phases, but the integer differences
still depend on them. For horizontal and vertical differences u, v
in steps, the movement along flight is exactly

    δ (u + √3 v) / 2.

Two movements agree if and only if **both** step differences agree.
Otherwise a nonzero difference in v would express √3 as a ratio
of integers. With zero difference in v, equality forces equal u as
well. The argument uses a common nonzero increment and no further
rounding. It says nothing about how close different readings can be.

On one axis let a be the number of steps from −1 to 0 and b the
number from 0 to 1. For δ ≤ 1, both are positive since the floor
arguments advance by at least one. A positive change by one true
unit gives a or b steps, and a change by two gives a + b, strictly
larger than either. Zero and negative changes follow by identity
and reversal. Thus knowing the signed step count fixes the true
component movement even if we cannot identify its endpoints.

Consequently agreement for δ ≤ 1 would require identical true
movements on both sides. This would give identical differences
between those movements, already [excluded for every order](../r400/REPLAY.md#exact-order-and-gaps).
The argument includes δ = 1 and all phases, even simultaneous
ties. It is specific to these five positions.

## Exact phase intervals

Subtract the index of the saved zero. The three relative marks
at −1, 0, 1 are then −a, 0, b. Let y be the signed position
of the mark nearest zero, so −δ/2 < y ≤ δ/2. The three residuals
after removing the relative marks are

    r = (aδ − 1, 0, 1 − bδ).

All three values round as required exactly when

    L < y ≤ U,     L = max(r) − δ/2,     U = min(r) + δ/2.

Recover the entire phase arc by using φ = y for y ≥ 0 and y + δ
otherwise. For L ≥ 0 take (L, U]. For U < 0 take (δ+L, δ+U].
Otherwise take [0, U] together with (δ+L, δ). This includes zero
alone in the first piece when U = 0. Each joint phase region is
the Cartesian product of its horizontal and vertical arcs.

Eliminate y by requiring all three pairwise distances between the
residuals to be less than δ. For (d, k) in (1, a), (1, b), (2, a+b)
this gives

    |d − kδ| < δ
    δ > d/(k+1)     and, when k > 1,     δ < d/(k−1).

Intersect these open intervals on each axis and then between axes.
Coincident endpoints leave no solution. A surviving pattern gives an
open interval of increments. Agreement of the movements depends
only on its integers and each circulation link is fixed. The union
of the successful intervals therefore cannot attain a positive
infimum. Different patterns can overlap and individual matches
can disappear.

For the increments where matches are possible, the whole one-axis
table simplifies as follows. Let c = |1 − δ/2|. The arcs are for
the signed zero y, before reduction modulo δ.

| a, b | What shares a mark | Range for δ > 1 | y |
|---|---|---|---|
| 1, 1 | Three distinct marks | 1 < δ < 2 | (−c, c] |
| 1, 0 | Positive and center | 1 < δ | (c, δ/2] |
| 0, 1 | Negative and center | 1 < δ | (−δ/2, −c] |
| 0, 0 | All three | 2 < δ | (−c, c] |

At exactly 2 only the middle two rows work. The third row includes
y = 0. The first and last rows have zero width there.

## Finite enumeration and earlier bound

Each component error lies in (−δ/2, δ/2]. The projected error has
magnitude at most (1 + √3)δ/4. This satisfies the [R405 model at
zero shift](../r405/bounds.csv) with h = (1 + √3)δ/2. The saved
errors are reused and the original has a common error on both
sides. For each ordered geometry compare its R405 lower bound with
h evaluated at the lower endpoint of **every** matching pattern.
There is no reason for the R405 bound to be sufficient.

The smallest earlier h is ¼ µm. At δ = ⅙ µm we have h < ¼ µm.
For δ ≥ ⅙ the mark difference for a unit displacement differs
from 1/δ by strictly less than one step. Each gap is therefore an
integer from 0 to 6. Test all 49 pairs of gaps on one axis. The
[19 possible pairs](axes.csv) give [79 joint patterns](bands.csv)
after intersecting the intervals. Retain their full spans, including
any portion below ⅙. At δ = 3 with both phases zero, all components
round to zero. This supplies an upper bound for every eligible
order, including the known-original cases.

[The calculation](../../../physics_first/ring_components.py) uses
integer differences, exact fractions and the R406 representation
(x + z√3)/den for lengths. The search covers the entire range of
real increments needed for the first matches. The concrete examples
use rational values. Decimal columns are for display only.

## The Wide example

Compare 13 → 17 with 23 → 12. The second is the reversal of 12 → 23.
Both far sides go from down to right. The facing side goes from
right to down in the first record and up to right in the second.
Write bₓ for the positive horizontal gap and a_z, b_z for the two
vertical gaps. In horizontal and vertical steps the facing readings
are (−bₓ, −a_z) and (bₓ, −b_z). Equality requires

    bₓ = 0     and     a_z = b_z.

At ¾ µm the three possible gap pairs on either axis are

| a, b | Phase in µm |
|---|---|
| 1, 1 | [0, ⅛] ∪ (⅝, ¾) |
| 2, 1 | (⅛, ⅜] |
| 1, 2 | (⅜, ⅝] |

Every bₓ is positive. The second facing reading minus the first is
3(2bₓ + √3(a_z − b_z))/8 µm. The smallest difference is
**3(2 − √3)/8 ≈ 0.100481 µm**. Take φₓ = 0 and φ_z = ½ µm.
[All nine phase pairs](wide.csv) give the same conclusion on all
three widths. At φₓ = φ_z = 0.20 µm we get (−1, −2) and (1, −1)
steps on the facing side, and (1, 2) on both far sides. Compare
[the earlier match after projection](../r406/REPLAY.md#the-first-phase-interval-on-wide)
at the same increment and offset.

For 1 < δ < 2, bₓ = 0 requires the second row of the simplified
one-axis table and a_z = b_z requires the first. Thus the full
first phase region in terms of the saved zeros is

    1 − δ/2 < yₓ ≤ δ/2,     δ/2 − 1 < y_z ≤ 1 − δ/2.

At δ = 5/4 with φₓ = ½ and φ_z = 0 the two facing changes
are both −5√3/8 µm and the far changes both +5√3/8 µm. At δ = 1
the x interval vanishes. At δ = 2 the z interval vanishes. Above
2 the vertical gaps must both be zero, and either horizontal pair
ending in zero works. Both recorded movements then vanish. The
same [circulation assignments](../r405/REPLAY.md#the-half-shift-example)
remain possible. These orders are 22246, 25396 and 28336 in
[R405](../r405/orders.csv).

## First matches on each map

For movements alone the infimum is 1 µm on every map, for both
references. With both signed circulation changes required, these
are the first limits and the numbers of comparisons approaching
them. Entries are individual, with separately chosen phases and
circulation assignments. No positive limit works at equality.

| Placement | Width (mm) | Pairs, limit (µm) | Count | Original, limit (µm) | Count |
|---|---:|---:|---:|---:|---:|
| Lower | 0 | 1 | 1 | 2 | 3 |
| Lower | 0.500 | 1 | 3 | 2 | 4 |
| Upper | 0 | — | 0 | — | 0 |
| Upper | 0.500 | — | 0 | — | 0 |
| Narrow | 0 | 1 | 31 | 1 | 9 |
| Narrow | 0.1875 | 1 | 31 | 1 | 9 |
| Narrow | 0.500 | 1 | 30 | 1 | 9 |
| Wide | 0 | 1 | 4 | 1 | 2 |
| Wide | 0.46875 | 1 | 4 | 1 | 2 |
| Wide | 0.500 | 1 | 2 | 1 | 2 |

The first 66 joint patterns exclude every order. For 1 < δ < 2,
eight further patterns give all the first matches. The following
counts include orders that can use more than one pattern. The two
digits on each axis specify the negative and positive gaps in steps.

| Band | x gaps | z gaps | Pair orders | With circulation | Original orders | With circulation |
|---|---|---|---:|---:|---:|---:|
| 67 | 0 1 | 0 1 | 204 | 12 | 144 | 3 |
| 68 | 0 1 | 1 0 | 846 | 27 | 187 | 15 |
| 69 | 0 1 | 1 1 | 29 | 0 | 19 | 0 |
| 70 | 1 0 | 0 1 | 932 | 66 | 187 | 18 |
| 71 | 1 0 | 1 0 | 135 | 4 | 150 | 6 |
| 72 | 1 0 | 1 1 | 30 | 3 | 20 | 0 |
| 73 | 1 1 | 0 1 | 166 | 10 | 39 | 3 |
| 74 | 1 1 | 1 0 | 140 | 4 | 40 | 6 |

**Pairs.** Counting the union gives 2,186 orders for 1,806
comparisons on movements alone. Of the 106 first orders that also
match circulation, 92 are on Narrow, 10 on Wide and four on Lower.
Both movements are nonzero in 16, one in 60 and neither in 30.
The number of nonzero sides stays fixed for each of these orders
over all its first patterns. At δ = 2 only bands 67, 68, 70 and
71 among these eight survive. Exactly 99 of the 106 still work.
The four Lower orders and the three Wide orders in the worked
example disappear at this increment.

**Known original.** Movements alone give 550 matches. The first
33 combined matches are on Narrow and Wide. Both sides read zero
in every first pattern for 21 orders. In six more one side always
moves. For the remaining six the number depends on the phases.
All 33 can still match at δ = 2. The seven Lower comparisons
need the up and down positions to share a vertical mark. The drawing
endpoints are 4 against 3, 9 against 8, 14 against 13 and, for
the 0.500 mm width only, 19 against 18, with the common starting
drawing 0. They first match above 2 in bands 75, 78 and 79.
At δ = 3, with a zero mark on both axes, every order with a signed
link can match, and every movement is zero.

For a nonzero example, take [order 30436](ties.csv) on Narrow
point readings. In the [paired assignments](../r387/assignments.csv),
drawing 7 misses the target and drawing 8 passes. From the original
they both move left on the facing side. Their far movements are
right and down respectively. Take δ = 5/4, φₓ = ½ and φ_z = ¾ µm.
The signed zero marks are ½ and −½ µm. This is band 70. The far
movements both read zero, and on the facing side both projected
movements are −5/8 µm. Link 4 with [families 1/1](../r398/readings.csv)
also gives equal signed circulation changes.

## Reading the tables

- [Axes](axes.csv) gives a and b as negative and positive. Lo and hi
  are the excluded endpoints of the increment interval. A blank hi
  is an unbounded upper end. Lower and upper are L and U at the
  example increment delta. Phase maps their midpoint into [0, δ).
  Raw gives the three mark indices at −1, 0 and +1 before subtracting
  the index at zero. To get the exact arc at **any** other increment
  in the row, use [the three residuals](#exact-phase-intervals).
- [Bands](bands.csv) joins one x axis and one z axis. It gives the
  intersection of their increment ranges, examples for both axes at
  the same increment, and counts of matching orders for each reference
  and test across the ten maps. These are individual possibilities.
  The choices of numerical terms can differ between orders.
- [Geometry](geometry.csv) gives the four endpoints in stored order
  for each of the 3,290 ordered geometries. Swap first_b and second_b
  for order `both`. Zero_h is the earlier h at g = 0. Inf_um is the
  new lower limit. Bands lists **all** matching patterns. First_bands
  lists those approaching the limit. An omitted pattern excludes this
  geometry throughout that pattern. Join to the [R405 orders](../r405/orders.csv)
  on geometry for the map, problem, record numbers and signed links.
  A blank circulation_link excludes the order from the combined test.
- [Summary](summary.csv) covers each map and the earliest result
  anywhere. Orders count the two directions separately. Comparisons
  count the underlying pair of records only once. Any_motion counts
  first orders for which at least one of the two reported movements
  can be nonzero in a first pattern. Zero_motion counts those for
  which both can vanish. An order can contribute to both counts
  with different phases. Orders_at_two refers to δ = 2 exactly.
- [Ties](ties.csv) lists each first order once. Four indicators tell
  whether it reaches the map or overall infimum in each test. Read
  the blocks of four step counts in the order of first_bands, with
  facing x and z followed by far x and z. Each step count multiplies
  δ. Products f/b refer to the facing and far [R398 families](../r398/readings.csv)
  on this map. Keep the problem with the record numbers, which start
  again at one when the original is known.
- [Wide](wide.csv) gives the complete ¾ µm example, including the
  signed facing readings, their difference and the common far reading.
  Four-column lengths use x, z, den, um. The first three fields give
  an exact value (x + z√3)/den in µm. The last rounds to nine places.

## Look up the phase intervals

Run from the repository root with Python 3.12. The
[reader](../../../physics_first/ring_components_query.py) takes
a positive increment in µm as a fraction or decimal. Optionally
fix one or both phases in [0, δ). It prints the entire arc for
each selected phase, the count and examples. Width 0 denotes
point readings. Omit the map to include all ten, keeping every
comparison on its own map.

    python -BS -m physics_first.ring_components_query --increment 3/4 --map wide 0
    python -BS -m physics_first.ring_components_query --increment 1.25 --x .5 --z 0 --map wide 0
    python -BS -m physics_first.ring_components_query --increment 2 --problem original --limit 0
    python -BS -m physics_first.ring_components_query --increment 3 --measurement position --x 0 --z 0 --limit 1

For any positive increment, the two gap lengths can only be the floor
or ceiling of 1/δ. Test these possibilities against the residual
intervals. This lets the reader handle arbitrarily small increments
without a larger archive.

## Independent checks

[Method tests](../../../tests/test_ring_components.py) exercise ties
on either side of zero, the upper and lower boundaries, arcs that
wrap, a singleton at the seam, vanishing intervals, reversed drawings,
the original, the Wide example and the phase reader.

[Archive tests](../../../tests/test_ring_components_archive.py)
use the standard library and independent readers of earlier tables.
For each component s the raw mark changes on a line

    φ = s + (½ − m)δ,     m an integer.

Two such lines meet at δ = 1/k or 2/k for a positive integer k.
Reaching either phase seam adds only 2/k with odd k. Extend the
range down to 1/7 to include the unclipped lower end of the first
archived band. Test all crossings up to k = 7 or 14 respectively,
add the ¾ and 3 µm controls, and extend through 5 µm. No crossings
remain beyond 2. Check each slice and the midpoint of each open
gap. On each slice use the three tie locations modulo δ and both
seams. Probe each included boundary and each open gap. Choose the
nearest raw mark by **minimizing distance**, taking the larger
index on a tie. Indices from −9 to 9 suffice since |s|/δ ≤ 7 and
0 ≤ φ/δ < 1. Check the Cartesian product of the phase probes.

The ordering of the affine tie lines cannot change between slices.
At a tie, the raw mark choice agrees with the side specified by the
rule. The sweep must recover exactly the active archived axes and
joint patterns, including every simultaneous tie. Below ⅙ compare
only patterns whose gaps fit the inventory. Independently check the
arcs and examples by splitting the phase circle at the raw boundaries
and the supplied endpoints.

Read the signed x and z coordinates from R387. Compute both projected
movements using root numerators R and R+1 with denominator D = 10¹⁹,
where R = 17320508075688772935. Verify R² < 3D² < (R+1)² and the
same strict ordering of all 625 integer vectors in [−12, 12]² at
both bounding roots. Differences are affine in the root. Thus
grouping by the lower rational projection gives exactly the grouping
at √3. Include both signs only for pairs. Index all accurate readings
by these two signed values and look up the alerts. Check every
matching pattern and every exclusion, the earlier lower bounds,
all map and overall limits and all tied readings. Rebuild the
signed circulation ranges from the R394 terms and check agreement
using the R398 assignments. Use both rational bounds to check
the displayed decimals.

There are 17 increment events including the extension below ⅙.
In the search range the sweep tests 29 slices, 184 single-axis
probes and 1,280 joint phase probes. In 183 joint probes both
axes have a tie. The single-axis probes include six double and
six triple ties. The archive contains all 19 axis patterns, 79
joint patterns, 3,290 geometries, 27 Wide cases, 44 summaries
and 2,743 orders that are first under at least one of the tests
or scopes.

## Clean replay

Use a fresh disk export of the repository root and run the following
commands separately in order. Keep one numerical thread, 1,536 MiB
address space and 420 s per command including the outer limit for each
phase. The [driver](replay.sh) uses the [shared setup](../r387/phases.sh).
Set WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON to override
the interpreter and library paths if needed. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
is optional on daisy. Keep its raw output local.

    timeout 420 bash docs/physics-first/r407/replay.sh maps
    timeout 420 bash docs/physics-first/r407/replay.sh traces
    timeout 420 bash docs/physics-first/r407/replay.sh comparisons
    timeout 420 bash docs/physics-first/r407/replay.sh response
    timeout 420 bash docs/physics-first/r407/replay.sh rounding

Before and after each phase verify 15,951 earlier entries, 29 R374
interruption hashes, 763 bound inputs and 19 result hashes. Require
1,458 prerequisite and 1,495 targeted tests. Recover the seven R375
and six R376 direct tables. Compare 295 generated files byte for
byte, from R379 through R407. Response includes the R405 exact
optimization checks. Rounding reproduces R406 and then the six new
tables with 6,202 data rows and [the new figure](components.png).
Preserve the [stops and exclusions](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
