# Checking a direction unresolved near zero and a bounded reading

[Report](../RING_LAG_BAND.md) · [Figure](lag_band.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Checks](resources.txt)

## Fixed comparison

Scientific R429 chooses the reference counts **before** the
direction or the numerical reading arrives. A guarantee has
to cover every possible report. One order with one common
category and one common reading defeats the guarantee. Both
observations must hold on the same two explanations. Other
comparisons may use other reports.

The [input check](../../../physics_first/ring_lag_band_inputs.py)
verifies 1,285 inputs and reconstructs [R428](../r428/REPLAY.md),
comparing every field in 13 tables with 19,711 rows. Retain the
[ten modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, point repeats, five positions per
outline, both origins, 0.500 mm pitch and correction, traversals,
support, decisions and numerical allowances.

Keep the [two same-map problems](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
separate.

* **Pairs** compare 146 incompatible pairs against 1,023 accurate
  pairs. Both estimates of initial slowing of spreading in an
  accurate pair are within 1% of the modeled value. No single
  slowing fits both estimates in an incompatible pair to 1%
  even with the retained allowances. Exclude 1,831 other pairs.
  There are 14,925 comparisons with two relative orders each.
  Reverse both sides of a drawing pair together. Swap starts
  and ends, negate all four movements and both signed changes
  in circulation, and preserve the order of the gap counts.
* **Identified originals** compare 100 misses with 138 moved
  passes. Keep drawing 0 first. There are 1,380 comparisons.
  Exclude two open readings and ten unchanged originals.

These give 31,230 [order identities](../r405/orders.csv) for
positions alone. For the combined measurement require both signed
changes with [one numerical assignment per section](../r397/REPLAY.md).
Retain the [joint products and residuals](../r398/REPLAY.md).
Of the 426 signed links, 377 concern pairs and 49 concern
originals. The reader reports missing signed links separately.

## What the record contains

Use [the R428 convention](../r428/REPLAY.md#what-the-record-contains)
in µm. Keep g = 0, one stationary grid per explanation, reuse of
marks and ties to the higher index. With vertical phases u on
the facing side and v on the far side, write

    δ = 0.8,      h = δ/2 = 0.4,      w = 1−δ = 0.2
    m(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u),     d(x,y) = |wrap(x−y)|
    −h ≤ a ≤ s ≤ b ≤ h,    0 ≤ ν, τ, η ≤ h,    −h ≤ ℓ < h.

Both centers are at −s relative to their own zeros. Each explanation
chooses its own s in the same closed interval [a,b]. Fixed shifts
are allowed. Keep the shifts ±h distinct. Both raw offsets ±h
give λ = −h. Each explanation shares one horizontal phase across
its two sides. Known horizontal alignment also requires that
phase to agree between explanations.

Save both starting heights, m(y,u)−m(−s,u) on the facing side
and its counterpart with v on the far side. Save the signed
horizontal and vertical movements on each side, facing first.
The references at −1−s, −s and 1−s define two gap counts per side.

| Choice | Cost | Saved reference counts |
|---|---:|---|
| `none` | 0 | Neither side |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower and upper facing, then lower and upper far |

Each true offset obeys **|λ| ≤ ν**. Define the category by

    negative      λ < −τ
    unresolved    −τ ≤ λ ≤ τ
    positive      λ > τ.

The half-width τ is known. Both edges are included. For true
offsets x and y, a common reading ℓ must satisfy d(x,ℓ) ≤ η
and d(y,ℓ) ≤ η. It can have either sign or fall outside [−ν,ν].
The bound and the category apply only to the true offsets.

| Set | Reader row | Observation beyond the bound and saved marks |
|---|---|---|
| E | `value` | One exact value x = y |
| R | `reading` | One reading with error at most η |
| S | `sign` | Same true sign, with zero a third sign |
| J | `joint` | Same true sign and one reading on the same offsets |
| C | `category` | Same category at half-width τ |
| B | `band` | Same category and one reading on the same offsets |
| H | `hidden` | None |

The extra `intersection` row is R ∩ C. Membership in two lists
may use different true offsets even for the same order. B
always checks both observations together. An order counts once
however many readings work.

## Reader

Use [the reader](../../../physics_first/ring_lag_band_query.py)
at the repository root with Python 3.12 and the standard library.
Give exact decimal or fractional lengths. For negative fractions
use an equals sign. Choose `--a` and `--b` or a fixed shift with
`--exact`. Give `--bound` ν, `--band` τ and `--radius` η.
The defaults are pairs, positions, hidden horizontal alignment,
two counts, both observations and one example. Only the map
width is in mm.

For all choices, the cells are comparisons / maximum disjoint.
The final column is the least number of counts giving zero
matches. “Fail” means all four counts can still match. Start
with A and B and vary the error or band. In a slice omit the
parameter being varied. Zero is separate and each positive
right endpoint belongs to the piece on its left. Merge adjacent
positive pieces only when every selected order set agrees in
every row, even if the costs happen to be identical.

    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --radius .025 --measurement combined --bands
    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --band .001 --measurement combined --radii
    python -BS -m physics_first.ring_lag_band_query --a=-.001 --b .001 --bound .2 --radius .4 --measurement combined --bands
    python -BS -m physics_first.ring_lag_band_query --a=-.001 --b .001 --bound .2 --band .001 --measurement combined --radii
    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --band .001 --radius .025 --measurement combined --bounds
    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --band 0 --radius .025 --measurement combined --compare
    python -BS -m physics_first.ring_lag_band_query --a=-.001 --b .001 --bound .2 --band .2 --radius 0 --measurement combined --compare

Use `--onsets` for the first radii. The symbols > and ≥ distinguish
an excluded infimum from an included one. “Never” excludes every
radius through h. The selection row takes the earliest onset,
preferring an included endpoint at a tie. A multiplier counts
orders. For a single choice request the category alone by
omitting the radius and using `--mode category`.

    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --band 0 --measurement combined --onsets
    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --band .0005 --measurement combined --onsets
    python -BS -m physics_first.ring_lag_band_query --a=-.001 --b .001 --bound .2 --band .001 --measurement combined --onsets
    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --band .0005 --radius .0005 --measurement combined --counts all --limit 3
    python -BS -m physics_first.ring_lag_band_query --a=-.001 --b .001 --bound .2 --band .0005 --radius .0005 --counts all --measurement combined --map narrow 3/16
    python -BS -m physics_first.ring_lag_band_query --a=-.001 --b .001 --bound .2 --band .001 --mode category --counts two --order 19375

Compare the total and disjoint counts, the two reflected exceptions
and both strict thresholds. Check the fixed-shift contact as well.

    python -BS -m physics_first.ring_lag_band_query --exact .35 --bound .2 --radius .076 --bands
    python -BS -m physics_first.ring_lag_band_query --exact .35 --bound .2 --band .15 --order 22 --onsets
    python -BS -m physics_first.ring_lag_band_query --exact .35 --bound .2 --band .1501 --radius .075 --counts none --order 22
    python -BS -m physics_first.ring_lag_band_query --exact .35 --bound .2 --band .1501 --radius .076 --counts none --order 22
    python -BS -m physics_first.ring_lag_band_query --exact=-7/20 --bound .2 --band .1501 --radius .076 --counts none --order 1893
    python -BS -m physics_first.ring_lag_band_query --exact=-3/10 --bound .3 --band 0 --measurement combined --onsets

Check the position-only choices, signed exclusions and originals.

    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --band .001 --radius 0 --horizontal known --compare
    python -BS -m physics_first.ring_lag_band_query --a=-.35 --b=-.25 --bound .25 --band .001 --radius 0 --compare
    python -BS -m physics_first.ring_lag_band_query --exact .35 --bound .2 --band .1501 --radius .076 --order 22 --measurement combined
    python -BS -m physics_first.ring_lag_band_query --exact 0 --bound .4 --band .4 --radius .4 --measurement combined --map upper .5 --compare
    python -BS -m physics_first.ring_lag_band_query --a=-.4 --b .4 --bound .4 --band .4 --radius .4 --measurement combined --problem original --compare

## Exact conditions

The four movements leave 66 pair orders with seven [geometries](geometry.csv)
and no identified original. Each geometry represents four drawing
IDs. Filter by map, measurement, alignment and any requested order.
The multiplicities before checking the starts, counts and offsets
are as follows.

| Selection | 22 | 177 | 481 | 1425 | 1577 | 1893 | 2205 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positions, hidden horizontal | 10 | 6 | 10 | 10 | 10 | 10 | 10 |
| Positions, known horizontal | 10 | 6 | 0 | 10 | 0 | 10 | 10 |
| Combined, either case | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

### A test directly from the marks

The [interval calculation](../../../physics_first/ring_lag_band.py)
uses the [R427 joined rectangles](../r427/REPLAY.md#from-grid-marks-to-two-intervals).
In (−h,h] the three mark cells (−w,w], (−h,−w], (w,h] give
the two gap counts (1,1), (1,2), (2,1). Adding s to a phase
locates its reference cell. Retain the translated copy and its
index change. Join assignments on the movements, the two starting
heights after these changes, and exactly the chosen counts.
Respect the horizontal requirement. Eliminating the phases and
the shift separately on each explanation gives two **open**
intervals of possible wrapped offsets, before clipping to
[−h,h). For a joined assignment their Cartesian product is
valid because the two explanations may choose different shifts.
Mixing intervals from two different assignments can invent a
match.

For each rectangle try each category on both axes. Intersect
each open interval with [−h,h), [−ν,ν] and that category. Retain
the endpoint flags. A singleton survives only when both ends
are included. In particular the unresolved interval is clipped
at ±min(ν,τ), with the +h representative always excluded. Keep
−h if available. The two one-sided categories are open toward
the band.

A reading covers two true offsets exactly when their circular
separation is at most 2η. Necessity follows from the triangle
inequality. Sufficiency follows by taking the midpoint on a
shorter circular path. For two intervals of one resolved sign,
ordinary distance suffices. For two unresolved intervals X and Y
try **Y−δ, Y, Y+δ** against X. The two neighboring copies include
both ways around the circle. Further copies cannot improve on
them. For each lift write I,J in order of increasing lower end.

    g₀ = inf J − sup I
    first radius = max(0,g₀)/2
    included ⇔ g₀ < 0 or (sup I belongs to I and inf J belongs to J).

Take the smallest radius over copies, categories and assignments.
An included end wins any tie. No surviving pair means no match
at any radius. An overlapping interval supplies a shared value.
At an excluded end choose interior points using less than the
available slack in 2η. The [construction](../../../physics_first/ring_lag_plan.py)
restores the explanation order, wraps both offsets, chooses a
common reading and reconstructs all absolute positions, jumps
and counts. It checks the category and both errors on those very
offsets. The midpoint need not have the same category.

### Short rule for any order

Here is a second way to read the answer using [the reduced rules](../../../physics_first/ring_lag_band_regions.py).
If ν = 0 every order is absent. At ν > 0 start with H. A star
evaluates the entire expression on [−b,−a]. The [earlier tests](../r428/REPLAY.md#limits-and-individual-tests)
are reproduced here to make the decision self-contained.

    L = a < −w                 P = b > w
    O = L or P                 Z = a < 0 < b
    V = ν > w                  M = L or b > 0
    Q = P and a < h            F = Q or Z or (L and b > −w)
    G = (O and V) or (P and a < w+ν) or (L and ν > 3w+a)

| Geometry | None | Lower facing | Two | All |
|---|---|---|---|---|
| 177, 481 | M | M | O or Z | F |
| 1425, 1577 | M* | O or Z | O or Z | F* |
| 22 | G | Q and V | Q and V | Never |
| 1893 | G* | O and V | Q* and V | Never |
| 2205 | O | O | O | Never |

A false entry excludes every mode. Among H matches, the following
table gives **all** exceptions to E and the gap k for each.
All others admit radius zero, included, at every τ.

| Bound | Geometry | Choice | Additional condition for an exception | k |
|---|---|---|---|---|
| 0 < ν ≤ w | 22 | None | Always | max(0,a−w) |
| 0 < ν ≤ w | 1893 | None | Always | max(0,−b−w) |
| 0 < ν ≤ w | 177, 1425 | Two | −w ≤ a < 0 < b ≤ w | 0 |
| 0 < ν ≤ w | 177, 1425 | All | Always | 0 |
| w < ν ≤ h | 1425 | All | −h < a = b < −w or ν−3w ≤ a < b ≤ −ν | 0 |
| w < ν ≤ h | 177 | All | Previous condition on [−b,−a] | 0 |

For these exceptions, R admits exactly **η > k/2**. Its
infimum is excluded. Apply the following rule to get B.

* **Positive τ.** Require **τ > k and η > k/2**. At τ ≤ k
  no radius works. Above k the first radius is k/2, excluded.
  Thus all zero-gap exceptions match as soon as both τ and η
  are positive. An order with k > 0 can occur only with no
  counts on 22 or 1893 and has 0 < k < ν ≤ w.
* **Zero τ.** Recover [R428](../r428/REPLAY.md#the-joint-rule).
  At ν ≤ w none of the exceptions can match. At ν > w take
  (p,q) = (−a,−b) on 1425 and (b,a) on 177. Set c = min(q,3w−p).
  The first radius is (c−w)/2 when ν ≤ c, and zero otherwise.
  Equality is excluded in both cases. The second case requires
  a fixed shift. A match requires η strictly above that radius.

For a selected group, take the minimum across surviving orders
with the same tie rule. For the category alone use η = h.
At ν = h there is no additional restriction on the true offset.
At τ ≥ ν the two offsets are both unresolved and B = R.
At η = 0, B = J = R = E. At η = h, B = C. For τ = 0 the
category alone is the sign including zero. These statements
include the corners τ = ν = 0 and τ = ν = h.

### Widening the band

The [proof below](#why-the-thresholds-hold-between-representatives)
gives the following inclusions and equalities **on these maps**.
Subscripts on E or R change the true bound only.

    E ⊆ J ⊆ B ⊆ R ∩ C ⊆ H,       J ⊆ S ⊆ C
    B = J                                      at τ = 0
    B = R ∩ C = Eν ∪ Rmin(τ,ν)                 at τ > 0.

For the last equality, any shared exact value works. A reading
match using only offsets of magnitude at most min(τ,ν) has both
offsets unresolved. Conversely, every B match outside E admits
an unresolved construction at this smaller bound. The same
argument with η = h gives C. At τ = 0 the separate intersection
can retain orders excluded by J, as in [example A](#worked-narrow-records).

Thus the set of matching **orders** can only grow as τ increases
with the other parameters fixed. This includes the step from
zero. The total and maximum disjoint counts cannot decrease.
The minimum number of counts needed for separation can only
stay the same or rise, with failure beyond four. The result
does not follow from the category definition alone. A particular
pair of true offsets can first agree, then disagree, then agree
again. The construction may change as the band widens.

For parameter slices keep zero separate. For τ, insert k where
positive. For η, insert the positive first radii of R, J and B.
For ν, use the [R427 cuts](../r427/REPLAY.md#a-short-test-for-every-geometry).
They are w, h and the values a−w, 3w+a and −b inside (0,h)
on both [a,b] and [−b,−a]. Within each such positive strip the
exception and its k are fixed. There is no new cut at ν = τ.
The strict tests above put each positive cut with the strip
on its left. For the entire reader compare all rows before
merging strips.

## The least number of counts

For any subset, filter the orders and evaluate the four nested
count choices in order. The first with no B match gives the
least cost. Every eligible original comparison already separates
on movements. A missing signed link must be reported before
applying this test. The [groups](groups.csv) give the totals and
disjoint certificates for every possible set and map.

### All ten maps

For pairs at ν = 0 use zero counts. With **ν, τ and η all
positive**, read down the applicable column. The entire closed
shift interval [a,b] must fit within a single listed interval
or singleton. Include the endpoints. Do not join touching
entries. If no entry fits, four counts can still match.

| Counts | Positions, either horizontal case | Combined, either horizontal case |
|---:|---|---|
| 0 | {0} | [0,w] |
| 1 | [−w,0] | [−w,0] |
| 2 | [0,w] | No addition |
| 4 | {−h} or {h} | {−h} or [w,h] |

These are precisely the [costs for H](../r427/REPLAY.md#all-ten-maps).
The stronger result is that **for each of the four choices, on
each map and overall**, the maximum disjoint count also equals
that for H whenever τ and η are positive. The number of matches
need not agree.

To prove this, only exceptions with k > 0 can still be lost
from H. All have no counts and geometry 22 or 1893. Each requires
O, so 2205 matches too. The [20 replacements](../r427/replacements.csv)
use the same map and accurate pair, with a different incompatible
pair. Both orders admit known alignment and neither has a signed
link. All 66 retained orders have distinct incompatible endpoints
within their maps. In a matching containing a lost edge, its
replacement cannot already be used because the accurate endpoint
is occupied. Its incompatible endpoint is free. Exchange every
lost edge in this way. The size is unchanged and B ⊆ H gives the
other inequality. With signed changes no replacement is needed.
This proof does not extend to a selection artificially restricted
to just the lost order.

For **τ = 0 or η = 0**, start with the same table. Use the
following [R428 adjustments](../r428/REPLAY.md#all-ten-maps).

1. Positions with hidden horizontal alignment keep the table.
   Geometries 481 and 1577 remain available whenever 177 and
   1425 lose a relevant two- or four-count match.
2. For positions with known horizontal alignment or for combined,
   if 0 < ν ≤ w, retain the first two rows. Two counts suffice
   for any remaining interval inside [−w,w]. Four suffice elsewhere.
3. For those selections at ν > w, additionally allow cost 4
   under the following test. For positions with known horizontal
   alignment try the reflected interval [−b,−a] as well.

       (η = 0 and −h < a = b < −w)
       or
       (a ≥ ν−3w and b ≤ −ν and a ≥ 2η−h and b ≤ −w−2η).

### A lost order that leaves the guarantee unchanged

Fix s = 0.35 and ν = 0.20. Without counts, geometry 22 has
k = 0.15. It requires **both τ > 0.15 and η > 0.075**.
No equality works even though the category and error limits
are closed. At τ = 0.1505 and η = 0.0755 the offsets −0.0005
and +0.1505 can report unresolved and ℓ = 0.075. The reflected
shift −0.35 gives the same thresholds on 1893. Both constructions
are in [worked.csv](worked.csv).

At s = 0.35, ν = 0.20 and η = 0.076, the no-count position
total with hidden horizontal alignment rises from **46 to 56**
as τ passes 0.15. The maximum disjoint count stays **30**.
One can exclude order 22 by itself at or below the indicated
edge. Across the full ten maps that exclusion leaves another
order with the same accurate endpoint.

## Worked Narrow records

For the combined measurement use orders 13285, 16435 and 19375,
all on geometry 1425. They compare incompatible drawings 15 → 23
with accurate drawings 0 → 23 at widths 0, 0.1875 and 0.5 mm.
Links 76, 76 and 69 retain [both products per order](circulation.csv).
Each common assignment works with the positions below. Reverse
both movements and both signed changes together. Each order
remains distinct and the three comparisons are disjoint.

| Example | [a,b] | ν | At τ = 0 | At τ > 0 |
|---|---|---:|---|---|
| A | [−0.35,−0.25] | 0.25 | Four suffice through η = 0.025 | Four suffice only at η = 0 |
| B | [−0.001,0.001] | 0.20 | Two suffice for every η | Two suffice only at η = 0 |

Beyond the stated limits all four counts can match. Positions
with known horizontal alignment have the same minima, though
more orders. With hidden horizontal alignment, positions alone
can match even at η = 0 with all counts.

### Both edges at once

Take any 0 < ε ≤ min(τ,η,0.0005). Use horizontal phase zero
and the following vertical phases and shifts. The [worked
records](worked.csv) include both examples at ε = 0.0005.

| Drawings | Facing | Far | λ | Shift in A | Shift in B |
|---|---|---|---|---:|---:|
| 15 → 23 | w−ε/2 | w+ε/2 | +ε | −0.30 | +ε |
| 0 → 23 | h+ε/2 | h−ε/2 | −ε | −0.30 | −ε |

For both drawings the start is (−1,0) and the four movements
are (0,2,0,−2). To see why this persists, the facing and far
phases are in cells A,C on 15 → 23 and B,C on 0 → 23, where
A, B, C denote the three mark cells listed above. In example A
the translated reference cells are A,A on both drawings. In B
they are C,C on both. The jumps are (0,0) and (−1,0) respectively.
Thus all four counts agree, (1,1,1,1) in A and (2,1,2,1) in B.
The offsets are both unresolved and both admit ℓ = 0. At
τ = η = ε each observation uses its closed boundary. Reducing
ε preserves every indicated cell and jump.

At η = 0 an exact common value is necessary. In A at −0.10
the gap counts (1,2,2,1) and (1,1,1,1) can agree on the two
chosen fields. In B at +0.0005 the counts (2,1,2,1) and
(2,1,1,2) agree on lower facing. These explain why fewer
counts fail. The [zero-band gaps](../r428/REPLAY.md#worked-narrow-records)
give the remaining endpoints. In A the common-sign limits
are (−0.20,−0.15) and (0.15,0.20), approached from outside
the gap. The separation must exceed 0.05. At η = 0.025,
intersecting the reading and sign lists retains all three
orders, though no single pair of offsets can meet both tests.
In B no common sign works with two counts.

### Directions, wrap and error limits

* In A take x = −0.1495 and y = −0.2005. Both admit ℓ = −0.175
  at η = 0.0255. They have the same category for τ < 0.1495
  and τ ≥ 0.2005. In between, an alternative unresolved pair
  keeps the order possible. Similarly x = 0.2005 and y = 0.1495
  can share ℓ = 0.175. The negative pair even admits ℓ = 0.399
  at η = 0.26, across the wrap and beyond the true bound.
* At τ = ν = 0.25 the offsets +0.25 and −0.25 can give the
  same unresolved answer. Their ordinary separation is 0.50.
  Across the wrap the separation is 0.30, with ℓ = −0.40 at
  η = 0.15 exactly. This is attainment on one rectangle. Other
  assignments have a lower first radius for the whole order.
* At ν = h in B, raw differences +0.4 and −0.4 both give
  λ = −0.4. They are negative for τ < h and unresolved at h.
  A common exact reading can now match with all four counts.
* For a fixed shift −0.30 with ν = 0.30, the first radius
  for four counts at τ = 0 is 0.05, excluded. Increasing ν
  to 0.301 gives zero, excluded. With τ > 0 both have an
  excluded first radius of zero.

## Independent proof over the continuum

The [independent calculation](../../../tests/ring_lag_band_cycles.py)
uses [absolute grid indices and directed cycles](../r426/REPLAY.md#absolute-observations-and-cycles).
It imports no production intervals, short rules, output lists or
reader results. The [archive checks](../../../tests/test_ring_lag_band_archive.py)
verify the reduction, the saved evidence and the sufficient
range of each construction.

### Absolute assignments and contacts

Retain the [R428 mark constraints](../r428/REPLAY.md#from-grid-indices-to-strict-tests).
From 39 vertical patterns and 207 choices including horizontal
cells, checking both starts and ends for the jumps leaves
208 sources. Nine reference cell pairs per explanation give
16,848 joint candidates before pruning. In units of w let
A = a/w, B = b/w and T = λ/w. Constrain differences between
0, −s, u and v by the source cells, translated reference cells,
shift bounds and v−u = T+4j for j in {−1,0,1}, all in these
units. Each joint candidate remembers both drawing assignments,
their jumps and both pairs of reference cells.

A feasible system requires nonnegative sums around all twenty
directed simple cycles, strict when a strict edge is used.
Conversely, reduce each strict edge by one sufficiently small
positive amount. The finitely many nonnegative sums remain
nonnegative. Shortest paths from an auxiliary source give
potentials satisfying the tightened constraints. Translate to
make the first potential zero. The closed tests reduce to
identities and A ≤ B. The 766 surviving candidates use 114 local
conjunctions of 72 strict tests of the form

    c + i A + j B + k T > 0,       ij = 0,       i,j,k ∈ {−1,0,1}.

On each axis retain individual candidate bits. Intersect
the first explanation’s bits on one cell with the second’s
on the other cell. Try the other order of the cells as well.
Only then project to the 28 geometry and count choices. This
prevents substitution of unrelated mark assignments.

### All center, bound and band orders

The [R427 partition](../r427/REPLAY.md#why-finitely-many-center-and-bound-reports-suffice)
keeps all affine T levels, their negatives and the integer levels
meeting [−2,2] on −2 ≤ A ≤ B ≤ 2. The 41 levels include zero
and both half steps. Their order and the tests independent of T
can change on 32 normalized lines. Projecting their intersections
and vertical lines gives nine cuts on A. At each contact and
inside each strip, keep all B contacts and all open pieces.
This gives 217 center representatives. Add ±ν/w at every
absolute level and in each intervening open strip. This gives
the 3,221 [center and bound triples](../r427/bounds.tsv).

Now insert ±τ/w at each absolute level, at ν/w and in all
open pieces between the resulting cuts. If ν lies in a strip
this includes τ on both sides of ν within that strip as well
as τ = ν. If a center order has n positions for ν, it has
n²+n−1 joint positions for ν and τ. Each of the (n−1)/2 open
positions creates two extra possibilities. This gives 56,125
quadruples, including 3,221 at τ = 0, 3,221 at τ = ν and
26,452 each with τ below and above ν.

Clip the true offsets to [−ν,ν]. Keep all open cells and
singleton contacts. The periodic assignments coincide at
both half steps. Drop the +h representative. Splitting at
±τ leaves every candidate bit constant on each resulting
cell. Classify both new contacts as unresolved. For a pair
of ordered cells X,Y of one category, with X before Y, compare

    inf Y − sup X        and        δ − sup Y + inf X.

Use half the smaller gap. For distinct cells each gap is
attained exactly when both are point cells. For the very same
cell a common value works, including inside an open cell.
Prefer attainment at a tie and retain the first result for
each bit. All values here and in the production calculation
are rational.

Of 15,121,356 unordered cell pairs including repetition,
9,494,444 have the same category and 9,372,490 admit a
joint assignment. On distinct feasible cells the route across
the wrap is shorter in 584,652 cases, all unresolved. The
two routes tie in 104,548. A straight-line calculation alone
could give the wrong answer on a rectangle.

### Why the thresholds hold between representatives

Ordering endpoints alone need not order distances. The following
argument removes that ambiguity **before** using the observed
counts as evidence over the continuum.

1. A common exact value survives at any band width and error.
   If H fails no observation can help it match. Both tests
   use assignment membership alone. At τ = 0 the [R428 proof](../r428/REPLAY.md#why-the-gap-list-suffices-between-representatives)
   covers both signs, zero and the possible touching gaps.
   Its only comparison of positive widths changes at A+B = ±3,
   already in the partition.
2. For each H match outside E, use the [R427 rank argument](../r427/REPLAY.md#why-distance-comparisons-between-representatives-are-safe)
   **before** imposing a category. Strict tests extend any point
   assignment into neighboring open cells within the bound.
   At −h use its inward neighbor. For each feasible pair of
   open cells X before Y keep the gap [sup X, inf Y]. Either
   adjacent cells work or all these gaps contain a common
   interval [0,k] with 0 < k < ν ≤ w. The latter interval
   itself occurs as a gap. This is checked by intersecting the
   gaps and testing membership of the result in the same list.
   The only positive cases are 56 triples each on 22 and 1893
   without counts. The endpoints k = a−w and k = −b−w
   respectively are already ranks of the affine cuts.
3. In the positive cases every feasible pair must therefore have
   one offset **strictly below zero** and the other **strictly
   above k**. Contact at zero or k would allow an inward
   perturbation contradicting the common gap. Because 2ν ≤ h,
   a shorter route through the wrap cannot intervene. A common
   category requires τ > k and a common reading requires
   η > k/2. For k = 0, failure of E already forces η > 0.
4. The key extra check is **where** the open approach can be
   made. For each of the 3,800 zero-gap and 112 positive-gap
   cases, take the open cell immediately below zero and the
   open cell immediately above k. Their intersection of
   assignment bits, allowing either order, is nonempty for
   this very choice. This condition only uses ranks and
   strict-test truth values. In particular, a zero gap found
   elsewhere does not have to be used. Every point in the
   same weak order has its own strictly positive margin.
5. Take ε positive and smaller than both open cell widths,
   τ−k and η−k/2. Then **−ε and k+ε**, in the appropriate
   order, are both unresolved. They share ℓ = k/2 since each
   error is k/2+ε. Both lie inside the true bound. This proves
   sufficiency everywhere and the claimed smaller-bound
   representation. The [approaches](approaches.csv) also give
   an explicit open ε range at each representative. For the
   indicated side and its partner the archive check tests the
   endpoint values of every affine inequality. Nonnegative
   values at both ends with at least one positive give strict
   positivity throughout the open segment. The same joint
   assignment must work on both segments.

The strict conditions determine every positive-band change
by comparing τ to the already ranked k and η to k/2. The
positive first radii from J require ν > w and those from R or
positive-band B require ν ≤ w. Within one bound order at most
one of the two reflected positive gaps can occur. Thus there
is no missing comparison of competing positive first radii.
Retain zero, any positive cut, h and the open pieces between
them. The two-route calculation independently checks all
173,847 resulting reports. The finite classification follows
from the rank argument, independent of the distances chosen
inside open pieces.

## Controls and certificates

The [builder](../../../physics_first/ring_lag_band_check.py) starts
from [lengths only](cases.tsv). The independent calculation
regenerates this file from first occurrences of complete decision
vectors. There are 61 such vectors for seven modes and 28 choices
of geometry and counts. All seven rows and the extra intersection
use only eleven geometry sets. Counts nest from none through all.
A vector is a combination of possible orders, with no frequency
or probability interpretation.

| Table | Rows | What to check |
|---|---:|---|
| [geometry](geometry.csv) | 7 | All 66 order identities, drawings, alignment and signed links |
| [circulation](circulation.csv) | 6 | Both products on each of the three signed orders |
| [controls](controls.csv) | 2,160 | Every R428 result and example with zero and full-band limits |
| [onsets](onsets.csv) | 12,884 | Four choices on 3,221 triples, with seven pairs of thresholds |
| [approaches](approaches.csv) | 3,912 | Every H match outside E, the gap k, side and open ε range |
| [worked](worked.csv) | 42 | Eleven concrete records at specified band widths, including the wrap |
| [results](results.csv) | 1,708 | All choices and modes for 61 representatives with overall totals |
| [examples](examples.csv) | 1,400 | The same selections for 50 extra reports |
| [witnesses](witnesses.csv) | 1,107 | Complete records reused by 7,276 result entries and 6,018 example entries |
| [minimum](minimum.csv) | 333 | Least costs for three overall selections on 111 reports |
| [groups](groups.csv) | 968 | Eleven sets on 88 selections with matchings and vertex covers |
| [differences](differences.csv) | 28 | First profile for each distinction by geometry and choice |
| [transitions](transitions.csv) | 424 | First profile for each combination of seven costs within a selection |

In the onset table, `signN` gives the J limit for geometry N
at τ = 0. The `gN` entry gives the R limit r for τ ≥ ν.
For a positive band read “never” and “≥0” unchanged. An entry
“>r” gives “never” if τ ≤ 2r and “>r” otherwise. In the worked
table `lag` is ν, `same_category` applies to the displayed
offsets and `any_match` allows different offsets on the same
geometry. In the result and example tables the witness IDs
are in geometry order. Verify every use from the absolute
marks including reversal and all fields requested by the
count choice.

For each of ten maps and their union there are two same-map
problems, two measurements and two horizontal conditions.
Recompute the edges for a selection from the original orders.
The saved matching has no repeated vertex. Every possible edge
touches a vertex of the saved cover. Their equal sizes prove
maximal cardinality. Across the eleven sets these give 231
matching selections, 649 separated selections and 88 missing
signed links. All missing links are on Upper maps.

The [extended checks](../../../tests/check_ring_lag_band.py)
compare 1,571,500 first radii or absences and 4,867,716 decisions.
There are 892,704 included zeros, 64,204 excluded zeros, 1,648
excluded positive radii and 612,944 absences. The three batches
of absolute records reconstruct every one of the 958,556 possible
cases at its first attainable piece and check all 65,852 excluded
endpoints. Relative to J there are 134,936 added decisions and
no losses. Relative to R there are 8,632 omissions including
624 with a positive band. The separate intersection adds 80
decisions, all at τ = 0.

The reader checks every group and all 111 reports on all 88
selections. It also checks 9,967 band slices and 10,755 bound
slices, including both possible orders inside an open strip.
The radius check parses all 1,796,000 onset labels and the
114,986 pieces of 56,125 radius slices. The [method tests](../../../tests/test_ring_lag_band.py)
include exact fractions, excluded contacts, tied circular paths,
input errors and selected orders.

## Clean replay

Before new science verify the 38,203 earlier entries and 29
separate R374 interruption hashes. Reproduce [R428](../r428/REPLAY.md#clean-replay)
from a fresh disk export including all its extended checks and
documented commands. For R429 use a new export with the archived
results. Run each phase separately and sequentially from its
repository root. The [driver](replay.sh) uses the [shared
setup](../r387/phases.sh). Set WATER_PYTHON, WATER_SCIPY_PATH
and WATER_PLOT_PYTHON as needed. Use one numerical thread,
1,536 MiB address space and 420 s per command and phase. The
[signal observer](../../workflow/REPLAY_SIGNALS.md) on daisy is
optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r429/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r429/replay.sh maps
    timeout 420 bash docs/physics-first/r429/replay.sh traces
    timeout 420 bash docs/physics-first/r429/replay.sh comparisons
    timeout 420 bash docs/physics-first/r429/replay.sh response
    timeout 420 bash docs/physics-first/r429/replay.sh rounding
    timeout 420 bash docs/physics-first/r429/replay.sh recording
    timeout 420 bash docs/physics-first/r429/replay.sh starts
    timeout 420 bash docs/physics-first/r429/replay.sh intervals
    timeout 420 bash docs/physics-first/r429/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r429/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r429/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r429/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r429/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r429/replay.sh lag_band
    timeout 420 bash docs/physics-first/r429/replay.sh tests

Each phase verifies 38,203 earlier entries, 29 interruption
hashes, 1,285 inputs and 30 result hashes before and after.
Require all 2,263 prerequisites, 490 earlier products, the
13 direct tables from R375 and R376, and the R405 audit.
The 13 new tables and the [figure](lag_band.png) bring the
total to 504 products. Repeat the prerequisites and add 60
tests for 2,323 targeted tests. Groups of 2,056, 46, 54, 55,
52 and 60 tests use separate processes to release caches.

Run each extended check separately with the same limits using
the numerical Python interpreter and standard library. Repeat
all 24 [reader commands](#reader).

    timeout 420 python -BS -m tests.check_ring_lag_band cells
    timeout 420 python -BS -m tests.check_ring_lag_band marks0
    timeout 420 python -BS -m tests.check_ring_lag_band marks1
    timeout 420 python -BS -m tests.check_ring_lag_band marks2
    timeout 420 python -BS -m tests.check_ring_lag_band reader
    timeout 420 python -BS -m tests.check_ring_lag_band radii

Stop at the three-category comparison on the 0.8 µm grid. No
new sample, release, design, placement search, retuning, added
velocity error, noise simulation, outline fit, evolution, 3D,
pressure replay, solver change or qualification, hardware, FEM
or historical allocation enters this study.

[Water interpretation](../RING_LAG_BAND.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
