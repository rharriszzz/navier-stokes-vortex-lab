# Checking two known distances to an unresolved band

[Report](../RING_LAG_EDGES.md) · [Figure](lag_edges.png) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Verification record](resources.txt)

## Fixed comparison

Scientific R431 keeps the same record as [R430](../r430/REPLAY.md#what-the-record-contains).
The negative edge of the unresolved band can now be a different
distance from zero than the positive one. Both distances are
known, and the zero stays fixed. For one reported direction
and reading, which edge pairs admit that report? Where could
two explanations still leave identical saved fields?

The [input check](../../../physics_first/ring_lag_edges_inputs.py)
verifies all 1,346 bound files and compares all 12 R430 tables
with a reconstruction, field by field, including the controls.
The 27,128 rows depend on the same ten [modeled 9 mm maps](../r379/REPLAY.md#recover-the-measurement-first),
placements, averaging widths, repeated points, five positions
per outline, both origins, traversals, 0.500 mm pitch and
correction, support, decisions and numerical allowances.
The two [same-map comparisons](../r395/REPLAY.md#two-disjoint-groups-at-a-time)
remain separate.

* **Pairs of drawings.** Compare 146 incompatible pairs with
  1,023 accurate pairs. Both estimates of slowing in an accurate
  pair come within 1% of the modeled slowing of initial spreading.
  In an incompatible pair no one slowing fits both estimates to
  1% even with numerical allowances. Exclude the other 1,831.
  Keep both relative orders of each of the 14,925 comparisons.
  Reversing a pair exchanges starts and ends, negates the four
  movements and both signed circulation changes and keeps the
  reference counts. Reverse both sides together.
* **Identified originals.** Compare 100 misses with 138 moved
  passes. Keep drawing 0 first in all 1,380 comparisons. Exclude
  two open readings and ten unchanged originals.

This preserves all 31,230 [order identities](../r405/orders.csv)
for positions. To include both signed circulation changes use
[one common numerical assignment per section](../r397/REPLAY.md)
and retain all [joint products and residuals](../r398/REPLAY.md).
There are 377 signed links for pairs and 49 for originals. Some
selections have no eligible link. Agreement on positions alone
requires no such link.

## What the record contains

All lengths below are in µm unless marked otherwise. Take
g = 0 and one stationary grid per explanation. Reuse a point's
mark each time it appears. A tie goes to the higher index.
For facing and far vertical phases u and v use

    δ = 0.8,       h = δ/2 = 0.4,       w = 1−δ = 0.2
    m(y,u) = floor((y−u)/δ + ½)
    wrap(t) = ((t+h) modulo δ) − h
    λ = wrap(v−u),       distance(x,y) = |wrap(x−y)|
    −h ≤ a ≤ s ≤ b ≤ h,       −h ≤ ℓ < h
    0 ≤ ν, τ₋, τ₊, η ≤ h.

Each explanation uses one shift s in the same closed [a,b].
Both local reference centers are at −s. Fixed s is allowed,
and s = −h and +h stay distinct. Both raw phase differences
±h give λ = −h. Share a horizontal phase across both sides in
one explanation. With known alignment it is common to the two
explanations. Hidden alignment allows it to differ.

Save the two starting heights relative to their center marks,
m(y,u)−m(−s,u) and its far counterpart with v. Save four signed
movements in the order facing horizontal and vertical, then far
horizontal and vertical. On each side the references at −1−s,
−s and 1−s give two gap counts between successive marks.

| Saved choice | Cost | Extra fields |
|---|---:|---|
| `none` | 0 | None |
| `lower` | 1 | Lower facing |
| `two` | 2 | Lower facing and upper far |
| `all` | 4 | Lower and upper facing, then lower and upper far |

The same true λ must satisfy the bound, category and reading
test within **each** explanation. The two λ values can differ.
The band distances and reported direction d and reading ℓ
are shared.

    |λ| ≤ ν                       distance(λ,ℓ) ≤ η
    d = negative                  λ < −τ₋
    d = unresolved                −τ₋ ≤ λ ≤ τ₊
    d = positive                  λ > τ₊.

Apply the category test to λ. The sign of ℓ can differ from
the sign of λ, and |ℓ| can exceed ν. There is no fitted offset,
bias or drift.

## Reader

From the repository root, use the standard library
[reader](../../../physics_first/ring_lag_edges_query.py).
Give exact decimals or fractions. Attach negative fractions
with `=`. Give either `--a` and `--b` or `--exact` for a fixed
shift. Supply ν as `--bound` and η as `--radius`. Edge distances
are nonnegative, negative side first.

| Question | What to specify |
|---|---|
| What survives this observation? | `--edges MINUS PLUS --direction D --reading L` |
| What if the edges were elsewhere? | `--edge-ranges --direction D --reading L` |
| What if the reading were elsewhere? | `--edges MINUS PLUS --ranges` with optional `--direction D` |
| Before receiving the report, what can match? | `--edges MINUS PLUS --advance` |

Defaults are `--problem pairs --measurement position --horizontal hidden --counts two`.
Choose `original` for a known first drawing, `combined` for both
signed changes too, or `known` for shared horizontal alignment.
Select one `--map NAME WIDTH_MM` or `--order NUMBER`. Only the
averaging width uses mm. Add `--ids` for matching order IDs for
the saved choice. For one report, `--limit` changes the maximum
number of examples from one. Zero hides them.

A square bracket includes the end, a round bracket excludes it
and braces enclose a single point. Edge ranges are products of
the two intervals, one row per disjoint tile. Read the audit
in this order.

1. **Impossible calibration** means no offset meets all the
   report constraints. There is no minimum.
2. **No signed circulation link** means the requested combined
   selection has no eligible order. It gives no positional
   separation claim or minimum.
3. **Separated** means no eligible order could match on the
   saved fields. **Match** means at least one could. A match
   does not identify which explanation is right.
4. Each of the four numerical cells gives comparisons / maximum
   disjoint. The first zero gives the least sufficient choice.
   `fail` means even all four can agree. This audit cannot
   recover a discarded count.

### Example B at the wrap

Inspect the whole edge square, then change just one distance.
The third command prints the three signed matches with both
products. Compare the fourth with only the saved choice changed.

    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edge-ranges --direction unresolved --reading .35 --measurement combined
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .199 .10 --direction unresolved --reading .35 --measurement combined --counts lower --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .20 .10 --direction unresolved --reading .35 --measurement combined --counts two --ids --limit 3
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .20 .10 --direction unresolved --reading .35 --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .20 .099 --direction unresolved --reading .35 --measurement combined --counts none
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .199 .099 --direction unresolved --reading .35 --measurement combined
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .251 --edges .20 .10 --direction unresolved --reading .35 --measurement combined --counts all --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edge-ranges --direction unresolved --reading=-.35 --measurement combined
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .20 .10 --ranges --measurement combined --counts all --ids

### Example A and the strict negative edge

    python -BS -m physics_first.ring_lag_edges_query --a=-.35 --b=-.25 --bound .25 --radius .0255 --edge-ranges --direction negative --reading=-.175 --measurement combined --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.35 --b=-.25 --bound .25 --radius .0255 --edges .149 .02 --direction negative --reading=-.175 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_edges_query --a=-.35 --b=-.25 --bound .25 --radius .0255 --edges .15 .02 --direction negative --reading=-.175 --measurement combined --counts two
    python -BS -m physics_first.ring_lag_edges_query --a=-.35 --b=-.25 --bound .25 --radius .0255 --edges .2005 .02 --direction negative --reading=-.175 --measurement combined
    python -BS -m physics_first.ring_lag_edges_query --a=-.35 --b=-.25 --bound .25 --radius .025 --edges .05 .02 --ranges --measurement combined --counts lower
    python -BS -m physics_first.ring_lag_edges_query --a=-.35 --b=-.25 --bound .25 --radius .15 --edge-ranges --direction unresolved --reading=-.4 --measurement combined --counts all

### Calibration, links, alignment and order

    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .2 .1 --direction unresolved --reading .35 --counts all --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .2 .1 --direction unresolved --reading .35 --counts all --ids --horizontal known
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .2 .1 --direction unresolved --reading .35 --measurement combined --map narrow 3/16 --order 16435 --horizontal known
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .2 .1 --direction unresolved --reading .35 --measurement combined --map upper .5
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .199 .099 --direction unresolved --reading .35 --measurement combined --map upper .5
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edge-ranges --direction unresolved --reading .35 --measurement combined --order 22
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .25 --edges .2 .1 --direction unresolved --reading .35 --problem original --measurement combined --counts none --ids

### Fixed shifts, zero edges and half steps

    python -BS -m physics_first.ring_lag_edges_query --exact .35 --bound .2 --radius .0755 --edge-ranges --direction unresolved --reading .075 --order 22 --counts none --ids
    python -BS -m physics_first.ring_lag_edges_query --exact=-.35 --bound .2 --radius .0755 --edge-ranges --direction unresolved --reading .075 --order 1893 --counts none --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.001 --b .001 --bound .2 --radius .025 --edge-ranges --direction unresolved --reading 0 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_edges_query --a=-.35 --b=-.25 --bound .25 --radius .025 --edge-ranges --direction unresolved --reading 0 --measurement combined --counts all
    python -BS -m physics_first.ring_lag_edges_query --exact 0 --bound 0 --radius .4 --edges 0 .2 --ranges
    python -BS -m physics_first.ring_lag_edges_query --exact 0 --bound .4 --radius 0 --edge-ranges --direction unresolved --reading=-2/5
    python -BS -m physics_first.ring_lag_edges_query --exact 0 --bound .4 --radius 0 --edge-ranges --direction positive --reading=-2/5
    python -BS -m physics_first.ring_lag_edges_query --exact 0 --bound .4 --radius 1/1000 --edges 0 .399 --direction positive --reading=-.4

### New combinations and advance maxima

    python -BS -m physics_first.ring_lag_edges_query --a=-.15 --b .025 --bound .2 --radius .2875 --edges .025 .2 --direction unresolved --reading=-.3125 --counts all --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.15 --b .025 --bound .2 --radius .225 --edges .15 .2 --direction unresolved --reading=-.375 --counts all --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.1 --b .05 --bound .2 --radius .25 --edges .1 .2 --direction unresolved --reading=-.35 --counts all --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.4 --b=-.35 --bound .25 --radius 0 --edges .25 0 --ranges --counts none
    python -BS -m physics_first.ring_lag_edges_query --a=-.4 --b=-.35 --bound .25 --radius 0 --edges .25 0 --advance --counts none --ids
    python -BS -m physics_first.ring_lag_edges_query --a=-.4 --b=-.35 --bound .25 --radius 0 --edges .25 0 --advance --counts all
    python -BS -m physics_first.ring_lag_edges_query --exact=-.4 --bound .3 --radius 0 --edges .15 .3 --advance --counts none


## Exact conditions

Use I = [−h,h). In formulas only, write m = τ₋, p = τ₊
for the two nonnegative distances. Use exact fractions through
every decision. There are two equivalent ways to do the
calculation. The first gives reading intervals for fixed edges.
The second gives regions of edge pairs at a fixed reading.

### Calibration alone

Intersect the true bound and the category in I to get C.

| Direction | C before removing +h | When empty |
|---|---|---|
| Negative | [−ν,−m) | m ≥ ν |
| Unresolved | [−min(ν,m), min(ν,p)] | Never |
| Positive | (p,ν] | p ≥ ν |

Remove +h even at a closed upper endpoint. Define Eη(S) to be
all readings in I within circular distance η of **some point**
of S. For a nonempty interval, widen each end by η keeping
its inclusion flag. Take the three translates by −δ, 0 and δ,
clip to I and unite. These are all the possible lifts for
distances at most h. When η = h the result is I. An excluded
end cannot supply a point exactly η away on that side. When
two pieces touch, join them if at least one includes the
contact. An isolated point needs both ends closed.

All possible readings for the calibration are Eη(C). Given ℓ,
the possible true offsets are

    T₀ = [−ν,ν] ∩ I ∩ Eη({ℓ}),       T = T₀ ∩ C.

This can give an empty set, a point, one interval or two pieces,
including a point and an interval. Empty T makes the report
impossible independent of drawings. Both raw half steps belong
to the negative or the unresolved category, according to m.
A positive report at ℓ = −h requires nonzero error.

### From saved marks to rectangles

Use the [joined assignments](../r427/REPLAY.md#from-grid-marks-to-two-intervals)
for the two records. In the phase period (−h,h] the mark cells
(−w,w], (−h,−w], (w,h] give the successive gap counts (1,1),
(1,2), (2,1). Adding s to a phase locates the shifted reference
cell. Preserve the translated copy and its index jump when
computing a start relative to that reference. Join only assignments
that agree on starts, signed movements and the chosen counts,
subject to the horizontal condition.

For clarity, let (i,j] and (k,l] be the source cells in one
explanation. Let (u,v] and (g,t] here denote its two lifted
reference cells. To obtain an unwrapped difference z between
far and facing phases, intersect each facing cell with its far
counterpart shifted back by z. Each intersection must have
positive width, and their open difference must admit a shift
in [a,b]. The [elimination](../../../physics_first/ring_exact_lag_regions.py)
gives exactly

    max(u−j, g−l) < b             min(v−i, t−k) > a
    L = max(k−j, g−v, g−j−b, k−v+a)
    U = min(l−i, t−u, l+b−u, t−a−i)
    L < z < U.

These inequalities hold also when a = b. Use the three possible
integer lifts of z to express this interval in λ. Before clipping
to I the two explanations give an open rectangle X × Y, since
their choices of shift in [a,b] are independent. Keep each
rectangle joined throughout. Taking separate unions on the
two axes would allow the first explanation of one assignment
to be combined with the second of an unrelated assignment.

### Reading ranges at specified edges

For every joined rectangle in the requested geometry and
choice, the [direct calculation](../../../physics_first/ring_lag_edges.py)
forms

    Eη(X ∩ C) ∩ Eη(Y ∩ C).

Take the union of these sets over rectangles. Both explanations
must give the same reading. Clipping each axis before widening
ensures the same offset satisfies both the category and reading.
At a fixed ℓ the equivalent test is that X and Y both hit T.
Use actual points from these intersections to reconstruct the
phases and shifts, then read the saved fields again.

The [reading sweep](../../../physics_first/ring_lag_edges_regions.py)
marks both ends of every resulting interval, keeping a distinct
event at a point and immediately after it. Start an included
lower end at the point and an excluded lower end just after it.
Stop an excluded upper end at the point and an included upper
end just after it. Keep one bit for calibration and one for each
of seven geometries and four choices. Merge adjacent pieces
only if all retained lists and calibration agree. Filtering to
a smaller selection can merge more pieces. The domain ends
at +h without including it.

### Edge pairs at a specified reading

The [inverse calculation](../../../physics_first/ring_lag_edges_inverse.py)
does not scan a mesh of m,p values. Start with the square
[0,h] × [0,h]. Use T₀ alone for calibration. For a joined
assignment intersect T₀ with X on one side and Y on the other.
For each nonempty interval fragment J, the following are
necessary and sufficient to hit J with the stated category.
Use only the row for the requested direction.

| Direction and fragment | Requirement on the two distances |
|---|---|
| Negative | m < −inf J. Empty if inf J ≥ 0. |
| Positive | p < sup J. Empty if sup J ≤ 0. |
| Unresolved and 0 in J | Entire square |
| Unresolved, J strictly negative | m ≥ −sup J if the upper end belongs to J, otherwise m > −sup J |
| Unresolved, J strictly positive | p ≥ inf J if the lower end belongs to J, otherwise p > inf J |

For a resolved direction the inequality is strict even if the
farthest end is present, since equality belongs to unresolved.
For unresolved the nearest end matters. If J approaches but
excludes zero, the corresponding edge distance must be
**strictly positive**. A lone −h gives m = h for unresolved.
A missing +h can be approached from below but never selected.

Each fragment therefore gives a rectangle, with the unmentioned
distance free. Unite the fragment rectangles for a single axis.
For a match, intersect the two requirements of the **same**
joined assignment, distributing over the fragment choices.
This allows the two axes to use opposite pieces at the wrap.
Unite over assignments only after this intersection. Discard
contained boxes for the same answer. All nonempty boxes for
one direction share a corner, (h,h) for unresolved or (0,0)
for a resolved direction. Their unions give the exact
calibration and the exact match regions for all four choices.

To list mutually exclusive outcomes, partition the square at
all surviving box boundaries. Treat contacts and open intervals
separately, including 0 and h. Within a column, merge neighboring
rows with the same four order lists and calibration result.
Then join adjacent columns exactly when the full columns agree.
This preserves isolated points and lines, and keeps two answers
with identical totals but different order IDs separate.

### Moving one edge

* For a negative direction only m matters. Increasing it shrinks
  the calibration and every match set. For positive use p.
* For unresolved, increasing either distance enlarges or
  preserves each set. Moving beyond ν on one side has no effect.
* Put q = min(m,p), r = max(m,p). The unresolved result lies
  between the symmetric results at q and r by inclusion.
  For either resolved sign the inclusions reverse. If both
  limits give the same possible report and the same lists,
  the intervening choices give exactly those lists. If only
  the least costs agree for two feasible limits, that cost
  is still fixed by nesting. Keep impossibility separate.
* These statements concern one observed direction. The union
  over all possible reports includes categories moving in
  different directions when an edge changes.

For a fixed shift s = +0.35, ν = 0.20, unresolved, ℓ = +0.075
and η = 0.0755, order 22 with no counts requires **both**
m > 0 and p > 0.15. Calibration itself works throughout the
square. With s = −0.35 it is order 1893 that has this same
requirement. The other of the two orders cannot match in each
case. These are positional examples.


## Worked Narrow records

The starts and movements leave [66 orders in seven geometries](geometry.csv)
for positions. Each surviving order comes from a different
incompatible pair. No identified original survives. Requiring
the signed changes too leaves geometry 1425, comparing drawings
15 → 23 with 0 → 23. These three same-order comparisons have a
common horizontal phase available.

| Narrow averaging width in mm | Order | Signed link | Products retained |
|---:|---:|---:|---|
| 0 | 13285 | 76 | 1/1 and 1/2 |
| 0.1875 | 16435 | 76 | 1/1 and 1/2 |
| 0.5 | 19375 | 69 | 1/1 and 1/2 |

The [signed values](circulation.csv) are exact fractions. The
reader rounds them for display. For the two shift intervals
below, the [R430 short tests](../r430/REPLAY.md#short-tests-for-the-two-narrow-examples)
apply verbatim because they use only which intervals T hits.
The proof there joins absolute marks in both orders on all
one- and two-cell selections. Each match needs at most two
offsets. Changing the edges changes T without changing that
proof. The tests below designate **matches**, so the least
sufficient choice is the first test that fails for nonempty T.

### The two offsets in example B

Use [a,b] = [−0.001,0.001], ν = 0.20. Here each letter means
that T meets the indicated interval.

    N = [−0.2,0)       P = (0,0.2]       Z = (−0.001,0.001)
    L = [−0.2,−0.199)  J = (−0.2,0)      K = (0,0.2)

    none     P or (Z and L)
    lower    P and (N or Z)
    two      N and K
    all      J and K

For unresolved, ℓ = 0.35 and η = 0.25, the arc from 0.10
to 0.60 wraps into [−0.4,−0.20] and [0.10,0.4). The true
bound leaves T₀ = {−0.20} ∪ [0.10,0.20]. The edges retain
the point if m ≥ 0.20 and the positive part [0.10,min(p,0.20)]
if p ≥ 0.10. Neither J nor Z can be hit. Thus the negative
point alone gives no matches, the positive part alone gives
a match with no counts only, and both together give a match
through two counts.

| Negative distance m | Positive distance p | Calibration | Least signed | Positions, known x | Positions, hidden x |
|---:|---:|---|---:|---:|---:|
| 0.199 | 0.099 | Impossible | — | — | — |
| 0.199 | 0.100 | +0.10 only | 1 | 1 | 2 |
| 0.200 | 0.099 | −0.20 only | 0 | 0 | fail |
| 0.200 | 0.100 | Both points | 4 | 4 | fail |

These four **settings** are in [minimum.csv](minimum.csv).
The [figure](lag_edges.png) shows the signed result throughout
the square. The positional columns here refer to the displayed
settings. For other choices consult [grid 218](edges.csv).

[Witness 1101](witnesses.csv) in `B-four-counts` uses horizontal
phase zero. Both circular errors equal 0.25. The grid fields
in the last three columns are integers.

| Drawings | u | v | s | λ | Starts | Movements | Four gap counts |
|---|---:|---:|---:|---:|---|---|---|
| 15 → 23 | 799/4000 | 1199/4000 | 1/2000 | 1/10 | −1, 0 | 0, 2, 0, −2 | 2, 1, 2, 1 |
| 0 → 23 | 1601/4000 | 801/4000 | −1/2000 | −1/5 | −1, 0 | 0, 2, 0, −2 | 2, 1, 1, 1 |

Both give the selected lower facing and upper far counts
(2,1). Every two-count match here needs both offset values.
A different assignment cannot make all four agree because J
is unavailable. Increasing η to 0.251 gives [−0.20,−0.199]
and [0.099,0.10] at these same edges. Now J and K are both
hit and even four can match. Decreasing η below 0.25 makes
this report impossible at the same edges.

At ℓ = −0.35 and η = 0.25 the roles of the point and interval
change. T₀ = [−0.20,−0.10] ∪ {0.20}. With both pieces retained,
P and N hold but K fails. Two counts now suffice. The choices
treat the facing and far gaps differently.

### The negative edge in example A

Use [a,b] = [−0.35,−0.25], ν = 0.25. The corresponding tests are

    N = [−0.25,0)       P = (0,0.25]     Z = (−0.15,0.15)
    L = [−0.25,−0.20)   R = (0.20,0.25]
    J = (−0.20,0)       K = (0.05,0.25]

    none     lower or J or K
    lower    L or two
    two      R or (N and (P or Z))
    all      (N and P) or (Z and (L or R)).

For a negative direction, ℓ = −0.175 and η = 0.0255,
T₀ = [−0.2005,−0.1495]. Intersect it with λ < −m.
Whenever feasible, N and L hold. P and R cannot hold.
Z is hit precisely for m < 0.15. Consequently

| Negative edge distance | Signed answer for any positive edge distance |
|---|---|
| [0,0.15) | All four can match |
| [0.15,0.2005) | Two suffice |
| [0.2005,0.4] | Impossible calibration |

Both internal boundaries belong to the region on their right.
With m = 0.05 and the smaller η = 0.025, T = [−0.20,−0.15].
Neither L nor Z holds, but J does. The lower facing count
suffices at this isolated reading. Just below it the least
cost is two and just above it four.

For unresolved, ℓ = −h and η = 0.15, T₀ consists of −0.25 and
+0.25. Each edge has to reach 0.25 to keep its point. With
neither point the calibration is impossible. With the negative
one alone the cost is two, with the positive one alone four,
and with both even all four can match.

### Zero and the edges of the central interval

For unresolved let x = min(ν,m), y = min(ν,p). If both are
positive, max(x,y) ≤ 0.20 and max(x,y)+η < h, feasible
readings form [−x−η,y+η]. Here T is [−x,y] intersected with
[ℓ−η,ℓ+η]. In A neither L nor R is available. In B four
counts require interior offsets of opposite signs. In both
examples the exact four-count match range is

    −η < ℓ < η.

This is empty for η = 0. Equality at a reading endpoint loses
one strict sign. If one edge is exactly zero the two signs
are unavailable together. At ℓ = 0, η = 0.025 the least costs
are as follows. Positive distances in this table can be
arbitrarily small.

| Example | Both zero | Only m positive | Only p positive | Both positive |
|---|---:|---:|---:|---:|
| A | 0 | 4 | 0 | fail |
| B | 0 | 0 | 2 | fail |

For **any** m,p,η > 0 at ℓ = 0, take
0 < ε ≤ min(m,p,η,0.0005). The [opposite-offset construction](../r429/REPLAY.md#both-edges-at-once)
uses ±ε. Both fall inside the unresolved band and both permit
the reading. For larger reading errors check the wrap before
extending any formula for the central interval. For example
at x = y = η = 0.20 and ℓ = −h the only possibilities are
±0.20. They give a four-count match in A and no four-count
match in B.


### All readings in two examples

Here are the full signed reading ranges in µm at two specified
edge pairs. The arrow gives the least sufficient count choice.
`fail` means all four can match. Every omitted reading in that
direction is impossible. A uses (m,p,η) = (0.05,0.02,0.025).
B uses (0.20,0.10,0.25).

| Example | Direction | Possible readings → least counts |
|---|---|---|
| A | Negative | [−0.275,−0.175) → 2 · {−0.175} → 1 · (−0.175,−0.025) → 4 |
| A | Unresolved | [−0.075,−0.025] → 4 · (−0.025,0.025) → fail · [0.025,0.045] → 0 |
| A | Positive | (−0.005,0.025] → 0 · (0.025,0.175] → 1 · (0.175,0.275] → 4 |
| B | Negative | None |
| B | Unresolved | [−0.4,−0.251] → 0 · (−0.251,−0.25] → 1 · (−0.25,0.25) → fail · [0.25,0.251) → 2 · [0.251,0.35) → 1 · {0.35} → 4 · (0.35,0.4) → 0 |
| B | Positive | [−0.4,−0.35] → 1 · (−0.15,0.4) → 1 |

For example, retain the two counts in B. With an unresolved
direction, readings just below and just above +0.35 both
separate the signed comparisons. The intervening point permits
all three to match. In this row the allowed arc can visit
both signs via the wrap as well as across zero.

## Independent proof over the continuum

The [independent calculation](../../../tests/ring_lag_edges_cycles.py)
uses absolute marks, difference constraints and circular order.
It builds the representatives in [cases.tsv](cases.tsv) without
the direct intervals or answers. Those representatives supply
only settings to the reconstruction. The [extended checks](../../../tests/check_ring_lag_edges.py)
compare the two calculations, including all endpoint flags.

### Absolute marks and the center arrangement

Reuse the verified [absolute assignments](../r429/REPLAY.md#absolute-assignments-and-contacts)
and [shift arrangement](../r427/REPLAY.md#why-finitely-many-center-and-bound-reports-suffice).
There are 39 vertical patterns and 207 choices including horizontal
cells. After checking starts, ends and index jumps, 208 sources
with nine possible reference cell pairs per explanation give
16,848 joint candidates before pruning.

Use w as the unit and write A = a/w, B = b/w and X = λ/w locally.
For each explanation put difference constraints on zero, −s,
the two phases and their differences. Include the lifted phases
and reference cells, both closed shift bounds and a phase
difference X + 4j with j in {−1,0,1}. On the four variables the
twenty directed simple cycles must have nonnegative sums. A
cycle with a strict edge requires a positive sum. These tests
suffice. Tighten the strict inequalities by a common sufficiently
small positive amount, using the finitely many positive margins.
With no negative cycle, shortest paths from an extra source
give feasible potentials. Translate the zero potential to zero.

The closed tests reduce to identities and A ≤ B. The 766
surviving joint assignments use 114 conjunctions of 72 strict
tests of the form

    c + i A + j B + k X > 0,    ij = 0,    i,j,k in {−1,0,1}.

Keep the same assignment bit on both axes until the two
explanations have been joined. At any allowed set of true
offsets unite the first-axis bits of all cells it hits. Do
likewise on the second axis. Intersect these two bit sets
and only then project to seven geometries times four choices.

The 41 affine levels in [−2,2] include the half steps, zero,
integer levels and reflections. Ordering them and evaluating
tests independent of X uses 32 lines in A,B. Their intersections
and vertical lines give nine cuts on A. Retain contacts and
open gaps first on A and then on B. This leaves 217 center
orders in −2 ≤ A ≤ B ≤ 2. Placing ν/w at each absolute level
and in each intervening gap gives 3,221 triples.

This arrangement also covers the direct rectangles. In units
of w the endpoints of the source and lifted cells are integers.
After subtracting the wrap from L and U, each relevant endpoint
is an integer or an integer plus or minus A or B. Five integer
levels and the nine possible translates from −4 through 4 for
each of ±A and ±B give the 41 levels. A candidate outside the
domain has to cross a wall before it can change a clipped
interval. The static conditions involve integer comparisons
with A or B. Equality and contacts are included explicitly.

### Where to put the edges

Fix one center order with n positions for the absolute bound
among points and gaps. Write n = 2k+1.

* In the unresolved category only the effective left and right
  lengths min(ν,m) and min(ν,p) matter. Place each independently
  at all n ranks. They cut **opposite sides** of zero. When they
  occupy the same open absolute gap there is still no comparison
  of their relative sizes needed for the order on either side.
  They can take any two lengths by setting ν to their maximum.
  This gives n² cases, including zero on one side or both.
* In a negative category put m strictly below ν, with p free.
  Insert ν in the cuts before choosing m. At the ith absolute
  point, indexing from zero, there are 2i earlier positions.
  In the gap after that point there are 2i+2, including a new
  open piece below ν in that same gap. Summing gives 2k(k+1)
  or (n²−1)/2 cases. The positive calculation uses p instead.
  The empty categories at or beyond ν follow directly.

The sums are 53,121 unresolved, 26,452 negative and 26,452
positive, **106,025 nonempty category cases**. Subdivide at
each absolute mark boundary, the true bound and the two category
edges. Keep contacts and open cells separately. Drop +h before
classification. There are 1,349,688 cells including 698,292
points. Within each cell all absolute tests are constant.

For each representative the direct rectangles must align with
these cells, including the correct end flags. Give those
rectangles their own bit indices. On all **25,604,640 ordered
cell pairs** compare the projected answers with the corresponding
absolute bits. This preserves the order of explanations. The
tests also cover cases in which no clipping at the bound
can produce a match.

### All possible reports

A closed circular arc hits a consecutive run in circular order.
When the linear listing splits at the wrap this can be a suffix
and a prefix. Even a partial intersection with an open cell
suffices since its bits are constant. If the two ends occupy
the same open cell, the run can be just that cell or the full
list. A hole inside the cell changes neither case. Conversely
choose points in the first and last cells and take the directed
arc between them, crossing the seam when needed. Use its
wrapped midpoint for ℓ and half its length for η. A singleton
uses zero error. The entire circle also works for the full
list. Thus every nonempty run is realized.

For r cells there are r(r−1)+1 distinct nonempty runs, counting
the full list once. Check the direct and independent projections
on all **24,360,977 runs**, including 10,883,813 split runs.
An empty run means impossible calibration. The run argument
does not assume that the numerical lengths at a representative
give the same ℓ or η as at other positions of its ranks.

The independent reading sweep additionally tests the numerical
coordinates at each rank representative. For each true cell
boundary x the reading changes at the applicable endpoints
x ± η modulo δ. Between events of the same slope the order
is fixed. The two slopes can exchange order only when
2η = (x−y) modulo δ. Include 0, h and crossings of the seam
at η = h−|x|. Probe each contact and every intervening gap.
At each radius test every reading endpoint and intervening
interval by distances on three lifts to the absolute cells.
A point admits equality, an open cell requires intersection
with its interior. Compare the entire resulting partition with
the direct sweep, including impossible portions and singletons.
These numerical sweeps check the implementation. The circular
run argument and the following endpoint proof cover the
continuous variation between representatives.

### Independent inverse boundaries

Before imposing either edge, start at every center and bound
triple. Order the two ends of the closed observed arc against
the absolute cells and the seam. Use every point and a midpoint
of every gap for each end, including the outside of the true
bound. In one common open gap also use two distinct interior
points in both orders. Coincident ends cover a singleton or
the entire circle. The whole circle is needed once. This
enumerates every weak order of arc ends and cuts. The order
determines the identities of the surviving cell fragments,
their flags and the expressions for their endpoints. Distances
on opposite sides of zero are tested on separate axes. No
order between the two absolute distances is presumed.

For each of these arcs, split the absolute cells at the arc
ends and keep the parts inside it. Attach an extra bit for
feasibility in addition to the 28 decisions. Test all three
directions.

1. For unresolved, visit the negative fragments from zero
   outward and independently the positive fragments from
   zero outward. A contact enters when its distance is reached.
   An open cell first contributes strictly above its near
   end. Put the zero cell, if available, into both initial
   prefixes. For each pair of prefixes, intersect the accumulated
   assignment bits as before. A projected decision is new
   exactly when it appears at this pair and at neither of
   the two immediate predecessor pairs. Monotonicity proves
   that these are precisely its minimal requirements.
2. For negative or positive visit the appropriate side from
   the farthest fragments inward. The first appearance of
   each projected bit gives its greatest allowable limit
   on that edge, always strict. Points and open fragments
   with the same far end have the same limit.
3. Compare the resulting minimal thresholds and inclusion
   flags to every direct rectangle, rejecting repeated
   requirements, unknown endpoints and any extra or missing
   decisions. The independent calculation uses integer ranks
   2q for a contact at scaled distance q and 2q+1 for a strict
   lower bound there. These ranks encode order and inclusion,
   with no finite tolerance substituted for strictness.

These comparisons check both actual coordinates and which
contacts are admitted. Within each order the same endpoints
control each inequality. This covers shifts fixed at a point,
zero error, zero length on either side, lengths at the bound,
the two raw half steps, isolated contacts and both wrap pieces.


## Controls and certificates

### Equal edges and the advance union

Putting m = p restores the [R430 intervals](../r430/REPLAY.md#exact-conditions)
point for point. The check compares the equal-edge reading
partitions, all 291 archived observations, their advance
unions and the earlier controls. At fixed a,b,ν,m,p,η, the advance
comparison takes the union **of order IDs** over directions and
readings, separately for each saved choice. This is exactly what
the reader's `--advance` option does. It neither sums totals
nor requires all comparisons to have the same report.

On the diagonal compare every one of the 173,847 [R429](../r429/REPLAY.md#exact-conditions)
representative settings against the independent advance
calculation. The 4,867,716 decisions are seven geometries
times four choices at each setting. Taking m = p = ν = h
also leaves only the unresolved report, recovering the
[unrestricted direction](../r426/REPLAY.md).

For each nonempty category case and each geometry and choice
require a construction or an exclusion at full radius. Where
possible choose a report that needs both wrap pieces, then
one requiring distinct offsets, otherwise any matching report.
Read the absolute marks back in both orientations with exact
shifts, wrap, error, category, horizontal cells and selected
counts. For a forced split, neither piece alone can work.
For a forced difference no cell permits both axes together.
The [archive tests](../../../tests/test_ring_lag_edges_archive.py)
also verify every saved witness at every use.

### Three new combinations of order lists

Call the four lists of matching geometries together a vector.
A profile is the direction and that whole vector, ignoring the
numerical settings used to obtain it. Among feasible reports
there are 189 profiles. The 68 negative and 19 positive ones
are unchanged. The unresolved category reaches 102 vectors,
including all 99 in R430 and all vectors attained by resolved
reports. The lists for individual choices still come from
the same 38 sets. The change is in which lists occur together.

The three new profiles all use ν = p = 0.20. They keep
177, 481, 1425 and 1577 with either `none` or `lower`,
and 481 and 1577 with `two`. Here are their `all` lists.

| Profile | [a,b] | m | ℓ | η | All four, hidden x and positions only |
|---:|---|---:|---:|---:|---|
| 119 | [−0.15,0.025] | 0.025 | −0.3125 | 0.2875 | 481 only |
| 121 | [−0.15,0.025] | 0.15 | −0.375 | 0.225 | 1577 only |
| 128 | [−0.10,0.05] | 0.10 | −0.35 | 0.25 | Empty |

Change only m to 0.20 in each row. The first three lists
stay the same, but the fourth now contains **both** 481 and
1577. Profiles 119 and 121 each give 10 disjoint matches with
four counts, on different order IDs. In profile 128 four counts
suffice. With known horizontal alignment, or with both signed
changes, two suffice in all three rows. These are counts of
different outcomes, with no weighting by frequency.

### One report and the disjoint maximum

**For each saved choice there is a single direction and reading
that preserves all the advance disjoint maxima** on the ten
maps. This holds for arbitrary legal a,b,ν,m,p,η. The report
can depend on the choice. It need not preserve every matching
order, maximize the number of matches or be the observed report.
Different comparisons may use their own mark assignments.

For an order set M, write V(M) for its accurate endpoints,
tagged by problem, map, measurement and horizontal alignment.
All surviving incompatible endpoints are distinct. Thus each
distinct accurate endpoint can be used once simultaneously in
that scope. Its vertices give an upper bound as well, since
every edge touches one. Preserving V preserves all the maxima.
Keep only signed links for the combined measurement and only
common horizontal phases for known alignment. No original
survives. A missing link stays a separate result.

The [segment checks](../../../tests/test_ring_lag_edges_archive.py)
use the 3,221 center and bound triples and four choices, giving
12,884 cases. Let U be the advance union. Let E be the union
over exact common offsets, and F the union allowing the two
offsets to be chosen anywhere within the true bound. Then
E ⊆ U ⊆ F. We use sets before restricting to the observed report.

1. **Zero error.** In all cases V(E) occurs in one absolute
   cell when both explanations use the same offset. Choose any
   point in that cell, its actual category and that same reading.
   At η = 0 this gives the advance maximum. The same report
   still supplies those vertices at every larger radius.
2. **Positive error and both edges positive.** In 11,382 cases
   V(E) = V(F), so the preceding construction suffices. In the
   other 1,502, ν > 0 and the cell at zero together with its
   two neighboring open cells gives V(F). The unresolved
   report ℓ = 0 hits all three, even if the band or positive
   radius is arbitrarily small.
3. **At least one edge zero.** Any two offsets in a single
   category are on the same closed half, allowing zero at
   either end. Take K to be the union of the matches within
   [−ν,0] and those within [0,ν], removing +h as usual. Then
   E ⊆ U ⊆ K. When both edges are zero, K can still serve as
   an upper bound. In 12,824 cases V(K) = V(E). The remaining
   60 involve four counts. Exactly one geometry in K supplies
   any vertices outside V(E), 177 in 30 cases and 1425 in 30.
   If that geometry is absent from U, the exact construction
   suffices.

   Otherwise take actual offsets x,y witnessing the new geometry
   in a common category and report. They lie on one closed
   half. Their straight distance is at most h and therefore
   is their circular distance, at most 2η. Use the ordinary
   midpoint as the new reading with the same category. The
   whole segment between x and y stays in that category and
   within error η. This works at equality, even when the original
   report reached them via the wrap.

   For each unordered pair of original absolute cells that can
   witness the new geometry on one half, join the assignments
   over all cells from the first through the last, inclusive.
   In every case they supply V(K). The segment hits both end
   cells and every intervening cell, and any part of an open
   cell carries the same bits. This checks **1,706 segments**,
   including 1,266 with a point cell at an end and 340 with
   zero at an end. Thus the new reading attains the bound.

The numerical maximum checks supplement this proof by comparing
the exact advance union and the observed partitions against the
independent sweeps on all 3,221 triples. Include both edges zero,
one zero and the other at ν or ν/2, both orders of ν/3 and
2ν/3, and lengths 10⁻¹⁸ and 2 × 10⁻¹⁸ with radius 10⁻¹⁸.
For the other settings use the union of the three directions'
radius events and gap probes.

### Why a single choice matters

Use positions alone, hidden alignment, [a,b] = [−0.4,−0.35],
ν = m = 0.25, p = η = 0. This is [setup 23](maxima.csv).
Negative is impossible. Each cell below gives matches /
maximum disjoint over all maps. All other readings are
impossible for the indicated direction.

| Direction | Reading | None | Lower | Two | All |
|---|---|---:|---:|---:|---:|
| Unresolved | {−0.25} | 30/10 | 20/10 | 20/10 | 0/0 |
| Unresolved | (−0.25,−0.20) | **50/20** | 40/20 | 40/20 | **20/20** |
| Unresolved | {−0.20} | 20/20 | 20/20 | 10/10 | 0/0 |
| Unresolved | (−0.20,−0.05] | **46/30** | 46/30 | 46/30 | 0/0 |
| Unresolved | (−0.05,0) | **46/30** | 46/30 | 46/30 | 10/10 |
| Unresolved | {0} | 0/0 | 0/0 | 0/0 | 0/0 |
| Positive | (0,0.15] | 0/0 | 0/0 | 0/0 | 0/0 |
| Positive | (0.15,0.20] | 20/20 | 0/0 | 0/0 | 0/0 |
| Positive | (0.20,0.25] | 36/30 | 36/30 | 36/30 | 0/0 |
| Union | All possible reports | **66/30** | 56/30 | 56/30 | **20/20** |

No report preserves both the disjoint maximum of 30 for no
counts and that of 20 for all four. For the first choice the
largest total is 50, but only 20 of those are disjoint. The
unresolved report at −0.025 attains the disjoint maximum of
30 with 46 matches. For the fourth choice use −0.225 instead.


## Reading the tables

The [builder](../../../physics_first/ring_lag_edges_check.py)
writes 15 CSV files with 35,743 data rows. Match by the explicit
IDs and parameter columns. Fractions are exact. Each interval's
`left` and `right` flags use 1 for inclusion and 0 for exclusion.
Equal endpoints with both flags set give a single point.

| File | Rows | How to read it |
|---|---:|---|
| [geometry](geometry.csv) | 7 | Four drawing IDs per geometry, alignment, order IDs and surviving links |
| [circulation](circulation.csv) | 6 | Both products of each surviving signed comparison |
| [profiles](profiles.csv) | 189 | Direction and the four exact geometry lists. Blank `symmetric_profile` identifies the three new profiles. |
| [minimum](minimum.csv) | 348 | One representative per profile and 159 examples. `hidden` and `known` use positions, `signed` requires both changes. `advance_` columns refer to the union over reports. |
| [results](results.csv) | 756 | The four choices at each representative |
| [examples](examples.csv) | 636 | The four choices at each named example, including 24 impossible reports |
| [offsets](offsets.csv) | 360 | Actual T for each possible report. There are 288 single pieces and 36 reports with two pieces. |
| [witnesses](witnesses.csv) | 1,246 | Phase, shift, offset, errors, indices, movements and all gap counts for both explanations. Read only the saved fields in a decision. |
| [ranges](ranges.csv) | 1,792 | 303 complete reading scans, including 287 singleton pieces |
| [conditions](conditions.csv) | 412 | Minimal edge requirements for feasibility and for each geometry and choice |
| [edges](edges.csv) | 612 | Complete disjoint square partitions for 231 fixed reports. Includes 99 line pieces and 12 points. |
| [controls](controls.csv) | 291 | The R430 observations on the diagonal and their unions |
| [maxima](maxima.csv) | 1,192 | One actual report per saved choice for 298 settings before the report is known |
| [groups](groups.csv) | 11,264 | Matching and equal-size cover for every geometry subset in all 88 scopes |
| [by_map](by_map.csv) | 16,632 | The four totals and least choice for each profile and scope |

Use `report` and `profile` together to identify an observation.
In `results` and `examples` the space-separated geometry and
witness lists correspond in order. All 2,457 representative
uses and 1,323 example uses of the witnesses are checked.
Impossible reports have no profile, offsets, minimum or
witnesses. A feasible empty match list can still have cost
zero. Use `feasible` to distinguish these.

* `scan` fixes a,b,ν,m,p,d,η. Look up ℓ in `ranges`.
* `grid` fixes a,b,ν,d,ℓ,η. Look up m,p in `edges`. Alternatively
  use `conditions`. Unite the boxes marked `calibration=1`.
  Separately, for each geometry and count choice unite all
  boxes listing it in that column. Each row gives one box's
  **contribution**. Include all overlapping boxes in the
  result. Four grids are impossible throughout and have
  no condition rows.
* `setup` fixes a,b,ν,m,p,η. In `maxima` the `union` and `kept`
  lists refer to one count choice. `tagged_vertices` combines
  all map, measurement and alignment tags. It counts the same
  accurate pair separately under different tags. Use `groups`
  for a numerical disjoint count within a scope. `total`,
  `largest_single` and `kept_total` are position totals with
  hidden alignment, respectively for the union, the largest
  single report and the recorded report preserving all tagged
  endpoints. `full_list` asks whether one report can retain
  every order for that choice. `full_vector` asks the same over
  all four choices together. `joint_disjoint` asks whether one
  report can preserve all tagged disjoint maxima across the
  four choices. This holds at 268 of the 298 archived settings.
  These settings illustrate the proof and include boundary
  cases. No frequency interpretation is intended.

For a profile and choice, use its exact geometry list in the
`geometries` column of `groups`. The ten maps and their total,
two problems, two measurements and two horizontal cases give
88 scopes. All 128 subsets of seven geometries have certificates
so even a union can be checked directly. Only 38 subsets occur
as a single observed choice. The [independent checks](../../../tests/test_ring_lag_edges_archive.py)
recover eligible and selected orders, verify matching disjointness,
cover every edge with an equal number of endpoints, and check
by exhaustive search on each map. Over all subsets and scopes
there are 3,253 match rows, 6,987 separated rows and 1,024
rows without a signed link. These counts include subsets that
cannot arise from an observed report.

The [printed-output check](../../../tests/ring_lag_edges_reader.py)
checks every representative, scope and saved choice. For both
measurements and both horizontal cases on the pair totals it
also reads all archived reading scans, edge grids and advance
settings. It compares exact endpoints, statuses, costs, totals,
disjoint counts and order IDs. The [unit tests](../../../tests/test_ring_lag_edges.py)
include individual orders, invalid input, map restrictions,
contacts, nests, wraps and actual signed examples.

## Clean replay

Before new science verify 40,863 earlier entries and the 29
separate R374 interruption hashes. Reproduce [R430](../r430/REPLAY.md#clean-replay)
from a fresh disk export, including the 20 extended checks
and all 31 reader commands. For R431 start from a fresh export
containing the results. Run each phase below from the repository
root in its own sequential caller. The [driver](replay.sh)
uses the [shared setup](../r387/phases.sh). Set WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON as needed. Keep disk
scratch, one numerical thread, 1,536 MiB address space and
420 s per command and phase. The [signal observer](../../workflow/REPLAY_SIGNALS.md)
on daisy is optional. Keep raw logs local.

    timeout 420 bash docs/physics-first/r431/replay.sh prerequisites
    timeout 420 bash docs/physics-first/r431/replay.sh maps
    timeout 420 bash docs/physics-first/r431/replay.sh traces
    timeout 420 bash docs/physics-first/r431/replay.sh comparisons
    timeout 420 bash docs/physics-first/r431/replay.sh response
    timeout 420 bash docs/physics-first/r431/replay.sh rounding
    timeout 420 bash docs/physics-first/r431/replay.sh recording
    timeout 420 bash docs/physics-first/r431/replay.sh starts
    timeout 420 bash docs/physics-first/r431/replay.sh intervals
    timeout 420 bash docs/physics-first/r431/replay.sh lag_sign
    timeout 420 bash docs/physics-first/r431/replay.sh exact_lag
    timeout 420 bash docs/physics-first/r431/replay.sh lag_arc
    timeout 420 bash docs/physics-first/r431/replay.sh lag_plan
    timeout 420 bash docs/physics-first/r431/replay.sh lag_joint
    timeout 420 bash docs/physics-first/r431/replay.sh lag_band
    timeout 420 bash docs/physics-first/r431/replay.sh lag_report
    timeout 420 bash docs/physics-first/r431/replay.sh lag_edges
    timeout 420 bash docs/physics-first/r431/replay.sh tests

Require 40,863 prior entries, 29 interruption hashes, 1,346 inputs
and 34 result hashes before and after each phase. Require all
2,387 prerequisite tests, 517 earlier products, the 13 direct
R375 and R376 tables and the R405 primal and dual audit. The
15 tables and [figure](lag_edges.png) bring the total to 533
products. Repeat the prerequisites and add the 71 new tests
for 2,458 targeted tests. Run groups of 2,056, 46, 54, 55,
52, 60, 64 and 71 in separate processes to release their caches.

Run the 92 extended checks below separately in sequence with
the same limits using the numerical Python interpreter and
standard library. Set the same thread limits and use
`ulimit -v 1572864` before the standalone commands. The
numbered parts take the zero-based enumeration index modulo
the number of parts in that family. The [check driver](../../../tests/check_ring_lag_edges.py)
lists the sizes. Repeat all 37 [reader commands](#reader).

    timeout 420 python -BS -m tests.check_ring_lag_edges ranks0
    timeout 420 python -BS -m tests.check_ring_lag_edges ranks1
    timeout 420 python -BS -m tests.check_ring_lag_edges ranks2
    timeout 420 python -BS -m tests.check_ring_lag_edges unions0
    timeout 420 python -BS -m tests.check_ring_lag_edges unions1
    timeout 420 python -BS -m tests.check_ring_lag_edges marks0
    timeout 420 python -BS -m tests.check_ring_lag_edges marks1
    timeout 420 python -BS -m tests.check_ring_lag_edges marks2
    timeout 420 python -BS -m tests.check_ring_lag_edges marks3
    timeout 420 python -BS -m tests.check_ring_lag_edges marks4
    timeout 420 python -BS -m tests.check_ring_lag_edges marks5
    timeout 420 python -BS -m tests.check_ring_lag_edges marks6
    timeout 420 python -BS -m tests.check_ring_lag_edges marks7
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps0
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps1
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps2
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps3
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps4
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps5
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps6
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps7
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps8
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps9
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps10
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps11
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps12
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps13
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps14
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps15
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps16
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps17
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps18
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps19
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps20
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps21
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps22
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps23
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps24
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps25
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps26
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps27
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps28
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps29
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps30
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps31
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps32
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps33
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps34
    timeout 420 python -BS -m tests.check_ring_lag_edges sweeps35
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse0
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse1
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse2
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse3
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse4
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse5
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse6
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse7
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse8
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse9
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse10
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse11
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse12
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse13
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse14
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse15
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse16
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse17
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse18
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse19
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse20
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse21
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse22
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse23
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse24
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse25
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse26
    timeout 420 python -BS -m tests.check_ring_lag_edges inverse27
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima0
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima1
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima2
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima3
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima4
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima5
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima6
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima7
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima8
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima9
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima10
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima11
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima12
    timeout 420 python -BS -m tests.check_ring_lag_edges maxima13
    timeout 420 python -BS -m tests.check_ring_lag_edges reader

Stop at this comparison of unequal known edges. No new sample,
release, design, placement search, retuning, added velocity
error, noise simulation, outline fit, evolution, 3D, pressure
replay, solver change or qualification, hardware, FEM or
historical allocation enters this study.

[Water interpretation](../RING_LAG_EDGES.md#what-is-hardest-to-do-in-water) · [Next task](../../../SESSION_HANDOFF.md#next-task)
